"""Management dashboard: computed from the tickets stored by this installation. No invented metrics."""
import pandas as pd
import streamlit as st

import ui

ui.header("Support dashboard", "Volume, routing, workload and response time across stored tickets.")
ui.synthetic_banner("Figures are computed live from this installation's stored tickets, not from a real business.")
client = ui.api()
customers = st.session_state.get("customers", [])
company = {c["tenant_id"]: c["company"] for c in customers}
ten = st.selectbox("Company", ["All"] + sorted(company), format_func=lambda t: company.get(t, "All companies"),
                   key="dash_tenant")
try:
    m = client.get("/api/metrics", tenant_id=None if ten == "All" else ten)
except Exception as e:  # noqa: BLE001
    ui.show_error(e)
    st.stop()

if not m["total"]:
    ui.empty("No tickets yet. Send a message from the customer portal, or run scripts/seed_demo.py to load the "
             "labelled synthetic demo set.")
    st.stop()

auto = m["by_decision"].get("AUTO_REPLY", 0)
k = st.columns(5)
k[0].metric("Tickets", m["total"], border=True)
k[1].metric("Replied automatically", f"{auto / m['total']:.0%}",
            help=f"{auto} of {m['total']} stored tickets got an automatic reply (answers, feedback acknowledgements "
                 "and clarification requests). Not graded for correctness: for independently graded resolution "
                 "on held-out cases, see AI evaluation.", border=True)
k[2].metric("Awaiting review", m["pending_reviews"], border=True)
k[3].metric("Open", m["open"], help="Not yet resolved, including escalations", border=True)
k[4].metric("Median AI time", ui.fmt_ms(m["latency_ms"]["median"]),
            help=f"AI pipeline time per ticket (n={m['latency_ms']['n']}); p90 {ui.fmt_ms(m['latency_ms']['p90'])}",
            border=True)

c1, c2 = st.columns(2, gap="large")
with c1:
    ui.bar(m["by_decision"], "Routing decision", {k: v[0] for k, v in ui.DECISION_LABEL.items()})
    ui.bar(m["by_segment"], "Customer segment", {"b2b": "B2B", "b2c": "B2C"})
with c2:
    ui.bar(m["by_intent"], "Intent")
    ui.bar(m["by_language"], "Language", {"en": "English", "ar": "Arabic"})

st.subheader("Recent tickets")
st.dataframe(pd.DataFrame([{"Ticket": r["ticket_ref"], "Received": ui.ago(r["created_at"]),
                            "Intent": (r["intent"] or "").replace("_", " "),
                            "Routing": ui.DECISION_LABEL.get(r["decision"], (r["decision"],))[0],
                            "Status": ui.status_text(r["status"]), "Lang": r["language"]} for r in m["recent"]]),
             hide_index=True, width="stretch")
st.caption(f"{m['feedback_items']} feedback items recorded · {m['notifications']} simulated notifications. "
           + m["note"])
