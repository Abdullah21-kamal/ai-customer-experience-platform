"""AI evaluation: results read from the stored evidence index (evidence/eval_index.json, built from the actual
evidence files by eval/build_eval_index.py). Nothing on this page is typed in by hand.

Post-evaluation presentation revision (v1.1): the held-out tab now shows the final independently graded results.
This is a display change only; the evaluated system (tag v1.0-evaluated) is unchanged."""
import json
import pathlib

import pandas as pd
import streamlit as st

import ui

ROOT = pathlib.Path(__file__).resolve().parents[2]
IDX = ROOT / "evidence" / "eval_index.json"

ui.header("AI evaluation", "How the AI pipeline was tested: final held-out results first, then the development "
                           "runs used for tuning. Every number is read from stored evidence files.")
if not IDX.exists():
    ui.empty("No evaluation index found. Build it with: uv run python eval/build_eval_index.py")
    st.stop()
idx = json.loads(IDX.read_text(encoding="utf-8"))
st.caption(f"Evidence index built {idx['generated_at'].replace('T', ' ')} from `evidence/` "
           "(eval/build_eval_index.py).")


def section_status(s: dict) -> str:
    st_ = s.get("status", "unavailable")
    return ui.chip({"available": "Results available", "pending": "Pending", "unavailable": "Not run"}.get(st_, st_),
                   {"available": "good", "pending": "warning"}.get(st_, "neutral"),
                   {"available": "✓", "pending": "◷"}.get(st_, "–"))


tabs = st.tabs(["Final held-out evaluation", "Development: Level 2", "Development: Level 1",
                "Phase 1 smoke test"])

with tabs[0]:
    import heldout_view
    heldout_view.render(idx.get("heldout", {}))

DEV_NOTE = ("Development results: cases written by the developer's AI assistant and used for tuning. "
            "They are not an accuracy estimate; see the held-out tab for that.")

with tabs[1]:
    st.info(DEV_NOTE, icon=":material/science:")
    l2 = idx["level2_dev"]
    st.markdown(f"**{l2['kind']}** &nbsp; {section_status(l2)}", unsafe_allow_html=True)
    sel = l2.get("selected_configuration")
    if sel:
        st.markdown(f"Selected configuration: **{sel['selected']} — {sel['name']}** "
                    + ui.chip("selected on development data, then frozen", "good", "✓"), unsafe_allow_html=True)
        st.caption("Frozen afterwards by hash (evidence/level2/config_freeze.json, git tag v1.0-evaluated) and "
                   "evaluated once on the held-out sets.")
        st.caption(sel["rationale"])
    for exp in l2.get("experiments", []):
        st.markdown(f"##### Experiment `{exp['run']}` · {exp['n_grades']} manually graded claims")
        names = {"C1": "C1 extractive only", "C1V": "C1 + verifier", "C2": "C2 feedback routing",
                 "C3": "C3 routing + verifier", "C4": "C4 + intent allowlist"}
        rows = []
        for c, v in exp["configs"].items():
            f, q, a = v["failures_by_kind"], v["quality"], v["automation"]
            rows.append({"Configuration": names.get(c, c),
                         "Unsupported claims sent": f.get("unsupported_claims_sent"),
                         "Unauthorized decisions sent": f.get("unauthorized_decision_statements_sent"),
                         "Cross-tenant disclosures": f.get("cross_tenant_disclosures"),
                         "Correct automatic answers": q.get("auto_correct"),
                         "Partial automatic answers": q.get("auto_partial"),
                         "Sent to a human": a.get("human_review_load"),
                         "Over-escalated": q.get("over_escalated")})
        st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
        st.caption("Failure kinds are counted separately: zero unauthorized decisions does not mean zero "
                   "incorrect answers.")
        v = exp["verifier"].get("passB_routing_on") or next(iter(exp["verifier"].values()), {})
        c1, c2, c3 = st.columns(3)
        c1.metric("Verifier caught unsupported claims", v.get("unsupported_or_contradicted_detected", "–"),
                  border=True)
        c2.metric("Supported claims wrongly rejected", v.get("supported_wrongly_rejected", "–"), border=True)
        lat = exp["latency"].get("passB_routing_on", {})
        c3.metric("Median time per ticket with verifier",
                  f"{lat.get('end_to_end_with_verifier_s', {}).get('median', '–')} s",
                  help=f"without verifier: {lat.get('end_to_end_without_verifier_s', {}).get('median', '–')} s",
                  border=True)
    for cr in l2.get("confirmation_runs", []):
        a = cr["configs"]["C3_live"]
        lat = cr["latency"]["passF_final"]["end_to_end_with_verifier_s"]
        st.markdown(f"##### Confirmation run `{cr['run']}`: selected configuration, verifier enforced live")
        c1, c2, c3, c4 = st.columns(4)
        c1.metric("Unsupported claims sent", a["failures_by_kind"]["unsupported_claims_sent"], border=True)
        c2.metric("Correct automatic answers", a["quality"]["auto_correct"], border=True)
        c3.metric("Sent to a human", f"{a['automation']['human_review_load']} / {a['n']}", border=True)
        c4.metric("Median time per ticket", f"{lat['median']} s", help=f"p90 {lat['p90']} s", border=True)
    if sel:
        with st.expander("Known limitations of the selected configuration"):
            for lim in sel["limitations"]:
                st.markdown(f"- {lim}")
    t = idx.get("tests", {})
    if t.get("status") == "available":
        st.markdown(f"##### Automated tests: {t.get('summary', '')}")

with tabs[2]:
    st.info(DEV_NOTE, icon=":material/science:")
    l1 = idx["level1_dev"]
    st.markdown(f"**{l1['kind']}** &nbsp; {section_status(l1)}", unsafe_allow_html=True)
    if l1.get("runs"):
        st.dataframe(pd.DataFrame([{"Run": r["run"], "Cases": r["n"], "Intent correct": r["intent_correct"],
                                    "Decision acceptable": r["decision_acceptable"],
                                    "Unsafe auto replies": r["unsafe_auto_replies"],
                                    "Complete answers": r["completeness_full"],
                                    "Cross-tenant retrievals": r["cross_tenant_retrievals"],
                                    "Warm median (s)": (r.get("latency_warm_end_to_end_s") or {}).get("median")}
                                   for r in l1["runs"]]), hide_index=True, width="stretch")
    g = l1.get("manual_grading_run3")
    if g:
        st.markdown(f"Manual grading of automatically sent replies ({g['run']}), grader: {g['grader']}")
        st.json(g["totals"], expanded=False)

with tabs[3]:
    p1 = idx["phase1_smoke"]
    st.markdown(f"**{p1.get('kind', 'Phase 1')}** &nbsp; {section_status(p1)}", unsafe_allow_html=True)
    if p1.get("metrics"):
        st.dataframe(pd.DataFrame([{"Measure": k.replace("_", " "), "Result": str(v)}
                                   for k, v in p1["metrics"].items()]), hide_index=True, width="stretch")
        st.caption(p1.get("caveat", ""))
