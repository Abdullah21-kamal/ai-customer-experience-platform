"""FastAPI service (Level 2): the single backend for the web UI and the n8n workflow.

Run:  uv run uvicorn cxp.api:app --host 127.0.0.1 --port 8000      (scripts/start_app.ps1 does this)

Trust model (local prototype, documented limitations):
  * Every endpoint except /api/health requires the local shared token (header X-CXP-Token, from .env CXP_API_TOKEN).
    It keeps other local programs and web pages from driving the API; it is NOT user authentication.
  * Roles (customer | agent | manager | developer) come from the X-CXP-Role header set by the UI's simulated role
    selector. Portal endpoints additionally take the simulated signed-in customer from X-CXP-Customer and only
    ever return that customer's own tickets. This simulates, and does not implement, authentication.
  * tenant_id is never accepted from a caller: it is derived from the customer record.
  * Notification dispatch (n8n) takes only {ticket_ref, event}; recipient and content come from stored ticket
    state; each (ticket, event) is delivered at most once; drafts never leave without an approved decision.
"""
from __future__ import annotations

import os
import secrets
import statistics
import threading
from typing import Literal

from fastapi import Depends, FastAPI, Header, HTTPException, Query
from fastapi.responses import PlainTextResponse
from pydantic import BaseModel, Field

from . import feedback as fb
from .pipeline import Pipeline, build_default
from .policy import template

ROLES = ("customer", "agent", "manager", "developer")
STAFF = ("agent", "manager", "developer")


class InquiryIn(BaseModel):
    customer_id: str = Field(..., max_length=64)
    message: str = Field(..., max_length=4000)     # the pipeline enforces the real 2000-character limit
    channel: Literal["portal", "chat", "email", "web_form", "n8n_form"] = "portal"
    message_id: str | None = Field(None, max_length=128)
    tenant_id: str | None = Field(None, description="Ignored for identity; if given it must match the customer.")


class DecisionIn(BaseModel):
    approve: bool
    reviewer: str = Field(..., min_length=1, max_length=80)
    edited_text: str | None = Field(None, max_length=4000)
    notes: str = Field("", max_length=1000)
    review_seconds: float | None = Field(None, ge=0, le=86400)


class DispatchIn(BaseModel):
    ticket_ref: str = Field(..., max_length=32)
    event: Literal["auto", "customer_reply_sent", "review_requested", "escalation_alert",
                   "decision_outcome_sent", "feedback_acknowledged"] = "auto"
    tenant_id: str | None = None
    requested_by: str = Field("n8n", max_length=40)


def _event_for(ticket: dict, store) -> tuple[str, str, str, str]:
    """Deterministic (event, channel, recipient, body) allowed by the STORED state of the ticket."""
    ref, cust = ticket["ticket_ref"], ticket["customer_id"]
    lang = ticket["language"] or "en"
    decided = [o for o in store.outbox(ref) if o["kind"] in ("approved_reply", "decision_notice")]
    if decided:  # a human decision exists: the customer is told the outcome recorded by the approval queue
        return "decision_outcome_sent", "email_simulated", f"customer:{cust}", decided[-1]["body"]
    if ticket["decision"] == "AUTO_REPLY":
        ev = "feedback_acknowledged" if ticket["status"] == "feedback_logged" else "customer_reply_sent"
        return ev, "email_simulated", f"customer:{cust}", ticket["customer_reply"] or ""
    summary = (f"Ticket {ref} ({ticket['tenant_id']}, intent {ticket['intent']}, priority {ticket['priority']}) "
               f"needs a human: rule {ticket['rule']}. Open the support workspace to review.")
    if ticket["decision"] == "DRAFT_FOR_AGENT":
        return "review_requested", "team_chat_simulated", f"support-team:{ticket['tenant_id']}", summary
    return "escalation_alert", "team_chat_simulated", f"support-team:{ticket['tenant_id']}", summary


def create_app(pipeline: Pipeline | None = None, token: str | None = None) -> FastAPI:
    app = FastAPI(title="AI-Powered Customer Experience Platform API (prototype)", version="0.2.0",
                  description="Local prototype. Synthetic data. Simulated sessions, roles and outbox.")
    state = {"pipe": pipeline, "lock": threading.Lock(),
             "token": token or os.getenv("CXP_API_TOKEN") or ""}
    if not state["token"]:
        raise RuntimeError("CXP_API_TOKEN is not set (scripts/start_app.ps1 creates one in .env)")

    def pipe() -> Pipeline:
        if state["pipe"] is None:
            state["pipe"] = build_default()
        return state["pipe"]

    def auth(x_cxp_token: str = Header(""), x_cxp_role: str = Header("customer")) -> str:
        if not secrets.compare_digest(x_cxp_token, state["token"]):
            raise HTTPException(401, "missing or invalid local API token")
        if x_cxp_role not in ROLES:
            raise HTTPException(400, f"unknown role {x_cxp_role!r}")
        return x_cxp_role

    def staff(role: str = Depends(auth)) -> str:
        if role not in STAFF:
            raise HTTPException(403, "staff role required")
        return role

    def manager(role: str = Depends(auth)) -> str:
        if role not in ("manager", "developer"):
            raise HTTPException(403, "manager or developer role required")
        return role

    def customer_of(cid: str) -> dict:
        c = next((c for c in pipe().records.customers() if c["customer_id"] == cid), None)
        if c is None:
            raise HTTPException(404, "unknown customer")
        return c

    # ------------------------------------------------------------------ health (no token: liveness only)
    @app.get("/api/health")
    def health():
        p = pipe()
        try:
            models = [m["name"] for m in p.llm.ps()]
            version = p.llm.http.get("/api/version", timeout=3).json().get("version")
        except Exception:  # noqa: BLE001
            models, version = [], None
        return {"api": "ok", "ollama": "ok" if version else "unavailable", "ollama_version": version,
                "models_loaded": models, "tickets": p.store.count_tickets(),
                "config": {"feedback_routing": p.s.feedback_routing, "verifier_mode": p.s.verifier_mode,
                           "auto_eligibility": p.s.auto_eligibility, "chat_model": p.s.chat_model}}

    # ------------------------------------------------------------------ customers and inquiries
    @app.get("/api/customers")
    def customers(role: str = Depends(auth)):
        return [{"customer_id": c["customer_id"], "tenant_id": c["tenant_id"], "segment": c["segment"],
                 "display": c.get("organization") or c["name"], "plan": c.get("plan"),
                 "company": pipe().s.company_names.get(c["tenant_id"], c["tenant_id"])}
                for c in pipe().records.customers()]

    @app.post("/api/inquiries")
    def submit(body: InquiryIn, role: str = Depends(auth), x_cxp_customer: str = Header("")):
        c = customer_of(body.customer_id)
        if role == "customer" and x_cxp_customer != body.customer_id:
            raise HTTPException(403, "a customer may only submit as the signed-in customer")
        if body.tenant_id and body.tenant_id != c["tenant_id"]:
            raise HTTPException(403, "tenant does not match the customer record")
        p = pipe()
        with state["lock"]:
            r = p.handle(p.records.trusted_session(c["customer_id"]), body.message, channel=body.channel,
                         message_id=body.message_id)
        t = p.store.ticket(r.ticket_ref)
        out = {"ticket_ref": r.ticket_ref, "duplicate": r.duplicate, "status": t["status"] if t else None,
               "customer_message": r.customer_message, "language": r.language,
               "needs_human": r.decision != "AUTO_REPLY"}
        if role != "customer":   # staff / automation see the routing decision, never the hidden reasoning
            out.update({"decision": r.decision, "rule": (r.trace.get("policy") or {}).get("rule"),
                        "approval_type": r.approval_type, "tenant_id": c["tenant_id"]})
        return out

    @app.get("/api/portal/tickets")
    def my_tickets(role: str = Depends(auth), x_cxp_customer: str = Header("")):
        customer_of(x_cxp_customer)
        rows = [t for t in pipe().store.tickets() if t["customer_id"] == x_cxp_customer]
        out = []
        for t in rows:
            msgs = [o for o in pipe().store.outbox(t["ticket_ref"])]
            out.append({"ticket_ref": t["ticket_ref"], "created_at": t["created_at"], "status": t["status"],
                        "message": t["message"], "replies": [{"at": o["created_at"], "body": o["body"]} for o in msgs]})
        return out

    # ------------------------------------------------------------------ support workspace
    @app.get("/api/tickets")
    def tickets(role: str = Depends(staff), tenant_id: str | None = None, decision: str | None = None,
                status: str | None = None, q: str | None = Query(None, max_length=100), limit: int = 200):
        rows = pipe().store.tickets(limit=min(limit, 500))
        if tenant_id:
            rows = [t for t in rows if t["tenant_id"] == tenant_id]
        if decision:
            rows = [t for t in rows if t["decision"] == decision]
        if status:
            rows = [t for t in rows if t["status"] == status]
        if q:
            ql = q.lower()
            rows = [t for t in rows if ql in (t["message"] or "").lower() or ql in t["ticket_ref"].lower()]
        return [{k: t[k] for k in ("ticket_ref", "tenant_id", "customer_id", "segment", "channel", "language",
                                   "intent", "priority", "decision", "rule", "status", "sensitive", "e2e_ms",
                                   "created_at", "updated_at", "message")} for t in rows]

    @app.get("/api/tickets/{ref}")
    def ticket(ref: str, role: str = Depends(staff)):
        s = pipe().store
        t = s.ticket(ref)
        if not t:
            raise HTTPException(404, "ticket not found")
        trace = s.trace(ref) or {}
        if role != "developer":   # agents get the structured steps; raw LLM call metrics are a developer view
            trace = {k: v for k, v in trace.items() if k != "llm_calls"}
        return {"ticket": {k: v for k, v in t.items() if k not in ("result_json", "idempotency_key")},
                "customer": next((c for c in pipe().records.customers() if c["customer_id"] == t["customer_id"]), None),
                "trace": trace, "approvals": [a for a in s.approvals(None) if a["ticket_ref"] == ref],
                "outbox": s.outbox(ref), "notifications": s.notifications(ref),
                "feedback": [f for f in s.feedback() if f["ticket_ref"] == ref]}

    @app.get("/api/approvals")
    def approvals(role: str = Depends(staff), status: str | None = "pending"):
        return pipe().store.approvals(status if status != "all" else None)

    @app.post("/api/approvals/{approval_id}/decision")
    def decide_approval(approval_id: int, body: DecisionIn, role: str = Depends(staff)):
        try:
            with state["lock"]:
                out = pipe().store.decide_approval(approval_id, body.approve, body.reviewer, body.edited_text,
                                                   body.notes + (f" [review_seconds={body.review_seconds:.0f}]"
                                                                 if body.review_seconds is not None else ""))
        except ValueError as e:
            raise HTTPException(409, str(e)) from e
        return out

    # ------------------------------------------------------------------ automation (n8n)
    @app.post("/api/notifications/dispatch")
    def dispatch(body: DispatchIn, role: str = Depends(staff)):
        s = pipe().store
        t = s.ticket(body.ticket_ref)
        if not t:
            raise HTTPException(404, "ticket not found")
        if body.tenant_id and body.tenant_id != t["tenant_id"]:
            raise HTTPException(403, "tenant does not match the ticket")
        event, channel, recipient, text = _event_for(t, s)
        if body.event not in ("auto", event):
            raise HTTPException(409, f"event {body.event!r} is not allowed by the ticket's stored state "
                                     f"(allowed now: {event!r})")
        row, created = s.add_notification(t["ticket_ref"], event, channel, recipient, text, body.requested_by)
        return {"created": created, "duplicate": not created, "notification": row,
                "decision": t["decision"], "status": t["status"]}

    @app.get("/api/notifications")
    def notifications(role: str = Depends(staff)):
        return pipe().store.notifications()

    # ------------------------------------------------------------------ management
    @app.get("/api/feedback")
    def feedback(role: str = Depends(manager), tenant_id: str | None = None):
        items = pipe().store.feedback(tenant_id)
        return {"items": items, "summary": fb.summarize(items)}

    @app.get("/api/feedback/report", response_class=PlainTextResponse)
    def feedback_report(role: str = Depends(manager), tenant_id: str | None = None):
        items = pipe().store.feedback(tenant_id)
        return fb.report_markdown(fb.summarize(items), tenant_id or "all tenants")

    @app.get("/api/metrics")
    def metrics(role: str = Depends(manager), tenant_id: str | None = None):
        s = pipe().store
        rows = [t for t in s.tickets(limit=100000) if not tenant_id or t["tenant_id"] == tenant_id]
        count = lambda key: dict(__import__("collections").Counter(t[key] or "?" for t in rows))  # noqa: E731
        lat = [t["e2e_ms"] for t in rows if t.get("e2e_ms")]
        pending = [a for a in s.approvals("pending") if not tenant_id or a["tenant_id"] == tenant_id]
        resolved = {"auto_resolved", "resolved", "resolved_approved_simulated", "resolved_rejected", "feedback_logged", "closed_no_reply"}
        return {"total": len(rows), "by_decision": count("decision"), "by_status": count("status"),
                "by_intent": count("intent"), "by_segment": count("segment"), "by_language": count("language"),
                "by_rule": count("rule"), "pending_reviews": len(pending),
                "open": sum(t["status"] not in resolved for t in rows),
                "resolved": sum(t["status"] in resolved for t in rows),
                "latency_ms": {"n": len(lat), "median": statistics.median(lat) if lat else None,
                               "p90": sorted(lat)[int(0.9 * (len(lat) - 1))] if lat else None},
                "feedback_items": len(s.feedback(tenant_id)),
                "notifications": len([n for n in s.notifications()]),
                "recent": [{k: t[k] for k in ("ticket_ref", "created_at", "customer_id", "intent", "decision",
                                              "status", "language")} for t in rows[:10]],
                "note": "Computed from the stored tickets of this installation (synthetic demonstration data)."}

    # ------------------------------------------------------------------ knowledge base (read-only)
    @app.get("/api/kb")
    def kb(role: str = Depends(staff), tenant_id: str | None = None):
        return [{"id": a.id, "tenant_id": a.tenant_id, "title": a.title, "lang": a.lang, "text": a.text}
                for a in pipe().kb.values() if not tenant_id or a.tenant_id == tenant_id]

    @app.get("/api/templates/{key}")
    def get_template(key: str, lang: str = "en", role: str = Depends(staff)):
        try:
            return {"key": key, "lang": lang, "text": template(key, lang)}
        except KeyError as e:
            raise HTTPException(404, "unknown template") from e

    return app


def _lazy_app() -> FastAPI:
    return create_app()


app = _lazy_app() if os.getenv("CXP_API_TOKEN") else None   # uvicorn cxp.api:app (token comes from .env)
