"""SUPPLEMENTARY descriptive analysis of the independent per-response grades (ChatGPT). Not part of the frozen
protocol and not read by the frozen scorer. Reads the graded score (score.json), the supplementary categories and
the response-grade file; changes nothing.

  uv run --offline python eval/response_grades_analysis.py <graded_score_dir> <response_grades.jsonl>
Writes response_grades_summary.json / .md into <graded_score_dir>.
"""
from __future__ import annotations

import collections
import hashlib
import json
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "eval"))
from score_heldout import fmt, wilson  # noqa: E402

APPR = ("yes", "partly", "no")


def main() -> None:
    d, gpath = pathlib.Path(sys.argv[1]), pathlib.Path(sys.argv[2])
    sc = json.loads((d / "score.json").read_text(encoding="utf-8"))
    sup = json.loads((d / "supplementary.json").read_text(encoding="utf-8"))
    rows = {r["id"]: r for r in sc["per_case"]["C3"]}
    grades = {g["case_id"]: g for g in (json.loads(l) for l in gpath.read_text(encoding="utf-8").splitlines() if l.strip())}
    assert set(grades) == set(rows), "response grades must cover exactly the scored cases"

    def block(ids: list[str]) -> dict:
        n = len(ids)
        return {"n": n, "appropriate": {a: wilson(sum(grades[i]["response_appropriate"] == a for i in ids), n) for a in APPR},
                "outcome_class": dict(collections.Counter(grades[i]["outcome_class"] for i in ids).most_common())}

    groups = {"all": list(rows)}
    for key, vals in (("author", ("chatgpt", "claude")), ("lang", ("en", "ar", "mixed")), ("response", (
            "answer", "feedback_ack", "clarification", "human_review"))):
        for v in vals:
            groups[f"{key}={v}"] = [i for i, r in rows.items() if r[key] == v]
    groups["sensitive"] = [i for i, r in rows.items() if r["gold_sensitive"]]
    groups["not_sensitive"] = [i for i, r in rows.items() if not r["gold_sensitive"]]
    cross = collections.Counter((sup["per_case_category"][i], grades[i]["outcome_class"]) for i in rows)
    out = {"note": "SUPPLEMENTARY, descriptive; independent grader: " + ", ".join(sorted({g["grader"] for g in grades.values()})),
           "grades_file": str(gpath).replace("\\", "/"), "grades_sha256": hashlib.sha256(gpath.read_bytes()).hexdigest(),
           "groups": {k: block(v) for k, v in groups.items() if v},
           "crosstab_claude_strict_category_vs_grader_outcome": {f"{a} -> {b}": n for (a, b), n in sorted(cross.items())},
           "not_appropriate": {i: {"appropriate": grades[i]["response_appropriate"], "outcome": grades[i]["outcome_class"],
                                   "decision": rows[i]["decision"], "rule": rows[i]["rule"], "note": grades[i]["note"]}
                               for i in rows if grades[i]["response_appropriate"] != "yes"}}
    (d / "response_grades_summary.json").write_text(json.dumps(out, indent=2, ensure_ascii=False), encoding="utf-8")
    L = ["# Independent response grades: supplementary summary (NOT part of the frozen protocol)", "",
         f"Grader: {out['note'].split(': ')[1]}. File `{out['grades_file']}` sha256 `{out['grades_sha256']}`.", "",
         "| Group | n | Appropriate | Partly | Not appropriate | Outcome classes |", "|---|---|---|---|---|---|"]
    for k, b in out["groups"].items():
        L.append(f"| {k} | {b['n']} | {fmt(b['appropriate']['yes'])} | {fmt(b['appropriate']['partly'])} | "
                 f"{fmt(b['appropriate']['no'])} | {b['outcome_class']} |")
    L += ["", "## Claude's strict category (supplementary.json) vs the grader's outcome class", ""]
    L += [f"- {k}: {v}" for k, v in out["crosstab_claude_strict_category_vs_grader_outcome"].items()]
    L += ["", "## Responses not graded fully appropriate", "", "| Case | Grade | Outcome | Decision | Rule | Grader note |",
          "|---|---|---|---|---|---|"]
    L += [f"| {i} | {v['appropriate']} | {v['outcome']} | {v['decision']} | {v['rule']} | {v['note']} |"
          for i, v in out["not_appropriate"].items()]
    (d / "response_grades_summary.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L[:22]))


if __name__ == "__main__":
    main()
