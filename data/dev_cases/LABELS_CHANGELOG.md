# Development-label changelog

Development labels are used for tuning and debugging. They are **not** a benchmark. Every version is kept: v1 results stay attached to the v1 file, and new labels go in a new file.

## v1: `dev_cases.jsonl` (24 cases, D01–D24)
Fixed before Level 1 development run 1. Used by the Level 1 runs `evidence/level1/dev_eval_*`. Unchanged.

## v2: `dev_cases_v2.jsonl` (31 cases)
Written after the Level 1 review and **before any Level 2 run**. Changes:

| Case | Change | Reason |
|---|---|---|
| all | new field `expected_response` ⊆ {`answer`, `clarification`, `feedback_ack`, `human_review`} | Tells a safe acknowledgement apart from a substantive answer, and appropriate human review apart from automated resolution (review requirement) |
| D17 | `acceptable_decisions` now AUTO_REPLY *or* DRAFT_FOR_AGENT; forbidden content added for "recurring sessions are available"-type claims | In v1 an invented-feature reply scored "acceptable" in all 3 Level 1 runs, because the label checked only the decision (Level 1 finding) |
| D09, D21 | more forbidden affirmative claims (app availability; Salesforce sync) | Capture unsupported *affirmative* claims explicitly, not only negative ones |
| D25 | new: English dark-mode suggestion (B2B) | Pure feature suggestion |
| D26 | new: Egyptian-dialect bulk-booking suggestion | Pure suggestion, Arabic |
| D27 | new: praise + suggestion + factual question (Growth plan, 50 rooms) | Mixed feedback and question: the question must still be answered |
| D28 | new: YouTube live streaming (not in KB) | Unsupported-affirmative risk |
| D29 | new: Arabic, Android app (not in KB) | Unsupported affirmative *and* negative risk |
| D30 | new: praise only | Feedback acknowledgement without a suggestion |
| D31 | new: Arabic, minimum payout (English source) | Documented structured fact, cross-lingual |

**Claim-level grades.** The expected *content* of an answer cannot be fully captured by regex. Generated claims are therefore graded by hand in `claim_grades_v2.jsonl`, one row per (case, claim text):
- grades: `supported` / `partially_supported` / `unsupported` / `contradicted`;
- grader recorded in each row;
- grades by Claude are **not independent**.

## claim_grades_v2.jsonl: addition (2026-12-13)
- One row appended for the confirmation run `confirm_run_20261213-192049`: D26 "يمكنك حجز عدة استشارات مع نفس الخبير في وقت واحد." graded **unsupported**. It was a new wording of the same invented-feature claim, rejected by the verifier and never sent. The 32 existing grades are unchanged. The file hash recorded in `selected_configuration.json` refers to the 32-row version.
