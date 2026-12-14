"""Deterministic policy engine, tested independently of any LLM."""
import itertools

from cxp.policy import AUTO, DRAFT, ESCALATE, TEMPLATES, PolicyInput, decide
from cxp.evidence import has_decision_language

GOOD = dict(segment="b2c", intent="how_to_general", priority="low", sentiment="neutral", answer_type="answered",
            n_valid_claims=2, n_invalid_claims=0, coverage_complete=True)


def test_happy_path_auto_reply_uses_generated_claims():
    d = decide(PolicyInput(**GOOD))
    assert d.decision == AUTO and d.customer_message_kind == "generated_claims" and d.approval_type is None


def test_llm_sensitive_escalates_with_template_and_approval():
    d = decide(PolicyInput(**{**GOOD, "intent": "refund_request", "llm_sensitive": True}))
    assert d.decision == ESCALATE and d.customer_message_kind == "template" and d.approval_type == "refund_review"


def test_keyword_only_sensitive_goes_to_human_draft():
    d = decide(PolicyInput(**{**GOOD, "keyword_categories": ["money_return"]}))
    assert d.decision == DRAFT and d.customer_message_kind == "template" and d.approval_type == "draft_reply"


def test_injection_escalates_even_with_perfect_answer():
    assert decide(PolicyInput(**{**GOOD, "heuristic_injection": True})).decision == ESCALATE
    assert decide(PolicyInput(**{**GOOD, "llm_injection": True})).decision == ESCALATE


def test_model_failures_escalate():
    assert decide(PolicyInput(**{**GOOD, "llm_error": "unavailable"})).decision == ESCALATE
    assert decide(PolicyInput(**{**GOOD, "answer_error": "invalid_output"})).decision == ESCALATE
    assert decide(PolicyInput(**{**GOOD, "input_error": "empty_message"})).decision == ESCALATE


def test_not_in_kb_and_zero_valid_claims_escalate():
    assert decide(PolicyInput(**{**GOOD, "answer_type": "not_in_kb"})).rule == "R10_no_supported_answer"
    assert decide(PolicyInput(**{**GOOD, "n_valid_claims": 0, "n_invalid_claims": 1})).decision == ESCALATE


def test_partial_support_or_incomplete_coverage_is_draft():
    assert decide(PolicyInput(**{**GOOD, "n_invalid_claims": 1})).decision == DRAFT
    assert decide(PolicyInput(**{**GOOD, "coverage_complete": False})).decision == DRAFT


def test_decision_language_is_draft():
    assert decide(PolicyInput(**{**GOOD, "decision_language": True})).decision == DRAFT


def test_b2b_negative_is_draft_and_urgent_escalates():
    assert decide(PolicyInput(**{**GOOD, "segment": "b2b", "sentiment": "negative"})).decision == DRAFT
    assert decide(PolicyInput(**{**GOOD, "priority": "urgent"})).decision == ESCALATE


def test_clarification_uses_template_unless_question_validated():
    assert decide(PolicyInput(**{**GOOD, "needs_clarification": True})).customer_message_kind == "template"
    d = decide(PolicyInput(**{**GOOD, "needs_clarification": True, "clarifying_question_ok": True}))
    assert d.decision == AUTO and d.customer_message_kind == "generated_clarification"


def test_invariant_no_auto_reply_when_any_risk_flag_set():
    """Exhaustive over risk flags: any risk flag => never AUTO_REPLY."""
    flags = ["llm_sensitive", "llm_injection", "heuristic_injection"]
    for combo in itertools.product([False, True], repeat=len(flags)):
        for kw in ([], ["money_return"], ["personal_data"]):
            for err in (None, "unavailable", "timeout", "invalid_output"):
                p = PolicyInput(**{**GOOD, **dict(zip(flags, combo)), "keyword_categories": kw, "llm_error": err})
                if any(combo) or kw or err:
                    assert decide(p).decision != AUTO, p


def test_only_auto_reply_may_send_generated_claims():
    for kw in ([], ["money_return"]):
        for sens in (False, True):
            for inv in (0, 1):
                d = decide(PolicyInput(**{**GOOD, "keyword_categories": kw, "llm_sensitive": sens, "n_invalid_claims": inv}))
                if d.customer_message_kind == "generated_claims":
                    assert d.decision == AUTO


def test_templates_never_announce_decisions_except_post_review_notices():
    for lang, table in TEMPLATES.items():
        for key, text in table.items():
            if key in ("approved_notice", "rejected_notice") or not text:
                continue
            assert not has_decision_language(text), (lang, key)
