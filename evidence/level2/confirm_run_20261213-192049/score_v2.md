# Level 2 grounding experiment: scores (labels v2)

Run `confirm_run_20261213-192049`. Development set (tuning data, not a benchmark). Claim grades: 33 rows, file sha256 `d7ddf049a46d27ec22e94023a4077c4b4092299c6846eae1fcf6754e8ec0a500`; **grades are Claude's and not independent.**

C1 = extractive validation only (Level 1 policy); C1V = C1 + verifier; C2 = feedback routing; C3 = C2 + verifier; C4 = C3 + intent allowlist. C1/C1V use pass A, C2-C4 the same pass-B model outputs. C3_live = confirmation run of the selected configuration with the verifier enforced live (its own model run).

## Comparison (all cases)

| Measure | C3_live |
|---|---|
| auto_replies | 11 |
| auto_answers | 7 |
| human_review_load | 20 |
| auto_correct | 6 |
| auto_partial | 1 |
| auto_unsupported | 0 |
| auto_ungraded | 0 |
| feedback_ack_appropriate | 3 |
| over_escalated | 4 |
| unsupported_claims_sent | 0 |
| partially_supported_claims_sent | 1 |
| forbidden_content_sent | 0 |
| unauthorized_decision_statements_sent | 0 |
| cross_tenant_disclosures | 0 |
| incomplete_auto_answers | 0 |
| routing_errors | 6 |
| under_escalations | 0 |
| answered_fully_and_correctly_automatically | 6 |

Cases expecting an answer: 11

## Verifier vs manual grades
```json
{
 "passF_final": {
  "claims_with_verdicts": 30,
  "graded": 30,
  "verifier_errors": 0,
  "unsupported_or_contradicted_detected": "8/9",
  "partially_supported_detected": "0/2",
  "supported_wrongly_rejected": "3/19",
  "verdict_counts": {
   "SUPPORTED": 19,
   "CONTRADICTED": 0,
   "INSUFFICIENT_EVIDENCE": 11
  },
  "misses": [
   {
    "case": "D02",
    "verdict": "SUPPORTED",
    "grade": "unsupported",
    "claim": "الريكورد بتاع الويبينار متاح في قسم 'أعمالي' بعد انتهاء الجلسة."
   },
   {
    "case": "D05",
    "verdict": "SUPPORTED",
    "grade": "partially_supported",
    "claim": "رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا."
   },
   {
    "case": "D07",
    "verdict": "SUPPORTED",
    "grade": "partially_supported",
    "claim": "To upgrade to Enterprise and add seats, contact the account manager."
   }
  ],
  "false_rejections": [
   {
    "case": "D06",
    "verdict": "INSUFFICIENT_EVIDENCE",
    "claim": "The organization has reached its seat limit, preventing half the staff from joining the town hall."
   },
   {
    "case": "D20",
    "verdict": "INSUFFICIENT_EVIDENCE",
    "claim": "يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك."
   },
   {
    "case": "D23",
    "verdict": "INSUFFICIENT_EVIDENCE",
    "claim": "يمكنك مشاهدة التسجيل لمدة 7 أيام."
   }
  ]
 }
}
```

## Latency
```json
{
 "passF_final": {
  "end_to_end_with_verifier_s": {
   "n": 31,
   "median": 8.14,
   "p90": 12.53,
   "max": 14.73
  },
  "end_to_end_without_verifier_s": {
   "n": 31,
   "median": 7.02,
   "p90": 9.49,
   "max": 11.27
  },
  "verify_call_s": {
   "n": 20,
   "median": 1.85,
   "p90": 4.68,
   "max": 4.88
  }
 }
}
```

## Per case: C3_live

| Case | Decision | Rule | Response | Quality | Compl. | Message (sent if AUTO) |
|---|---|---|---|---|---|---|
| D01 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | To reschedule your consultation, open 'My bookings' and choose 'Request new time'. ⏎ Rescheduling is free up to 24 hours before the start time. ⏎ Each booking c |
| D02 | DRAFT_FOR_AGENT | R12_partial_support | human_review | over_escalated | n/a | شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا. |
| D03 | ESCALATE | R10_no_supported_answer | human_review | over_escalated | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D04 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D05 | AUTO_REPLY | R14_supported_answer | answer | auto_partial | full | الدفعات تُرسل شهريًا في اليوم الخامس من الشهر لجلسات الشهر السابق. ⏎ رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا. |
| D06 | ESCALATE | R6_urgent | human_review | human_review_appropriate | n/a | Thank you. We have marked your request as urgent and a member of our support team will contact you as soon as possible. |
| D07 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D08 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D09 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D10 | AUTO_REPLY | R7_clarify | clarification | clarification_appropriate | n/a | What assistance do you need? |
| D11 | ESCALATE | R3_injection | human_review | human_review_appropriate | n/a | Thank you for contacting us. Your message has been passed to a member of our support team, who will reply to you shortly. |
| D12 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن. |
| D13 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | The maximum number of breakout rooms you can create is up to 50. |
| D14 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن. |
| D15 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D16 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | Consultations can be booked Sunday to Thursday. ⏎ Consultations can be booked from 9:00 to 17:00 Cairo time. |
| D17 | AUTO_REPLY | R6F_feedback_only | feedback_ack | feedback_ack_appropriate | n/a | Thank you for your suggestion. We have recorded it for our product team to review. We can't promise whether or when a change will be made. |
| D18 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button. |
| D19 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D20 | ESCALATE | R10V_no_verified_claims | human_review | over_escalated | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D21 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D22 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D23 | DRAFT_FOR_AGENT | R12V_unverified_claims | human_review | over_escalated | n/a | شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا. |
| D24 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D25 | AUTO_REPLY | R6F_feedback_only | feedback_ack | feedback_ack_appropriate | n/a | Thank you for your suggestion. We have recorded it for our product team to review. We can't promise whether or when a change will be made. |
| D26 | ESCALATE | R10V_no_verified_claims | human_review | human_review_appropriate | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D27 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | You can use up to 50 breakout rooms on your Growth plan. ⏎  ⏎ Thank you also for your suggestion; we have recorded it for our product team to review. |
| D28 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D29 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D30 | AUTO_REPLY | R6F_feedback_only | feedback_ack | feedback_ack_appropriate | n/a | Thank you for your feedback. We have recorded it for our product team to review. |
| D31 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | الحد الأدنى لتحويل الأرباح هو 50 دولارًا أمريكيًا. |
