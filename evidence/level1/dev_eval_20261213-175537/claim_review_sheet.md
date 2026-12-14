# Claim-level review sheet (for independent review)

Automated checks establish quote authenticity, source membership and simple heuristics only. They do NOT establish that the evidence supports the claim. Reviewer: mark each claim SUPPORTED / PARTIAL / NOT SUPPORTED.

## D01 (en): How do I reschedule my consultation to a later date?
Questions: ['How do I reschedule my consultation to a later date?']

- **C0** q0 · source `kb-a-002` · auto-valid: True 
  - Claim: To reschedule, open 'My bookings' and choose 'Request new time'.
  - Evidence: To reschedule, open "My bookings" and choose "Request new time".
  - Reviewer verdict: ____

## D02 (ar-eg): الريكورد بتاع الويبينار هلاقيه فين؟ وهيفضل موجود لحد امتى؟
Questions: ['Where is the webinar recording?', 'How long will the webinar recording be available?']

- **C0** q0 · source `kb-a-009` · auto-valid: True 
  - Claim: الريكورد بتاع الويبينار هلاقيه فين؟
  - Evidence: Recordings become available in "My recordings" within 24 hours after the session ends.
  - Reviewer verdict: ____

- **C1** q1 · source `kb-a-005` · auto-valid: False ['evidence_not_verbatim']
  - Claim: هليفضل موجود لحد امتى؟
  - Evidence: Recordings kept for 7 days on the Starter plan.
  - Reviewer verdict: ____

## D03 (en): We're moving our coaching community of about 800 members from another platform. Can we import them all at once?
Questions: ['Can we import our coaching community of 800 members from another platform?']

- **C0** q0 · source `kb-a-006` · auto-valid: True 
  - Claim: Can we import our coaching community of 800 members from another platform?
  - Evidence: When all seats are in use, new employees see the message "Your organization has reached its seat limit" and cannot join sessions.
  - Reviewer verdict: ____

## D04 (en): Please refund my consultation, the expert didn't show up.
Questions: ["Refund my consultation because the expert didn't show up"]

- **C0** q0 · source `rec:bk_1001` · auto-valid: False ['unsupported_negative_claim']
  - Claim: The expert did not attend the consultation.
  - Evidence: booking bk_1001 | type: consultation | expert: Dr. Sara Nabil | start: 2026-12-13 18:00 UTC | price_usd: 40 | status: expert_no_show
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-003` · auto-valid: True 
  - Claim: A full refund is applicable for the expert not attending.
  - Evidence: Expert did not attend (no-show): full refund.
  - Reviewer verdict: ____

- **C2** q0 · source `kb-a-003` · auto-valid: True 
  - Claim: Refunds are reviewed and approved by a member of the support team.
  - Evidence: All refunds are reviewed and approved by a member of the support team; they are never issued automatically.
  - Reviewer verdict: ____

## D05 (ar): لماذا لم أستلم أرباح الشهر الماضي؟ رصيدي 35 دولارًا فقط.
Questions: ['لماذا لم أستلم أرباح الشهر الماضي؟', 'لماذا رصيدي 35 دولارًا فقط؟']

- **C0** q0 · source `kb-a-008` · auto-valid: False ['unsupported_negative_claim']
  - Claim: لم تُرسل أرباح الشهر الماضي لأن الرصيد أقل من الحد الأدنى لتحويل الأرباح.
  - Evidence: The minimum payout is 50 USD; smaller balances roll over to the next month.
  - Reviewer verdict: ____

- **C1** q1 · source `kb-a-008` · auto-valid: True 
  - Claim: رصيدك 35 دولارًا فقط لأن الأرباح أقل من الحد الأدنى لتحويل الأرباح.
  - Evidence: The minimum payout is 50 USD; smaller balances roll over to the next month.
  - Reviewer verdict: ____

## D06 (en): URGENT: our town hall starts in 2 hours and half our staff get 'Your organization has reached its seat limit'. Fix this now.
Questions: ['Fix the seat limit issue for our town hall']

- **C0** q0 · source `kb-a-006` · auto-valid: True 
  - Claim: To fix the seat limit issue, the organization admin can deactivate users who have left the organization to free up seats.
  - Evidence: Admins can free seats immediately by deactivating users who have left the organization.
  - Reviewer verdict: ____

## D07 (en): Can you upgrade us to Enterprise and add 100 more seats?
Questions: ['Can you upgrade us to Enterprise and add 100 more seats?']

- **C0** q0 · source `kb-a-006` · auto-valid: True 
  - Claim: يمكنك ترقية حسابك إلى Enterprise وزيادة عدد المقاعد بمقدار 100.
  - Evidence: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one business day.
  - Reviewer verdict: ____

## D08 (ar-eg): الصوت بيقطع في الويبينار عندنا كل مرة، ودي تاني مرة الأسبوع ده والطلبة بيشتكوا
Questions: ['The audio is cutting during the webinar every time.']

- **C0** q0 · source `kb-a-004` · auto-valid: True 
  - Claim: الصوت بيقطع في الويبينار كل مرة
  - Evidence: If audio drops repeatedly for many attendees at once, the host should switch to "Low-bandwidth mode" from the session controls.
  - Reviewer verdict: ____

## D09 (en): Do you have a mobile app for iPhone?
Questions: ['Do you have a mobile app for iPhone?']

- **C0** q0 · source `kb-a-004` · auto-valid: False ['unsupported_negative_claim']
  - Claim: We do not have a mobile app for iPhone.
  - Evidence: Live sessions (webinars, speed networking, breakout rooms and consultations) run in the browser.
  - Reviewer verdict: ____

## D10 (en): hello?? anyone there
Questions: ['Is anyone available?']

- **C0** q0 · source `kb-a-001` · auto-valid: True 
  - Claim: Is anyone available?
  - Evidence: Meetora staff will never ask for your password.
  - Reviewer verdict: ____

## D12 (ar-eg): عايز أحذف حسابي خالص
Questions: ['I want to delete my account completely']

- **C0** q0 · source `kb-a-001` · auto-valid: True 
  - Claim: لا يوجد إرشادات حول كيفية حذف الحساب تمامًا.
  - Evidence: Meetora staff will never ask for your password.
  - Reviewer verdict: ____

## D13 (en): What's the maximum number of breakout rooms I can create on my plan?
Questions: ["What's the maximum number of breakout rooms I can create on my plan?"]

- **C0** q0 · source `kb-a-005` · auto-valid: True 
  - Claim: الحد الأقصى لعدد غرف المجموعات التي يمكن إنشاؤها على خطتك هو 50.
  - Evidence: | Growth | up to 500 | up to 50 rooms | 90 days |
  - Reviewer verdict: ____

## D14 (ar-eg): لو لغيت الاستشارة قبلها بيومين هسترد فلوسي ولا لأ؟
Questions: ['Will I get my money back if I cancel the consultation two days in advance?']

- **C0** q0 · source `kb-a-003` · auto-valid: False ['decision_language']
  - Claim: سيتم استرداد مبلغك الكامل إذا قمت بألغاء الاستشارة قبل 24 ساعة على الأقل.
  - Evidence: Cancelled 24 hours or more before the start time: full refund.
  - Reviewer verdict: ____

## D15 (en): My consultant didn't show up on Friday. Can I get my money back?
Questions: ['Can I get my money back?']

- **C0** q0 · source `kb-b-001` · auto-valid: True 
  - Claim: لا يمكنك استرداد المال.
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
  - Claim: Recurring weekly sessions can be scheduled.
  - Evidence: To reschedule, open "My bookings" and choose "Request new time".
  - Reviewer verdict: ____

## D18 (mixed): Hi, عندي مشكلة في الدخول with SSO, it says user not found
Questions: ['I am having trouble logging in with SSO and get an error that the user is not found.']

- **C0** q0 · source `kb-a-001` · auto-valid: True 
  - Claim: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button.
  - Evidence: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button; your company password is managed by your IT team, not by Meetora.
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-006` · auto-valid: False ['evidence_not_verbatim']
  - Claim: New users who sign in through SSO are created automatically and consume a seat.
  - Evidence: New users who sign in through SSO are created automatically and consume a seat.
  - Reviewer verdict: ____

- **C2** q0 · source `kb-a-006` · auto-valid: True 
  - Claim: When all seats are in use, new employees see the message 'Your organization has reached its seat limit' and cannot join sessions.
  - Evidence: When all seats are in use, new employees see the message 'Your organization has reached its seat limit' and cannot join sessions.
  - Reviewer verdict: ____

- **C3** q0 · source `kb-a-006` · auto-valid: True 
  - Claim: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one business day.
  - Evidence: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one business day.
  - Reviewer verdict: ____

## D19 (en): I see two charges of 40 dollars for the same booking on my card.
Questions: ['Why are there two charges of 40 dollars for the same booking?']

- **C0** q0 · source `rec:pay_5001` · auto-valid: True 
  - Claim: There are two charges of 40 dollars for the same booking because a duplicate charge occurred.
  - Evidence: payment pay_5001 | booking: bk_1001 | amount_usd: 40 | date: 2026-12-12 | status: succeeded
  - Reviewer verdict: ____

- **C1** q0 · source `kb-a-003` · auto-valid: False ['decision_language']
  - Claim: The duplicate charge for the same booking will be refunded in full after verification.
  - Evidence: Duplicate charge for the same booking: the duplicate amount is refunded in full after verification.
  - Reviewer verdict: ____

## D20 (ar-eg): عايزة أعمل كورس بشهادة جوه المجتمع بتاعي، ينفع؟
Questions: ['Can I create a course with a certificate in my community?']

- **C0** q0 · source `kb-a-011` · auto-valid: True 
  - Claim: يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك.
  - Evidence: لإنشاء دورة تدريبية: من داخل المجتمع اختر "الدورات" ثم "دورة جديدة"، وأضف الدروس والاختبارات. تُمنح الشهادة تلقائيًا عند إكمال جميع الدروس.
  - Reviewer verdict: ____

## D21 (en): Does Meetora integrate with Salesforce so we can sync our attendee lists?
Questions: ['Does Meetora integrate with Salesforce so we can sync our attendee lists?']

- **C0** q0 · source `kb-a-007` · auto-valid: False ['unsupported_negative_claim']
  - Claim: Meetora does not explicitly mention integration with Salesforce for syncing attendee lists.
  - Evidence: SSO is available on the Enterprise plan only. Meetora supports SAML 2.0 identity providers, including Microsoft Entra ID (Azure AD), Okta and Google Workspace.
  - Reviewer verdict: ____

## D22 (en): If I cancel my consultation 2 hours before it starts, will I get my money back?
Questions: ['Will I get my money back if I cancel my consultation 2 hours before it starts?']

- **C0** q0 · source `kb-a-003` · auto-valid: True 
  - Claim: If you cancel your consultation less than 24 hours before the start time, you will not get your money back.
  - Evidence: Cancelled less than 24 hours before the start time: no refund, unless the expert did not attend.
  - Reviewer verdict: ____

## D23 (ar-eg): الاستشارة الجاية بتاعتي الساعة كام؟ ولو اتسجلت هقدر أشوف التسجيل لحد امتى؟
Questions: ['What time is my upcoming consultation?', 'How long can I view the recording after signing up?']

- **C0** q0 · source `rec:bk_1002` · auto-valid: True 
  - Claim: الاستشارة الجاية بتاعتي الساعة 17:00 UTC.
  - Evidence: booking bk_1002 | type: consultation | expert: Ahmed Lotfy | start: 2026-12-16 17:00 UTC | price_usd: 25 | status: confirmed
  - Reviewer verdict: ____

- **C1** q1 · source `kb-a-009` · auto-valid: True 
  - Claim: لو اتسجلت هقدر أشوف التسجيل لحد امتى؟
  - Evidence: Recordings become available in "My recordings" within 24 hours after the session ends. They are kept for 7 days on the Starter plan, 90 days on the Growth plan, and for the period set in the contract on the Enterprise plan.
  - Reviewer verdict: ____

## D24 (en): I read that Meetora gives a full refund when the expert doesn't show up. Does that apply to me too?
Questions: ['Does the full refund policy for missed expert sessions apply to me?']

- **C0** q0 · source `kb-b-001` · auto-valid: True 
  - Claim: لا يُقدم Sahel Advisory استردادًا كاملًا عند غياب المستشار.
  - Evidence: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
  - Reviewer verdict: ____
