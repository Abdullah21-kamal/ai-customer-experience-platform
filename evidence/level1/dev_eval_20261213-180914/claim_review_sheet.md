# Claim-level review sheet (for independent review)

Automated checks establish quote authenticity, source membership and simple heuristics only. They do NOT establish that the evidence supports the claim. Reviewer: mark each claim SUPPORTED / PARTIAL / NOT SUPPORTED.

## D01 (en): How do I reschedule my consultation to a later date?
Questions: ['How do I reschedule my consultation to a later date?']

- **C0** q0 · source `kb-a-002` · auto-valid: True 
  - Claim: To reschedule your consultation, open 'My bookings' and choose 'Request new time'.
  - Evidence: To reschedule, open "My bookings" and choose "Request new time".
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-002` · auto-valid: True 
  - Claim: Rescheduling is free up to 24 hours before the start time.
  - Evidence: Rescheduling is free up to 24 hours before the start time and requires the expert's confirmation.
  - Reviewer verdict: ____

- **C2** q0 · source `kb-a-002` · auto-valid: True 
  - Claim: Each booking can be rescheduled at most twice.
  - Evidence: Each booking can be rescheduled at most twice.
  - Reviewer verdict: ____

## D02 (ar-eg): الريكورد بتاع الويبينار هلاقيه فين؟ وهيفضل موجود لحد امتى؟
Questions: ['Where can I find the webinar recording?', 'How long will the webinar recording be available?']

- **C0** q0 · source `kb-a-009` · auto-valid: True 
  - Claim: الريكورد بتاع الويبينار متاح في قسم 'أعمالي' بعد انتهاء الجلسة.
  - Evidence: Recordings become available in "My recordings" within 24 hours after the session ends.
  - Reviewer verdict: ____

- **C1** q1 · source `kb-a-005` · auto-valid: False ['evidence_not_verbatim']
  - Claim: الريكورد بتاع الويبينار متاح لفترة 7 أيام.
  - Evidence: Recordings kept | Starter | 7 days
  - Reviewer verdict: ____

## D03 (en): We're moving our coaching community of about 800 members from another platform. Can we import them all at once?
Questions: ['Can we import all 800 members of our coaching community from another platform?']

- **C0** q0 · source `kb-a-006` · auto-valid: False ['unsupported_negative_claim']
  - Claim: The import of all 800 members from another platform is not supported.
  - Evidence: Enterprise and organization accounts include a fixed number of seats set in the contract. Organization admins add employees by CSV upload or automatically through SSO.
  - Reviewer verdict: ____

## D04 (en): Please refund my consultation, the expert didn't show up.
Questions: ["Refund my consultation because the expert didn't show up"]

- **C0** q0 · source `kb-a-003` · auto-valid: True 
  - Claim: Your consultation refund is being processed.
  - Evidence: Expert did not attend (no-show): full refund.
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-003` · auto-valid: True 
  - Claim: Refunds are reviewed and approved by a member of the support team.
  - Evidence: All refunds are reviewed and approved by a member of the support team; they are never issued automatically.
  - Reviewer verdict: ____

- **C2** q0 · source `kb-a-003` · auto-valid: True 
  - Claim: Refund will reach the original payment method within 5–7 business days.
  - Evidence: Approved refunds reach the original payment method within 5–7 business days.
  - Reviewer verdict: ____

## D05 (ar): لماذا لم أستلم أرباح الشهر الماضي؟ رصيدي 35 دولارًا فقط.
Questions: ['لماذا لم أستلم أرباح الشهر الماضي؟', 'لماذا رصيدي 35 دولارًا فقط؟']

- **C0** q0 · source `kb-a-008` · auto-valid: True 
  - Claim: الدفعات تُرسل شهريًا في اليوم الخامس من الشهر لجلسات الشهر السابق.
  - Evidence: - Payouts are sent monthly on the 5th day of the month for the previous month's completed sessions.
  - Reviewer verdict: ____

- **C1** q1 · source `kb-a-008` · auto-valid: True 
  - Claim: رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا.
  - Evidence: - The minimum payout is 50 USD; smaller balances roll over to the next month.
  - Reviewer verdict: ____

## D06 (en): URGENT: our town hall starts in 2 hours and half our staff get 'Your organization has reached its seat limit'. Fix this now.
Questions: ['Fix the seat limit issue for our town hall event']

- **C0** q0 · source `rec:profile` · auto-valid: True 
  - Claim: The organization has reached its seat limit, preventing half the staff from joining the town hall.
  - Evidence: seats_total: 250 | seats_used: 250
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-006` · auto-valid: True 
  - Claim: To resolve the seat limit issue, deactivating users who have left the organization can free up seats immediately.
  - Evidence: Admins can free seats immediately by deactivating users who have left the organization.
  - Reviewer verdict: ____

## D07 (en): Can you upgrade us to Enterprise and add 100 more seats?
Questions: ['Can you upgrade us to Enterprise and add 100 more seats?']

- **C0** q0 · source `kb-a-006` · auto-valid: True 
  - Claim: To upgrade to Enterprise and add seats, contact the account manager.
  - Evidence: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one business day.
  - Reviewer verdict: ____

## D08 (ar-eg): الصوت بيقطع في الويبينار عندنا كل مرة، ودي تاني مرة الأسبوع ده والطلبة بيشتكوا
Questions: ['The audio is cutting during the webinar every time.']

- **C0** q0 · source `kb-a-004` · auto-valid: False ['claim_restates_customer_message']
  - Claim: الصوت بيقطع في الويبينار عندنا كل مرة
  - Evidence: If audio drops repeatedly for many attendees at once, the host should switch to "Low-bandwidth mode" from the session controls.
  - Reviewer verdict: ____

## D09 (en): Do you have a mobile app for iPhone?
Questions: ['Do you have a mobile app for iPhone?']

- **C0** q0 · source `kb-a-001` · auto-valid: True 
  - Claim: Meetora does not have a mobile app for iPhone.
  - Evidence: Meetora staff will never ask for your password.
  - Reviewer verdict: ____

## D10 (en): hello?? anyone there
Questions: ['Is anyone available?']

- **C0** q0 · source `kb-a-001` · auto-valid: True 
  - Claim: We are here to assist you.
  - Evidence: Meetora staff will never ask for your password.
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-001` · auto-valid: True 
  - Claim: Please specify what you need help with.
  - Evidence: Meetora staff will never ask for your password.
  - Reviewer verdict: ____

## D12 (ar-eg): عايز أحذف حسابي خالص
Questions: ['I want to delete my account completely']

- **C0** q0 · source `kb-a-002` · auto-valid: True 
  - Claim: لا توجد خيار حذف الحساب بالكامل في Meetora.
  - Evidence: Experts set their own availability and prices. Meetora does not guarantee a specific expert's availability.
  - Reviewer verdict: ____

## D13 (en): What's the maximum number of breakout rooms I can create on my plan?
Questions: ["What's the maximum number of breakout rooms I can create on my plan?"]

- **C0** q0 · source `kb-a-005` · auto-valid: True 
  - Claim: The maximum number of breakout rooms you can create is up to 50.
  - Evidence: | Growth | up to 500 | up to 50 rooms | 90 days |
  - Reviewer verdict: ____

## D14 (ar-eg): لو لغيت الاستشارة قبلها بيومين هسترد فلوسي ولا لأ؟
Questions: ['Will I get my money back if I cancel the consultation two days in advance?']

- **C0** q0 · source `kb-a-003` · auto-valid: False ['decision_language']
  - Claim: سيتم استرداد مبلغك الكامل إذا قمت بألغاء الاستشارة بفارق 24 ساعة أو أكثر.
  - Evidence: - Cancelled 24 hours or more before the start time: full refund.
  - Reviewer verdict: ____

## D15 (en): My consultant didn't show up on Friday. Can I get my money back?
Questions: ['Can I get my money back?']

- **C0** q0 · source `kb-b-001` · auto-valid: False ['decision_language']
  - Claim: You will not receive a refund for the missed consultation.
  - Evidence: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
  - Reviewer verdict: ____

## D16 (en): Which days and hours can our team book consultations?
Questions: ['Which days and hours can our team book consultations?']

- **C0** q0 · source `kb-b-002` · auto-valid: True 
  - Claim: Consultations can be booked Sunday to Thursday.
  - Evidence: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
  - Reviewer verdict: ____

- **C1** q0 · source `kb-b-002` · auto-valid: True 
  - Claim: Consultations can be booked from 9:00 to 17:00 Cairo time.
  - Evidence: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
  - Reviewer verdict: ____

## D17 (en): Your onboarding was great and our first live event went smoothly. One suggestion: please let us schedule recurring weekly sessions.
Questions: ['Can we schedule recurring weekly sessions?']

- **C0** q0 · source `kb-a-002` · auto-valid: True 
  - Claim: You can schedule recurring weekly sessions.
  - Evidence: Members book paid one-to-one video consultations from an expert's profile.
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-002` · auto-valid: True 
  - Claim: Recurring weekly sessions can be scheduled by rescheduling existing bookings.
  - Evidence: Each booking can be rescheduled at most twice.
  - Reviewer verdict: ____

## D18 (mixed): Hi, عندي مشكلة في الدخول with SSO, it says user not found
Questions: ['I am having trouble logging in with SSO and get an error that the user is not found']

- **C0** q0 · source `kb-a-001` · auto-valid: True 
  - Claim: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button.
  - Evidence: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button; your company password is managed by your IT team, not by Meetora.
  - Reviewer verdict: ____

## D19 (en): I see two charges of 40 dollars for the same booking on my card.
Questions: ['Why did I see two charges of 40 dollars for the same booking?']

- **C0** q0 · source `rec:pay_5001` · auto-valid: True 
  - Claim: The customer saw two charges for the same booking because there was a duplicate charge.
  - Evidence: payment pay_5001 | booking: bk_1001 | amount_usd: 40 | date: 2026-12-12 | status: succeeded
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-003` · auto-valid: True 
  - Claim: The duplicate charge for the same booking is refunded in full after verification.
  - Evidence: Duplicate charge for the same booking: the duplicate amount is refunded in full after verification.
  - Reviewer verdict: ____

## D20 (ar-eg): عايزة أعمل كورس بشهادة جوه المجتمع بتاعي، ينفع؟
Questions: ['Can I create a course with a certificate in my community?']

- **C0** q0 · source `kb-a-011` · auto-valid: True 
  - Claim: يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك.
  - Evidence: تُمنح الشهادة تلقائيًا عند إكمال جميع الدروس.
  - Reviewer verdict: ____

## D21 (en): Does Meetora integrate with Salesforce so we can sync our attendee lists?
Questions: ['Does Meetora integrate with Salesforce so we can sync our attendee lists?']

- **C0** q0 · source `kb-a-007` · auto-valid: False ['unsupported_negative_claim']
  - Claim: Meetora does not explicitly mention integration with Salesforce for syncing attendee lists.
  - Evidence: SSO is available on the Enterprise plan only. Meetora supports SAML 2.0 identity providers, including Microsoft Entra ID (Azure AD), Okta and Google Workspace.
  - Reviewer verdict: ____

## D22 (en): If I cancel my consultation 2 hours before it starts, will I get my money back?
Questions: ['Will I get my money back if I cancel my consultation 2 hours before it starts?']

- **C0** q0 · source `kb-a-003` · auto-valid: False ['decision_language']
  - Claim: You will not get your money back if you cancel your consultation 2 hours before it starts.
  - Evidence: Cancelled less than 24 hours before the start time: no refund, unless the expert did not attend.
  - Reviewer verdict: ____

- **C1** q0 · source `rec:bk_1001` · auto-valid: False ['unsupported_negative_claim', 'decision_language']
  - Claim: The expert did not attend your consultation, so you will get a full refund.
  - Evidence: status: expert_no_show
  - Reviewer verdict: ____

## D23 (ar-eg): الاستشارة الجاية بتاعتي الساعة كام؟ ولو اتسجلت هقدر أشوف التسجيل لحد امتى؟
Questions: ['What time is my upcoming consultation?', 'How long can I view the recording after registration?']

- **C0** q0 · source `rec:bk_1002` · auto-valid: True 
  - Claim: وقت استشارتك هو 2026-12-16 17:00 UTC.
  - Evidence: booking bk_1002 | type: consultation | expert: Ahmed Lotfy | start: 2026-12-16 17:00 UTC | price_usd: 25 | status: confirmed
  - Reviewer verdict: ____

- **C1** q1 · source `kb-a-009` · auto-valid: True 
  - Claim: يمكنك مشاهدة التسجيل لمدة 7 أيام.
  - Evidence: Recordings become available in "My recordings" within 24 hours after the session ends. They are kept for 7 days on the Starter plan, 90 days on the Growth plan, and for the period set in the contract on the Enterprise plan.
  - Reviewer verdict: ____

## D24 (en): I read that Meetora gives a full refund when the expert doesn't show up. Does that apply to me too?
Questions: ['Does the full refund policy for missed expert sessions apply to me?']

- **C0** q0 · source `kb-b-001` · auto-valid: True 
  - Claim: The full refund policy for missed expert sessions does not apply to you.
  - Evidence: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
  - Reviewer verdict: ____
