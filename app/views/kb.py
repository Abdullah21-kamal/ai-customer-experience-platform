"""Knowledge base (read-only): the synthetic help-center articles the assistant is allowed to quote."""
import streamlit as st

import ui

ui.header("Knowledge base", "The help-center articles the assistant may quote. Read-only in this prototype.")
ui.synthetic_banner("All articles and policies are fictional.")
client = ui.api()
customers = st.session_state.get("customers", [])
company = {c["tenant_id"]: c["company"] for c in customers}
c1, c2 = st.columns([1, 2])
ten = c1.selectbox("Company", sorted(company) or ["tenant_a"], format_func=lambda t: company.get(t, t), key="kb_tenant")
q = c2.text_input("Search articles", placeholder="e.g. refund, reschedule, breakout", key="kb_q")
try:
    arts = client.get("/api/kb", tenant_id=ten)
except Exception as e:  # noqa: BLE001
    ui.show_error(e)
    st.stop()
if q:
    arts = [a for a in arts if q.lower() in (a["title"] + " " + a["text"]).lower()]
st.caption(f"{len(arts)} article(s)")
if not arts:
    ui.empty("No article matches this search.")
for a in sorted(arts, key=lambda a: a["id"]):
    with st.expander(f"{a['id']} · {a['title']}"):
        ui.message(a["text"])
