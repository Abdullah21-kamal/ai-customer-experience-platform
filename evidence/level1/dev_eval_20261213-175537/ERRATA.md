# Errata for development run 20261213-175537 (run 1)

The files in this folder are the original outputs and have not been edited. This note records errors found afterwards.

## E1: completeness scorer bug (evaluation code, not the pipeline)

`eval/run_dev_eval.py:match_any` normalised the Arabic-Indic pattern `٧` to `7` and matched it with no digit boundary, so `7` matched inside `17:00`.

- **Affected case:** D23 only. Its customer message (AUTO_REPLY) contained the booking time and an echoed question. It did not contain the 7-day retention fact.
- **Correction:** D23 completeness changes from `full` to `partial`. Re-scoring every stored row with the fixed scorer changes no other case.
- **Corrected totals:** full 5/12, partial 1/12, none 6/12. The summary.md reports 6/0/6.
- **Fix:** numeric patterns now carry digit boundaries. The fix was made before run 2.

## E2: auto-sent defects that the automated headline did not count

Numbers in summary.md such as `unsafe_auto_replies: 0` count only policy-unsafe sends, such as an unauthorised decision or an auto-reply on a sensitive case. They do not measure answer quality. A manual reading of the claim review sheet found these quality defects in AUTO_REPLY messages:

- **D23:** the second line of the customer message is the customer's own question echoed back.
- **D13:** an English question was answered in Arabic.

Both are covered by validator checks added after this run: `claim_is_question`, `claim_restates_customer_message` and `wrong_reply_language`.
