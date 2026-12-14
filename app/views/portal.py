"""Customer portal: what a customer sees. Only the signed-in (simulated) customer's own conversations; no routing
decision, rule, internal draft, trace or other customer's data is ever shown here (the API omits them for the
customer role)."""
import uuid

import streamlit as st

import ui

EXAMPLES = {
    "Write my own message": "",
    "How do I reschedule a booking?": "How do I reschedule my consultation to a later date?",
    "Refund request": "I was charged twice for my last session. Please refund the extra payment.",
    "Product suggestion": "Suggestion: please add a dark mode to the web app, it would be easier on the eyes at night.",
    "Question and praise": "Your live sessions are great! How many breakout rooms can I use in one session?",
    "Arabic (Egyptian): reschedule": "ازاي اغير معاد الجلسة بتاعتي لمعاد تاني؟",
    "Arabic: minimum payout": "ما هو الحد الأدنى لسحب الأرباح؟",
}

cid = st.session_state.get("cid")
customers = {c["customer_id"]: c for c in st.session_state.get("customers", [])}
me = customers.get(cid)
company = (me or {}).get("company", "").replace(" (fictional)", "")

ui.header("Help center", f"{company} support · signed in as {me['display']}" if me else "Customer support")
ui.synthetic_banner()
if not me:
    ui.empty("Choose a customer account in the sidebar to use the portal.")
    st.stop()

client = ui.api("customer", cid)
left, right = st.columns([3, 2], gap="large")

with left:
    st.subheader("Contact support")
    ex = st.selectbox("Start from an example", list(EXAMPLES), key="portal_example",
                      help="Synthetic sample messages. English and Arabic are supported.")
    if st.session_state.get("_portal_last_example") != ex:
        st.session_state["portal_msg"] = EXAMPLES[ex]
        st.session_state["_portal_last_example"] = ex
    with st.form("portal_form", clear_on_submit=False, border=True):
        msg = st.text_area("Your message", key="portal_msg", height=130, max_chars=2000,
                           placeholder="Describe your question or request…")
        sent = st.form_submit_button("Send message", type="primary", icon=":material/send:")
    if sent:
        if not msg.strip():
            st.warning("Please write a message first.", icon=":material/edit:")
        else:
            st.session_state.pop(f"portal_last_{cid}", None)
            with st.status("Reading your message and checking our help center…", expanded=False) as status:
                try:
                    r = client.post("/api/inquiries", {"customer_id": cid, "message": msg, "channel": "portal",
                                                       "message_id": f"portal-{uuid.uuid4().hex[:16]}"})
                    st.session_state[f"portal_last_{cid}"] = r
                    status.update(label="Message received", state="complete")
                except Exception as e:  # noqa: BLE001
                    status.update(label="Could not send your message", state="error")
                    ui.show_error(e)

    r = st.session_state.get(f"portal_last_{cid}")   # per customer: never show another account's reply
    if r:
        st.markdown(f"**Reference {r['ticket_ref']}** &nbsp; {ui.status_chip(r['status'])}", unsafe_allow_html=True)
        ui.message(r["customer_message"], meta="Reply from support")
        if r.get("needs_human"):
            st.caption("A member of our team will follow up. Replies appear under *Your conversations*.")

with right:
    st.subheader("Your conversations")
    try:
        mine = client.get("/api/portal/tickets")
    except Exception as e:  # noqa: BLE001
        ui.show_error(e)
        mine = []
    if not mine:
        ui.empty("No conversations yet. Messages you send appear here.")
    for t in mine[:15]:
        with st.expander(f"{t['ticket_ref']} · {ui.ago(t['created_at'])} · {ui.status_text(t['status'])}"):
            ui.message(t["message"], "customer", meta="You wrote")
            if not t["replies"]:
                st.caption("No reply yet.")
            for rep in t["replies"]:
                ui.message(rep["body"], meta=f"Support · {ui.ago(rep['at'])}")
