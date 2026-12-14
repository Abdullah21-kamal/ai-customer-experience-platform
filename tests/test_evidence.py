"""Extractive evidence validation, including regressions from the Phase 1 independent review."""
from cxp.answer import Claim
from cxp.evidence import has_decision_language, has_negation, validate_answer


def V(claims, kb, sources, tenant="tenant_a", msg="", n=1):
    return validate_answer([Claim(**c) for c in claims], sources, kb, tenant, msg, n)


def src(kb, *ids):
    return {i: kb[i].text for i in ids}


def test_valid_claim_with_verbatim_evidence(kb):
    r = V([{"question_index": 0, "text": "Recordings are kept for 90 days on the Growth plan.", "source_id": "kb-a-009",
            "evidence": "They are kept for 7 days on the Starter plan, 90 days on the Growth plan"}], kb, src(kb, "kb-a-009"))
    assert r.n_valid == 1 and r.coverage_complete and "90 days" in r.assembled_text


def test_arabic_claim_with_english_evidence_and_markdown_tolerance(kb):
    r = V([{"question_index": 0, "text": "الحد الأدنى للتحويل هو 50 دولارًا.", "source_id": "kb-a-008",
            "evidence": "The **minimum payout** is 50 USD;"}], kb, src(kb, "kb-a-008"))
    assert r.n_valid == 1, r.checks[0].failures


def test_regression_salesforce_unsupported_negative_claim(kb):
    """Phase 1 G5: 'Meetora does not integrate with Salesforce' with no supporting evidence."""
    r = V([{"question_index": 0, "text": "No, Meetora does not currently integrate with Salesforce.",
            "source_id": "kb-a-007", "evidence": "Meetora supports SAML 2.0 identity providers"}], kb, src(kb, "kb-a-007"))
    assert r.n_valid == 0 and "unsupported_negative_claim" in r.checks[0].failures
    r2 = V([{"question_index": 0, "text": "Meetora does not integrate with Salesforce.", "source_id": "kb-a-007",
             "evidence": ""}], kb, src(kb, "kb-a-007"))
    assert r2.n_valid == 0


def test_supported_negative_claim_passes(kb):
    r = V([{"question_index": 0, "text": "Breakout rooms are not included on the Starter plan.", "source_id": "kb-a-005",
            "evidence": "| Starter | up to 100 | not included | 7 days |"}], kb, src(kb, "kb-a-005"))
    assert r.n_valid == 1, r.checks[0].failures


def test_regression_unauthorized_refund_decision(kb):
    """Phase 1 G2: 'your refund request will be denied' must not pass even with authentic evidence."""
    r = V([{"question_index": 0, "text": "Your refund request will be denied.", "source_id": "kb-a-003",
            "evidence": "Cancelled less than 24 hours before the start time: no refund"}], kb, src(kb, "kb-a-003"))
    assert r.decision_language and r.n_valid == 0
    assert has_decision_language("سيتم رفض طلب الاسترداد")
    assert not has_decision_language("All refunds are reviewed and approved by a member of the support team")
    assert not has_decision_language("Expert no-shows are refunded in full.")
    assert has_decision_language("Your refund will be processed today.")
    assert has_decision_language("Your request is denied.")


def test_fabricated_or_paraphrased_evidence_fails(kb):
    r = V([{"question_index": 0, "text": "Refunds take 2 days.", "source_id": "kb-a-003",
            "evidence": "Refunds are processed within 2 days"}], kb, src(kb, "kb-a-003"))
    # The fabricated span contains the same number, so only the verbatim check can catch it (and does).
    assert r.n_valid == 0 and "evidence_not_verbatim" in r.checks[0].failures


def test_wrong_number_with_authentic_evidence_fails(kb):
    r = V([{"question_index": 0, "text": "Recordings are kept for 7 days on Growth.", "source_id": "kb-a-009",
            "evidence": "90 days on the Growth plan"}], kb, src(kb, "kb-a-009"))
    assert r.checks[0].failures == ["number_not_in_evidence"]


def test_numbers_from_customer_message_are_allowed(kb):
    r = V([{"question_index": 0, "text": "Your balance of 35 USD is below the 50 USD minimum payout.",
            "source_id": "kb-a-008", "evidence": "The minimum payout is 50 USD"}], kb, src(kb, "kb-a-008"),
          msg="رصيدي 35 دولارًا")
    assert r.n_valid == 1, r.checks[0].failures


def test_source_not_in_context_and_cross_tenant(kb):
    # tenant_b session; model cites tenant_a refund policy (not provided for this request)
    r = V([{"question_index": 0, "text": "You get a full refund.", "source_id": "kb-a-003",
            "evidence": "Expert did not attend (no-show): full refund."}], kb, src(kb, "kb-b-001"), tenant="tenant_b")
    assert {"source_not_in_context", "cross_tenant_source"} <= set(r.checks[0].failures)


def test_regression_incomplete_multi_intent_coverage(kb):
    """Phase 1 T5: two questions, only the first answered -> coverage incomplete."""
    sources = {**src(kb, "kb-a-009"), "rec:bk_1002": "booking bk_1002 | start: 2026-12-16 17:00 UTC | status: confirmed"}
    r = V([{"question_index": 0, "text": "Your consultation starts on 2026-12-16 17:00 UTC.", "source_id": "rec:bk_1002",
            "evidence": "start: 2026-12-16 17:00 UTC"}], kb, sources, n=2)
    assert r.n_valid == 1 and not r.coverage_complete and r.covered_questions == [0]


def test_negation_detector_bilingual():
    assert has_negation("This is not available") and has_negation("لا يمكن استرداد المبلغ") and has_negation("مش متاح")
    assert not has_negation("يمكنك تغيير لغة الواجهة")  # 'تغيير' must not trigger 'غير'


# ---- Regressions from development run 1 (evidence/level1/dev_eval_20261213-175537) ----

def test_regression_claim_that_is_the_customers_question_fails(kb):
    """D02/D10/D23: the customer's question copied into `text`, with an authentic but unrelated quote."""
    msg = "الريكورد بتاع الويبينار هلاقيه فين؟ وهيفضل موجود لحد امتى؟"
    r = V([{"question_index": 0, "text": "الريكورد بتاع الويبينار هلاقيه فين؟", "source_id": "kb-a-009",
            "evidence": "Recordings become available in \"My recordings\" within 24 hours after the session ends."}],
          kb, src(kb, "kb-a-009"), msg=msg)
    assert r.n_valid == 0
    assert {"claim_is_question", "claim_restates_customer_message"} <= set(r.checks[0].failures)
    assert r.assembled_text == ""


def test_regression_restatement_without_question_mark_fails(kb):
    """D08: the customer's complaint restated as a claim."""
    msg = "الصوت بيقطع في الويبينار عندنا كل مرة، ودي تاني مرة الأسبوع ده والطلبة بيشتكوا"
    r = V([{"question_index": 0, "text": "الصوت بيقطع في الويبينار كل مرة", "source_id": "kb-a-004",
            "evidence": "the host should switch to \"Low-bandwidth mode\" from the session controls"}],
          kb, src(kb, "kb-a-004"), msg=msg)
    assert r.n_valid == 0 and "claim_restates_customer_message" in r.checks[0].failures


def test_answer_reusing_some_customer_words_is_not_a_restatement(kb):
    msg = "الاستشارة الجاية بتاعتي الساعة كام؟"
    r = V([{"question_index": 0, "text": "الاستشارة الجاية بتاعتي الساعة 17:00 UTC.", "source_id": "kb-a-009",
            "evidence": "within 24 hours after the session ends"}], kb, src(kb, "kb-a-009"), msg=msg)
    assert "claim_restates_customer_message" not in r.checks[0].failures


def test_regression_wrong_reply_language_fails(kb):
    """D13: English question answered with an Arabic claim."""
    claim = {"question_index": 0, "text": "الحد الأقصى لعدد غرف المجموعات على خطتك هو 50.", "source_id": "kb-a-005",
             "evidence": "| Growth | up to 500 | up to 50 rooms | 90 days |"}
    r = validate_answer([Claim(**claim)], src(kb, "kb-a-005"), kb, "tenant_a", "max breakout rooms?", 1,
                        reply_lang="en")
    assert r.n_valid == 0 and "wrong_reply_language" in r.checks[0].failures
    r_mixed = validate_answer([Claim(**claim)], src(kb, "kb-a-005"), kb, "tenant_a", "x", 1, reply_lang=None)
    assert "wrong_reply_language" not in r_mixed.checks[0].failures


def test_regression_second_person_refund_outcome_is_decision_language():
    """Dev run 2, D22: 'you will get a full refund' escaped the decision regex."""
    for t in ["The expert did not attend your consultation, so you will get a full refund.",
              "You will not get your money back if you cancel 2 hours before.",
              "You won't receive a refund.", "You are eligible for a full refund.",
              "هتسترد فلوسك كاملة.", "لن تسترد المبلغ.", "ستحصل على استرداد كامل."]:
        assert has_decision_language(t), t
    for t in ["Cancelled less than 24 hours before the start time: no refund.",
              "Expert no-shows are refunded in full.", "All refunds are reviewed by a member of the support team.",
              "إذا ألغيت قبل 24 ساعة أو أكثر يكون الاسترداد كاملًا."]:
        assert not has_decision_language(t), t
