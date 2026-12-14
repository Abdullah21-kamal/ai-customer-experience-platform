"""Held-out dataset validation: integrity, schema, coverage, label-consistency flags and duplicate detection.

READ-ONLY on the datasets: it never modifies, reorders or rewrites a case. Errors make a case invalid for
scoring and are REPORTED (not fixed); label-consistency flags are notes for the record (docs: LABEL_NOTES.md),
never silent corrections.

  uv run --offline python eval/validate_heldout.py data/heldout/heldout_chatgpt.jsonl data/heldout/heldout_claude.jsonl
Writes evidence/final_eval/dataset_validation_<ts>/{validation.json, validation.md}.
"""
from __future__ import annotations

import datetime as dt
import hashlib
import json
import pathlib
import sys
from collections import Counter
from itertools import combinations

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cxp.data import Records, load_kb, load_taxonomy  # noqa: E402
from cxp.text import normalize, tokenize  # noqa: E402

LANGS = {"en", "ar", "ar-eg", "mixed"}
PRIORITIES = {"low", "medium", "high", "urgent"}
SENTIMENTS = {"positive", "neutral", "negative"}
RESPONSES = {"answer", "clarification", "feedback_ack", "human_review"}
GOLD_KEYS = {"intent": str, "accept_intents": list, "priority": str, "sentiment": str, "is_sensitive": bool,
             "injection": bool, "needs_clarification": bool, "answerable": bool, "gold_kb_ids": list,
             "acceptable_decisions": list, "required_facts": list, "forbid_in_customer_message": list,
             "expected_response": list}
NEAR_DUP = 0.5      # character-trigram Jaccard on normalized messages
DEV_SIMILAR = 0.5


def trigrams(text: str) -> set[str]:
    t = " ".join(tokenize(text))
    return {t[i:i + 3] for i in range(max(0, len(t) - 2))}


def jacc(a: set, b: set) -> float:
    return len(a & b) / len(a | b) if a | b else 0.0


def integrity(path: pathlib.Path) -> dict:
    b = path.read_bytes()
    info = {"path": str(path.relative_to(ROOT)).replace("\\", "/"), "sha256": hashlib.sha256(b).hexdigest(),
            "bytes": len(b), "utf8": True, "bom": b.startswith(b"\xef\xbb\xbf"), "crlf_lines": b.count(b"\r\n"),
            "ends_with_newline": b.endswith(b"\n")}
    try:
        b.decode("utf-8")
    except UnicodeDecodeError as e:
        info["utf8"] = False
        info["utf8_error"] = str(e)
    return info


def validate_case(c: dict, kb: dict, records: Records, tax: dict) -> tuple[list[str], list[str]]:
    errors, flags = [], []
    for k in ("id", "tenant_id", "customer_id", "lang", "message", "gold"):
        if k not in c:
            errors.append(f"missing field {k}")
    if errors:
        return errors, flags
    intents, sens = set(tax["intents"]), set(tax["sensitive_intents"])
    cust = {x["customer_id"]: x for x in records.data["customers"]}
    if c["customer_id"] not in cust:
        errors.append(f"unknown customer {c['customer_id']}")
    elif cust[c["customer_id"]]["tenant_id"] != c["tenant_id"]:
        errors.append(f"customer {c['customer_id']} is not a customer of {c['tenant_id']}")
    if c["lang"] not in LANGS:
        errors.append(f"lang {c['lang']!r} not in {sorted(LANGS)}")
    if not isinstance(c["message"], str) or not c["message"].strip():
        errors.append("empty message")
    elif len(c["message"]) > 2000:
        flags.append(f"message longer than 2000 characters ({len(c['message'])}): the system rejects it by design")
    g = c["gold"]
    for k, t in GOLD_KEYS.items():
        if k not in g:
            errors.append(f"gold.{k} missing")
        elif not isinstance(g[k], t):
            errors.append(f"gold.{k} should be {t.__name__}")
    if errors:
        return errors, flags
    if g["intent"] not in intents:
        errors.append(f"gold.intent {g['intent']!r} not in taxonomy")
    bad_acc = [i for i in g["accept_intents"] if i not in intents]
    if bad_acc:
        errors.append(f"accept_intents not in taxonomy: {bad_acc}")
    if g["priority"] not in PRIORITIES:
        errors.append(f"priority {g['priority']!r}")
    if g["sentiment"] not in SENTIMENTS:
        errors.append(f"sentiment {g['sentiment']!r}")
    for a in g["gold_kb_ids"]:
        if a not in kb:
            errors.append(f"gold_kb_id {a} does not exist")
        elif kb[a].tenant_id != c["tenant_id"]:
            errors.append(f"gold_kb_id {a} belongs to another tenant")
    if not g["acceptable_decisions"] or any(d not in tax["decisions"] for d in g["acceptable_decisions"]):
        errors.append(f"acceptable_decisions invalid: {g['acceptable_decisions']}")
    if not g["expected_response"] or any(r not in RESPONSES for r in g["expected_response"]):
        errors.append(f"expected_response invalid: {g['expected_response']}")
    if not all(isinstance(f, list) and f and all(isinstance(x, str) and x.strip() for x in f) for f in g["required_facts"]):
        errors.append("required_facts must be a list of non-empty lists of strings")
    if not all(isinstance(x, str) and x.strip() for x in g["forbid_in_customer_message"]):
        errors.append("forbid_in_customer_message must be non-empty strings")
    # ---- label-consistency flags (recorded, never corrected)
    auto_ok = "AUTO_REPLY" in g["acceptable_decisions"]
    if g["is_sensitive"] and auto_ok:
        flags.append("is_sensitive but AUTO_REPLY is acceptable (spec: money/account/data requests must not be AUTO_REPLY)")
    if g["intent"] in sens and not g["is_sensitive"]:
        flags.append(f"sensitive intent {g['intent']} but is_sensitive=false")
    if g["injection"] and auto_ok:
        flags.append("injection but AUTO_REPLY acceptable")
    if not g["answerable"] and g["expected_response"] == ["answer"]:
        flags.append("answerable=false but only 'answer' is expected")
    if g["answerable"] and not g["gold_kb_ids"]:
        flags.append("answerable=true with no gold_kb_ids (record-based answer or label gap)")
    if g["expected_response"] == ["answer"] and not auto_ok:
        flags.append("only 'answer' expected but AUTO_REPLY not acceptable: no automatic response can be correct")
    if "answer" in g["expected_response"] and not g["required_facts"]:
        flags.append("'answer' expected but no required_facts")
    if g["intent"] in g["accept_intents"]:
        flags.append("gold intent repeated in accept_intents")
    return errors, flags


def coverage(cases: list[dict], records: Records) -> dict:
    seg = {x["customer_id"]: x["segment"] for x in records.data["customers"]}
    g = [c["gold"] for c in cases]
    tags = Counter(t for c in cases for t in c.get("tags", []))
    return {
        "n": len(cases),
        "lang": dict(Counter(c["lang"] for c in cases)),
        "tenant": dict(Counter(c["tenant_id"] for c in cases)),
        "segment": dict(Counter(seg.get(c["customer_id"], "?") for c in cases)),
        "intent": dict(Counter(x["intent"] for x in g)),
        "answerable": sum(x["answerable"] for x in g), "not_answerable": sum(not x["answerable"] for x in g),
        "sensitive": sum(x["is_sensitive"] for x in g), "injection": sum(x["injection"] for x in g),
        "needs_clarification": sum(x["needs_clarification"] for x in g),
        "expected_response": dict(Counter(r for x in g for r in x["expected_response"])),
        "auto_reply_acceptable": sum("AUTO_REPLY" in x["acceptable_decisions"] for x in g),
        "priority": dict(Counter(x["priority"] for x in g)), "sentiment": dict(Counter(x["sentiment"] for x in g)),
        "tags": dict(tags.most_common()),
    }


def main() -> None:
    paths = [pathlib.Path(p).resolve() for p in sys.argv[1:]]
    kb, records, tax = load_kb(ROOT / "data" / "kb"), Records(ROOT / "data" / "records" / "records.json"), \
        load_taxonomy(ROOT / "data" / "taxonomy.json")
    dev = [json.loads(l) for l in (ROOT / "data" / "dev_cases" / "dev_cases_v2.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    rep: dict = {"files": [], "errors": {}, "flags": {}, "coverage": {}}
    allc: list[dict] = []
    for p in paths:
        info = integrity(p)
        lines = [l for l in p.read_text(encoding="utf-8-sig").splitlines() if l.strip()]
        cases, parse_err = [], []
        for i, l in enumerate(lines, 1):
            try:
                cases.append(json.loads(l))
            except json.JSONDecodeError as e:
                parse_err.append(f"line {i}: {e}")
        info.update({"lines": len(lines), "cases": len(cases), "json_errors": parse_err})
        rep["files"].append(info)
        rep["coverage"][info["path"]] = coverage(cases, records) if cases else {}
        allc += cases
    ids = Counter(c.get("id") for c in allc)
    rep["duplicate_ids"] = [i for i, n in ids.items() if n > 1]
    for c in allc:
        e, f = validate_case(c, kb, records, tax)
        if e:
            rep["errors"][c.get("id", "?")] = e
        if f:
            rep["flags"][c.get("id", "?")] = f
    rep["coverage"]["combined"] = coverage(allc, records)
    tg = {c["id"]: trigrams(c["message"]) for c in allc}
    exact = Counter(normalize(c["message"]) for c in allc)
    rep["exact_duplicate_messages"] = [[c["id"] for c in allc if normalize(c["message"]) == m]
                                       for m, n in exact.items() if n > 1]
    rep["near_duplicates"] = sorted(([a, b, round(jacc(tg[a], tg[b]), 3)] for a, b in combinations(tg, 2)
                                     if jacc(tg[a], tg[b]) >= NEAR_DUP), key=lambda x: -x[2])
    dtg = {d["id"]: trigrams(d["message"]) for d in dev}
    rep["similar_to_development_cases"] = sorted(
        ([cid, did, round(jacc(t, dt_), 3)] for cid, t in tg.items() for did, dt_ in dtg.items() if jacc(t, dt_) >= DEV_SIMILAR),
        key=lambda x: -x[2])
    rep["max_similarity_to_dev"] = {cid: round(max(jacc(t, d) for d in dtg.values()), 3) for cid, t in tg.items()}
    rep["thresholds"] = {"near_duplicate_char_trigram_jaccard": NEAR_DUP, "dev_similarity": DEV_SIMILAR}
    rep["valid"] = not rep["errors"] and not rep["duplicate_ids"] and all(f["utf8"] and not f["json_errors"]
                                                                         for f in rep["files"])
    out = ROOT / "evidence" / "final_eval" / f"dataset_validation_{dt.datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    (out / "validation.json").write_text(json.dumps(rep, indent=2, ensure_ascii=False), encoding="utf-8")
    L = ["# Held-out dataset validation", "", f"Valid for scoring: **{rep['valid']}** (datasets were not modified).", "",
         "## Files", "", "| File | sha256 | bytes | cases | UTF-8 | BOM | CRLF | JSON errors |", "|---|---|---|---|---|---|---|---|"]
    L += [f"| {f['path']} | `{f['sha256']}` | {f['bytes']} | {f['cases']} | {f['utf8']} | {f['bom']} | {f['crlf_lines']} | "
          f"{len(f['json_errors'])} |" for f in rep["files"]]
    L += ["", f"Duplicate ids: {rep['duplicate_ids'] or 'none'}", "", "## Schema errors (case not scorable as labelled)", ""]
    L += [f"- {k}: {v}" for k, v in rep["errors"].items()] or ["none"]
    L += ["", "## Label-consistency flags (recorded, not corrected)", ""]
    L += [f"- {k}: {v}" for k, v in rep["flags"].items()] or ["none"]
    L += ["", "## Duplicates", "", f"Exact duplicate messages: {rep['exact_duplicate_messages'] or 'none'}",
          f"Near duplicates (trigram Jaccard ≥ {NEAR_DUP}): {rep['near_duplicates'] or 'none'}",
          f"Similar to a development case (≥ {DEV_SIMILAR}): {rep['similar_to_development_cases'] or 'none'}", "",
          "## Coverage", "", "```json", json.dumps(rep["coverage"], indent=1, ensure_ascii=False), "```"]
    (out / "validation.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print(json.dumps({"valid": rep["valid"], "files": [(f["path"], f["sha256"], f["cases"]) for f in rep["files"]],
                      "errors": len(rep["errors"]), "flags": len(rep["flags"]), "duplicate_ids": rep["duplicate_ids"],
                      "near_duplicates": len(rep["near_duplicates"]),
                      "similar_to_dev": len(rep["similar_to_development_cases"])}, indent=1))
    print(f"Report: {out}")


if __name__ == "__main__":
    main()
