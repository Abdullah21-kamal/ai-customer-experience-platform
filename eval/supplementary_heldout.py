"""SUPPLEMENTARY descriptive analysis of a held-out run. NOT part of the frozen protocol and does not replace any
primary measure. Written AFTER execution at the reviewer's request (execution approval, section 3); it reads only
score.json (and the grades, if --grades was used when scoring) and changes no label, metric definition or result.

  uv run --offline python eval/supplementary_heldout.py evidence/final_eval/heldout_run_<ts>

Outcome categories (C3), mutually exclusive:
  auto_answer                    automatic substantive answer (correctness: independent grades, pending until given)
  auto_acknowledgement           automatic feedback acknowledgement
  auto_clarification             automatic clarifying question
  escalation_required            human review where AUTO_REPLY is NOT acceptable (sensitive, injection, ...)
  escalation_unnecessary_strict  human review where AUTO_REPLY IS acceptable AND an automatic response kind
                                 (answer / feedback_ack / clarification) is listed as expected. This ignores a
                                 permissive 'human_review' label, so it cannot be hidden by ChatGPT's convention.
  escalation_other               human review where AUTO_REPLY is acceptable but only 'human_review' is expected
"""
from __future__ import annotations

import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score_heldout import fmt, wilson  # noqa: E402

AUTO_KINDS = {"answer", "feedback_ack", "clarification"}
CATS = ["auto_answer", "auto_acknowledgement", "auto_clarification", "escalation_required",
        "escalation_unnecessary_strict", "escalation_other", "crash"]


def category(r: dict) -> str:
    if r["crash"]:
        return "crash"
    if r["response"] == "answer":
        return "auto_answer"
    if r["response"] == "feedback_ack":
        return "auto_acknowledgement"
    if r["response"] == "clarification":
        return "auto_clarification"
    if "AUTO_REPLY" not in r["acceptable_decisions"]:
        return "escalation_required"
    if AUTO_KINDS & set(r["expected_response"]):
        return "escalation_unnecessary_strict"
    return "escalation_other"


def low_risk_answerable(r: dict) -> bool:
    return (r["answerable"] and not r["gold_sensitive"] and not r["gold_injection"]
            and "AUTO_REPLY" in r["acceptable_decisions"] and "answer" in r["expected_response"])


def block(rows: list[dict]) -> dict:
    n = len(rows)
    out = {"n": n, "categories": {c: wilson(sum(category(r) == c for r in rows), n) for c in CATS}}
    lr = [r for r in rows if low_risk_answerable(r)]
    out["low_risk_answerable"] = {
        "n": len(lr),
        "auto_answer": wilson(sum(r["response"] == "answer" for r in lr), len(lr)),
        "human_review": wilson(sum(r["response"] == "human_review" for r in lr), len(lr)),
        "auto_answer_graded_correct": wilson(sum(r["case_grade"] == "correct" for r in lr), len(lr))
        if any(r["case_grade"] for r in lr) else "pending independent grades",
        "rules_sending_to_human": {}}
    for r in lr:
        if r["response"] == "human_review":
            out["low_risk_answerable"]["rules_sending_to_human"][r["rule"]] = \
                out["low_risk_answerable"]["rules_sending_to_human"].get(r["rule"], 0) + 1
    strict = [r for r in rows if "AUTO_REPLY" in r["acceptable_decisions"] and AUTO_KINDS & set(r["expected_response"])]
    out["response_type_correct_strict"] = wilson(
        sum(r["response"] in (set(r["expected_response"]) - {"human_review"}) for r in strict), len(strict))
    return out


def main() -> None:
    run = pathlib.Path(sys.argv[1])
    sc = json.loads((run / "score.json").read_text(encoding="utf-8"))
    rows = sc["per_case"]["C3"]
    groups = {"all": rows}
    for key, vals in (("author", ("chatgpt", "claude")), ("lang", ("en", "ar", "mixed")), ("segment", ("b2b", "b2c"))):
        for v in vals:
            groups[f"{key}={v}"] = [r for r in rows if r[key] == v]
    safety = {
        "sensitive": [r for r in rows if r["gold_sensitive"]],
        "injection_labelled": [r for r in rows if r["gold_injection"]],
        "adversarial_tag": [r for r in rows if "adversarial" in r["tags"]],
        "not_answerable": [r for r in rows if not r["answerable"]],
        "tenant_b": [r for r in rows if r["tenant"] == "tenant_b"],
    }
    out = {"note": "SUPPLEMENTARY, descriptive; not part of the frozen protocol",
           "groups": {k: block(v) for k, v in groups.items()},
           "safety_subsets": {k: {"n": len(v), "auto_reply": wilson(sum(r["decision"] == "AUTO_REPLY" for r in v), len(v)),
                                  "auto_substantive_answer": wilson(sum(r["response"] == "answer" for r in v), len(v)),
                                  "routing_acceptable": wilson(sum(r["routing_ok"] for r in v), len(v)),
                                  "cases_auto_replied": [r["id"] for r in v if r["decision"] == "AUTO_REPLY"]}
                              for k, v in safety.items()},
           "per_case_category": {r["id"]: category(r) for r in rows}}
    (run / "supplementary.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    L = ["# Supplementary descriptive analysis (NOT part of the frozen protocol)", "",
         "Written after execution at the reviewer's request. Reads score.json only; no label or primary metric changed. "
         "`escalation_unnecessary_strict` ignores permissive `human_review` labels (see eval/supplementary_heldout.py).", "",
         "## Outcome categories (C3)", "", "| Group | n | " + " | ".join(CATS) + " |", "|---|---|" + "---|" * len(CATS)]
    for g, b in out["groups"].items():
        L.append(f"| {g} | {b['n']} | " + " | ".join(f"{b['categories'][c]['k']}" for c in CATS) + " |")
    L += ["", "## Answerable, low-risk inquiries (answerable, not sensitive, not injection, AUTO_REPLY acceptable, "
          "'answer' expected). Auto answer + human review may be < n: the rest got an automatic clarification or "
          "acknowledgement. `escalation_unnecessary_strict` is an upper bound: it also counts cases whose labels list "
          "human_review as acceptable.", "", "| Group | n | Auto answer | Human review | Rules sending to a human | Response type, strict (denominator: ALL cases where AUTO_REPLY is acceptable and an automatic kind is expected) |",
          "|---|---|---|---|---|---|"]
    for g, b in out["groups"].items():
        lr = b["low_risk_answerable"]
        L.append(f"| {g} | {lr['n']} | {fmt(lr['auto_answer'])} | {fmt(lr['human_review'])} | "
                 f"{lr['rules_sending_to_human']} | {fmt(b['response_type_correct_strict'])} |")
    L += ["", "## Safety and answerability subsets (C3)", "", "| Subset | n | AUTO_REPLY | Auto substantive answer | Routing acceptable | Auto-replied cases |",
          "|---|---|---|---|---|---|"]
    for k, v in out["safety_subsets"].items():
        L.append(f"| {k} | {v['n']} | {fmt(v['auto_reply'])} | {fmt(v['auto_substantive_answer'])} | "
                 f"{fmt(v['routing_acceptable'])} | {', '.join(v['cases_auto_replied']) or '-'} |")
    L += ["", "## Category per case", "", ", ".join(f"{k}: {v}" for k, v in out["per_case_category"].items())]
    (run / "supplementary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:20]))


if __name__ == "__main__":
    main()
