"""FastAPI layer: token, simulated roles, tenant derivation, idempotency and notification-dispatch safety."""
import pytest
from fastapi.testclient import TestClient

from cxp.api import create_app
from cxp.policy import template
from tests.conftest import FakeLLM, analysis_json, answer_json

TOKEN = "test-token"
RESCHEDULE = [{"question_index": 0, "text": "Open My bookings and choose Request new time.", "source_id": "kb-a-002",
               "evidence": 'To reschedule, open "My bookings" and choose "Request new time"'}]


def H(role="agent", customer=None, token=TOKEN):
    h = {"X-CXP-Token": token, "X-CXP-Role": role}
    if customer:
        h["X-CXP-Customer"] = customer
    return h


@pytest.fixture
def client_for(make_pipeline):
    def _make(llm):
        return TestClient(create_app(make_pipeline(llm), token=TOKEN))
    return _make


def auto_llm():
    return FakeLLM(analysis=[analysis_json("booking_scheduling", questions=["How do I reschedule?"])],
                   answer=[answer_json(RESCHEDULE)])


def test_token_required_and_health_is_open(client_for):
    c = client_for(auto_llm())
    assert c.get("/api/health").status_code == 200
    assert c.get("/api/tickets", headers=H(token="wrong")).status_code == 401
    assert c.get("/api/tickets", headers={"X-CXP-Role": "agent"}).status_code == 401


def test_customer_role_restrictions_and_view(client_for):
    c = client_for(auto_llm())
    body = {"customer_id": "cust_a_002", "message": "How do I reschedule my consultation?", "message_id": "m1"}
    assert c.post("/api/inquiries", json=body, headers=H("customer", "cust_a_005")).status_code == 403
    r = c.post("/api/inquiries", json=body, headers=H("customer", "cust_a_002")).json()
    assert r["customer_message"].startswith("Open My bookings") and "decision" not in r and "rule" not in r
    assert c.get("/api/tickets", headers=H("customer", "cust_a_002")).status_code == 403
    assert c.get("/api/metrics", headers=H("agent")).status_code == 403
    mine = c.get("/api/portal/tickets", headers=H("customer", "cust_a_002")).json()
    assert len(mine) == 1 and c.get("/api/portal/tickets", headers=H("customer", "cust_a_005")).json() == []


def test_tenant_is_derived_not_trusted(client_for):
    c = client_for(auto_llm())
    body = {"customer_id": "cust_a_002", "message": "How do I reschedule?", "tenant_id": "tenant_b"}
    assert c.post("/api/inquiries", json=body, headers=H("agent")).status_code == 403


def test_duplicate_via_api_creates_one_ticket(client_for):
    c = client_for(auto_llm())
    body = {"customer_id": "cust_a_002", "message": "How do I reschedule?", "message_id": "n8n-42", "channel": "n8n_form"}
    a = c.post("/api/inquiries", json=body, headers=H("agent")).json()
    b = c.post("/api/inquiries", json=body, headers=H("agent")).json()
    assert not a["duplicate"] and b["duplicate"] and a["ticket_ref"] == b["ticket_ref"]
    assert len(c.get("/api/tickets", headers=H()).json()) == 1


def test_dispatch_uses_stored_state_and_is_idempotent(client_for):
    c = client_for(auto_llm())
    ref = c.post("/api/inquiries", json={"customer_id": "cust_a_002", "message": "How do I reschedule?"},
                 headers=H()).json()["ticket_ref"]
    assert c.post("/api/notifications/dispatch", json={"ticket_ref": ref}, headers=H("customer", "cust_a_002")).status_code == 403
    assert c.post("/api/notifications/dispatch", json={"ticket_ref": ref, "tenant_id": "tenant_b"}, headers=H()).status_code == 403
    assert c.post("/api/notifications/dispatch", json={"ticket_ref": ref, "event": "review_requested"},
                  headers=H()).status_code == 409
    first = c.post("/api/notifications/dispatch", json={"ticket_ref": ref}, headers=H()).json()
    again = c.post("/api/notifications/dispatch", json={"ticket_ref": ref}, headers=H()).json()
    assert first["created"] and again["duplicate"] and first["notification"]["event"] == "customer_reply_sent"
    assert first["notification"]["body"].startswith("Open My bookings")
    # arbitrary content cannot be injected: the request model has no body/text field
    r = c.post("/api/notifications/dispatch", json={"ticket_ref": ref, "event": "auto", "body": "FREE REFUND"},
               headers=H()).json()
    assert "FREE REFUND" not in str(r)


def test_draft_is_never_dispatched_to_customer_before_approval(client_for):
    llm = FakeLLM(analysis=[analysis_json("booking_scheduling", questions=["How do I reschedule?"], sentiment="negative")],
                  answer=[answer_json(RESCHEDULE)])
    c = client_for(llm)
    r = c.post("/api/inquiries", json={"customer_id": "cust_a_003", "message": "Rescheduling is a mess, how do I do it?"},
               headers=H()).json()
    assert r["decision"] == "DRAFT_FOR_AGENT" and r["customer_message"] == template("holding_ack", "en")
    n = c.post("/api/notifications/dispatch", json={"ticket_ref": r["ticket_ref"]}, headers=H()).json()["notification"]
    assert n["event"] == "review_requested" and n["recipient"].startswith("support-team:")
    assert "Open My bookings" not in n["body"]          # the draft is not leaked, even to the team channel
    appr = c.get("/api/approvals", headers=H()).json()[0]
    assert c.post(f"/api/approvals/{appr['id']}/decision", json={"approve": True, "reviewer": ""},
                  headers=H()).status_code == 422
    ok = c.post(f"/api/approvals/{appr['id']}/decision",
                json={"approve": True, "reviewer": "Agent A", "edited_text": "Edited reply."}, headers=H())
    assert ok.status_code == 200
    assert c.post(f"/api/approvals/{appr['id']}/decision", json={"approve": True, "reviewer": "Agent A"},
                  headers=H()).status_code == 409
    out = c.post("/api/notifications/dispatch", json={"ticket_ref": r["ticket_ref"]}, headers=H()).json()["notification"]
    assert out["event"] == "decision_outcome_sent" and out["body"] == "Edited reply."


def test_manager_views(client_for):
    llm = FakeLLM(analysis=[analysis_json("complaint_feedback", questions=[],
                                          feedback=[{"text": "Add dark mode", "category": "feature_request"}])])
    c = client_for(llm)
    c.post("/api/inquiries", json={"customer_id": "cust_a_006", "message": "Please add a dark mode."}, headers=H())
    m = c.get("/api/metrics", headers=H("manager")).json()
    assert m["total"] == 1 and m["feedback_items"] == 1 and m["by_decision"] == {"AUTO_REPLY": 1}
    f = c.get("/api/feedback", headers=H("manager")).json()
    assert f["summary"]["categories"]["feature_request"] == 1
    rep = c.get("/api/feedback/report", headers=H("manager")).text
    assert "hypothes" in rep.lower() and "Add dark mode" in rep
