"""Feedback intelligence: customer suggestions, complaints and praise recorded by the feedback route, grouped into
themes with ticket references. Observed feedback is kept separate from hypotheses about causes and next steps."""
import pandas as pd
import streamlit as st

import ui

ui.header("Feedback intelligence", "What customers ask for, grouped into themes, with references to the tickets.")
ui.synthetic_banner()
client = ui.api()
customers = st.session_state.get("customers", [])
company = {c["tenant_id"]: c["company"] for c in customers}
ten = st.selectbox("Company", ["All"] + sorted(company), format_func=lambda t: company.get(t, "All companies"),
                   key="fb_tenant")
tid = None if ten == "All" else ten
try:
    data = client.get("/api/feedback", tenant_id=tid)
except Exception as e:  # noqa: BLE001
    ui.show_error(e)
    st.stop()
items, s = data["items"], data["summary"]
if not items:
    ui.empty("No feedback recorded yet. Suggestions sent through the portal are recorded here.")
    st.stop()

k = st.columns(3)
k[0].metric("Feedback items", s["total"], border=True)
k[1].metric("Themes", len(s["themes"]), border=True)
k[2].metric("Tickets referenced", len({i["ticket_ref"] for i in items}), border=True)

c1, c2 = st.columns([2, 3], gap="large")
with c1:
    ui.bar({c: n for c, n in s["categories"].items() if n}, "Feedback category")
with c2:
    st.markdown("##### Themes (observed)")
    for th in s["themes"]:
        with st.container(border=True):
            st.markdown(f"**{th['label']}** · {th['count']} item(s) · segments "
                        f"{', '.join(f'{x.upper()} {n}' for x, n in th['segments'].items())} · languages "
                        f"{', '.join(f'{x} {n}' for x, n in th['languages'].items())}")
            for ex in th["examples"]:
                ui.message(ex["text"], meta=ex["ticket_ref"])
            if th.get("recurring_keywords"):
                st.caption("Recurring words: " + ", ".join(th["recurring_keywords"]))
            if th.get("suggested_next_step"):
                st.caption(f"Hypothesis for the product team (not a verified root cause): "
                           f"{th['suggested_next_step']}")

st.subheader("All recorded feedback")
st.dataframe(pd.DataFrame([{"Ticket": i["ticket_ref"], "Recorded": ui.ago(i["created_at"]),
                            "Category": i["category"].replace("_", " "), "Segment": (i["segment"] or "").upper(),
                            "Language": i["language"], "Source": i["source"].replace("_", " "), "Feedback": i["text"]}
                           for i in items]), hide_index=True, width="stretch")
try:
    report = client.get("/api/feedback/report", tenant_id=tid)
    st.download_button("Download feedback report (Markdown)", report, file_name="feedback_report.md",
                       mime="text/markdown", icon=":material/download:")
except Exception as e:  # noqa: BLE001
    ui.show_error(e)
