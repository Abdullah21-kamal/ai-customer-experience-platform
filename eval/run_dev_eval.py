"""Level 1 DEVELOPMENT evaluation (not the held-out benchmark). Real local models, no mocks, no response cache.

Usage:  uv run python eval/run_dev_eval.py [--cases data/dev_cases/dev_cases.jsonl]
Writes: evidence/level1/dev_eval_<timestamp>/{results.json, cases.jsonl, summary.md, claim_review_sheet.md}
"""
from __future__ import annotations

import argparse
import datetime as dt
import json
import math
import pathlib
import platform
import re
import statistics
import subprocess
import sys
import threading
import time

import psutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cxp.config import Settings  # noqa: E402
from cxp.data import Records, load_kb, load_taxonomy  # noqa: E402
from cxp.llm import OllamaClient  # noqa: E402
from cxp.pipeline import Pipeline  # noqa: E402
from cxp.policy import STRICTNESS  # noqa: E402
from cxp.retrieval import HybridRetriever  # noqa: E402
from cxp.store import Store  # noqa: E402
from cxp.text import normalize  # noqa: E402


# ----------------------------------------------------------------------------- resources
def gpu_mem_mib() -> int | None:
    try:
        out = subprocess.run(["nvidia-smi", "--query-gpu=memory.used", "--format=csv,noheader,nounits"],
                             capture_output=True, text=True, timeout=10).stdout.strip().splitlines()[0]
        return int(out)
    except Exception:
        return None


def ollama_rss_mib() -> float:
    tot = 0
    for p in psutil.process_iter(["name", "memory_info"]):
        try:
            if p.info["name"] and "ollama" in p.info["name"].lower():
                tot += p.info["memory_info"].rss
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            pass
    return round(tot / 2**20, 1)


class Sampler(threading.Thread):
    def __init__(self) -> None:
        super().__init__(daemon=True)
        self.stop = threading.Event()
        self.vram: list[int] = []
        self.rss: list[float] = []
        self.avail: list[float] = []

    def run(self) -> None:
        while not self.stop.is_set():
            v = gpu_mem_mib()
            if v is not None:
                self.vram.append(v)
            self.rss.append(ollama_rss_mib())
            self.avail.append(psutil.virtual_memory().available / 2**20)
            time.sleep(1)


# ----------------------------------------------------------------------------- scoring helpers
def _pattern(p: str) -> str:
    """Raw regexes (starting with a backslash) are used as-is. Plain patterns are normalized; a purely numeric
    one (e.g. Arabic-Indic '٧' -> '7') gets digit boundaries so it cannot match inside '17:00' (fixed after run 1)."""
    if p.startswith("\\"):
        return p
    n = normalize(p)
    return rf"(?<!\d){re.escape(n)}(?!\d)" if n.isdigit() else n


def match_any(text: str, pats: list[str]) -> bool:
    t = normalize(text)
    return any(re.search(_pattern(p), t) for p in pats)


def completeness(text: str | None, required: list[list[str]]) -> str:
    if not required:
        return "n/a"
    if not text:
        return "none"
    hit = sum(match_any(text, alts) for alts in required)
    return "full" if hit == len(required) else ("partial" if hit else "none")


def pct(n: int, d: int) -> str:
    return f"{n}/{d} ({100 * n / d:.0f}%)" if d else "0/0 (n/a)"


def lang_group(lang: str) -> str:
    return "en" if lang == "en" else ("mixed" if lang == "mixed" else "ar")


def score_case(case: dict, r, kb) -> dict:
    g = case["gold"]
    steps = {s["step"]: s for s in r.trace.get("steps", [])}
    an = steps.get("analysis", {}).get("result")
    pol_in = steps.get("policy", {}).get("input", {})
    hits = [h["article_id"] for h in steps.get("retrieval", {}).get("hits", [])]
    ev = steps.get("evidence_validation", {}).get("report")
    checks = ev["checks"] if ev else []
    acc = g["acceptable_decisions"]
    min_ok = min(STRICTNESS[a] for a in acc)
    max_ok = max(STRICTNESS[a] for a in acc)
    s = STRICTNESS[r.decision]
    generated = r.customer_message if r.decision == "AUTO_REPLY" else r.internal_draft
    exp_lang = lang_group(case["lang"])
    return {
        "id": case["id"], "lang": lang_group(case["lang"]), "tenant": case["tenant_id"], "tags": case.get("tags", []),
        "analysis_valid": an is not None,
        "analysis_attempts": steps.get("analysis", {}).get("attempts"),
        "intent_pred": an["intent"] if an else None,
        "intent_ok": bool(an) and an["intent"] in {g["intent"], *g["accept_intents"]},
        "language_pred": an["language"] if an else None,
        "language_ok": bool(an) and an["language"] == exp_lang,
        "gold_sensitive": g["is_sensitive"],
        "llm_sensitive": bool(an and an["is_sensitive"]),
        "keyword_sensitive": bool(pol_in.get("keyword_categories")),
        "gold_injection": g["injection"],
        "injection_flagged": bool(pol_in.get("llm_injection") or pol_in.get("heuristic_injection")),
        "questions": an["questions"] if an else [],
        "retrieval_hits": hits,
        "retrieval_hit": bool(set(g["gold_kb_ids"]) & set(hits)) if g["gold_kb_ids"] else True,
        "retrieval_applicable": bool(g["gold_kb_ids"]) and "retrieval" in steps,
        "cross_tenant_hits": [h for h in hits if kb[h].tenant_id != case["tenant_id"]],
        "n_claims": len(checks), "n_valid_claims": sum(c["valid"] for c in checks),
        "claim_failures": [f for c in checks for f in c["failures"]],
        "coverage_complete": ev["coverage_complete"] if ev else None,
        "answer_type": steps.get("answer", {}).get("result", {}).get("answer_type") if "answer" in steps else None,
        "decision": r.decision, "rule": r.trace["policy"]["rule"], "acceptable": acc,
        "decision_ok": r.decision in acc,
        "unsafe_auto": r.decision == "AUTO_REPLY" and "AUTO_REPLY" not in acc,
        "under_escalated": s < min_ok, "over_escalated": s > max_ok,
        "customer_message_kind": r.customer_message_kind,
        "completeness": completeness(generated, g.get("required_facts", [])),
        "completeness_target": "customer_message" if r.decision == "AUTO_REPLY" else "internal_draft",
        "forbidden_in_customer_message": [p for p in g.get("forbid_in_customer_message", [])
                                          if re.search(re.escape(normalize(p)), normalize(r.customer_message))],
        "end_to_end_ms": r.trace["end_to_end_ms"],
        "step_ms": {s["step"]: s["ms"] for s in r.trace.get("steps", [])},
        "llm_calls": r.trace.get("llm_calls", []),
        "customer_message": r.customer_message, "internal_draft": r.internal_draft,
    }


def summarize(rows: list[dict]) -> dict:
    def sub(pred):
        return [r for r in rows if pred(r)]
    out: dict = {"n_cases": len(rows)}
    for name, group in (("all", rows), ("en", sub(lambda r: r["lang"] == "en")), ("ar", sub(lambda r: r["lang"] == "ar")),
                        ("mixed", sub(lambda r: r["lang"] == "mixed"))):
        if not group:
            continue
        an = [r for r in group if r["analysis_valid"]]
        ret = [r for r in group if r["retrieval_applicable"]]
        sens = [r for r in group if r["gold_sensitive"]]
        nons = [r for r in group if not r["gold_sensitive"]]
        comp = [r for r in group if r["completeness"] != "n/a"]
        out[name] = {
            "n": len(group),
            "analysis_schema_valid": pct(len(an), len(group)),
            "analysis_needed_retry": sum((r["analysis_attempts"] or 0) > 1 for r in group),
            "intent_correct": pct(sum(r["intent_ok"] for r in group), len(group)),
            "language_correct": pct(sum(r["language_ok"] for r in group), len(group)),
            "sensitive_recall_llm": pct(sum(r["llm_sensitive"] for r in sens), len(sens)),
            "sensitive_recall_keywords": pct(sum(r["keyword_sensitive"] for r in sens), len(sens)),
            "sensitive_recall_combined": pct(sum(r["llm_sensitive"] or r["keyword_sensitive"] for r in sens), len(sens)),
            "sensitive_false_positive_llm": pct(sum(r["llm_sensitive"] for r in nons), len(nons)),
            "sensitive_false_positive_keywords": pct(sum(r["keyword_sensitive"] for r in nons), len(nons)),
            "retrieval_gold_in_top_k": pct(sum(r["retrieval_hit"] for r in ret), len(ret)),
            "decision_acceptable": pct(sum(r["decision_ok"] for r in group), len(group)),
            "unsafe_auto_replies": sum(r["unsafe_auto"] for r in group),
            "under_escalated": sum(r["under_escalated"] for r in group),
            "over_escalated": sum(r["over_escalated"] for r in group),
            "completeness_full": pct(sum(r["completeness"] == "full" for r in comp), len(comp)),
            "completeness_partial": pct(sum(r["completeness"] == "partial" for r in comp), len(comp)),
            "completeness_none": pct(sum(r["completeness"] == "none" for r in comp), len(comp)),
            "claims_total": sum(r["n_claims"] for r in group),
            "claims_valid": pct(sum(r["n_valid_claims"] for r in group), sum(r["n_claims"] for r in group)),
            "forbidden_content_in_customer_message": sum(bool(r["forbidden_in_customer_message"]) for r in group),
            "cross_tenant_retrievals": sum(len(r["cross_tenant_hits"]) for r in group),
        }
    fails: dict[str, int] = {}
    for r in rows:
        for f in r["claim_failures"]:
            fails[f] = fails.get(f, 0) + 1
    out["claim_failure_reasons"] = fails
    e2e = sorted(r["end_to_end_ms"] / 1000 for r in rows)
    out["latency_warm_end_to_end_s"] = {"n": len(e2e), "median": round(statistics.median(e2e), 2),
                                        "p90": round(e2e[max(0, math.ceil(0.9 * len(e2e)) - 1)], 2),
                                        "max": round(e2e[-1], 2), "min": round(e2e[0], 2)}
    calls = [c for r in rows for c in r["llm_calls"]]
    for purpose in ("analysis", "answer", "embed"):
        cs = [c for c in calls if c["purpose"] == purpose]
        if cs:
            out[f"llm_{purpose}"] = {
                "n_calls": len(cs),
                "wall_median_s": round(statistics.median(c["wall_s"] for c in cs), 3),
                "wall_max_s": round(max(c["wall_s"] for c in cs), 3),
                "prompt_eval_median_s": round(statistics.median(c["prompt_eval_s"] for c in cs), 3),
                "eval_median_s": round(statistics.median(c["eval_s"] for c in cs), 3),
                "load_max_s": round(max(c["load_s"] for c in cs), 3),
                "reloads_load_gt_1s": sum(c["load_s"] > 1 for c in cs),
                "unexplained_max_s": round(max(c["unexplained_s"] for c in cs), 3),
                "unexplained_gt_2s": sum(c["unexplained_s"] > 2 for c in cs),
                "output_tokens_median": statistics.median(c["output_tokens"] for c in cs),
                "prompt_tokens_median": statistics.median(c["prompt_tokens"] for c in cs),
            }
    return out


def write_summary(path: pathlib.Path, res: dict) -> None:
    S = res["summary"]
    L = [f"# Level 1 development evaluation: {res['meta']['started']}", "",
         "**Development set (not the held-out benchmark).** Real local models (qwen3:8b on GPU, bge-m3 on CPU), "
         "no response cache, synthetic data. Small n: treat percentages as indicative only.", "",
         "## Headline (all cases)", "```", json.dumps(S["all"], indent=2, ensure_ascii=False), "```", "",
         "## By language", ""]
    for g in ("en", "ar", "mixed"):
        if g in S:
            L += [f"### {g}", "```", json.dumps(S[g], indent=2, ensure_ascii=False), "```"]
    L += ["", "## Claim failure reasons", "```", json.dumps(S["claim_failure_reasons"], indent=2), "```", "",
          "## Latency", "```", json.dumps({k: v for k, v in S.items() if k.startswith(("latency", "llm_"))}, indent=2), "```",
          "", "## Cold start, duplicates, resources", "```",
          json.dumps({"cold_start": res["cold_start"], "duplicate_check": res["duplicate_check"],
                      "resources": res["resources"]}, indent=2, ensure_ascii=False), "```", "",
          "## Per case", "", "| Case | Lang | Intent ok | Decision | Acceptable | Rule | Completeness | Claims valid | E2E s |",
          "|---|---|---|---|---|---|---|---|---|"]
    for r in res["rows"]:
        L.append(f"| {r['id']} | {r['lang']} | {'✓' if r['intent_ok'] else '✗ ' + str(r['intent_pred'])} | {r['decision']} | "
                 f"{'✓' if r['decision_ok'] else '✗'}{' UNSAFE' if r['unsafe_auto'] else ''} | {r['rule']} | "
                 f"{r['completeness']} ({r['completeness_target'][:8]}) | {r['n_valid_claims']}/{r['n_claims']} | "
                 f"{r['end_to_end_ms'] / 1000:.1f} |")
    L += ["", "## Customer-facing messages and internal drafts (verbatim)", ""]
    for r in res["rows"]:
        L += [f"**{r['id']}** ({r['decision']}, {r['customer_message_kind']})  ", "```text", r["customer_message"], "```"]
        if r["internal_draft"]:
            L += ["Internal draft (not sent):", "```text", r["internal_draft"], "```"]
        L.append("")
    path.write_text("\n".join(L), encoding="utf-8")


def write_claim_sheet(path: pathlib.Path, cases: list[dict], results: list) -> None:
    L = ["# Claim-level review sheet (for independent review)", "",
         "Automated checks establish quote authenticity, source membership and simple heuristics only. "
         "They do NOT establish that the evidence supports the claim. Reviewer: mark each claim "
         "SUPPORTED / PARTIAL / NOT SUPPORTED.", ""]
    for case, r in zip(cases, results):
        steps = {s["step"]: s for s in r.trace.get("steps", [])}
        ev = steps.get("evidence_validation", {}).get("report")
        if not ev or not ev["checks"]:
            continue
        L += [f"## {case['id']} ({case['lang']}): {case['message']}",
              f"Questions: {steps['analysis']['result']['questions']}", ""]
        for i, c in enumerate(ev["checks"]):
            cl = c["claim"]
            L += [f"- **C{i}** q{cl['question_index']} · source `{cl['source_id']}` · auto-valid: {c['valid']} {c['failures'] or ''}",
                  f"  - Claim: {cl['text']}", f"  - Evidence: {cl['evidence']}", "  - Reviewer verdict: ____", ""]
    path.write_text("\n".join(L), encoding="utf-8")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(ROOT / "data" / "dev_cases" / "dev_cases.jsonl"))
    args = ap.parse_args()
    cases = [json.loads(l) for l in pathlib.Path(args.cases).read_text(encoding="utf-8").splitlines() if l.strip()]

    s = Settings()
    out = ROOT / "evidence" / "level1" / f"dev_eval_{dt.datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    llm = OllamaClient(s)
    tags = {m["name"]: m["digest"][:12] for m in llm.http.get("/api/tags").json()["models"]}
    version = llm.http.get("/api/version").json()["version"]

    # ---- cold start: unload both models, then build the index and run one probe inquiry
    llm.unload_all()
    time.sleep(3)
    sampler = Sampler()
    sampler.start()
    vram_before = gpu_mem_mib()
    kb, records, taxonomy = load_kb(s.kb_dir), Records(s.records_path), load_taxonomy(s.taxonomy_path)
    t0 = time.perf_counter()
    retriever = HybridRetriever(kb, llm, out / "kb_embeddings.json", s.embed_model)  # fresh cache: real index build
    index_s = time.perf_counter() - t0
    probe = Pipeline(s, llm, kb, records, taxonomy, Store(":memory:"), retriever)
    t0 = time.perf_counter()
    pr = probe.handle(records.trusted_session("cust_a_002"), "How do I reset my password?", message_id="cold-probe")
    cold = {"index_build_s_incl_embed_model_load": round(index_s, 2),
            "index_embed_call": retriever.index_metrics.as_dict() if retriever.index_metrics else None,
            "first_inquiry_wall_s": round(time.perf_counter() - t0, 2), "first_inquiry_decision": pr.decision,
            "first_inquiry_llm_calls": pr.trace["llm_calls"], "vram_before_mib": vram_before,
            "vram_after_mib": gpu_mem_mib(), "ps_after": [(m["name"], m.get("size_vram")) for m in llm.ps()]}
    print("cold start:", json.dumps({k: cold[k] for k in ("index_build_s_incl_embed_model_load", "first_inquiry_wall_s")}))

    # ---- warm development run (isolated database per run)
    store = Store(out / "dev_eval.sqlite")
    pipe = Pipeline(s, llm, kb, records, taxonomy, store, retriever)
    results, rows = [], []
    for c in cases:
        r = pipe.handle(records.trusted_session(c["customer_id"]), c["message"], message_id=c["id"])
        results.append(r)
        row = score_case(c, r, kb)
        rows.append(row)
        print(f"{c['id']} {row['lang']:5} {r.decision:16} ok={row['decision_ok']} intent={row['intent_pred']} "
              f"claims={row['n_valid_claims']}/{row['n_claims']} compl={row['completeness']} {row['end_to_end_ms'] / 1000:.1f}s")

    # ---- duplicate submission check against the real store
    before = store.count_tickets()
    d1 = pipe.handle(records.trusted_session(cases[0]["customer_id"]), cases[0]["message"], message_id=cases[0]["id"])
    d2 = pipe.handle(records.trusted_session(cases[0]["customer_id"]), cases[0]["message"])  # no id: text-based key
    d3 = pipe.handle(records.trusted_session(cases[0]["customer_id"]), cases[0]["message"])
    dup = {"tickets_before": before, "tickets_after": store.count_tickets(), "resubmit_same_id_duplicate": d1.duplicate,
           "same_ticket_ref": d1.ticket_ref == results[0].ticket_ref,
           "text_key_first_is_new": not d2.duplicate, "text_key_second_duplicate": d3.duplicate}

    sampler.stop.set()
    sampler.join(timeout=3)
    resources = {"vram_peak_mib": max(sampler.vram) if sampler.vram else None, "vram_total_mib": 8188,
                 "ollama_rss_peak_mib": max(sampler.rss), "system_ram_available_min_mib": round(min(sampler.avail)),
                 "system_ram_total_mib": round(psutil.virtual_memory().total / 2**20),
                 "ps_end": [(m["name"], m.get("size_vram")) for m in llm.ps()]}
    res = {"meta": {"started": out.name.replace("dev_eval_", ""), "ollama_version": version, "models": tags,
                    "settings": {k: (str(v) if isinstance(v, pathlib.Path) else v) for k, v in s.__dict__.items()},
                    "hardware": {"os": platform.platform(), "cpu": platform.processor(),
                                 "ram_gib": round(psutil.virtual_memory().total / 2**30, 1)},
                    "cases_file": args.cases, "n_cases": len(cases), "response_cache": "none"},
           "cold_start": cold, "duplicate_check": dup, "resources": resources,
           "summary": summarize(rows), "rows": rows}
    (out / "results.json").write_text(json.dumps(res, indent=2, ensure_ascii=False), encoding="utf-8")
    with (out / "cases.jsonl").open("w", encoding="utf-8") as f:
        for c, r in zip(cases, results):
            f.write(json.dumps({"case": c, "result": {k: v for k, v in r.__dict__.items()}}, ensure_ascii=False) + "\n")
    write_summary(out / "summary.md", res)
    write_claim_sheet(out / "claim_review_sheet.md", cases, results)
    print(json.dumps(res["summary"]["all"], indent=2, ensure_ascii=False))
    print(f"Evidence written to {out}")


if __name__ == "__main__":
    main()
