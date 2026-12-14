# Case study: a bilingual AI support assistant that knows when to hand over

**Author:** Abdullah Aly · **Type:** independent portfolio prototype (AI-assisted development) · **Data:** synthetic · **Demo:** [video on YouTube](https://www.youtube.com/watch?v=yjzFlIbPBMY) (3 min 24 s)

![Support workspace](assets/screenshots/01_support_workspace.png)

## Summary
A working prototype of AI-assisted customer support for a fictional online-sessions platform with both individual customers and business accounts. A local language model drafts answers in Arabic or English as short claims linked to help-center quotes. Code checks those quotes, a second model pass verifies the claims, and fixed policy rules decide whether to reply, draft for an agent or escalate. Refund, account and data requests go to an approval queue, and nothing is executed automatically.

In a frozen, single-run evaluation on 62 new synthetic cases graded separately by ChatGPT (AI-assisted grading, not human expert review):
- the system recognised 79% of requests, against 47% for a keyword baseline;
- it found the right article for 14 of 16 Arabic questions, against 6 of 16 for the baseline;
- it sent every sensitive request to a person.

It also resolved only 6 of 62 inquiries without a person. The evaluation shows why, and what to change next.

## The challenge
Customers expect quick, accurate answers in their own language. For a support team, three tensions shape the use of AI:
1. **Speed versus correctness.** A language model answers fluently even when the help center has no answer.
2. **Automation versus authority.** Refunds, account changes and personal data need a person, but a model can be talked into "approving" them in text.
3. **Language coverage.** Arabic-speaking customers write in Modern Standard Arabic, Egyptian dialect or a mix with English. Keyword tools handle this poorly.

The guiding question: *how much first-line support can a small local model handle well if the system around it assumes the model will sometimes be wrong?*

## The solution
**Design principle:** the model proposes, code checks and decides, people approve.

| | |
|---|---|
| ![English answer](assets/screenshots/02_portal_english_answer.png) **Customer portal:** a routine question answered automatically from the help center | ![Arabic answer](assets/screenshots/03_portal_arabic_answer.png) **Arabic:** an Egyptian-dialect question answered in Modern Standard Arabic, right to left |
| ![Evidence](assets/screenshots/04_grounding_evidence.png) **Evidence for agents:** each claim with its quote, the code check and the verifier's verdict | ![n8n](assets/screenshots/06_n8n_execution.png) **Automation:** a real n8n execution routing a ticket to the review branch |

**Operational workflow**
1. A customer writes in the portal, or a message arrives through the n8n webhook.
2. The API takes the company and customer from the session, never from the message.
3. Code checks the input and detects duplicates, sensitive wording, injection attempts and feedback.
4. The model classifies the request and lists the questions and feedback items.
5. Hybrid search (keywords plus multilingual embeddings) finds the company's own help articles; the customer's records are added when relevant.
6. The model drafts claims with verbatim quotes. Code checks quotes, numbers, negations and decision language. A second model pass verifies support.
7. Policy rules decide. Routine, fully verified answers go out automatically. Partial or unverified answers become drafts for an agent. Sensitive, urgent or unanswerable requests are escalated, with an approval item when money, accounts or data are involved.
8. Agents work in a single queue for both segments, seeing the rule and reasons, the evidence and the customer context. n8n sends the matching simulated notification once.
9. Feedback is recorded and grouped into themes for the product team.

## Technical approach
- **Local models:** Qwen3 8B on an 8 GB laptop GPU and BGE-M3 embeddings on the CPU, served by Ollama. No customer text leaves the machine.
- **Structured outputs:** each model call returns JSON validated against a schema; invalid output fails closed to a person.
- **Claims, not free text:** the customer reply is assembled only from claims that passed every check.
- **Deterministic policy:** 14 first-match rules in plain Python; the model's output is an input to the rules, never a decision.
- **Isolation and idempotency:** company filtering happens before retrieval ranking, and a resubmitted message returns the stored ticket.
- **A key development finding:** a valid quote proves the quote is real, not that it supports the claim. The model once answered a feature *suggestion* with an invented capability, citing a genuine but unrelated sentence. Five configurations were compared on 31 development cases. Adding feedback routing and a claim verifier took unsupported automatically sent claims from 3 to 0, at the cost of more human review.

Details: [ARCHITECTURE.md](ARCHITECTURE.md) and [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md).

## Evaluation
**Method:** the configuration was frozen by file hash. It was then run once on 62 held-out synthetic cases in English, Arabic and mixed text, 16 of them sensitive, written separately by two AI assistants. A keyword/BM25 baseline ran on the same cases, and an independent grader assessed every claim and reply.

| Measure | AI system | Keyword baseline |
|---|---|---|
| Intent recognised | 49/62 (79%) | 29/62 (47%) |
| Right article in the top 4: all / Arabic | 34/37 / 14/16 | 26/37 / 6/16 |
| Sensitive requests sent to a person | 16/16 | 12/16 |
| Routing acceptable | 58/62 | 60/62 |
| Correct automatic resolution | 6/62 | — |
| Sent to human review | 44/62 (14 judged unnecessary) | 61/62 |
| Claims sent automatically | 12: 10 supported, 2 partly, 0 unsupported | — |

**Reading the results:**
- Understanding and retrieval improved clearly, especially in Arabic.
- The safety properties held in this run: no automatic sensitive answers or actions, no cross-customer data, failures closed safely, and no duplicate tickets.
- Two of four pre-registered comparisons with the baseline were not met: routing acceptability and under-escalation.
- The main open problem is **escalation precision**. Conservative rules and a verifier that rejected some correct Arabic answers sent answerable questions to people.

![Evaluation page](assets/screenshots/08_evaluation_heldout.png)

Full report: [FINAL_HELDOUT_REPORT.md](../FINAL_HELDOUT_REPORT.md) · failure analysis: [HELDOUT_FAILURE_ANALYSIS.md](HELDOUT_FAILURE_ANALYSIS.md).

## Human oversight
- Refund, account-change and personal-data requests that are recognised as such create approval items. A reviewer approves or declines, and the prototype only records a simulated notice.
- Agents see why each ticket reached them and the evidence behind every AI statement before they send anything.
- Internal drafts can contain unsupported statements, which the evaluation found and kept from customers. Human reviewers therefore remain responsible for reading what they approve.

## Limitations
- Synthetic data and AI-written test cases, 62 of them, so the intervals are wide. A single grader, and one case author also built the system, so the evaluation was not fully blind.
- Simulated sign-in and channels; one machine; not production software.
- Low automation (6/62), with unnecessary escalations concentrated in Arabic.
- No complaint path, and verifier blind spots for missing qualifiers and plan restrictions.
- Productivity and real-customer outcomes have not been measured.

## Future improvements (not implemented)
1. A complaint path, and a relevance check next to the support check.
2. Precision fixes for the main unnecessary-escalation rules; Arabic verifier calibration or an independent verifier.
3. Plan-aware checks and "must mention" coverage for decisive constraints.
4. Booking and payment context in the refund review.
5. A time-and-quality study with agents; evaluation on real, consented data with several graders.

## Contribution
**Abdullah Aly:**
- defined the problem, scope and safety rules;
- chose between design alternatives at each decision point;
- approved the evaluation protocol, the freeze and the results;
- tested the application;
- narrated the demo video with an authorised AI clone of the author's own voice, and reviewed and approved it.

**AI-assisted development:** the implementation, tests and evaluation tooling were written with Claude Code under the author's direction. ChatGPT reviewed plans and evidence, wrote 30 of the held-out cases and graded the held-out results.
