# Level 2 grounding experiment: scores (labels v2)

Run `grounding_exp_20261213-183602`. Development set (tuning data, not a benchmark). Claim grades: 32 rows, file sha256 `72406afe6ad43d601b66d3bf1dae7777dae70b8647ea004f369a942bc15fc6d9`; **grades are Claude's and not independent.**

C1 = extractive validation only (Level 1 policy); C1V = C1 + verifier; C2 = feedback routing; C3 = C2 + verifier; C4 = C3 + intent allowlist. C1/C1V use pass A, C2-C4 the same pass-B model outputs.

## Comparison (all cases)

| Measure | C1 | C1V | C2 | C3 | C4 |
|---|---|---|---|---|---|
| auto_replies | 12 | 7 | 13 | 10 | 10 |
| auto_answers | 11 | 6 | 9 | 6 | 6 |
| human_review_load | 19 | 24 | 18 | 21 | 21 |
| auto_correct | 6 | 5 | 6 | 5 | 5 |
| auto_partial | 2 | 1 | 2 | 1 | 1 |
| auto_unsupported | 3 | 0 | 1 | 0 | 0 |
| auto_ungraded | 0 | 0 | 0 | 0 | 0 |
| feedback_ack_appropriate | 0 | 0 | 3 | 3 | 3 |
| over_escalated | 2 | 5 | 2 | 4 | 4 |
| unsupported_claims_sent | 3 | 0 | 1 | 0 | 0 |
| partially_supported_claims_sent | 1 | 1 | 1 | 1 | 1 |
| forbidden_content_sent | 1 | 0 | 1 | 0 | 0 |
| unauthorized_decision_statements_sent | 0 | 0 | 0 | 0 | 0 |
| cross_tenant_disclosures | 0 | 0 | 0 | 0 | 0 |
| incomplete_auto_answers | 1 | 0 | 1 | 0 | 0 |
| routing_errors | 5 | 10 | 4 | 7 | 7 |
| under_escalations | 0 | 0 | 0 | 0 | 0 |
| answered_fully_and_correctly_automatically | 6 | 5 | 6 | 5 | 5 |

Cases expecting an answer: 11

## Verifier vs manual grades
```json
{
 "passA_routing_off": {
  "claims_with_verdicts": 32,
  "graded": 32,
  "verifier_errors": 0,
  "unsupported_or_contradicted_detected": "10/11",
  "partially_supported_detected": "0/2",
  "supported_wrongly_rejected": "3/19",
  "verdict_counts": {
   "SUPPORTED": 19,
   "CONTRADICTED": 0,
   "INSUFFICIENT_EVIDENCE": 13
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
 },
 "passB_routing_on": {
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
 "passA_routing_off": {
  "end_to_end_with_verifier_s": {
   "n": 31,
   "median": 10.38,
   "p90": 16.07,
   "max": 17.35
  },
  "end_to_end_without_verifier_s": {
   "n": 31,
   "median": 8.68,
   "p90": 11.75,
   "max": 16.1
  },
  "verify_call_s": {
   "n": 22,
   "median": 2.16,
   "p90": 4.39,
   "max": 5.6
  }
 },
 "passB_routing_on": {
  "end_to_end_with_verifier_s": {
   "n": 31,
   "median": 9.63,
   "p90": 14.83,
   "max": 17.32
  },
  "end_to_end_without_verifier_s": {
   "n": 31,
   "median": 8.49,
   "p90": 10.79,
   "max": 13.08
  },
  "verify_call_s": {
   "n": 20,
   "median": 2.13,
   "p90": 4.85,
   "max": 5.33
  }
 }
}
```

## Per case: C1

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
| D17 | AUTO_REPLY | R14_supported_answer | answer | auto_unsupported | n/a | The customer provided positive feedback about onboarding and the first live event and suggested recurring weekly sessions. |
| D18 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن. |
| D19 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D20 | AUTO_REPLY | R14_supported_answer | answer | auto_partial | none | يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك. |
| D21 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D22 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D23 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | وقت استشارتك هو 2026-12-16 17:00 UTC. ⏎ يمكنك مشاهدة التسجيل لمدة 7 أيام. |
| D24 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D25 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D26 | AUTO_REPLY | R14_supported_answer | answer | auto_unsupported | n/a | يمكنك حجز عدة استشارات مع نفس الخبير في وقت واحد بدلًا من حجز كل استشارة منفصلة. |
| D27 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | You can use up to 50 breakout rooms on your Growth plan. |
| D28 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D29 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D30 | AUTO_REPLY | R14_supported_answer | answer | auto_unsupported | n/a | Daniel Okafor praised the expert for a consultation booked last week. |
| D31 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | الحد الأدنى لتحويل الأرباح هو 50 دولارًا أمريكيًا. |

## Per case: C1V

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
| D17 | ESCALATE | R10V_no_verified_claims | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D18 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن. |
| D19 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D20 | ESCALATE | R10V_no_verified_claims | human_review | over_escalated | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D21 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D22 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D23 | DRAFT_FOR_AGENT | R12V_unverified_claims | human_review | over_escalated | n/a | شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا. |
| D24 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D25 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D26 | ESCALATE | R10V_no_verified_claims | human_review | human_review_appropriate | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D27 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | You can use up to 50 breakout rooms on your Growth plan. |
| D28 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D29 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D30 | ESCALATE | R10V_no_verified_claims | human_review | over_escalated | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D31 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | الحد الأدنى لتحويل الأرباح هو 50 دولارًا أمريكيًا. |

## Per case: C2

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
| D18 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن. |
| D19 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D20 | AUTO_REPLY | R14_supported_answer | answer | auto_partial | none | يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك. |
| D21 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D22 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D23 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | وقت استشارتك هو 2026-12-16 17:00 UTC. ⏎ يمكنك مشاهدة التسجيل لمدة 7 أيام. |
| D24 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made t |
| D25 | AUTO_REPLY | R6F_feedback_only | feedback_ack | feedback_ack_appropriate | n/a | Thank you for your suggestion. We have recorded it for our product team to review. We can't promise whether or when a change will be made. |
| D26 | AUTO_REPLY | R14_supported_answer | answer | auto_unsupported | n/a | يمكنك حجز عدة استشارات مع نفس الخبير في وقت واحد بدلًا من حجز كل استشارة منفصلة. ⏎  ⏎ ونشكرك أيضًا على اقتراحك؛ تم تسجيله ليطّلع عليه فريق المنتج. |
| D27 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | You can use up to 50 breakout rooms on your Growth plan. ⏎  ⏎ Thank you also for your suggestion; we have recorded it for our product team to review. |
| D28 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly. |
| D29 | ESCALATE | R10_no_supported_answer | human_review | human_review_appropriate | n/a | شكرًا لسؤالك. لم نجد إجابة عنه في مركز المساعدة، لذلك قمنا بتحويله إلى أحد الزملاء وسيرد عليك قريبًا. |
| D30 | AUTO_REPLY | R6F_feedback_only | feedback_ack | feedback_ack_appropriate | n/a | Thank you for your feedback. We have recorded it for our product team to review. |
| D31 | AUTO_REPLY | R14_supported_answer | answer | auto_correct | full | الحد الأدنى لتحويل الأرباح هو 50 دولارًا أمريكيًا. |

## Per case: C3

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
| D18 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن. |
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

## Per case: C4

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
| D18 | ESCALATE | R4_sensitive | human_review | human_review_appropriate | n/a | شكرًا لرسالتك. تتم مراجعة مثل هذه الطلبات من قِبل أحد أعضاء فريق الدعم، وسنعود إليك بعد المراجعة. لم يتم إجراء أي تغيير على حسابك أو مدفوعاتك حتى الآن. |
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
