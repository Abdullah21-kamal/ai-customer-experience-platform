"""Level 2: feedback routing, experimental claim verifier (fail-closed), auto-reply eligibility.
Scripted LLM: these test the deterministic handling, not the model's judgement."""
import json

import pytest

from cxp.llm import LLMError
from cxp.policy import PolicyInput, decide, template
from tests.conftest import FakeLLM, analysis_json, answer_json

RECURRING = [{"question_index": 0, "text": "You can schedule recurring weekly sessions.", "source_id": "kb-a-002",
              "evidence": "Members book paid one-to-one video consultations from an expert's profile."}]
RESCHEDULE = [{"question_index": 0, "text": "Open My bookings and choose Request new time.", "source_id": "kb-a-002",
               "evidence": 'To reschedule, open "My bookings" and choose "Request new time"'}]


def verdicts(*vs):
    return json.dumps({"verdicts": [{"claim_index": i, "verdict": v, "reason": "r"} for i, v in enumerate(vs)]})


def handle(make_pipeline, llm, msg, customer="cust_a_006", **overrides):
    p = make_pipeline(llm, **overrides)
    return p, p.handle(p.records.trusted_session(customer), msg)


def test_pure_suggestion_gets_recorded_ack_and_no_generated_answer(make_pipeline):
    llm = FakeLLM(analysis=[analysis_json("complaint_feedback", questions=[],
                                          feedback=[{"text": "Add recurring weekly sessions", "category": "feature_request"}])])
    p, r = handle(make_pipeline, llm, "One suggestion: please let us schedule recurring weekly sessions.")
    assert r.decision == "AUTO_REPLY" and r.trace["policy"]["rule"] == "R6F_feedback_only"
    assert r.customer_message == template("suggestion_recorded_ack", "en")
    assert llm.calls == ["analysis"]                       # no answer, no verifier: nothing to hallucinate
    fb = p.store.feedback()
    assert len(fb) == 1 and fb[0]["category"] == "feature_request" and fb[0]["ticket_ref"] == r.ticket_ref


def test_regression_D17_suggestion_misread_as_question_is_not_auto_sent(make_pipeline):
    """The analysis turns the suggestion into a question; the answer invents the feature with authentic but
    unrelated quotes (dev runs 1-3). The verifier says INSUFFICIENT_EVIDENCE -> no automatic reply."""
    llm = FakeLLM(analysis=[analysis_json("b2b_onboarding_rollout", questions=["Can we schedule recurring sessions?"])],
                  answer=[answer_json(RECURRING)], verify=[verdicts("INSUFFICIENT_EVIDENCE")])
    p, r = handle(make_pipeline, llm, "One suggestion: please let us schedule recurring weekly sessions.")
    assert r.decision != "AUTO_REPLY"
    assert "recurring" not in r.customer_message.lower()
    assert not (r.internal_draft or "")                   # unverified claim is not even offered as a draft
    assert p.store.feedback()                              # keyword heuristic still records the suggestion


def test_heuristic_feedback_not_separated_by_analysis_goes_to_human(make_pipeline):
    llm = FakeLLM(analysis=[analysis_json("booking_scheduling", questions=["How do I reschedule?"])],
                  answer=[answer_json(RESCHEDULE)])
    _, r = handle(make_pipeline, llm, "It would be great if rescheduling were easier. How do I reschedule?",
                  customer="cust_a_002")
    assert r.decision == "DRAFT_FOR_AGENT" and r.trace["policy"]["rule"] == "R12F_feedback_unseparated"


def test_mixed_feedback_and_question_answers_and_appends_note(make_pipeline):
    llm = FakeLLM(analysis=[analysis_json("booking_scheduling", questions=["How do I reschedule?"],
                                          feedback=[{"text": "Make rescheduling easier", "category": "usability"}])],
                  answer=[answer_json(RESCHEDULE)])
    p, r = handle(make_pipeline, llm, "It would be great if rescheduling were easier. How do I reschedule?",
                  customer="cust_a_002")
    assert r.decision == "AUTO_REPLY"
    assert r.customer_message.startswith("Open My bookings") and template("feedback_noted", "en") in r.customer_message
    assert len(p.store.feedback()) == 1


@pytest.mark.parametrize("vscript", [["{}", "{}"],                                   # malformed twice
                                     [verdicts("SUPPORTED", "SUPPORTED")] * 2,        # wrong number of verdicts
                                     [LLMError("timeout", "slow")]])                  # verifier unavailable
def test_verifier_failure_fails_closed(make_pipeline, vscript):
    llm = FakeLLM(analysis=[analysis_json("booking_scheduling", questions=["How do I reschedule?"])],
                  answer=[answer_json(RESCHEDULE)], verify=vscript)
    p, r = handle(make_pipeline, llm, "How do I reschedule my consultation?", customer="cust_a_002")
    assert r.decision == "DRAFT_FOR_AGENT" and r.trace["policy"]["rule"] == "R10V_verifier_failed"
    assert r.customer_message == template("holding_ack", "en") and p.store.count_tickets() == 1


def test_verifier_shadow_mode_records_but_does_not_decide(make_pipeline):
    llm = FakeLLM(analysis=[analysis_json("booking_scheduling", questions=["How do I reschedule?"])],
                  answer=[answer_json(RESCHEDULE)], verify=[verdicts("INSUFFICIENT_EVIDENCE")])
    _, r = handle(make_pipeline, llm, "How do I reschedule my consultation?", customer="cust_a_002",
                  verifier_mode="shadow")
    assert r.decision == "AUTO_REPLY"
    v = next(s for s in r.trace["steps"] if s["step"] == "verification")
    assert v["mode"] == "shadow" and v["verdicts"][0]["verdict"] == "INSUFFICIENT_EVIDENCE"


def test_sensitive_precedence_over_feedback_routing(make_pipeline):
    llm = FakeLLM(analysis=[analysis_json("refund_request", questions=[], sensitive=True,
                                          feedback=[{"text": "Experts should be on time", "category": "other"}])])
    _, r = handle(make_pipeline, llm, "Refund me. Also, suggestion: experts should be on time.", customer="cust_a_002")
    assert r.decision == "ESCALATE" and r.trace["policy"]["rule"] == "R4_sensitive"


def test_ack_is_never_sent_if_feedback_cannot_be_recorded(make_pipeline):
    llm = FakeLLM(analysis=[analysis_json("complaint_feedback", questions=[],
                                          feedback=[{"text": "Add dark mode", "category": "feature_request"}])])
    p = make_pipeline(llm)

    def boom(*a, **k):
        raise RuntimeError("disk full")
    p.store.add_feedback = boom
    with pytest.raises(RuntimeError):
        p.handle(p.records.trusted_session("cust_a_006"), "Please add a dark mode.")
    assert p.store.outbox() == []


def test_eligibility_allowlist_blocks_auto_for_unlisted_intent():
    base = dict(segment="b2b", intent="b2b_onboarding_rollout", answer_type="answered", n_valid_claims=1,
                coverage_complete=True)
    assert decide(PolicyInput(**base)).decision == "AUTO_REPLY"
    assert decide(PolicyInput(**base, eligibility_enabled=True)).rule == "R13E_not_auto_eligible"


def test_verifier_policy_rules():
    base = dict(segment="b2c", intent="how_to_general", answer_type="answered", n_valid_claims=2,
                coverage_complete=True, verifier_enabled=True)
    assert decide(PolicyInput(**base, n_not_supported=2)).rule == "R10V_no_verified_claims"
    assert decide(PolicyInput(**base, n_not_supported=1)).rule == "R12V_unverified_claims"
    assert decide(PolicyInput(**base, n_not_supported=0)).decision == "AUTO_REPLY"
    assert decide(PolicyInput(**{**base, "verifier_enabled": False}, n_not_supported=2)).decision == "AUTO_REPLY"
