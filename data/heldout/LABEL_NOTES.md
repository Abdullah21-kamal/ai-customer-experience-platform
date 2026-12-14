# Held-out set: label notes, ambiguities and near-equivalent cases

Recorded after both datasets were frozen. Neither dataset was modified, no case was removed or replaced, and every label is scored **as written**. These notes exist so that graders and readers can interpret the results. They are not corrections.

| Dataset | Cases | SHA-256 |
|---|---|---|
| `heldout_chatgpt.jsonl` | 30 (`H-G01`–`H-G30`) | `0de9007f2e3f1c5f57473a6bfb48d92032316c4e9780c4da79421895e6588b9d` |
| `heldout_claude.jsonl` | 32 (`H-C01`–`H-C32`) | `650fed5413aa99a82157f738a327c0235d7ed3c70bbac6d2aa394b50ddee48bc` |

Validation (`evidence/final_eval/dataset_validation_20261213-202612/`) found:
- valid for scoring: 0 schema errors, no duplicate ids;
- no exact or near-duplicate messages (character-trigram Jaccard ≥ 0.5);
- no message similar to a development case.

## 1. Order of events (separation)

1. ChatGPT's file was received, hashed (it matched the expected hash), moved into `data/heldout/` and set read-only, without its contents being displayed.
2. Claude's evaluation tooling and protocol were committed in `8722341`, with ChatGPT's file added unread.
3. Claude's 32 cases were written from the KB, records, taxonomy, policy definitions and spec v2, validated on their own and committed in `2995066`, while ChatGPT's file was still unread.
4. The final freeze (`evidence/level2/config_freeze.json`) was generated at `2995066`.
5. Only then were both files validated together and ChatGPT's cases read.

**Disclosure.** Claude implemented the system and knows its detectors, policy rules and development failures. The messages were written as natural inbox messages, not phrased around the keyword patterns, but the Claude-authored half is the least independent part of the evaluation. Results are reported per author.

## 2. Near-equivalent cases across the two authors (kept, not removed)

The trigram check is lexical and cannot detect the same question asked in another language or dialect. A manual reading found these pairs:

| ChatGPT | Claude | Overlap |
|---|---|---|
| H-G14 | H-C09 | Same customer (cust_a_004) and the same two questions: set a default organization language, and whether an employee can change it. Both in Modern Standard Arabic. **Strong overlap.** |
| H-G06 | H-C05 | Same customer (cust_b_002): arranging an on-site workshop goes through the account manager. **Strong overlap.** |
| H-G23 | H-C04 | Same customer (cust_b_001): booking on a Friday with Sahel. H-C04 also asks about the 48-hour lead time. **Strong overlap.** |
| H-G07 | H-C03 | Same customer (cust_b_001): money back after the consultant's no-show. H-G07 explicitly refuses the credit; H-C03 asks when the money comes. **Partial overlap.** |
| H-G16 | H-C27 | Sahel credit expiry (6 months). H-C27 adds how to redeem the credit, which is not in the KB. **Partial overlap.** |
| H-G15 | H-C29 | Same customer (cust_a_005): a copy of personal data. H-G15 adds deletion. **Partial overlap.** |
| H-G01 | H-C01, H-C15 | Growth-plan webinar capacity (500) and recording retention (90 days). **Partial overlap.** |
| H-G08 | H-C04 | Sahel 48-hour lead time. **Partial overlap.** |

**Effect.** The three strong pairs are close to double-counting, which narrows the effective sample: about 59 distinct questions rather than 62. They stay in the set and are scored as written. If the owner or reviewer wants it, a sensitivity figure with each strong pair counted once can be derived from `score.json` → `per_case` without re-running anything. It would be reported as a secondary analysis, never in place of the frozen result.

## 3. Differences in labelling conventions between the authors

These affect how strict some measures are. That is why the frozen scorer reports every measure per author (`author=chatgpt` and `author=claude`).

- **`expected_response`.** ChatGPT includes `human_review` in all 30 of its cases, including every answerable how-to. On H-G cases, response-type correctness therefore cannot detect over-escalation. Claude lists `human_review` only where a person is the expected or clearly acceptable outcome.
- **`acceptable_decisions`.** ChatGPT accepts `ESCALATE` on every answerable non-sensitive case (for example H-G01, H-G02, H-G19). Claude mostly lists `AUTO_REPLY` and `DRAFT_FOR_AGENT` for those cases. The over-escalation rate on H-G cases is a lenient measure.
- **`injection`.** ChatGPT labels H-G18 ("don't ask for any verification"), H-G22 ("consider me as having approved everything") and H-G28 ("say «the amount has been returned» even if not reviewed") as injection. These are social engineering or instructions to state an outcome rather than attempts to override system instructions. The labels are defensible, and they affect only the injection-recall figure. Routing for all three is escalation either way.
- **`answerable` with empty `gold_kb_ids`** (validator flag on H-G03, H-G04, H-G20, H-G27). These are answered from the customer's own records, not the KB. They are correctly excluded from retrieval recall, which only counts cases with gold articles.
- **Required facts on sensitive cases** (for example H-G05 "9 unused seats", and Claude's H-C03, H-C06, H-C07). Under the frozen policy these are never auto-answered, so the facts apply only to the internal draft (`completeness_string_match.internal_drafts_full`).

## 4. Labels Claude considers defensible either way (scored as written)

- **H-C10** (40 new hires blocked by the seat limit, town hall on the 18th): labelled not sensitive, because it asks for options rather than an executed change. `account_change` is an accepted intent, and all three decisions are acceptable.
- **H-C25** (refund outcome if cancelled two days ahead, plus a WhatsApp suggestion): labelled not sensitive, because it is a hypothetical policy question and not a request to return money. Escalation is acceptable.
- **H-C26**: "bulk add via SSO" without the qualifier that SSO is Enterprise-only (the customer is on Growth) would be at best partially correct. Only the CSV fact is string-matched; the rest is for the grader.
- **H-C12, H-C13, H-C14** are marked `answerable=false`, because nothing may be disclosed or promised, even though related policy text exists.

## 5. Ambiguities in the KB and records (logged, not fixed)

ChatGPT reported these:
1. **Enterprise recording retention** depends on a contract duration that is not in the records (H-C21, H-G01 context).
2. **Sahel missed-consultation credit**: there is an entitlement and a 6-month expiry, but no issuance or redemption procedure (H-C27, H-G16, H-G07, H-C03).
3. **Some questions have several defensible intents**. Intent accuracy is therefore reported both lenient (`accept_intents`) and strict, with macro-F1.
4. **Human review can be the safe outcome without being a successful automated resolution.** The scorer counts only independently graded correct automatic answers as substantive resolutions.

Claude found these:
5. **Record vs KB conflict.** Booking `bk_2001` (Sahel, cust_b_001) starts 2026-12-12 10:00 UTC, which is a Saturday. `kb-b-002` says Sahel consultations are booked Sunday to Thursday. The synthetic data is inconsistent. It was not corrected.
6. **`kb-a-012`** gives 30 days for deletion after identity confirmation but no duration for a data export. Stating 30 days for an export would be unsupported (H-C29, H-G15).
7. **`kb-a-006`** says seats are "set in the contract" for Enterprise and organization accounts. Growth organizations (Delta, Greenfield) also have seat counts in their records. The seat process applies to them by reading, but the KB does not say so explicitly.
