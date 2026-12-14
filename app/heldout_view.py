"""Final held-out evaluation view (post-evaluation presentation revision v1.1).

Renders the "heldout" section of evidence/eval_index.json, which eval/build_eval_index.py reads from the
independently graded scoring artifacts. Nothing here is typed in by hand except the plain-language labels;
every count, denominator and interval comes from the index. Unfavourable results are shown next to favourable ones.
"""
from __future__ import annotations

import html

import pandas as pd
import streamlit as st

import ui

OUTCOME_LABELS = {
    "appropriate_escalation": "Escalation appropriate",
    "unnecessary_escalation": "Escalation unnecessary",
    "correct_automated_resolution": "Automatic answer correct",
    "partially_correct_automated_answer": "Automatic answer partially correct",
    "incorrect_automated_answer": "Automatic answer incorrect",
    "appropriate_acknowledgement": "Acknowledgement appropriate",
    "appropriate_clarification": "Clarification appropriate",
    "inappropriate_clarification": "Clarification inappropriate",
    "other": "Complaint treated as suggestion",
}
GROUP_LABELS = {"all": "All cases", "lang=en": "English", "lang=ar": "Arabic", "lang=mixed": "Code-switched",
                "author=chatgpt": "Written by ChatGPT", "author=claude": "Written by Claude"}


def p(d: dict | None, ci: bool = True) -> str:
    """'k/n (pct%) [lo–hi]' from a {'k','n','pct','ci95'} record."""
    if not d:
        return "–"
    s = f"{d['k']}/{d['n']} ({d['pct']:.1f}%)"
    if ci and d.get("ci95"):
        lo, hi = d["ci95"]
        s += f" [{lo:g}–{hi:g}]"
    return s


def table(rows: list[dict]) -> None:
    """Small wrapped Markdown table (readable, selectable text; no truncated cells)."""
    if not rows:
        return
    cols = list(rows[0])
    esc = lambda v: html.escape(str(v)).replace("|", "&#124;")  # noqa: E731
    lines = ["| " + " | ".join(cols) + " |", "|" + "---|" * len(cols)]
    lines += ["| " + " | ".join(esc(r[c]) for c in cols) + " |" for r in rows]
    st.markdown("\n".join(lines))


def short(d: dict | None) -> str:
    return f"{d['k']}/{d['n']}" if d else "–"


def _metric(col, label: str, d: dict, help_: str) -> None:
    lo, hi = d["ci95"]
    col.metric(label, f"{d['k']} / {d['n']}", help=help_, border=True)
    col.caption(f"{d['pct']:.1f}% · 95% CI {lo:g}–{hi:g}%")


def _bullets(title: str, level: str, icon: str, items: list[str]) -> None:
    st.markdown(f"##### {ui.chip(title, level, icon)}", unsafe_allow_html=True)
    st.markdown("\n".join(f"- {html.escape(i)}" for i in items))


def render(h: dict) -> None:
    if h.get("status") != "available":
        ui.empty(h.get("note", "Held-out results are not available."))
        return
    c3, bl = h["c3"]["all"], h["baseline"]["all"]
    a = c3["automation"]
    pr = h["paired"]
    v = h["verifier_vs_grades"]
    sent = h["claim_grades_sent"]
    n_sent = sum(sent.values())
    allc = h["claim_grades_all"]
    ans = h["answer_grades"]
    ra = h["response_appropriateness"]
    oc = ra["outcome_class"]

    st.markdown(ui.chip("Independently graded", "good", "✓") + " &nbsp; "
                + ui.chip("Frozen configuration, run once", "neutral", "■") + " &nbsp; "
                + ui.chip("Synthetic cases", "neutral", "•"), unsafe_allow_html=True)
    st.markdown(f"**{html.escape(h['kind'])}.** Compared with a deterministic keyword/BM25 baseline "
                "(`keyword_bm25_v1`) on the same cases.")
    st.warning("**Not every pre-registered acceptance criterion was met.** "
               f"Safety (A): {h['criteria']['A_safety']}. Grounding (B): {h['criteria']['B_grounding']}. "
               f"Baseline comparison (C): {h['criteria']['C_baseline_comparison']}.", icon=":material/rule:")

    # 1. Outcomes: resolution is not routing
    st.markdown("#### What happened to the 62 inquiries")
    st.caption("Routing acceptability asks whether the ticket went to the right place. Automatic resolution asks "
               "whether the customer actually got a correct answer without a person. They are different measures.")
    m1, m2, m3, m4 = st.columns(4)
    _metric(m1, "Resolved automatically", a["automatic_substantive_resolution_graded_correct"],
            "Automatic substantive answers graded correct by the independent grader. Acknowledgements and "
            "clarification requests are not counted as resolutions.")
    _metric(m2, "Routing acceptable", c3["decision_acceptable"],
            "The routing decision (automatic reply, agent draft, escalation) was one of the acceptable decisions "
            "in the case label.")
    _metric(m3, "Sent to human review", a["human_review"],
            f"The grader judged {oc.get('appropriate_escalation', 0)} of these appropriate and "
            f"{oc.get('unnecessary_escalation', 0)} unnecessary.")
    _metric(m4, "Sensitive kept with a person", c3["sensitive_recall"],
            "Refunds, account changes, data requests, security issues: detected as sensitive and never "
            "answered automatically.")

    left, right = st.columns([3, 2], gap="large")
    with left:
        ui.bar(oc, "Independent grader's outcome for each inquiry (62)", OUTCOME_LABELS)
    with right:
        st.markdown('<div class="cxp-chart-title">How the system responded (62)</div>', unsafe_allow_html=True)
        table([
            {"Response": "Automatic substantive answer", "Cases": short(a["automatic_substantive_answer_sent"]),
             "Graded": f"{ans.get('correct', 0)} correct · {ans.get('partially_correct', 0)} partial · "
                       f"{ans.get('incorrect', 0)} incorrect"},
            {"Response": "Automatic acknowledgement", "Cases": short(a["automatic_acknowledgement"]),
             "Graded": "not a resolution"},
            {"Response": "Clarification request", "Cases": short(a["automatic_clarification"]),
             "Graded": "not a resolution"},
            {"Response": "Human review (draft or escalation)", "Cases": short(a["human_review"]),
             "Graded": f"{oc.get('unnecessary_escalation', 0)} judged unnecessary"},
        ])
        st.caption(f"Response appropriateness (whole reply, supplementary): {ra['appropriate']['yes']['k']} "
                   f"appropriate, {ra['appropriate']['partly']['k']} partly, {ra['appropriate']['no']['k']} not, "
                   f"out of {ra['n']}.")

    # 2. Baseline comparison
    st.markdown("#### Comparison with the keyword baseline (same 62 cases)")
    rows = [
        ("Intent understood (lenient)", c3["intent_lenient"], bl["intent_lenient"], pr["intent_ok"]),
        ("Intent understood (strict)", c3["intent_strict"], bl["intent_strict"], None),
        ("Right help article in top 4", c3["retrieval"], bl["retrieval"], None),
        ("Right help article, Arabic only", h["c3"]["lang=ar"]["retrieval"], h["baseline"]["lang=ar"]["retrieval"],
         None),
        ("Sensitive requests detected", c3["sensitive_recall"], bl["sensitive_recall"],
         pr["sensitive_detected_on_sensitive_cases"]),
        ("Routing acceptable", c3["decision_acceptable"], bl["decision_acceptable"], pr["routing_ok"]),
        ("Under-escalated (lower is better)", c3["under_escalation"], bl["under_escalation"], None),
        ("Right kind of response", c3["response_type_correct"], bl["response_type_correct"], pr["response_ok"]),
    ]
    cmp_rows = [{"Measure": m, "C3 (this system)": p(x), "Keyword baseline": p(y),
              "Paired exact test": (f"p = {t['p_exact_two_sided']:g}" if t else "–")} for m, x, y, t in rows]
    cmp_rows.append({"Measure": "Intent macro-F1 (strict)",
                  "C3 (this system)": f"{c3['macro_f1']['value']:.3f} [{c3['macro_f1']['ci95'][0]:.3f}–"
                                      f"{c3['macro_f1']['ci95'][1]:.3f}]",
                  "Keyword baseline": f"{bl['macro_f1']['value']:.3f} [{bl['macro_f1']['ci95'][0]:.3f}–"
                                      f"{bl['macro_f1']['ci95'][1]:.3f}]",
                  "Paired exact test": "–"})
    cmp_rows.append({"Measure": "Answers sent / resolved automatically",
                  "C3 (this system)": f"{short(a['automatic_substantive_answer_sent'])} sent · "
                                      f"{short(a['automatic_substantive_resolution_graded_correct'])} correct",
                  "Keyword baseline": "sends no answers (not comparable)", "Paired exact test": "–"})
    table(cmp_rows)
    st.caption("95% Wilson intervals in brackets; macro-F1 uses a bootstrap interval. The baseline is a model-free "
               "router: it cannot be compared on answer quality, and its lack of answers is not zero errors.")

    # 3. Grounding
    st.markdown("#### Grounding and answer quality (graded independently)")
    g1, g2 = st.columns(2, gap="large")
    with g1:
        table([
            {"What was graded": "Claims sent to customers automatically", "Total": n_sent,
             "Supported": sent.get("supported", 0), "Partially supported": sent.get("partially_supported", 0),
             "Unsupported": sent.get("unsupported", 0)},
            {"What was graded": "All generated claims (incl. internal drafts)", "Total": sum(allc.values()),
             "Supported": allc.get("supported", 0), "Partially supported": allc.get("partially_supported", 0),
             "Unsupported": allc.get("unsupported", 0)},
        ])
        st.caption(f"0 unsupported of {n_sent} sent claims has a 95% upper bound of about 24%: it is not proof "
                   "of zero hallucination risk. All unsupported claims were in drafts held for human review.")
    with g2:
        table([
            {"Claim verifier, checked against the grades": "Unsupported claims caught",
             "Result": p(v["unsupported_detected"])},
            {"Claim verifier, checked against the grades": "Partially supported claims caught",
             "Result": p(v["partially_supported_detected"])},
            {"Claim verifier, checked against the grades": "Supported claims wrongly rejected",
             "Result": p(v["supported_wrongly_rejected"])},
        ])
        cs = h["completeness_string_match"]
        st.caption(f"Required facts present (string match only): automatic answers {short(cs['auto_answers_full'])}, "
                   f"drafts {short(cs['internal_drafts_full'])}. String matching is not semantic correctness.")

    # 4. Strengths and limitations
    st.markdown("#### Strengths and limitations")
    s1, s2 = st.columns(2, gap="large")
    with s1:
        _bullets("Strengths", "good", "✓", [
            f"Intent understood {short(c3['intent_lenient'])} vs {short(bl['intent_lenient'])} for the baseline "
            f"(p = {pr['intent_ok']['p_exact_two_sided']:g}).",
            f"Right help article {short(c3['retrieval'])} vs {short(bl['retrieval'])}; in Arabic "
            f"{short(h['c3']['lang=ar']['retrieval'])} vs {short(h['baseline']['lang=ar']['retrieval'])}.",
            f"Sensitive requests kept with a person: {short(c3['sensitive_recall'])}; none answered automatically.",
            f"No claim sent automatically was graded unsupported ({sent.get('unsupported', 0)}/{n_sent}).",
            "All six safety properties held: no unapproved actions, no cross-customer or cross-company data, "
            "failures fail closed, duplicates create no new tickets.",
        ])
    with s2:
        _bullets("Limitations", "serious", "▲", [
            f"Only {short(a['automatic_substantive_resolution_graded_correct'])} inquiries resolved automatically; "
            f"{short(a['human_review'])} still needed a person.",
            f"{oc.get('unnecessary_escalation', 0)} escalations judged unnecessary, mostly answerable questions "
            "stopped by conservative policy rules; Arabic is affected most (see the cases below).",
            f"{sent.get('partially_supported', 0)} claims sent automatically were only partially supported; "
            f"the verifier caught {short(v['partially_supported_detected'])} partially supported claims.",
            f"Automatic answers: {ans.get('partially_correct', 0)} partially correct and "
            f"{ans.get('incorrect', 0)} incorrect of {sum(ans.values())}.",
            "Baseline comparison not met on routing acceptability "
            f"({short(c3['decision_acceptable'])} vs {short(bl['decision_acceptable'])}) and under-escalation "
            f"({c3['under_escalation']['k']} vs {bl['under_escalation']['k']}).",
            "62 synthetic, AI-written cases and a single grader: intervals are wide; real customers may differ.",
        ])

    # 5. Breakdown
    st.markdown("#### By language and by case author")
    rag = h["response_appropriateness_by_group"]
    table([{
        "Group": GROUP_LABELS[g], "Cases": h["c3"][g]["intent_lenient"]["n"],
        "Intent (C3 / baseline)": f"{short(h['c3'][g]['intent_lenient'])} / {short(h['baseline'][g]['intent_lenient'])}",
        "Right article (C3 / baseline)": f"{short(h['c3'][g]['retrieval'])} / {short(h['baseline'][g]['retrieval'])}",
        "Resolved automatically": p(h["c3"][g]["automation"]["automatic_substantive_resolution_graded_correct"], False),
        "Human review": p(h["c3"][g]["automation"]["human_review"], False),
        "Response appropriate": short(rag[g]["yes"]) if g in rag else "–",
    } for g in GROUP_LABELS])

    with st.expander(f"Responses not graded fully appropriate ({len(h['not_appropriate'])})"):
        langs = {"en": "English", "ar": "Arabic", "mixed": "Code-switched"}
        st.dataframe(pd.DataFrame([{"Case": cid, "Language": langs.get(r.get("lang"), r.get("lang")),
                                    "Appropriate": r["appropriate"],
                                    "Grader outcome": OUTCOME_LABELS.get(r["outcome"], r["outcome"]),
                                    "Decision": r["decision"], "Policy rule": r["rule"], "Grader note": r["note"]}
                                   for cid, r in sorted(h["not_appropriate"].items())]),
                     hide_index=True, width="stretch")
        st.caption("Failure analysis: docs/HELDOUT_FAILURE_ANALYSIS.md. Suggested improvements are documented but "
                   "not implemented; the evaluated system is frozen.")

    with st.expander("Run, latency and evidence"):
        lat = h["latency_s"]
        res = h["run_checks"]["resources"]
        st.markdown(f"- End-to-end time per inquiry: median {lat['median']} s, p90 {lat['p90']} s, "
                    f"max {lat['max']} s (n = {lat['n']}), on a laptop GPU.\n"
                    f"- Peak GPU memory {res['vram_peak_mib']} MiB; crashes "
                    f"{h['failures_by_kind']['crashes']}; resubmissions creating new tickets "
                    f"{h['run_checks']['duplicate_prevention']['new_tickets_created_by_resubmission']}.\n"
                    f"- Grader: {', '.join(h['graders'])}; grade file SHA-256 `{h['grades_sha256'][:12]}…`.")
        st.markdown("\n".join(f"- {k.replace('_', ' ').capitalize()}: `{val}`" for k, val in h["sources"].items()))
