"""Support workspace: ticket queue, customer context, AI classification, evidence, draft, policy reason and the
human approval actions. Approve / edit / reject go through the backend approval queue, which is the only path by
which a draft or a decision notice reaches the (simulated) customer outbox."""
import time

import pandas as pd
import streamlit as st

import ui

ui.header("Support workspace", "Tickets that need a person, with the AI's analysis, evidence and suggested draft.")
ui.synthetic_banner()
client = ui.api()

REPLY_TYPES = {"draft_reply", "manual_answer", "manual_triage", "security_review", "sensitive_review"}
QUEUES = {"Needs action": ("pending_review", "escalated", "needs_manual_reply"), "All tickets": None}
DECISIONS = {"Any routing": None, "Automated reply": "AUTO_REPLY", "Agent review": "DRAFT_FOR_AGENT",
             "Escalated": "ESCALATE"}

try:
    pending = client.get("/api/approvals", status="pending")
    customers = {c["customer_id"]: c for c in st.session_state.get("customers", [])}
    tenants = sorted({c["tenant_id"] for c in customers.values()})
except Exception as e:  # noqa: BLE001
    ui.show_error(e)
    st.stop()

f1, f2, f3, f4 = st.columns([2, 3, 2, 2])
queue = f1.segmented_control("Queue", list(QUEUES), default="Needs action", key="ws_queue")
q = f2.text_input("Search", placeholder="Ticket reference or message text", key="ws_q")
dec = f3.selectbox("Routing", list(DECISIONS), key="ws_dec")
company = {c["tenant_id"]: c["company"] for c in customers.values()}
ten = f4.selectbox("Company", ["All"] + tenants, format_func=lambda t: company.get(t, t), key="ws_tenant")

try:
    rows = client.get("/api/tickets", q=q or None, decision=DECISIONS[dec], tenant_id=None if ten == "All" else ten)
except Exception as e:  # noqa: BLE001
    ui.show_error(e)
    st.stop()
if QUEUES.get(queue or "All tickets"):
    rows = [t for t in rows if t["status"] in QUEUES[queue]]

m1, m2, m3 = st.columns(3)
m1.metric("Waiting for a decision", len(pending), border=True)
m2.metric("Tickets in this view", len(rows), border=True)
m3.metric("Escalated (in view)", sum(t["decision"] == "ESCALATE" for t in rows), border=True)

if not rows:
    ui.empty("No tickets match these filters." if (q or dec != "Any routing" or ten != "All")
             else "The queue is empty. New inquiries from the portal or the automation workflow appear here.")
    st.stop()

df = pd.DataFrame([{
    "Ticket": t["ticket_ref"], "Received": ui.ago(t["created_at"]),
    "Customer": customers.get(t["customer_id"], {}).get("display", t["customer_id"]),
    "Segment": (t["segment"] or "").upper(), "Lang": t["language"], "Intent": (t["intent"] or "").replace("_", " "),
    "Priority": t["priority"], "Routing": ui.DECISION_LABEL.get(t["decision"], (t["decision"],))[0],
    "Status": ui.status_text(t["status"]), "Message": (t["message"] or "")[:90]} for t in rows])
sel = st.dataframe(df, hide_index=True, width="stretch", on_select="rerun", selection_mode="single-row",
                   key="ws_table", height=min(38 + 35 * len(df), 320),
                   column_config={"Message": st.column_config.TextColumn(width="large")})
idx = sel.selection.rows[0] if sel.selection.rows else 0
ref = rows[idx]["ticket_ref"]
if not sel.selection.rows:
    st.caption(f"Showing the first ticket. Select a row to open another.")

try:
    d = client.get(f"/api/tickets/{ref}")
except Exception as e:  # noqa: BLE001
    ui.show_error(e)
    st.stop()
t, trace, cust = d["ticket"], d["trace"], d["customer"] or {}
steps = {s["step"]: s for s in trace.get("steps", [])}
pol = trace.get("policy") or {}
if st.session_state.get("_ws_open") != ref:
    st.session_state["_ws_open"], st.session_state["_ws_opened_at"] = ref, time.time()

st.divider()
st.markdown(f"### {ref} &nbsp; {ui.decision_chip(t['decision'])} {ui.status_chip(t['status'])}",
            unsafe_allow_html=True)
c1, c2 = st.columns([3, 2], gap="large")

with c1:
    ui.message(t["message"], "customer", meta=f"{cust.get('name', t['customer_id'])} · via {t['channel']} · "
                                              f"{ui.ago(t['created_at'])}")
    a = (steps.get("analysis") or {}).get("result") or {}
    st.markdown("##### Why it was routed here")
    ui.kv([("Policy rule", f"<code>{pol.get('rule', t['rule'])}</code>"),
           ("Reasons", "; ".join(pol.get("reasons", [])) or "–"),
           ("Human review type", (pol.get("approval_type") or "none").replace("_", " "))])

    claims = ((steps.get("evidence_validation") or {}).get("report") or {}).get("checks", [])
    vstep = steps.get("verification") or {}
    verdicts = {(v.get("claim"), v.get("source_id")): v for v in vstep.get("verdicts", [])}
    st.markdown("##### Grounding evidence")
    if vstep.get("error"):
        st.warning(f"The semantic verifier failed ({vstep['error'][:80]}); the ticket was held for review.",
                   icon=":material/warning:")
    if not claims:
        st.caption("No knowledge-base claims were generated for this ticket.")
    for ch in claims:
        c = ch["claim"]
        v = verdicts.get((c["text"], c["source_id"])) if ch["valid"] else None
        if ch["valid"]:
            vtxt = (v or {}).get("verdict", "not run")
            level = {"SUPPORTED": "good", "CONTRADICTED": "critical"}.get(vtxt, "warning" if v else "neutral")
            badge = (ui.chip("Quote matches source", "good", "✓") + " " +
                     ui.chip(f"Verifier: {vtxt.lower().replace('_', ' ')}", level, "•"))
        else:
            badge = ui.chip("Quote check failed: " + ", ".join(ch["failures"]), "critical", "✕")
        with st.container(border=True):
            st.markdown(f"{badge}<br>{ui.html.escape(c['text'])}", unsafe_allow_html=True)
            st.caption(f"Source {c['source_id']}: “{c['evidence']}”")
            if v and v.get("reason"):
                st.caption(f"Verifier note: {v['reason']}")

    if d["feedback"]:
        st.markdown("##### Feedback recorded")
        for f in d["feedback"]:
            st.markdown(f"- **{f['category'].replace('_', ' ')}**: {ui.html.escape(f['text'])}")

with c2:
    st.markdown("##### Customer")
    ui.kv([("Name", ui.html.escape(cust.get("name", t["customer_id"]))),
           ("Organisation", ui.html.escape(cust.get("organization") or "–")),
           ("Company", ui.html.escape(company.get(t["tenant_id"], t["tenant_id"]))),
           ("Segment", (t["segment"] or "").upper()), ("Plan", ui.html.escape(str(cust.get("plan") or "–")))])
    st.markdown("##### AI classification")
    ui.kv([("Intent", (t["intent"] or "–").replace("_", " ")), ("Priority", t["priority"] or "–"),
           ("Sentiment", a.get("sentiment", "–")), ("Language", t["language"] or "–"),
           ("Sensitive", "yes" if t.get("sensitive") else "no"),
           ("Processing time", ui.fmt_ms(t.get("e2e_ms")))])
    if a.get("summary_en"):
        st.caption(f"Summary: {a['summary_en']}")

    st.markdown("##### Decision")
    my = [x for x in d["approvals"] if x["status"] == "pending"]
    if not my:
        done = [x for x in d["approvals"] if x["status"] != "pending"]
        if done:
            x = done[-1]
            st.success(f"{x['status'].capitalize()} by {x['reviewer']} · {ui.ago(x['decided_at'])}",
                       icon=":material/task_alt:")
        else:
            st.caption("Nothing to approve: this ticket was answered automatically or needs no decision.")
    for x in my:
        kind = x["type"].replace("_", " ")
        reply_type = x["type"] in REPLY_TYPES
        with st.container(border=True):
            st.markdown(f"**{kind.capitalize()}** {ui.chip('Pending', 'warning', '◷')}", unsafe_allow_html=True)
            reviewer = st.text_input("Your name", key=f"rev_{x['id']}", placeholder="Required to decide")
            edited = None
            if reply_type:
                if x["draft"]:
                    st.caption("AI draft built only from claims that passed the evidence checks. Check every "
                               "statement before sending; edit freely.")
                else:
                    st.caption("No AI draft for this ticket. Write the reply the customer should receive.")
                edited = st.text_area("Reply to the customer", value=x["draft"] or "", key=f"draft_{x['id']}",
                                      height=150)
                ok_label, no_label = "Send reply", ("Reject draft" if x["type"] == "draft_reply"
                                                    else "Close without reply")
            else:
                st.caption("This is a business decision. Approving records it and sends a standard notice; the "
                           "action itself (refund, account or data change) is never executed by this prototype.")
                ok_label, no_label = "Approve request", "Decline request"
            notes = st.text_input("Internal note (optional)", key=f"note_{x['id']}")
            b1, b2 = st.columns(2)
            ok = b1.button(ok_label, type="primary", key=f"ap_{x['id']}", icon=":material/check:", width="stretch")
            no = b2.button(no_label, key=f"rj_{x['id']}", icon=":material/close:", width="stretch")
            if ok or no:
                if not reviewer.strip():
                    st.warning("Enter your name before deciding.", icon=":material/badge:")
                elif ok and reply_type and not (edited or "").strip():
                    st.warning("Write a reply before sending.", icon=":material/edit:")
                else:
                    body = {"approve": bool(ok), "reviewer": reviewer.strip(), "notes": notes,
                            "review_seconds": round(time.time() - st.session_state["_ws_opened_at"], 1)}
                    if edited is not None and edited.strip() != (x["draft"] or "").strip():
                        body["edited_text"] = edited
                    try:
                        res = client.post(f"/api/approvals/{x['id']}/decision", body)
                        st.toast(f"{ref}: {ui.status_text(res['status'])}", icon=":material/task_alt:")
                        time.sleep(0.4)
                        st.rerun()
                    except Exception as e:  # noqa: BLE001
                        ui.show_error(e)

    st.markdown("##### Sent to customer (simulated outbox)")
    if not d["outbox"]:
        st.caption("Nothing sent yet.")
    for o in d["outbox"]:
        ui.message(o["body"], meta=f"{o['kind'].replace('_', ' ')} · {ui.ago(o['created_at'])}")
    if d["notifications"]:
        st.markdown("##### Notifications (simulated)")
        for n in d["notifications"]:
            st.caption(f"{n['event'].replace('_', ' ')} → {n['recipient']} via {n['channel']} "
                       f"(requested by {n['requested_by']}, {ui.ago(n['created_at'])})")

if st.session_state.get("role") == "developer":
    with st.expander("Developer: full trace (JSON)"):
        st.json(trace, expanded=False)
