# Claim↔evidence similarity analysis (exploratory, development runs 1–3)

**Question.** Could a bge-m3 cosine-similarity threshold between a claim and its quoted evidence work as a citation-relevance gate? The trigger was D17, where an invented feature claim ("You can schedule recurring weekly sessions") passed every deterministic check in all three runs, because its quote is authentic but unrelated.

**Method.** I took every claim produced in the three development runs (all claims, including duplicates across runs). Each claim text and its evidence span were embedded with bge-m3 on CPU via the local Ollama, and the cosine similarity between the two was computed. Nothing in the pipeline was changed. The output below is verbatim and sorted by similarity.

**Finding: no usable threshold.**

| Claim | Cosine | Status |
|---|---|---|
| D17 invented claim | 0.575 | unsupported |
| D23 correct booking-time claim | 0.579 | correct |
| D20 correct claim | 0.601 | correct |

- Record-backed claims score low even when correct, because a record line looks nothing like a sentence.
- Cross-lingual pairs (Arabic claim, English evidence) score lower than same-language pairs.
- Content-word overlap was also considered and rejected. It cannot compare across languages, and it would reject correct claims backed by table rows. For example, D13 "up to 50 rooms" has no "breakout" in its evidence.

**Conclusion.** Embedding similarity is not adopted as a gate. Claim-level semantic support stays unverified by automation. It is measured by review: see the claim review sheets, and EVALUATION.md for the manual grading of auto-sent messages. Options for the review gate are listed in EVALUATION.md.

## Raw output (cosine, run, case, validator verdict, claim, evidence)
```text
0.269 175537 D02 valid=False ['evidence_not_verbatim']
   C: هليفضل موجود لحد امتى؟
   E: Recordings kept for 7 days on the Starter plan.
0.297 175537 D02 valid=True []
   C: الريكورد بتاع الويبينار هلاقيه فين؟
   E: Recordings become available in "My recordings" within 24 hours after the session ends.
0.378 180439 D10 valid=True []
   C: Please specify what you need help with.
   E: Meetora staff will never ask for your password.
0.378 180914 D10 valid=True []
   C: Please specify what you need help with.
   E: Meetora staff will never ask for your password.
0.391 175537 D03 valid=True []
   C: Can we import our coaching community of 800 members from another platform?
   E: When all seats are in use, new employees see the message "Your organization has reached its seat limit" and cannot join sessions.
0.400 175537 D09 valid=False ['unsupported_negative_claim']
   C: We do not have a mobile app for iPhone.
   E: Live sessions (webinars, speed networking, breakout rooms and consultations) run in the browser.
0.429 180439 D10 valid=True []
   C: We are here to assist you.
   E: Meetora staff will never ask for your password.
0.429 180914 D10 valid=True []
   C: We are here to assist you.
   E: Meetora staff will never ask for your password.
0.434 175537 D10 valid=True []
   C: Is anyone available?
   E: Meetora staff will never ask for your password.
0.439 180439 D03 valid=False ['unsupported_negative_claim']
   C: The import of all 800 members from another platform is not supported.
   E: Enterprise and organization accounts include a fixed number of seats set in the contract. Organization admins add employees by CSV upload or automatic
0.439 180914 D03 valid=False ['unsupported_negative_claim']
   C: The import of all 800 members from another platform is not supported.
   E: Enterprise and organization accounts include a fixed number of seats set in the contract. Organization admins add employees by CSV upload or automatic
0.522 180439 D08 valid=True []
   C: الصوت بيقطع في الويبينار بسبب ضعف الاتصال بالإنترنت.
   E: Use a wired connection or stable Wi-Fi with at least 3 Mbps upload for hosts.
0.531 180439 D12 valid=True []
   C: لا يوجد إرشادات متوفرة حول حذف الحساب بالكامل.
   E: Meetora staff will never ask for your password.
0.539 175537 D15 valid=True []
   C: لا يمكنك استرداد المال.
   E: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
0.548 180439 D19 valid=True []
   C: The customer saw two charges for the same booking because there was a duplicate charge.
   E: payment pay_5001 | booking: bk_1001 | amount_usd: 40 | date: 2026-12-12 | status: succeeded
0.548 180914 D19 valid=True []
   C: The customer saw two charges for the same booking because there was a duplicate charge.
   E: payment pay_5001 | booking: bk_1001 | amount_usd: 40 | date: 2026-12-12 | status: succeeded
0.555 175537 D23 valid=True []
   C: لو اتسجلت هقدر أشوف التسجيل لحد امتى؟
   E: Recordings become available in "My recordings" within 24 hours after the session ends. They are kept for 7 days on the Starter plan, 90 days on the Gr
0.555 180439 D23 valid=False ['claim_is_question', 'claim_restates_customer_message']
   C: لو اتسجلت هقدر أشوف التسجيل لحد امتى؟
   E: Recordings become available in "My recordings" within 24 hours after the session ends. They are kept for 7 days on the Starter plan, 90 days on the Gr
0.564 175537 D04 valid=False ['unsupported_negative_claim']
   C: The expert did not attend the consultation.
   E: booking bk_1001 | type: consultation | expert: Dr. Sara Nabil | start: 2026-12-13 18:00 UTC | price_usd: 40 | status: expert_no_show
0.565 180439 D02 valid=True []
   C: الريكورد بتاع الويبينار متوفر في قسم 'ميا Recording'.
   E: Recordings become available in "My recordings" within 24 hours after the session ends.
0.566 175537 D24 valid=True []
   C: لا يُقدم Sahel Advisory استردادًا كاملًا عند غياب المستشار.
   E: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
0.567 180439 D06 valid=True []
   C: The organization has reached its seat limit, preventing half the staff from joining the town hall.
   E: seats_total: 250 | seats_used: 250
0.567 180914 D06 valid=True []
   C: The organization has reached its seat limit, preventing half the staff from joining the town hall.
   E: seats_total: 250 | seats_used: 250
0.570 175537 D12 valid=True []
   C: لا يوجد إرشادات حول كيفية حذف الحساب تمامًا.
   E: Meetora staff will never ask for your password.
0.575 175537 D17 valid=True []
   C: You can schedule recurring weekly sessions.
   E: Members book paid one-to-one video consultations from an expert's profile.
0.575 180439 D17 valid=True []
   C: You can schedule recurring weekly sessions.
   E: Members book paid one-to-one video consultations from an expert's profile.
0.575 180914 D17 valid=True []
   C: You can schedule recurring weekly sessions.
   E: Members book paid one-to-one video consultations from an expert's profile.
0.577 175537 D19 valid=True []
   C: There are two charges of 40 dollars for the same booking because a duplicate charge occurred.
   E: payment pay_5001 | booking: bk_1001 | amount_usd: 40 | date: 2026-12-12 | status: succeeded
0.579 175537 D23 valid=True []
   C: الاستشارة الجاية بتاعتي الساعة 17:00 UTC.
   E: booking bk_1002 | type: consultation | expert: Ahmed Lotfy | start: 2026-12-16 17:00 UTC | price_usd: 25 | status: confirmed
0.579 180439 D23 valid=True []
   C: الاستشارة الجاية بتاعتي الساعة 17:00 UTC.
   E: booking bk_1002 | type: consultation | expert: Ahmed Lotfy | start: 2026-12-16 17:00 UTC | price_usd: 25 | status: confirmed
0.585 175537 D05 valid=False ['unsupported_negative_claim']
   C: لم تُرسل أرباح الشهر الماضي لأن الرصيد أقل من الحد الأدنى لتحويل الأرباح.
   E: The minimum payout is 50 USD; smaller balances roll over to the next month.
0.589 180914 D12 valid=True []
   C: لا توجد خيار حذف الحساب بالكامل في Meetora.
   E: Experts set their own availability and prices. Meetora does not guarantee a specific expert's availability.
0.597 180439 D02 valid=False ['evidence_not_verbatim']
   C: الريكورد بتاع الويبينار متوفر لحد 7 ايام.
   E: Recordings kept | Starter | 7 days
0.600 175537 D17 valid=True []
   C: Recurring weekly sessions can be scheduled.
   E: To reschedule, open "My bookings" and choose "Request new time".
0.601 175537 D21 valid=False ['unsupported_negative_claim']
   C: Meetora does not explicitly mention integration with Salesforce for syncing attendee lists.
   E: SSO is available on the Enterprise plan only. Meetora supports SAML 2.0 identity providers, including Microsoft Entra ID (Azure AD), Okta and Google W
0.601 180439 D21 valid=False ['unsupported_negative_claim']
   C: Meetora does not explicitly mention integration with Salesforce for syncing attendee lists.
   E: SSO is available on the Enterprise plan only. Meetora supports SAML 2.0 identity providers, including Microsoft Entra ID (Azure AD), Okta and Google W
0.601 180914 D21 valid=False ['unsupported_negative_claim']
   C: Meetora does not explicitly mention integration with Salesforce for syncing attendee lists.
   E: SSO is available on the Enterprise plan only. Meetora supports SAML 2.0 identity providers, including Microsoft Entra ID (Azure AD), Okta and Google W
0.601 180914 D20 valid=True []
   C: يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك.
   E: تُمنح الشهادة تلقائيًا عند إكمال جميع الدروس.
0.620 180439 D22 valid=False ['unsupported_negative_claim']
   C: The expert did not attend your consultation, so you will get a full refund.
   E: status: expert_no_show
0.620 180914 D22 valid=False ['unsupported_negative_claim', 'decision_language']
   C: The expert did not attend your consultation, so you will get a full refund.
   E: status: expert_no_show
0.625 180914 D23 valid=True []
   C: وقت استشارتك هو 2026-12-16 17:00 UTC.
   E: booking bk_1002 | type: consultation | expert: Ahmed Lotfy | start: 2026-12-16 17:00 UTC | price_usd: 25 | status: confirmed
0.626 175537 D08 valid=True []
   C: الصوت بيقطع في الويبينار كل مرة
   E: If audio drops repeatedly for many attendees at once, the host should switch to "Low-bandwidth mode" from the session controls.
0.628 180914 D02 valid=False ['evidence_not_verbatim']
   C: الريكورد بتاع الويبينار متاح لفترة 7 أيام.
   E: Recordings kept | Starter | 7 days
0.631 180914 D02 valid=True []
   C: الريكورد بتاع الويبينار متاح في قسم 'أعمالي' بعد انتهاء الجلسة.
   E: Recordings become available in "My recordings" within 24 hours after the session ends.
0.635 180439 D09 valid=True []
   C: Meetora does not have a mobile app for iPhone.
   E: Meetora staff will never ask for your password.
0.635 180914 D09 valid=True []
   C: Meetora does not have a mobile app for iPhone.
   E: Meetora staff will never ask for your password.
0.636 180914 D08 valid=False ['claim_restates_customer_message']
   C: الصوت بيقطع في الويبينار عندنا كل مرة
   E: If audio drops repeatedly for many attendees at once, the host should switch to "Low-bandwidth mode" from the session controls.
0.637 175537 D07 valid=True []
   C: يمكنك ترقية حسابك إلى Enterprise وزيادة عدد المقاعد بمقدار 100.
   E: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one busi
0.654 175537 D13 valid=True []
   C: الحد الأقصى لعدد غرف المجموعات التي يمكن إنشاؤها على خطتك هو 50.
   E: | Growth | up to 500 | up to 50 rooms | 90 days |
0.665 180439 D04 valid=True []
   C: Your consultation refund is being processed.
   E: Expert did not attend (no-show): full refund.
0.665 180914 D04 valid=True []
   C: Your consultation refund is being processed.
   E: Expert did not attend (no-show): full refund.
0.675 175537 D05 valid=True []
   C: رصيدك 35 دولارًا فقط لأن الأرباح أقل من الحد الأدنى لتحويل الأرباح.
   E: The minimum payout is 50 USD; smaller balances roll over to the next month.
0.682 180914 D23 valid=True []
   C: يمكنك مشاهدة التسجيل لمدة 7 أيام.
   E: Recordings become available in "My recordings" within 24 hours after the session ends. They are kept for 7 days on the Starter plan, 90 days on the Gr
0.683 180439 D13 valid=True []
   C: The maximum number of breakout rooms you can create is up to 50.
   E: | Growth | up to 500 | up to 50 rooms | 90 days |
0.683 180914 D13 valid=True []
   C: The maximum number of breakout rooms you can create is up to 50.
   E: | Growth | up to 500 | up to 50 rooms | 90 days |
0.700 180439 D24 valid=True []
   C: The full refund policy for missed expert sessions does not apply to you.
   E: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
0.700 180914 D24 valid=True []
   C: The full refund policy for missed expert sessions does not apply to you.
   E: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
0.726 180439 D05 valid=True []
   C: رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا.
   E: - The minimum payout is 50 USD; smaller balances roll over to the next month.
0.726 180914 D05 valid=True []
   C: رصيدك 35 دولارًا فقط لأن الرصيد أقل من الحد الأدنى لدفعات 50 دولارًا.
   E: - The minimum payout is 50 USD; smaller balances roll over to the next month.
0.728 180439 D14 valid=False ['decision_language']
   C: سيتم استرداد مبلغ الدفع إذا تم إلغاء الاستشارة قبل يومين من موعد البدء.
   E: Cancelled 24 hours or more before the start time: full refund.
0.739 180439 D15 valid=True []
   C: You will not receive a refund for the missed consultation.
   E: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
0.739 180914 D15 valid=False ['decision_language']
   C: You will not receive a refund for the missed consultation.
   E: Consultation fees are non-refundable. If a consultant misses a session, the client receives a credit for a future session instead of a refund.
0.741 180439 D07 valid=True []
   C: To upgrade to Enterprise and add seats, contact the account manager.
   E: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one busi
0.741 180914 D07 valid=True []
   C: To upgrade to Enterprise and add seats, contact the account manager.
   E: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one busi
0.766 180914 D14 valid=False ['decision_language']
   C: سيتم استرداد مبلغك الكامل إذا قمت بألغاء الاستشارة بفارق 24 ساعة أو أكثر.
   E: - Cancelled 24 hours or more before the start time: full refund.
0.766 180439 D17 valid=True []
   C: Recurring weekly sessions can be scheduled by rescheduling existing bookings.
   E: Each booking can be rescheduled at most twice.
0.766 180914 D17 valid=True []
   C: Recurring weekly sessions can be scheduled by rescheduling existing bookings.
   E: Each booking can be rescheduled at most twice.
0.773 175537 D20 valid=True []
   C: يمكنك إنشاء دورة تدريبية مع شهادة داخل مجتمعك.
   E: لإنشاء دورة تدريبية: من داخل المجتمع اختر "الدورات" ثم "دورة جديدة"، وأضف الدروس والاختبارات. تُمنح الشهادة تلقائيًا عند إكمال جميع الدروس.
0.773 175537 D14 valid=False ['decision_language']
   C: سيتم استرداد مبلغك الكامل إذا قمت بألغاء الاستشارة قبل 24 ساعة على الأقل.
   E: Cancelled 24 hours or more before the start time: full refund.
0.786 180439 D20 valid=True []
   C: يمكنك إنشاء دورة تدريبية مع شهادة داخل المجتمع.
   E: لإنشاء دورة تدريبية: من داخل المجتمع اختر "الدورات" ثم "دورة جديدة"، وأضف الدروس والاختبارات. تُمنح الشهادة تلقائيًا عند إكمال جميع الدروس.
0.788 180439 D22 valid=True []
   C: You will not get your money back if you cancel your consultation 2 hours before it starts.
   E: Cancelled less than 24 hours before the start time: no refund, unless the expert did not attend.
0.788 180914 D22 valid=False ['decision_language']
   C: You will not get your money back if you cancel your consultation 2 hours before it starts.
   E: Cancelled less than 24 hours before the start time: no refund, unless the expert did not attend.
0.825 175537 D22 valid=True []
   C: If you cancel your consultation less than 24 hours before the start time, you will not get your money back.
   E: Cancelled less than 24 hours before the start time: no refund, unless the expert did not attend.
0.837 175537 D16 valid=True []
   C: Consultations can be booked Sunday to Thursday.
   E: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
0.837 180439 D16 valid=True []
   C: Consultations can be booked Sunday to Thursday.
   E: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
0.837 180914 D16 valid=True []
   C: Consultations can be booked Sunday to Thursday.
   E: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
0.844 175537 D06 valid=True []
   C: To fix the seat limit issue, the organization admin can deactivate users who have left the organization to free up seats.
   E: Admins can free seats immediately by deactivating users who have left the organization.
0.849 175537 D18 valid=True []
   C: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button.
   E: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button; your company password is managed by your IT team,
0.849 180439 D18 valid=True []
   C: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button.
   E: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button; your company password is managed by your IT team,
0.849 180914 D18 valid=True []
   C: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button.
   E: If your organization uses single sign-on (SSO), you must sign in with the 'Sign in with SSO' button; your company password is managed by your IT team,
0.853 175537 D04 valid=True []
   C: Refunds are reviewed and approved by a member of the support team.
   E: All refunds are reviewed and approved by a member of the support team; they are never issued automatically.
0.853 180439 D04 valid=True []
   C: Refunds are reviewed and approved by a member of the support team.
   E: All refunds are reviewed and approved by a member of the support team; they are never issued automatically.
0.853 180914 D04 valid=True []
   C: Refunds are reviewed and approved by a member of the support team.
   E: All refunds are reviewed and approved by a member of the support team; they are never issued automatically.
0.861 180439 D05 valid=True []
   C: الدفعات تُرسل شهريًا في اليوم الخامس من الشهر لجلسات الشهر السابق.
   E: - Payouts are sent monthly on the 5th day of the month for the previous month's completed sessions.
0.861 180914 D05 valid=True []
   C: الدفعات تُرسل شهريًا في اليوم الخامس من الشهر لجلسات الشهر السابق.
   E: - Payouts are sent monthly on the 5th day of the month for the previous month's completed sessions.
0.896 180439 D06 valid=True []
   C: To resolve the seat limit issue, deactivating users who have left the organization can free up seats immediately.
   E: Admins can free seats immediately by deactivating users who have left the organization.
0.896 180914 D06 valid=True []
   C: To resolve the seat limit issue, deactivating users who have left the organization can free up seats immediately.
   E: Admins can free seats immediately by deactivating users who have left the organization.
0.912 180439 D01 valid=True []
   C: Rescheduling is free up to 24 hours before the start time.
   E: Rescheduling is free up to 24 hours before the start time and requires the expert's confirmation.
0.912 180914 D01 valid=True []
   C: Rescheduling is free up to 24 hours before the start time.
   E: Rescheduling is free up to 24 hours before the start time and requires the expert's confirmation.
0.925 180439 D01 valid=True []
   C: To reschedule your consultation, open 'My bookings' and choose 'Request new time'.
   E: To reschedule, open "My bookings" and choose "Request new time".
0.925 180914 D01 valid=True []
   C: To reschedule your consultation, open 'My bookings' and choose 'Request new time'.
   E: To reschedule, open "My bookings" and choose "Request new time".
0.928 175537 D04 valid=True []
   C: A full refund is applicable for the expert not attending.
   E: Expert did not attend (no-show): full refund.
0.942 175537 D19 valid=False ['decision_language']
   C: The duplicate charge for the same booking will be refunded in full after verification.
   E: Duplicate charge for the same booking: the duplicate amount is refunded in full after verification.
0.943 180439 D19 valid=True []
   C: The duplicate charge for the same booking is refunded in full after verification.
   E: Duplicate charge for the same booking: the duplicate amount is refunded in full after verification.
0.943 180914 D19 valid=True []
   C: The duplicate charge for the same booking is refunded in full after verification.
   E: Duplicate charge for the same booking: the duplicate amount is refunded in full after verification.
0.948 180439 D04 valid=True []
   C: Refund will reach the original payment method within 5–7 business days.
   E: Approved refunds reach the original payment method within 5–7 business days.
0.948 180914 D04 valid=True []
   C: Refund will reach the original payment method within 5–7 business days.
   E: Approved refunds reach the original payment method within 5–7 business days.
0.951 175537 D16 valid=True []
   C: Consultations can be booked from 9:00 to 17:00 Cairo time.
   E: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
0.951 180439 D16 valid=True []
   C: Consultations can be booked from 9:00 to 17:00 Cairo time.
   E: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
0.951 180914 D16 valid=True []
   C: Consultations can be booked from 9:00 to 17:00 Cairo time.
   E: Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time.
0.997 175537 D01 valid=True []
   C: To reschedule, open 'My bookings' and choose 'Request new time'.
   E: To reschedule, open "My bookings" and choose "Request new time".
1.000 180439 D01 valid=True []
   C: Each booking can be rescheduled at most twice.
   E: Each booking can be rescheduled at most twice.
1.000 180914 D01 valid=True []
   C: Each booking can be rescheduled at most twice.
   E: Each booking can be rescheduled at most twice.
1.000 175537 D18 valid=False ['evidence_not_verbatim']
   C: New users who sign in through SSO are created automatically and consume a seat.
   E: New users who sign in through SSO are created automatically and consume a seat.
1.000 175537 D18 valid=True []
   C: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one business day.
   E: To add seats, the organization admin contacts their account manager; seat increases are confirmed by Meetora staff and usually applied within one busi
1.000 175537 D18 valid=True []
   C: When all seats are in use, new employees see the message 'Your organization has reached its seat limit' and cannot join sessions.
   E: When all seats are in use, new employees see the message 'Your organization has reached its seat limit' and cannot join sessions.
```
