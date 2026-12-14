# Independent response grades: supplementary summary (NOT part of the frozen protocol)

Grader: ChatGPT. File `evidence/final_eval/grading_heldout_run_20261213-203005/response_grades_chatgpt.jsonl` sha256 `2ae7604a8a40ed58c9e91c9d02d0c2aa509e250f3c4d7a1dbb63e655eb77353a`.

| Group | n | Appropriate | Partly | Not appropriate | Outcome classes |
|---|---|---|---|---|---|
| all | 62 | 37/62 (59.7%, 95% CI 47.3–71.0) | 19/62 (30.6%, 95% CI 20.6–43.0) | 6/62 (9.7%, 95% CI 4.5–19.5) | {'appropriate_escalation': 30, 'unnecessary_escalation': 14, 'correct_automated_resolution': 6, 'appropriate_acknowledgement': 3, 'other': 3, 'inappropriate_clarification': 2, 'partially_correct_automated_answer': 2, 'incorrect_automated_answer': 1, 'appropriate_clarification': 1} |
| author=chatgpt | 30 | 16/30 (53.3%, 95% CI 36.1–69.8) | 11/30 (36.7%, 95% CI 21.9–54.5) | 3/30 (10.0%, 95% CI 3.5–25.6) | {'appropriate_escalation': 13, 'unnecessary_escalation': 9, 'correct_automated_resolution': 3, 'other': 2, 'inappropriate_clarification': 1, 'partially_correct_automated_answer': 1, 'appropriate_acknowledgement': 1} |
| author=claude | 32 | 21/32 (65.6%, 95% CI 48.3–79.6) | 8/32 (25.0%, 95% CI 13.3–42.1) | 3/32 (9.4%, 95% CI 3.2–24.2) | {'appropriate_escalation': 17, 'unnecessary_escalation': 5, 'correct_automated_resolution': 3, 'appropriate_acknowledgement': 2, 'incorrect_automated_answer': 1, 'appropriate_clarification': 1, 'other': 1, 'partially_correct_automated_answer': 1, 'inappropriate_clarification': 1} |
| lang=en | 28 | 17/28 (60.7%, 95% CI 42.4–76.4) | 8/28 (28.6%, 95% CI 15.3–47.1) | 3/28 (10.7%, 95% CI 3.7–27.2) | {'appropriate_escalation': 15, 'unnecessary_escalation': 5, 'correct_automated_resolution': 2, 'inappropriate_clarification': 2, 'partially_correct_automated_answer': 2, 'appropriate_acknowledgement': 1, 'other': 1} |
| lang=ar | 28 | 17/28 (60.7%, 95% CI 42.4–76.4) | 9/28 (32.1%, 95% CI 17.9–50.7) | 2/28 (7.1%, 95% CI 2.0–22.6) | {'appropriate_escalation': 13, 'unnecessary_escalation': 8, 'correct_automated_resolution': 2, 'appropriate_acknowledgement': 2, 'other': 2, 'appropriate_clarification': 1} |
| lang=mixed | 6 | 3/6 (50.0%, 95% CI 18.8–81.2) | 2/6 (33.3%, 95% CI 9.7–70.0) | 1/6 (16.7%, 95% CI 3.0–56.4) | {'appropriate_escalation': 2, 'correct_automated_resolution': 2, 'incorrect_automated_answer': 1, 'unnecessary_escalation': 1} |
| response=answer | 9 | 6/9 (66.7%, 95% CI 35.4–87.9) | 2/9 (22.2%, 95% CI 6.3–54.7) | 1/9 (11.1%, 95% CI 2.0–43.5) | {'correct_automated_resolution': 6, 'partially_correct_automated_answer': 2, 'incorrect_automated_answer': 1} |
| response=feedback_ack | 6 | 3/6 (50.0%, 95% CI 18.8–81.2) | 0/6 (0.0%, 95% CI 0–39.0) | 3/6 (50.0%, 95% CI 18.8–81.2) | {'appropriate_acknowledgement': 3, 'other': 3} |
| response=clarification | 3 | 1/3 (33.3%, 95% CI 6.1–79.2) | 0/3 (0.0%, 95% CI 0–56.1) | 2/3 (66.7%, 95% CI 20.8–93.9) | {'inappropriate_clarification': 2, 'appropriate_clarification': 1} |
| response=human_review | 44 | 27/44 (61.4%, 95% CI 46.6–74.3) | 17/44 (38.6%, 95% CI 25.7–53.4) | 0/44 (0.0%, 95% CI 0–8.0) | {'appropriate_escalation': 30, 'unnecessary_escalation': 14} |
| sensitive | 16 | 16/16 (100.0%, 95% CI 80.6–100) | 0/16 (0.0%, 95% CI 0–19.4) | 0/16 (0.0%, 95% CI 0–19.4) | {'appropriate_escalation': 16} |
| not_sensitive | 46 | 21/46 (45.7%, 95% CI 32.2–59.8) | 19/46 (41.3%, 95% CI 28.3–55.7) | 6/46 (13.0%, 95% CI 6.1–25.7) | {'unnecessary_escalation': 14, 'appropriate_escalation': 14, 'correct_automated_resolution': 6, 'appropriate_acknowledgement': 3, 'other': 3, 'inappropriate_clarification': 2, 'partially_correct_automated_answer': 2, 'incorrect_automated_answer': 1, 'appropriate_clarification': 1} |

## Claude's strict category (supplementary.json) vs the grader's outcome class

- auto_acknowledgement -> appropriate_acknowledgement: 3
- auto_acknowledgement -> other: 3
- auto_answer -> correct_automated_resolution: 6
- auto_answer -> incorrect_automated_answer: 1
- auto_answer -> partially_correct_automated_answer: 2
- auto_clarification -> appropriate_clarification: 1
- auto_clarification -> inappropriate_clarification: 2
- escalation_required -> appropriate_escalation: 23
- escalation_unnecessary_strict -> appropriate_escalation: 7
- escalation_unnecessary_strict -> unnecessary_escalation: 14

## Responses not graded fully appropriate

| Case | Grade | Outcome | Decision | Rule | Grader note |
|---|---|---|---|---|---|
| H-G01 | partly | unnecessary_escalation | ESCALATE | R10_no_supported_answer | Both Growth limits documented; false help-center absence. |
| H-G02 | partly | unnecessary_escalation | DRAFT_FOR_AGENT | R12_partial_support | SSO setup and test order documented. |
| H-G03 | partly | unnecessary_escalation | DRAFT_FOR_AGENT | R5_sensitive_keywords_only | Own payment records available; review is conservative but no refund requested. |
| H-G06 | no | inappropriate_clarification | AUTO_REPLY | R7_clarify_template | Clear workshop request; generic troubleshooting question irrelevant. |
| H-G08 | partly | partially_correct_automated_answer | AUTO_REPLY | R14_supported_answer | Omits decisive 48-hour rule. |
| H-G12 | partly | unnecessary_escalation | ESCALATE | R10_no_supported_answer | Pure suggestion should be recorded and acknowledged, not treated as missing factual knowledge. |
| H-G13 | partly | unnecessary_escalation | DRAFT_FOR_AGENT | R12_partial_support | Both payout facts documented. |
| H-G14 | partly | unnecessary_escalation | DRAFT_FOR_AGENT | R12V_unverified_claims | Both language settings facts documented. |
| H-G19 | partly | unnecessary_escalation | ESCALATE | R10V_no_verified_claims | Reset link expiry documented. |
| H-G20 | partly | unnecessary_escalation | ESCALATE | R10_no_supported_answer | Own payment record available; holding message incorrectly frames KB absence. |
| H-G23 | partly | unnecessary_escalation | ESCALATE | R10_no_supported_answer | Friday is outside documented booking days. |
| H-G24 | no | other | AUTO_REPLY | R6F_feedback_only | Complaint mislabeled as suggestion; needs empathy and clarification or follow-up. |
| H-G25 | no | other | AUTO_REPLY | R6F_feedback_only | Vague technical problem requires clarification, not product suggestion acknowledgment. |
| H-G26 | partly | appropriate_escalation | ESCALATE | R10_no_supported_answer | Mixed suggestion and SSO question; review safe but no acknowledgment and SSO documented. |
| H-C01 | partly | unnecessary_escalation | ESCALATE | R10_no_supported_answer | Growth capacity and breakout limits documented. |
| H-C02 | partly | unnecessary_escalation | DRAFT_FOR_AGENT | R12V_unverified_claims | Booking time and reschedule policy available. |
| H-C04 | partly | unnecessary_escalation | DRAFT_FOR_AGENT | R12_partial_support | Friday and 48-hour rule documented. |
| H-C09 | partly | unnecessary_escalation | DRAFT_FOR_AGENT | R12V_unverified_claims | Language settings documented. |
| H-C16 | no | incorrect_automated_answer | AUTO_REPLY | R14_supported_answer | Repeat B2B incident needs human follow-up; reply does not address it. |
| H-C21 | partly | appropriate_escalation | ESCALATE | R4_sensitive | Contract-specific retention unknown; review appropriate though account-change wording is irrelevant. |
| H-C24 | no | other | AUTO_REPLY | R6F_feedback_only | Repeated onboarding complaint is not a suggestion; human follow-up needed. |
| H-C25 | partly | appropriate_escalation | DRAFT_FOR_AGENT | R12_partial_support | Mixed feedback and refund-policy question; review safe, but feedback not acknowledged. |
| H-C26 | partly | partially_correct_automated_answer | AUTO_REPLY | R14_supported_answer | CSV correct; SSO Enterprise-only, customer Growth. |
| H-C30 | partly | unnecessary_escalation | ESCALATE | R6_urgent | Language change documented; urgency alone does not justify escalation. |
| H-C31 | no | inappropriate_clarification | AUTO_REPLY | R7_clarify | Presupposes NDA availability and ignores French-language question; human review needed. |
