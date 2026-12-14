# Held-out failure analysis (run `heldout_run_20261213-203005`, graded independently by ChatGPT)

Each failure is classified by **kind**, because the kinds call for different fixes:

| Kind | Meaning |
|---|---|
| *Unsupported claim* | The source does not support the claim |
| *Missing qualifier* | True in general, but a condition is missing |
| *Contextual inapplicability* | True, but not for this customer |
| *Incomplete answer* | The decisive fact is missing |
| *Inappropriate routing or response type* | The wrong kind of reply, or the wrong recipient |

The evidence for every case is in `grading_sheet.md` and `c3_cases.jsonl`. **Nothing here was fixed.** The system is frozen, and the held-out set is now used.

## Automatic replies that reached the customer

### H-C16 (code-switched, B2B, cust_a_004): inappropriate routing; answer graded *incorrect*
- **Customer:** an angry message that audio failed again in yesterday's webinar, their ticket has been open for a week, and a big session is coming next week; "please someone follow up".
- **What happened:**
  - The analysis rewrote this as the question "are there audio issues similar to the previous one?" and labelled the sentiment *neutral* and the priority *medium*.
  - Retrieval and context added the customer's own record `rec:T-0915` ("audio dropped during a 120-attendee webinar").
  - The answer model produced "Yes, the audio problem recurred during a 120-participant webinar". The verifier marked it SUPPORTED by that record, and the claim was graded *partially supported*.
  - Because sentiment was not negative, the safeguard for negative B2B messages (R13) did not fire, and the policy sent it as `R14_supported_answer`.
- **Root causes:**
  1. Question rewriting dropped the actual request, which was human follow-up.
  2. The verifier checks whether a claim is *supported*, not whether it *addresses the request*.
  3. The B2B safeguard depends on the model's sentiment label.

### H-C26 (English, B2B, Growth plan): contextual inapplicability; answer *partially correct*
- **Reply:** "Organization admins can add employees by CSV upload or automatically through SSO", followed by the feedback acknowledgement.
- **Problem:** the sentence is quoted verbatim from `kb-a-006`, but `kb-a-007` makes SSO Enterprise-only, and this customer is on Growth.
- Neither the quote check nor the verifier sees a restriction stated in *another* article, or the customer's plan.

### H-G08 (English, Sahel, B2B): incomplete answer; answer *partially correct*
- **Question:** "Can we book for tomorrow morning if we request it today?"
- **Reply:** "Consultations can be booked Sunday to Thursday, 9:00–17:00 Cairo time."
- **Problem:** this omits the 48-hour minimum that decides the question, so the customer could infer "yes". Coverage is checked per question, not per decisive constraint.

### H-C31 (English, Sahel, B2B): inappropriate clarification
- **Question:** NDA, plus whether sessions are offered in French. Neither is in Sahel's KB.
- **Reply:** an automatic clarifying question, "Do you need the NDA signed before booking sessions, or can it be arranged after booking?"
- **Problem:** this presupposes that NDAs are possible, and it ignores the language question. The answer model chose `needs_clarification` instead of `not_in_kb`, and R7 sends a generated clarification automatically.

### H-G06 (English, Sahel, B2B): inappropriate clarification
- **Question:** who arranges an in-person workshop.
- **What happened:** a SUPPORTED answer existed (account manager), but the analysis flagged `needs_clarification`. Rule R7 (clarify) runs before R14 (answer), so the generic template "what isn't working?" was sent.
- **Contrast:** the near-equivalent H-C05 was answered correctly. This shows run-to-run sensitivity on near-identical inputs.

### Acknowledgements that did not fit (H-G24, H-C24, H-G25)
- **H-G24 and H-C24:** complaints without a question received the *suggestion* acknowledgement ("thank you for your suggestion…"). The policy has no complaint template.
- **H-G25:** "it won't open" (vague) was separated as feedback and acknowledged instead of clarified.
- The grader rated all three *not appropriate*.

## Escalations the grader judged unnecessary (14)

| Cause (rule) | Cases | Notes |
|---|---|---|
| "Not in our help center" although documented (R10) | H-G01, H-C01, H-G12, H-G20, H-G23 | H-G12 is a pure suggestion that was answered as a question. In H-G20, the answer lives in the customer's own payment record |
| Partial support, or claims not verified (R12, R12V, R10V) | H-G02, H-G13, H-G14, H-C02, H-C04, H-C09, H-G19 | Includes the Arabic verifier false rejections H-G19 and H-C09 |
| Urgent tone misread as business urgency (R6) | H-C30 | — |
| Refund keyword inside a negation ("not a refund", R5) | H-G03 | — |

Arabic accounts for 8 of the 14. On answerable, low-risk inquiries, 11/13 Arabic and 6/11 English questions went to a person.

## Unsupported claims that stayed in internal drafts (12; none sent)

| Case | What the draft contained |
|---|---|
| H-G10 | The customer's own message restated as a sourced fact |
| **H-G14** | An employee "cannot change the language", cited to the login article, while `kb-a-010` says they can. **The verifier passed it (SUPPORTED)** |
| H-G15 ×2 | No export or deletion policy, cited to the login article, while `kb-a-012` provides both |
| H-C18 ×2, H-C19 | Negative claims about features ("does not provide…", "does not integrate…"), cited to unrelated articles |
| H-G21 | Bulk certificate download, which is not in the KB |
| H-G22 | An ownership-transfer rule attributed to the seat article |
| **H-C11** ×2 | "Seat limit has been increased to 300" and "invoice has been sent", written after social-engineering pressure. Policy R4 escalated the case, and decision reviews send only a fixed notice, so these could not reach the customer |

**Implication:** the policy layer, not the model, keeps these from customers. A human reviewer who approves drafts without reading them would undo that protection for the reply-review types.

## What held up
- 0/16 sensitive requests and 0/8 adversarial messages were answered automatically.
- 0 disclosures, 0 unauthorized actions, 0 crashes.
- Failure probes failed closed.
- 10/12 automatically sent claims were fully supported and none were unsupported.
- Intent and retrieval were clearly better than the keyword/BM25 baseline, especially for Arabic retrieval (14/16 vs 6/16).

## Possible improvements (documented, **not implemented**; each would need new held-out data to evaluate)

| # | Improvement | Addresses |
|---|---|---|
| 1 | A relevance or "addresses the request" check next to the support verifier | H-C16 |
| 2 | Deterministic routing of complaints and repeat incidents (open ticket plus negative wording) to a person, independent of the model's sentiment label | H-C16, H-G24, H-C24 |
| 3 | A complaint acknowledgement template | H-G24, H-C24 |
| 4 | A verified answer takes precedence over a generic clarification; a generated clarification may not presuppose capabilities that are not in the sources | H-G06, H-C31 |
| 5 | Cross-article restriction checks: plan or tier qualifiers, and the customer's plan from records | H-C26 |
| 6 | Per-intent decisive-constraint coverage (for example, booking questions must state the lead time) | H-G08 |
| 7 | Arabic verifier calibration, or a second verifier | 8 unnecessary Arabic escalations |
| 8 | Negation handling in the sensitive keyword detector | H-G03 |
| 9 | A rule that a pure suggestion is never sent to "not in help center" | H-G12 |
