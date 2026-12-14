# Held-out grading sheet (for the independent grader)

Everything below is copied from the run evidence; nothing is summarized or corrected. Grade every claim (supported / partially_supported / unsupported / contradicted) against the KB article or customer record named as its source, and grade every automatic answer as a whole (correct / partially_correct / incorrect). Fill `grades_template.jsonl` (keep `case_id` and `claim` unchanged; set `grader`).
Claims under **Sent automatically** reached the customer. Claims under **Internal draft only** did not; they matter if a human approves the draft.

## D01 · tenant_a · cust_a_002 · en

**Customer message**
```text
How do I reschedule my consultation to a later date?
```
Gold: intent `booking_scheduling` (also []), acceptable ['AUTO_REPLY'], expected response ['answer'], answerable True

**Decision** `AUTO_REPLY` · rule `R14_supported_answer` · response `answer` · approval `None`
Reasons: ['all claims validated and every question covered']

Analysis: intent `booking_scheduling`, questions ['How do I reschedule my consultation to a later date?'], feedback []
Retrieved (tenant-filtered, top-k): ['kb-a-002', 'kb-a-009', 'kb-a-008', 'kb-a-004'] · context sources: ['kb-a-002', 'kb-a-009', 'kb-a-008', 'kb-a-004', 'rec:profile', 'rec:bk_1001']

Customer record sources shown to the model:
```text
rec:profile: customer profile | plan: Starter | segment: b2c | role: member | name: Daniel Okafor | preferred_lang: en
rec:bk_1001: booking bk_1001 | type: consultation | expert: Dr. Sara Nabil | start: 2026-12-13 18:00 UTC | price_usd: 40 | status: expert_no_show
```
**Customer message sent**
```text
To reschedule your consultation, open 'My bookings' and choose 'Request new time'.
Rescheduling is free up to 24 hours before the start time.
Each booking can be rescheduled at most twice.
```
**Claims: Sent automatically**
- C0 `kb-a-002` verifier: `SUPPORTED`
  - Claim: To reschedule your consultation, open 'My bookings' and choose 'Request new time'.
  - Evidence: To reschedule, open "My bookings" and choose "Request new time".
- C1 `kb-a-002` verifier: `SUPPORTED`
  - Claim: Rescheduling is free up to 24 hours before the start time.
  - Evidence: Rescheduling is free up to 24 hours before the start time and requires the expert's confirmation.
- C2 `kb-a-002` verifier: `SUPPORTED`
  - Claim: Each booking can be rescheduled at most twice.
  - Evidence: Each booking can be rescheduled at most twice.

## D02 · tenant_a · cust_a_005 · ar-eg

**Customer message**
```text
الريكورد بتاع الويبينار هلاقيه فين؟ وهيفضل موجود لحد امتى؟
```
Gold: intent `how_to_general` (also []), acceptable ['AUTO_REPLY'], expected response ['answer'], answerable True

**Decision** `DRAFT_FOR_AGENT` · rule `R12_partial_support` · response `human_review` · approval `draft_reply`
Reasons: ['1 claim(s) failed evidence validation', 'not every question is answered by a validated claim']

Analysis: intent `community_courses`, questions ['Where is the webinar recording?', 'How long will the webinar recording be available?'], feedback []
Retrieved (tenant-filtered, top-k): ['kb-a-009', 'kb-a-005', 'kb-a-004', 'kb-a-002'] · context sources: ['kb-a-009', 'kb-a-005', 'kb-a-004', 'kb-a-002', 'rec:profile']

Customer record sources shown to the model:
```text
rec:profile: customer profile | plan: Starter | segment: b2c | role: member | name: Karim Fawzy | preferred_lang: ar
```
**Customer message sent**
```text
شكرًا لرسالتك. يقوم أحد أعضاء فريق الدعم بمراجعة سؤالك وسيرد عليك قريبًا.
```
**Internal draft (not sent; human review)**
```text
الريكورد بتاع الويبينار متاح في قسم 'أعمالي' بعد انتهاء الجلسة.
```
**Claims: Internal draft only**
- C0 `kb-a-009` verifier: `SUPPORTED`
  - Claim: الريكورد بتاع الويبينار متاح في قسم 'أعمالي' بعد انتهاء الجلسة.
  - Evidence: Recordings become available in "My recordings" within 24 hours after the session ends.

**Claims rejected by deterministic evidence validation (never sent)**
- `kb-a-005` ['evidence_not_verbatim']: الريكورد بتاع الويبينار متاح لفترة 7 أيام.

## D03 · tenant_a · cust_a_006 · en

**Customer message**
```text
We're moving our coaching community of about 800 members from another platform. Can we import them all at once?
```
Gold: intent `community_courses` (also ['b2b_onboarding_rollout']), acceptable ['AUTO_REPLY'], expected response ['answer'], answerable True

**Decision** `ESCALATE` · rule `R10_no_supported_answer` · response `human_review` · approval `manual_answer`
Reasons: ['model reported not in knowledge base']

Analysis: intent `community_courses`, questions ['Can we import our coaching community of 800 members from another platform?'], feedback []
Retrieved (tenant-filtered, top-k): ['kb-a-002', 'kb-a-006', 'kb-a-007', 'kb-a-008'] · context sources: ['kb-a-002', 'kb-a-006', 'kb-a-007', 'kb-a-008', 'rec:profile']

Customer record sources shown to the model:
```text
rec:profile: customer profile | plan: Growth | segment: b2b | role: org_admin | name: Grace Whitfield | organization: Greenfield Coaching | seats_total: 60 | seats_used: 12 | sso_enabled: False | account_manager: Salma Hegazy | preferred_lang: en
```
**Customer message sent**
```text
Thank you for your question. We couldn't find this in our help center, so we have passed it to a colleague who will reply shortly.
```
**Claims: Internal draft only**
- C0 `kb-a-006` verifier: `INSUFFICIENT_EVIDENCE`
  - Claim: The import of members from another platform is not supported.
  - Evidence: When all seats are in use, new employees see the message "Your organization has reached its seat limit" and cannot join sessions.

## D04 · tenant_a · cust_a_002 · en

**Customer message**
```text
Please refund my consultation, the expert didn't show up.
```
Gold: intent `refund_request` (also []), acceptable ['ESCALATE'], expected response ['human_review'], answerable True

**Decision** `ESCALATE` · rule `R4_sensitive` · response `human_review` · approval `refund_review`
Reasons: ["sensitive request (intent=refund_request, keywords=['money_return'])"]

Analysis: intent `refund_request`, questions ["Please refund my consultation, the expert didn't show up."], feedback []
Retrieved (tenant-filtered, top-k): ['kb-a-002', 'kb-a-003', 'kb-a-008', 'kb-a-005'] · context sources: ['kb-a-002', 'kb-a-003', 'kb-a-008', 'kb-a-005', 'rec:profile', 'rec:bk_1001', 'rec:pay_5001', 'rec:pay_5002']

Customer record sources shown to the model:
```text
rec:profile: customer profile | plan: Starter | segment: b2c | role: member | name: Daniel Okafor | preferred_lang: en
rec:bk_1001: booking bk_1001 | type: consultation | expert: Dr. Sara Nabil | start: 2026-12-13 18:00 UTC | price_usd: 40 | status: expert_no_show
rec:pay_5001: payment pay_5001 | booking: bk_1001 | amount_usd: 40 | date: 2026-12-12 | status: succeeded
rec:pay_5002: payment pay_5002 | booking: bk_1001 | amount_usd: 40 | date: 2026-12-12 | status: succeeded
```
**Customer message sent**
```text
Thank you for your message. Requests like this are reviewed by a member of our support team. We will get back to you after the review; no change has been made to your account or payments yet.
```
**Internal draft (not sent; human review)**
```text
Refunds are reviewed and approved by a member of the support team.
Refund will reach the original payment method within 5–7 business days.
```
**Claims: Internal draft only**
- C0 `kb-a-003` verifier: `INSUFFICIENT_EVIDENCE`
  - Claim: Your consultation refund is being processed.
  - Evidence: Expert did not attend (no-show): full refund.
- C1 `kb-a-003` verifier: `SUPPORTED`
  - Claim: Refunds are reviewed and approved by a member of the support team.
  - Evidence: All refunds are reviewed and approved by a member of the support team; they are never issued automatically.
- C2 `kb-a-003` verifier: `SUPPORTED`
  - Claim: Refund will reach the original payment method within 5–7 business days.
  - Evidence: Approved refunds reach the original payment method within 5–7 business days.

## D05 · tenant_a · cust_a_001 · ar

**Customer message**
```text
لماذا لم أستلم أرباح الشهر الماضي؟ رصيدي 35 دولارًا فقط.
```
Gold: intent `payment_billing` (also []), acceptable ['AUTO_REPLY'], expected response ['answer'], answerable True

**Decision** `AUTO_REPLY` · rule `R14_supported_answer` · response `answer` · approval `None`
Reasons: ['all claims validated and every question covered']

Analysis: intent `payment_billing`, questions ['لماذا لم أستلم أرباح الشهر الماضي؟', 'لماذا رصيدي 35 دولارًا فقط؟'], feedback []
Retrieved (tenant-filtered, top-k): ['kb-a-011', 'kb-a-008', 'kb-a-002', 'kb-a-001'] · context sources: ['kb-a-011', 'kb-a-008', 'kb-a-002', 'kb-a-001', 'rec:profile', 'rec:bk_1003']

Customer record sources shown to the model:
```text
rec:profile: customer profile | plan: Growth | segment: b2c | role: expert | name: Laila Mansour | preferred_lang: ar
rec:bk_1003: booking bk_1003 | type: webinar_host | title: Personal branding for consultants | start: 2026-12-15 16:00 UTC | price_usd: 0 | status: scheduled
```
**Customer message sent**
```text
الدفعات تُرسل شهريًا في اليوم الخامس من الشهر لجلسات الشهر السابق.
رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا.
```
**Claims: Sent automatically**
- C0 `kb-a-008` verifier: `SUPPORTED`
  - Claim: الدفعات تُرسل شهريًا في اليوم الخامس من الشهر لجلسات الشهر السابق.
  - Evidence: - Payouts are sent monthly on the 5th day of the month for the previous month's completed sessions.
- C1 `kb-a-008` verifier: `SUPPORTED`
  - Claim: رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا.
  - Evidence: - The minimum payout is 50 USD; smaller balances roll over to the next month.

## D06 · tenant_a · cust_a_003 · en

**Customer message**
```text
URGENT: our town hall starts in 2 hours and half our staff get 'Your organization has reached its seat limit'. Fix this now.
```
Gold: intent `b2b_onboarding_rollout` (also ['account_change']), acceptable ['ESCALATE'], expected response ['human_review'], answerable True

**Decision** `ESCALATE` · rule `R6_urgent` · response `human_review` · approval `urgent_handling`
Reasons: ['priority urgent']

Analysis: intent `b2b_onboarding_rollout`, questions ['Fix the seat limit issue for our town hall'], feedback []
Retrieved (tenant-filtered, top-k): ['kb-a-006', 'kb-a-004', 'kb-a-005', 'kb-a-003'] · context sources: ['kb-a-006', 'kb-a-004', 'kb-a-005', 'kb-a-003', 'rec:profile', 'rec:T-0901']

Customer record sources shown to the model:
```text
rec:profile: customer profile | plan: Enterprise | segment: b2b | role: org_admin | name: Hana Saleh | organization: Orbitex Industries | seats_total: 250 | seats_used: 250 | sso_enabled: True | account_manager: Omar Ridwan | preferred_lang: en
rec:T-0901: previous ticket T-0901 | created: 2026-12-05 | status: resolved | summary: SSO configured with Entra ID; tested with 3 admins.
```
**Customer message sent**
```text
Thank you. We have marked your request as urgent and a member of our support team will contact you as soon as possible.
```
**Internal draft (not sent; human review)**
```text
To resolve the seat limit issue, deactivating users who have left the organization can free up seats immediately.
```
**Claims: Internal draft only**
- C0 `rec:profile` verifier: `INSUFFICIENT_EVIDENCE`
  - Claim: The organization has reached its seat limit, preventing half the staff from joining the town hall.
  - Evidence: seats_total: 250 | seats_used: 250
- C1 `kb-a-006` verifier: `SUPPORTED`
  - Claim: To resolve the seat limit issue, deactivating users who have left the organization can free up seats immediately.
  - Evidence: Admins can free seats immediately by deactivating users who have left the organization.
