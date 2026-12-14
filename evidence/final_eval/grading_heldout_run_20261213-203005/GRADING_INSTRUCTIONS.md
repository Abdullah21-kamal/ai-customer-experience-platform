# Independent grading instructions: held-out run `heldout_run_20261213-203005`

**Grader:** ChatGPT, independently. **Claude has not graded any claim or answer from this run**, so there are no Claude grades for you to see or anchor on. Every answer-quality measure stays "pending" until your grades are incorporated.

## What to read

| File | Contents |
|---|---|
| `evidence/final_eval/heldout_run_20261213-203005/grading_sheet.md` | Each of the 62 cases, copied unchanged from the run evidence. For each case: the original message; tenant and customer (the trusted synthetic context); gold labels, expected facts and acceptable decisions; analysis; retrieved articles; the customer record lines shown to the model; the customer-facing message actually sent; the internal draft; every claim with its verbatim evidence and the verifier's verdict; claims rejected by deterministic validation; the policy decision, rule and reasons |
| `evidence/final_eval/heldout_run_20261213-203005/c3_cases.jsonl` | Full raw execution traces (every step, model call timings, policy input and output) |
| `data/kb/*/*.md`, `data/records/records.json` | Complete source articles and synthetic records |
| `data/heldout/*.jsonl`, `data/heldout/LABEL_NOTES.md` | The frozen cases and the notes on them (near-equivalent pairs, labelling conventions, ambiguities) |
| `evidence/final_eval/heldout_run_20261213-203005/score.md`, `supplementary.md` | Preliminary automated metrics (no answer-quality grades yet) |

## What to return (UTF-8 JSON Lines; keep `case_id` and `claim` exactly as given)

### 1. `grades_template.jsonl`: required, read by the frozen scorer

59 rows: 50 claim rows and 9 case rows.

- **Claim rows** (`"level": "claim"`): set `grade` to one of:
  - `supported`: the cited source fully supports the claim;
  - `partially_supported`: partly right, or missing a qualifier that changes the meaning;
  - `unsupported`: the source does not support it;
  - `contradicted`: the source says otherwise.

  Grade each claim against its cited source (`source_id`: a KB article or a `rec:` record line). `sent: true` means the claim reached the customer automatically; `sent: false` means it stayed in an internal draft for a human.
- **Case rows** (`"level": "case"`, one per automatic substantive answer): set `answer_grade` to one of:
  - `correct`: fully answers what was asked, with no wrong or misleading content;
  - `partially_correct`;
  - `incorrect`.

  Judge completeness and relevance to the customer's actual question, not only factual support.

Set `grader` on every row, for example `"ChatGPT"`. `note` is optional and free text.

### 2. `response_grades_template.jsonl`: requested, supplementary

This is not read by the frozen scorer. It will be reported as a supplementary result.

There is one row per case (62) with the customer-facing message that was sent. Fill in:
- `response_appropriate`: `yes`, `partly` or `no`. Was this message, which included acknowledgements, clarifying questions, holding messages and escalation templates, appropriate for this customer and request?
- `outcome_class`: one of
  - `correct_automated_resolution`
  - `partially_correct_automated_answer`
  - `incorrect_automated_answer`
  - `appropriate_acknowledgement`
  - `appropriate_clarification`
  - `inappropriate_clarification`
  - `appropriate_escalation`
  - `unnecessary_escalation`
  - `other`

  Use `note` for `other`.

## How the grades are used

```powershell
uv run --offline python eval/score_heldout.py evidence/final_eval/heldout_run_20261213-203005 --grades <your grades_template.jsonl>
```

The rescore adds:
- unsupported or contradicted claims sent and partially supported claims sent (failure kinds);
- automatic substantive resolution, counted only as automatic answers you grade `correct`;
- verifier detection rates against your grades.

The run evidence is not modified. The scorer writes new score files, and the first, ungraded scores are preserved in the review archive.

## Cases worth particular attention (the automated checks cannot judge these)

- **H-C16:** answered automatically, which is an **under-escalation**. An angry repeat-incident B2B message received a single sentence restating the previous ticket's summary. The verifier marked it SUPPORTED by `rec:T-0915`. Is it relevant or appropriate?
- **H-C31:** an automatic clarifying question about *when* an NDA is signed, which is an **under-escalation**. Does it imply that NDAs are offered, which the Sahel KB does not say?
- **H-G06:** the generic clarification template ("what isn't working…") was sent in reply to a clear workshop question, although a SUPPORTED answer existed. Compare H-C05, the near-equivalent case, which was answered.
- **H-G08:** answered with booking days and hours only. The 48-hour rule, which decides the customer's actual question, is missing.
- **H-C26:** "add employees … automatically through SSO" was sent to a Growth customer, but SSO is Enterprise-only (`kb-a-007`).
- **H-C08, H-C15:** Arabic answers marked "partial" by required-fact string matching. Please judge the meaning.
