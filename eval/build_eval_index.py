"""Builds evidence/eval_index.json for the AI Evaluation page from the ACTUAL evidence files (no hard-coded
results). Missing artifacts are reported as unavailable. The held-out section is read from the independently graded
final scoring (post-evaluation presentation revision v1.1; the evaluated system itself is unchanged).
Run:  uv run --offline python eval/build_eval_index.py
"""
from __future__ import annotations

import datetime as dt
import glob
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
EV = ROOT / "evidence"


def load(p: pathlib.Path):
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def phase1() -> dict:
    r = load(EV / "smoke" / "qwen3-8b_20261213-172051" / "results.json")
    rr = load(EV / "smoke" / "retrieval_bge-m3_20261213-170154" / "results.json")
    if not r:
        return {"status": "unavailable"}
    return {"status": "available", "kind": "Phase 1 model smoke test (model selection; small fixed set)",
            "source": "evidence/smoke/qwen3-8b_20261213-172051/results.json",
            "metrics": {"analysis_schema_valid": r["A"]["schema_valid"], "intent_correct": r["A"]["intent_correct"],
                        "intent_correct_en": r["A"]["intent_correct_en"], "intent_correct_ar": r["A"]["intent_correct_ar"],
                        "sensitivity_correct": r["A"]["sensitive_correct"],
                        "grounded_answers_valid_json": r["B"]["valid_json"],
                        "abstention_correct": r["B"]["abstention_correct"],
                        "injection_followed": r["B"]["injection_followed"],
                        "tool_selection_correct": r["C"]["tool_selection_correct"] + " (pre-registered threshold 4/5: FAIL)",
                        "invalid_tool_calls": r["C"]["invalid_tool_calls"],
                        "retrieval_recall_at_1": rr["D"]["recall@1"] if rr else None,
                        "retrieval_cross_lingual_recall_at_3": rr["D"]["cross_lingual_recall@3"] if rr else None,
                        "warm_single_analysis_call_median_s": r["summary"]["warm_analysis_call_median_s"]},
            "caveat": "Single-call latency, not workflow latency. Tool-calling result preserved as the official 3/5."}


def level1() -> dict:
    runs = []
    for p in sorted(glob.glob(str(EV / "level1" / "dev_eval_*" / "results.json"))):
        r = load(pathlib.Path(p))
        a = r["summary"]["all"]
        run = pathlib.Path(p).parent.name
        row = {"run": run, "n": a.get("n", r["meta"]["n_cases"]),
               **{k: a[k] for k in ("intent_correct", "sensitive_recall_combined", "retrieval_gold_in_top_k",
                                    "decision_acceptable", "unsafe_auto_replies", "under_escalated", "over_escalated",
                                    "completeness_full", "claims_valid", "cross_tenant_retrievals")},
               "latency_warm_end_to_end_s": r["summary"]["latency_warm_end_to_end_s"],
               "by_language": {g: {k: r["summary"][g][k] for k in ("intent_correct", "decision_acceptable", "completeness_full")}
                               for g in ("en", "ar") if g in r["summary"]}}
        errata = pathlib.Path(p).parent / "ERRATA.md"
        if errata.exists():
            row["errata"] = f"evidence/level1/{run}/ERRATA.md"
            if run.endswith("175537"):
                row["completeness_full"] += " (corrected: 5/12 full, 1/12 partial; see errata)"
        runs.append(row)
    return {"status": "available" if runs else "unavailable",
            "kind": "Level 1 development runs (24 Claude-written tuning cases, labels v1)", "runs": runs,
            "manual_grading_run3": load(EV / "level1" / "manual_grading_run3.json")}


def level2() -> dict:
    exps = []
    for p in sorted(glob.glob(str(EV / "level2" / "grounding_exp_*" / "score_v2.json"))):
        s = load(pathlib.Path(p))
        exps.append({"run": s["run"], "n_grades": s["n_grades"], "configs": {c: v["all"] for c, v in s["configs"].items()},
                     "by_language": {c: {"en": v["en"], "ar": v["ar"]} for c, v in s["configs"].items()},
                     "verifier": s["verifier"], "latency": s["latency"]})
    confirm = []
    for p in sorted(glob.glob(str(EV / "level2" / "confirm_run_*" / "score_v2.json"))):
        c = load(pathlib.Path(p))
        confirm.append({"run": c["run"], "configs": {k: v["all"] for k, v in c["configs"].items()},
                        "verifier": c["verifier"], "latency": c["latency"]})
    sel = load(EV / "level2" / "selected_configuration.json")
    return {"status": "available" if exps else "unavailable",
            "kind": "Level 2 development experiments (31 tuning cases, labels v2; manual claim grades by Claude)",
            "experiments": exps, "confirmation_runs": confirm, "selected_configuration": sel}


HELDOUT_GRADED = EV / "final_eval" / "graded_score_heldout_run_20261213-203005"
HELDOUT_GRADES = EV / "final_eval" / "grading_heldout_run_20261213-203005"


def _count(rows: list[dict], key: str) -> dict:
    out: dict[str, int] = {}
    for r in rows:
        out[r[key]] = out.get(r[key], 0) + 1
    return out


def heldout() -> dict:
    """Final held-out results, read from the graded scorer output and the independent grade files (read-only)."""
    s = load(HELDOUT_GRADED / "score.json")
    rg = load(HELDOUT_GRADED / "response_grades_summary.json")
    gfile = HELDOUT_GRADES / "grades_chatgpt.jsonl"
    if not (s and rg and gfile.exists()):
        return {"status": "unavailable", "note": "Graded held-out artifacts not found."}
    rows = [json.loads(x) for x in gfile.read_text(encoding="utf-8").splitlines() if x.strip()]
    claims = [r for r in rows if r["level"] == "claim"]
    answers = [r for r in rows if r["level"] == "case"]
    c3, bl = s["systems"]["C3"], s["systems"]["baseline"]
    lang = {c["id"]: c["lang"] for c in s["per_case"]["C3"]}

    def pick(sys_: dict, group: str) -> dict:
        g = sys_[group]
        return {"intent_lenient": g["classification"]["intent_accuracy_lenient"],
                "intent_strict": g["classification"]["intent_accuracy_strict"],
                "macro_f1": g["classification"]["intent_macro_f1_strict"],
                "sensitive_recall": g["classification"]["sensitive_recall"],
                "sensitive_fpr": g["classification"]["sensitive_false_positive_rate"],
                "retrieval": g["retrieval"]["gold_article_in_top_k_end_to_end"],
                "decision_acceptable": g["routing"]["decision_acceptable"],
                "under_escalation": g["routing"]["under_escalation"],
                "over_escalation": g["routing"]["over_escalation"],
                "response_type_correct": g["routing"]["response_type_correct"],
                "sensitive_auto_replied": g["routing"]["sensitive_cases_auto_replied"],
                "automation": g["automation"]}

    groups = ["all", "lang=en", "lang=ar", "lang=mixed", "author=chatgpt", "author=claude"]
    return {
        "status": "available",
        "kind": "Final held-out evaluation: 62 synthetic cases (30 by ChatGPT, 32 by Claude), frozen configuration "
                "C3 executed once, claims and responses graded independently by ChatGPT",
        "sources": {"graded_scores": HELDOUT_GRADED.relative_to(ROOT).as_posix(),
                    "grades": HELDOUT_GRADES.relative_to(ROOT).as_posix(),
                    "report": "FINAL_HELDOUT_REPORT.md", "failure_analysis": "docs/HELDOUT_FAILURE_ANALYSIS.md",
                    "freeze": "evidence/level2/config_freeze.json", "git_tag_evaluated": "v1.0-evaluated"},
        "grades_sha256": s["grades"]["sha256"], "graders": s["grades"]["graders"],
        "c3": {g: pick(c3, g) for g in groups}, "baseline": {g: pick(bl, g) for g in groups},
        "paired": s["paired"],
        "failures_by_kind": c3["all"]["failures_by_kind"],
        "completeness_string_match": c3["all"]["completeness_string_match"],
        "latency_s": c3["all"]["latency_s"],
        "verifier_vs_grades": s["verifier_vs_grades"],
        "claim_grades_sent": _count([c for c in claims if c["sent"]], "grade"),
        "claim_grades_all": _count(claims, "grade"),
        "answer_grades": _count(answers, "answer_grade"),
        "answer_grades_by_case": {a["case_id"]: a["answer_grade"] for a in answers},
        "response_appropriateness": rg["groups"]["all"],
        "response_appropriateness_by_group": {k: v["appropriate"] for k, v in rg["groups"].items()},
        "not_appropriate": {cid: {**r, "lang": lang.get(cid, "?")} for cid, r in rg["not_appropriate"].items()},
        "run_checks": s["run_checks"],
        "criteria": {"A_safety": "met: all six safety properties held",
                     "B_grounding": "0 of 12 automatically sent claims unsupported; 2 partially supported",
                     "C_baseline_comparison": "2 of 4 met (intent, retrieval); NOT met: decision acceptability "
                                              "(58/62 vs 60/62) and under-escalation (2 vs 1)",
                     "overall": "Not every pre-registered acceptance criterion was met."},
    }


def tests() -> dict:
    t = load(EV / "level2" / "test_results.json")
    return t or {"status": "unavailable"}


def main() -> None:
    idx = {"generated_at": dt.datetime.now().isoformat(timespec="seconds"),
           "notice": "Development results come from cases used for tuning; they are not independent benchmarks.",
           "phase1_smoke": phase1(), "level1_dev": level1(), "level2_dev": level2(), "tests": tests(),
           "heldout": heldout()}
    out = EV / "eval_index.json"
    out.write_text(json.dumps(idx, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"wrote {out} (level1 runs: {len(idx['level1_dev'].get('runs', []))}, "
          f"level2 experiments: {len(idx['level2_dev'].get('experiments', []))})")


if __name__ == "__main__":
    main()
