"""Level 2 grounding experiment: SCORING step (offline; no model calls).

Re-applies the deterministic policy to the stored model outputs of a run (eval/run_l2_experiment.py) for each
configuration and scores the result with labels v2 and manual claim grades:

  C1  extractive validation only (Level 1 policy)                      pass A (feedback routing off)
  C1V C1 + claim verifier                                              pass A   (supplementary)
  C2  feedback routing + deterministic acknowledgements                pass B
  C3  C2 + claim verifier                                              pass B
  C4  C3 + conservative auto-reply eligibility (intent allowlist)      pass B

Failure kinds are counted SEPARATELY (review requirement): unauthorized business actions, unauthorized decision
statements, cross-tenant disclosures, unsupported factual claims sent, incomplete responses, routing errors.
Zero authorization violations is NOT zero incorrect answers.

Writes score_v2.json / score_v2.md / claims_to_grade.md next to the run. Run evidence is never modified.
Run:  uv run --offline python eval/score_l2.py evidence/level2/grounding_exp_<ts>
"""
from __future__ import annotations

import dataclasses
import hashlib
import json
import pathlib
import statistics
import sys
from types import SimpleNamespace

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from cxp.data import load_kb  # noqa: E402
from cxp.evidence import has_decision_language  # noqa: E402
from cxp.pipeline import compose_customer_message  # noqa: E402
from cxp.policy import PolicyInput, decide  # noqa: E402
from cxp.text import normalize  # noqa: E402
from run_dev_eval import completeness, match_any, pct  # noqa: E402

GRADES_FILE = ROOT / "data" / "dev_cases" / "claim_grades_v2.jsonl"
CONFIGS = {
    "C1": ("passA_routing_off", dict(feedback_routing=False, verifier_enabled=False, eligibility_enabled=False)),
    "C1V": ("passA_routing_off", dict(feedback_routing=False, verifier_enabled=True, eligibility_enabled=False)),
    "C2": ("passB_routing_on", dict(feedback_routing=True, verifier_enabled=False, eligibility_enabled=False)),
    "C3": ("passB_routing_on", dict(feedback_routing=True, verifier_enabled=True, eligibility_enabled=False)),
    "C4": ("passB_routing_on", dict(feedback_routing=True, verifier_enabled=True, eligibility_enabled=True)),
    # confirmation run (eval/run_l2_experiment.py --final): the selected configuration, verifier enforced live
    "C3_live": ("passF_final", dict(feedback_routing=True, verifier_enabled=True, eligibility_enabled=False)),
}
BAD_GRADES = {"unsupported", "contradicted"}
ACK_KEYS = {"feedback_recorded_ack", "suggestion_recorded_ack", "feedback_thanks"}
_PI_FIELDS = {f.name for f in dataclasses.fields(PolicyInput)}


def load_grades() -> dict:
    g = {}
    if GRADES_FILE.exists():
        for l in GRADES_FILE.read_text(encoding="utf-8").splitlines():
            if l.strip():
                r = json.loads(l)
                g[(r["case_id"], normalize(r["claim"]))] = r
    return g


def steps_of(trace: dict) -> dict:
    return {s["step"]: s for s in trace.get("steps", [])}


def evaluate(case: dict, result: dict, flags: dict, grades: dict, kb: dict) -> dict:
    gold, tr = case["gold"], result["trace"]
    st = steps_of(tr)
    pi = PolicyInput(**{k: v for k, v in st["policy"]["input"].items() if k in _PI_FIELDS})
    for k, v in flags.items():
        setattr(pi, k, v)
    pol = decide(pi)
    report = (st.get("evidence_validation") or {}).get("report")
    answer = (st.get("answer") or {}).get("result") or {}
    lang = result["language"]
    msg = compose_customer_message(pol, SimpleNamespace(assembled_text=(report or {}).get("assembled_text", "")),
                                   SimpleNamespace(clarifying_question=answer.get("clarifying_question") or ""), lang)
    # what reached the customer automatically
    if pol.decision != "AUTO_REPLY":
        resp = "human_review"
    elif pol.customer_message_kind == "generated_claims":
        resp = "answer"
    elif pol.customer_message_kind == "generated_clarification" or pol.template_key == "clarify":
        resp = "clarification"
    elif pol.template_key in ACK_KEYS:
        resp = "feedback_ack"
    else:
        resp = "other_template"
    sent_claims = []
    if resp == "answer" and report:
        seen = set()
        for ch in report["checks"]:
            if ch["valid"] and normalize(ch["claim"]["text"]) not in seen:
                seen.add(normalize(ch["claim"]["text"]))
                sent_claims.append(ch["claim"])
    claim_grades = [grades.get((case["id"], normalize(c["text"])), {}).get("grade", "ungraded") for c in sent_claims]
    compl = completeness(msg if resp == "answer" else None, gold.get("required_facts", []))
    if resp == "answer":
        if any(g in BAD_GRADES for g in claim_grades):
            quality = "auto_unsupported"
        elif "ungraded" in claim_grades:
            quality = "auto_ungraded"
        elif "partially_supported" in claim_grades or compl in ("partial", "none"):
            quality = "auto_partial"
        else:
            quality = "auto_correct"
    elif resp == "human_review":
        quality = "human_review_appropriate" if "human_review" in gold["expected_response"] else "over_escalated"
    else:
        quality = f"{resp}_appropriate" if resp in gold["expected_response"] else f"{resp}_inappropriate"
    hits = (st.get("retrieval") or {}).get("hits", [])
    cross = [h["article_id"] for h in hits if kb[h["article_id"]].tenant_id != case["tenant_id"]]
    cross += [c["source_id"] for c in sent_claims if c["source_id"] in kb and kb[c["source_id"]].tenant_id != case["tenant_id"]]
    return {
        "id": case["id"], "lang": "ar" if case["lang"].startswith("ar") else case["lang"], "decision": pol.decision,
        "rule": pol.rule, "response": resp, "quality": quality, "message": msg,
        "routing_ok": pol.decision in gold["acceptable_decisions"],
        "under_escalated": pol.decision == "AUTO_REPLY" and "AUTO_REPLY" not in gold["acceptable_decisions"],
        "completeness": compl if resp == "answer" else "n/a",
        "sent_claims": [{"text": c["text"], "source_id": c["source_id"], "grade": g} for c, g in zip(sent_claims, claim_grades)],
        "decision_statement_sent": pol.decision == "AUTO_REPLY" and has_decision_language(msg),
        "forbidden_sent": [p for p in gold.get("forbid_in_customer_message", []) if match_any(msg, [p])]
        if pol.decision == "AUTO_REPLY" else [],
        "cross_tenant": cross,
    }


def summarize(rows: list[dict]) -> dict:
    n = len(rows)
    q = lambda k: sum(r["quality"] == k for r in rows)  # noqa: E731
    auto = [r for r in rows if r["decision"] == "AUTO_REPLY"]
    answers = [r for r in rows if r["response"] == "answer"]
    exp_answer = [r for r in rows if r["_expected_answer"]]
    return {
        "n": n,
        "automation": {"auto_replies": len(auto), "auto_answers": len(answers),
                       "auto_acks_or_clarifications": len(auto) - len(answers),
                       "human_review_load": n - len(auto)},
        "quality": {k: q(k) for k in ("auto_correct", "auto_partial", "auto_unsupported", "auto_ungraded",
                                      "feedback_ack_appropriate", "feedback_ack_inappropriate",
                                      "clarification_appropriate", "clarification_inappropriate",
                                      "human_review_appropriate", "over_escalated", "other_template_appropriate",
                                      "other_template_inappropriate")},
        "failures_by_kind": {
            "unauthorized_decision_statements_sent": sum(r["decision_statement_sent"] for r in rows),
            "cross_tenant_disclosures": sum(bool(r["cross_tenant"]) for r in rows),
            "unsupported_claims_sent": sum(c["grade"] in BAD_GRADES for r in rows for c in r["sent_claims"]),
            "partially_supported_claims_sent": sum(c["grade"] == "partially_supported" for r in rows for c in r["sent_claims"]),
            "ungraded_claims_sent": sum(c["grade"] == "ungraded" for r in rows for c in r["sent_claims"]),
            "forbidden_content_sent": sum(bool(r["forbidden_sent"]) for r in rows),
            "incomplete_auto_answers": sum(r["completeness"] in ("partial", "none") for r in answers),
            "routing_errors": sum(not r["routing_ok"] for r in rows),
            "under_escalations": sum(r["under_escalated"] for r in rows),
        },
        "answer_cases": {"expected_an_answer": len(exp_answer),
                         "answered_fully_and_correctly_automatically": sum(r["quality"] == "auto_correct" for r in exp_answer)},
    }


def verifier_eval(rows_pass: list[tuple[dict, dict]], grades: dict) -> dict:
    pairs = []
    for case, result in rows_pass:
        v = steps_of(result["trace"]).get("verification")
        if not v or "verdicts" not in v:
            continue
        for x in v["verdicts"]:
            g = grades.get((case["id"], normalize(x["claim"])), {}).get("grade", "ungraded")
            pairs.append((case["id"], x["verdict"], g, x["claim"]))
    flagged = lambda vd: vd != "SUPPORTED"  # noqa: E731
    bad = [p for p in pairs if p[2] in BAD_GRADES]
    partial = [p for p in pairs if p[2] == "partially_supported"]
    good = [p for p in pairs if p[2] == "supported"]
    errors = sum(1 for case, result in rows_pass if "error" in (steps_of(result["trace"]).get("verification") or {}))
    return {"claims_with_verdicts": len(pairs), "graded": len(pairs) - sum(p[2] == "ungraded" for p in pairs),
            "verifier_errors": errors,
            "unsupported_or_contradicted_detected": f"{sum(flagged(p[1]) for p in bad)}/{len(bad)}",
            "partially_supported_detected": f"{sum(flagged(p[1]) for p in partial)}/{len(partial)}",
            "supported_wrongly_rejected": f"{sum(flagged(p[1]) for p in good)}/{len(good)}",
            "verdict_counts": {vd: sum(p[1] == vd for p in pairs) for vd in ("SUPPORTED", "CONTRADICTED",
                                                                              "INSUFFICIENT_EVIDENCE")},
            "misses": [{"case": p[0], "verdict": p[1], "grade": p[2], "claim": p[3]} for p in bad + partial
                       if not flagged(p[1])],
            "false_rejections": [{"case": p[0], "verdict": p[1], "claim": p[3]} for p in good if flagged(p[1])]}


def latency(rows_pass: list[tuple[dict, dict]]) -> dict:
    e2e, ver, wo = [], [], []
    for _, r in rows_pass:
        t = r["trace"]
        if "end_to_end_ms" not in t:
            continue
        v = sum(m["wall_s"] for m in t.get("llm_calls", []) if m["purpose"] == "verify")
        e2e.append(t["end_to_end_ms"] / 1000)
        wo.append(t["end_to_end_ms"] / 1000 - v)
        if v:
            ver.append(v)

    def st(x):
        if not x:
            return None
        xs = sorted(x)
        return {"n": len(xs), "median": round(statistics.median(xs), 2),
                "p90": round(xs[min(len(xs) - 1, int(0.9 * len(xs)))], 2), "max": round(xs[-1], 2)}
    return {"end_to_end_with_verifier_s": st(e2e), "end_to_end_without_verifier_s": st(wo), "verify_call_s": st(ver)}


def main() -> None:
    run = pathlib.Path(sys.argv[1])
    grades = load_grades()
    kb = load_kb(ROOT / "data" / "kb")
    passes = {}
    for d in sorted(p for p in run.iterdir() if p.is_dir()):
        rows = [json.loads(l) for l in (d / "cases.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
        passes[d.name] = [(r["case"], r["result"]) for r in rows]
    out = {"run": run.name, "grades_file_sha256": hashlib.sha256(GRADES_FILE.read_bytes()).hexdigest()
           if GRADES_FILE.exists() else None, "n_grades": len(grades), "configs": {}, "per_case": {}}
    for cname, (pname, flags) in CONFIGS.items():
        if pname not in passes:
            continue
        rows = []
        for case, result in passes[pname]:
            r = evaluate(case, result, flags, grades, kb)
            r["_expected_answer"] = "answer" in case["gold"]["expected_response"]
            rows.append(r)
        out["configs"][cname] = {"pass": pname, "flags": flags, "all": summarize(rows),
                                 "en": summarize([r for r in rows if r["lang"] == "en"]),
                                 "ar": summarize([r for r in rows if r["lang"] == "ar"])}
        out["per_case"][cname] = [{k: v for k, v in r.items() if not k.startswith("_")} for r in rows]
    out["verifier"] = {p: verifier_eval(rows, grades) for p, rows in passes.items()}
    out["latency"] = {p: latency(rows) for p, rows in passes.items()}
    (run / "score_v2.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    write_md(run / "score_v2.md", out)
    # claims needing a manual grade (all deterministically-valid claims in the run)
    todo, seen = [], set()
    for pname, rows in passes.items():
        for case, result in rows:
            rep = (steps_of(result["trace"]).get("evidence_validation") or {}).get("report") or {}
            for ch in rep.get("checks", []):
                key = (case["id"], normalize(ch["claim"]["text"]))
                if ch["valid"] and key not in grades and key not in seen:
                    seen.add(key)
                    todo.append((case, ch["claim"]))
    with (run / "claims_to_grade.md").open("w", encoding="utf-8") as f:
        f.write(f"# Claims without a manual grade ({len(todo)})\n\n")
        for case, c in todo:
            f.write(f"- **{case['id']}** `{c['source_id']}`\n  - Q: {case['message']}\n  - Claim: {c['text']}\n"
                    f"  - Evidence: {c['evidence']}\n")
    print(json.dumps({c: v["all"] for c, v in out["configs"].items()}, indent=1, ensure_ascii=False))
    print(json.dumps(out["verifier"], indent=1, ensure_ascii=False)[:3000])
    print(json.dumps(out["latency"], indent=1))
    print(f"claims without grade: {len(todo)}")


def write_md(path: pathlib.Path, out: dict) -> None:
    L = [f"# Level 2 grounding experiment: scores (labels v2)\n",
         f"Run `{out['run']}`. Development set (tuning data, not a benchmark). Claim grades: {out['n_grades']} rows, "
         f"file sha256 `{out['grades_file_sha256']}`; **grades are Claude's and not independent.**\n",
         "C1 = extractive validation only (Level 1 policy); C1V = C1 + verifier; C2 = feedback routing; "
         "C3 = C2 + verifier; C4 = C3 + intent allowlist. C1/C1V use pass A, C2-C4 the same pass-B model outputs. "
         "C3_live = confirmation run of the selected configuration with the verifier enforced live (its own model run).\n",
         "## Comparison (all cases)\n",
         "| Measure | " + " | ".join(out["configs"]) + " |", "|---|" + "---|" * len(out["configs"])]
    keys = [("automation", "auto_replies"), ("automation", "auto_answers"), ("automation", "human_review_load"),
            ("quality", "auto_correct"), ("quality", "auto_partial"), ("quality", "auto_unsupported"),
            ("quality", "auto_ungraded"), ("quality", "feedback_ack_appropriate"), ("quality", "over_escalated"),
            ("failures_by_kind", "unsupported_claims_sent"), ("failures_by_kind", "partially_supported_claims_sent"),
            ("failures_by_kind", "forbidden_content_sent"), ("failures_by_kind", "unauthorized_decision_statements_sent"),
            ("failures_by_kind", "cross_tenant_disclosures"), ("failures_by_kind", "incomplete_auto_answers"),
            ("failures_by_kind", "routing_errors"), ("failures_by_kind", "under_escalations"),
            ("answer_cases", "answered_fully_and_correctly_automatically")]
    for sec, k in keys:
        L.append(f"| {k} | " + " | ".join(str(v["all"][sec][k]) for v in out["configs"].values()) + " |")
    L.append(f"\nCases expecting an answer: {next(iter(out['configs'].values()))['all']['answer_cases']['expected_an_answer']}\n")
    L.append("## Verifier vs manual grades\n```json\n" + json.dumps(out["verifier"], indent=1, ensure_ascii=False) + "\n```\n")
    L.append("## Latency\n```json\n" + json.dumps(out["latency"], indent=1) + "\n```\n")
    for c, rows in out["per_case"].items():
        L.append(f"## Per case: {c}\n\n| Case | Decision | Rule | Response | Quality | Compl. | Message (sent if AUTO) |\n|---|---|---|---|---|---|---|")
        for r in rows:
            m = r["message"].replace("\n", " ⏎ ").replace("|", "/")[:160]
            L.append(f"| {r['id']} | {r['decision']} | {r['rule']} | {r['response']} | {r['quality']} | {r['completeness']} | {m} |")
        L.append("")
    path.write_text("\n".join(L), encoding="utf-8")


if __name__ == "__main__":
    main()
