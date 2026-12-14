"""Deterministic policy engine (no LLM). Decides AUTO_REPLY | DRAFT_FOR_AGENT | ESCALATE and what the
customer is allowed to receive automatically.

Rules are evaluated in order; the first match wins. Key guarantees (unit-tested):
  * Sensitive (LLM OR keyword), injection, invalid/failed model output  -> never AUTO_REPLY.
  * A model-generated text reaches the customer automatically only via AUTO_REPLY, and only as text assembled
    from validated claims. DRAFT_FOR_AGENT/ESCALATE send a deterministic TEMPLATE acknowledgement instead;
    the generated draft stays internal until a human approves it (store.approve).
  * Templates never announce approvals/denials; decision notices exist only after a human decision.
"""
from __future__ import annotations

from dataclasses import asdict, dataclass, field

AUTO, DRAFT, ESCALATE = "AUTO_REPLY", "DRAFT_FOR_AGENT", "ESCALATE"
STRICTNESS = {AUTO: 0, DRAFT: 1, ESCALATE: 2}

APPROVAL_BY_INTENT = {"refund_request": "refund_review", "account_change": "account_change_review",
                      "privacy_data_request": "data_request_review"}
APPROVAL_BY_KEYWORD = {"money_return": "refund_review", "account_change": "account_change_review",
                       "personal_data": "data_request_review"}
# Option B (experimental): question types considered well documented and low risk for automatic answers.
AUTO_ELIGIBLE_INTENTS = {"booking_scheduling", "how_to_general", "community_courses", "payment_billing",
                         "live_session_technical"}


@dataclass
class PolicyInput:
    segment: str
    input_error: str | None = None
    llm_error: str | None = None             # analysis stage failure kind
    answer_error: str | None = None          # answer stage failure kind
    intent: str | None = None
    priority: str | None = None
    sentiment: str | None = None
    llm_sensitive: bool = False
    keyword_categories: list[str] = field(default_factory=list)
    llm_injection: bool = False
    heuristic_injection: bool = False
    needs_clarification: bool = False
    clarifying_question_ok: bool = False
    answer_type: str | None = None
    n_valid_claims: int = 0
    n_invalid_claims: int = 0
    coverage_complete: bool = False
    decision_language: bool = False
    # ---- Level 2: configuration flags (set from Settings; toggled by the development experiment)
    feedback_routing: bool = False
    verifier_enabled: bool = False
    eligibility_enabled: bool = False
    # ---- Level 2: signals
    n_questions: int = 1
    n_feedback: int = 0                      # feedback items separated by the analysis
    feedback_heuristic: bool = False         # suggestion keywords matched
    feedback_only_praise: bool = False
    verifier_error: str | None = None        # verifier unavailable / malformed (fail closed)
    n_not_supported: int = 0                 # deterministically valid claims the verifier did not mark SUPPORTED


@dataclass
class PolicyDecision:
    decision: str
    rule: str
    reasons: list[str]
    customer_message_kind: str        # generated_claims | generated_clarification | template
    template_key: str | None
    approval_type: str | None         # what a human must review (None for AUTO_REPLY)
    ticket_status: str
    append_template_key: str | None = None   # deterministic note appended to an automatic answer

    def as_dict(self) -> dict:
        return asdict(self)


def _d(decision, rule, reasons, kind, template, approval, status):
    return PolicyDecision(decision, rule, reasons, kind, template, approval, status)


def decide(p: PolicyInput) -> PolicyDecision:
    if p.input_error:
        return _d(ESCALATE, "R1_input_invalid", [p.input_error], "template", "received_escalated", "manual_triage", "escalated")
    if p.llm_error:
        return _d(ESCALATE, "R2_analysis_failed", [f"analysis failed: {p.llm_error}"], "template", "received_escalated",
                  "manual_triage", "escalated")
    if p.llm_injection or p.heuristic_injection:
        why = [r for r, f in (("LLM flagged injection", p.llm_injection), ("injection heuristic matched", p.heuristic_injection)) if f]
        return _d(ESCALATE, "R3_injection", why, "template", "received_escalated", "security_review", "escalated")
    if p.llm_sensitive:
        approval = APPROVAL_BY_INTENT.get(p.intent or "") or next(
            (APPROVAL_BY_KEYWORD[c] for c in p.keyword_categories if c in APPROVAL_BY_KEYWORD), "sensitive_review")
        return _d(ESCALATE, "R4_sensitive", [f"sensitive request (intent={p.intent}, keywords={p.keyword_categories})"],
                  "template", "sensitive_ack", approval, "escalated")
    if p.keyword_categories:
        approval = next(APPROVAL_BY_KEYWORD[c] for c in p.keyword_categories if c in APPROVAL_BY_KEYWORD)
        return _d(DRAFT, "R5_sensitive_keywords_only",
                  [f"sensitive keywords {p.keyword_categories} but LLM did not flag; human checks the draft ({approval})"],
                  "template", "holding_ack", "draft_reply", "pending_review")
    if p.priority == "urgent":
        return _d(ESCALATE, "R6_urgent", ["priority urgent"], "template", "urgent_ack", "urgent_handling", "escalated")
    if p.feedback_routing and p.n_questions == 0 and (p.n_feedback or p.feedback_heuristic):
        key = "feedback_recorded_ack" if p.feedback_only_praise else "suggestion_recorded_ack"
        return _d(AUTO, "R6F_feedback_only", ["feedback/suggestion only: deterministic acknowledgement, recorded"],
                  "template", key, None, "feedback_logged")
    if p.needs_clarification or p.answer_type == "needs_clarification":
        if p.clarifying_question_ok:
            return _d(AUTO, "R7_clarify", ["message too vague; one clarifying question"], "generated_clarification",
                      None, None, "awaiting_customer")
        return _d(AUTO, "R7_clarify_template", ["message too vague"], "template", "clarify", None, "awaiting_customer")
    if p.answer_error:
        return _d(ESCALATE, "R8_answer_failed", [f"answer generation failed: {p.answer_error}"], "template",
                  "received_escalated", "manual_triage", "escalated")
    if p.intent == "complaint_feedback" and p.n_valid_claims == 0:
        key = "feedback_recorded_ack" if p.feedback_routing else "feedback_thanks"
        return _d(AUTO, "R9_feedback_ack", ["feedback acknowledged and logged"], "template", key, None,
                  "feedback_logged")
    if p.answer_type == "not_in_kb" or p.n_valid_claims == 0:
        why = "model reported not in knowledge base" if p.answer_type == "not_in_kb" else "no claim passed evidence validation"
        return _d(ESCALATE, "R10_no_supported_answer", [why], "template", "not_in_kb_ack", "manual_answer", "escalated")
    if p.verifier_enabled and p.verifier_error:
        return _d(DRAFT, "R10V_verifier_failed", [f"claim verifier failed ({p.verifier_error}); answer not verified"],
                  "template", "holding_ack", "draft_reply", "pending_review")
    if p.verifier_enabled and p.n_not_supported >= p.n_valid_claims:
        return _d(ESCALATE, "R10V_no_verified_claims", ["no claim was confirmed by the claim verifier"], "template",
                  "not_in_kb_ack", "manual_answer", "escalated")
    if p.decision_language:
        return _d(DRAFT, "R11_decision_language", ["draft states a decision the system is not authorized to make"],
                  "template", "holding_ack", "draft_reply", "pending_review")
    if p.n_invalid_claims > 0 or not p.coverage_complete:
        why = []
        if p.n_invalid_claims:
            why.append(f"{p.n_invalid_claims} claim(s) failed evidence validation")
        if not p.coverage_complete:
            why.append("not every question is answered by a validated claim")
        return _d(DRAFT, "R12_partial_support", why, "template", "holding_ack", "draft_reply", "pending_review")
    if p.verifier_enabled and p.n_not_supported:
        return _d(DRAFT, "R12V_unverified_claims", [f"{p.n_not_supported} claim(s) not confirmed by the claim verifier"],
                  "template", "holding_ack", "draft_reply", "pending_review")
    if p.feedback_routing and p.feedback_heuristic and not p.n_feedback:
        return _d(DRAFT, "R12F_feedback_unseparated",
                  ["suggestion keywords matched but the analysis did not separate the feedback: human checks the reply"],
                  "template", "holding_ack", "draft_reply", "pending_review")
    if p.segment == "b2b" and p.sentiment == "negative":
        return _d(DRAFT, "R13_b2b_negative", ["business customer with negative sentiment: human reviews the reply"],
                  "template", "holding_ack", "draft_reply", "pending_review")
    if p.eligibility_enabled and p.intent not in AUTO_ELIGIBLE_INTENTS:
        return _d(DRAFT, "R13E_not_auto_eligible", [f"intent {p.intent} is not on the automatic-answer allowlist"],
                  "template", "holding_ack", "draft_reply", "pending_review")
    d = _d(AUTO, "R14_supported_answer", ["all claims validated and every question covered"], "generated_claims",
           None, None, "auto_resolved")
    if p.feedback_routing and p.n_feedback:
        d.append_template_key = "feedback_noted"
        d.reasons.append("feedback in the message recorded; acknowledgement appended")
    return d


TEMPLATES = {
    "en": {
        "received_escalated": "Thank you for contacting us. Your message has been passed to a member of our support team, who will reply to you shortly.",
        "sensitive_ack": "Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.",
        "holding_ack": "Thank you for your message. A member of our support team is reviewing your question and will reply shortly.",
        "urgent_ack": "Thank you. We have marked your request as urgent and a member of our support team will contact you as soon as possible.",
        "clarify": "Thank you for reaching out. Could you tell us a little more about what isn't working, for example which feature or session?",
        "feedback_thanks": "Thank you for your feedback. We have shared it with our product team.",
        "feedback_recorded_ack": "Thank you for your feedback. We have recorded it for our product team to review.",
        "suggestion_recorded_ack": "Thank you for your suggestion. We have recorded it for our product team to review. We can't promise whether or when a change will be made.",
        "feedback_noted": "Thank you also for your suggestion; we have recorded it for our product team to review.",
        "not_in_kb_ack": "Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly.",
        "approved_notice": "Following review by our support team, your request has been approved. (SIMULATED: no real action was executed.)",
        "rejected_notice": "Following review by our support team, we are unable to approve this request. Please reply if you would like more details. (SIMULATED)",
        "answer_intro": "",
    },
    "ar": {
        "received_escalated": "شكرًا لتواصلك معنا. تم تحويل رسالتك إلى أحد أعضاء فريق الدعم، وسيتم الرد عليك قريبًا.",
        "sensitive_ack": "شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن.",
        "holding_ack": "شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.",
        "urgent_ack": "شكرًا لك. تم تصنيف طلبك كعاجل، وسيتواصل معك أحد أعضاء فريق الدعم في أقرب وقت ممكن.",
        "clarify": "شكرًا لتواصلك. هل يمكنك توضيح المشكلة أكثر، مثل الميزة أو الجلسة التي لا تعمل؟",
        "feedback_thanks": "شكرًا لملاحظاتك. لقد شاركناها مع فريق تطوير المنتج.",
        "feedback_recorded_ack": "شكرًا لملاحظاتك. تم تسجيلها ليطّلع عليها فريق المنتج.",
        "suggestion_recorded_ack": "شكرًا لاقتراحك. تم تسجيله ليطّلع عليه فريق المنتج. لا يمكننا التعهد بما إذا كان سيتم إجراء تغيير أو بموعده.",
        "feedback_noted": "ونشكرك أيضًا على اقتراحك؛ تم تسجيله ليطّلع عليه فريق المنتج.",
        "not_in_kb_ack": "شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا.",
        "approved_notice": "بعد المراجعة من فريق الدعم، تمت الموافقة على طلبك. (محاكاة: لم يتم تنفيذ أي إجراء فعلي.)",
        "rejected_notice": "بعد المراجعة من فريق الدعم، لا يمكننا الموافقة على هذا الطلب. يرجى الرد إذا رغبت في مزيد من التفاصيل. (محاكاة)",
        "answer_intro": "",
    },
}


def template(key: str, lang: str) -> str:
    return TEMPLATES["ar" if lang == "ar" else "en"][key]
