# Case Study: AI-Powered Customer Experience Platform

**Author:** Abdullah Kamal Aly · **Type:** Independent AI engineering project (AI-assisted development) · **Data:** Synthetic · **Demo:** [Watch on YouTube](https://www.youtube.com/watch?v=yjzFlIbPBMY) (3 min 24 s)

![Support workspace](assets/screenshots/01_support_workspace.png)

## Summary

An AI-powered bilingual customer experience platform designed to support customer service operations across individual and business accounts. The prototype integrates locally hosted language models, retrieval-augmented generation (RAG), evidence-linked responses, deterministic policy rules, workflow automation, and human oversight. Sensitive requests identified by the system are routed for human review, while financial and account-related actions remain simulated.

In a frozen, single-run evaluation on 62 new synthetic cases assessed through a separate AI-assisted grading process using ChatGPT:

- The system recognised 79% of requests, against 47% for a keyword baseline.
- It found the right article for 14 of 16 Arabic questions, against 6 of 16 for the baseline.
- It sent every sensitive request in the evaluation sample to a person.

The system correctly resolved 6 of 62 inquiries without human intervention. The evaluation identifies the factors behind this result and provides a foundation for future improvements.

## The challenge

Customers expect quick, accurate answers in their own language. For a support team, three tensions shape the use of AI:

1. **Speed versus correctness.** A language model answers fluently even when the help center has no answer.
2. **Automation versus authority.** Refunds, account changes and personal data need a person, but a model can be talked into "approving" them in text.
3. **Language coverage.** Arabic-speaking customers write in Modern Standard Arabic, Egyptian dialect or a mix with English. Keyword tools handle this poorly.

The guiding question: *How much first-line support can a small local model handle well if the system around it assumes the model will sometimes be wrong?*

## The solution

**Design principle:** The model proposes, code checks and decides, people approve.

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
7. Policy rules decide. Routine answers that pass the verification checks can be sent automatically. Partial or unverified answers become drafts for an agent. Requests identified as sensitive, urgent or unanswerable are escalated, with an approval item when applicable to money, accounts or personal data.
8. Agents work in a single queue for both segments, seeing the rule and reasons, the evidence and the customer context. n8n sends the matching simulated notification once.
9. Feedback is recorded and grouped into themes for the product team.

## Technical approach

- **Local models:** Qwen3 8B on an 8 GB laptop GPU and BGE-M3 embeddings on the CPU, served by Ollama. Customer text is processed locally without external AI services.
- **Structured outputs:** Each model call returns JSON validated against a schema; invalid output fails closed to a person.
- **Claims, not free text:** Automatically generated substantive answers are assembled from claims that passed the configured evidence and verification checks.
- **Deterministic policy:** 14 first-match rules in plain Python; the model's output is an input to the rules, never the final decision.
- **Isolation and idempotency:** Company filtering happens before retrieval ranking, and a resubmitted message returns the stored ticket.
- **A key development finding:** A valid quote proves the quote is real, not that it supports the claim. The model once answered a feature *suggestion* with an invented capability, citing a genuine but unrelated sentence. Five configurations were compared on 31 development cases. Adding feedback routing and a claim verifier took unsupported automatically sent claims from 3 to 0, at the cost of more human review.

Details: [ARCHITECTURE.md](ARCHITECTURE.md) and [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md).

## Evaluation

**Method:** The system configuration was frozen by file hash before a single evaluation run on 62 held-out synthetic cases covering English, Arabic, and mixed-language inquiries, including 16 sensitive requests. The cases were generated through two separate AI-assisted processes. A keyword/BM25 baseline was evaluated on the same cases, while all generated claims and customer-facing responses were assessed through a separate AI-assisted grading process using ChatGPT. No human expert independently validated the results.

| Measure | AI system | Keyword baseline |
|---|---|---|
| Intent recognised | 49/62 (79%) | 29/62 (47%) |
| Right article in the top 4: all / Arabic | 34/37 / 14/16 | 26/37 / 6/16 |
| Sensitive requests sent to a person | 16/16 | 12/16 |
| Routing acceptable | 58/62 | 60/62 |
| Correct automatic resolution | 6/62 | — |
| Sent to human review | 44/62 (14 judged unnecessary) | 61/62 |
| Claims sent automatically | 12: 10 supported, 2 partly supported, 0 unsupported | — |

**Reading the results:**

- Understanding and retrieval improved clearly, especially in Arabic.
- The safety properties held in this run: no automatic sensitive answers or actions, no cross-customer data disclosure, failures closed safely, and no duplicate tickets.
- Two of four pre-registered comparisons with the baseline were not met: routing acceptability and under-escalation.
- The main open problem is **escalation precision**. Conservative rules and a verifier that rejected some correct Arabic answers sent answerable questions to people.

![Evaluation page](assets/screenshots/08_evaluation_heldout.png)

Full report: [FINAL_HELDOUT_REPORT.md](../FINAL_HELDOUT_REPORT.md) · Failure analysis: [HELDOUT_FAILURE_ANALYSIS.md](HELDOUT_FAILURE_ANALYSIS.md).

## Human oversight

- Refund, account-change and personal-data requests that are recognised as such create approval items. A reviewer approves or declines, and the prototype only records a simulated notice.
- Agents see why each ticket reached them and the evidence behind every AI statement before they send anything.
- Internal drafts can contain unsupported statements. In the held-out evaluation, the unsupported claims identified by the grading process were kept from customers. Human reviewers therefore remain responsible for reading what they approve.

## Limitations

- The evaluation uses 62 synthetic, AI-generated cases, resulting in wide confidence intervals. A single AI-assisted grader was used, with prior exposure to development materials, and there was overlap between the AI tools used for implementation and case generation. Consequently, the evaluation was not fully blind.
- Simulated sign-in and channels; one machine; not production software.
- Low correct automatic resolution (6/62), with unnecessary escalations concentrated in Arabic.
- No complaint path, and verifier blind spots for missing qualifiers and plan restrictions.
- Productivity and real-customer outcomes have not been measured.

## Future improvements (not implemented)

1. A complaint path, and a relevance check next to the support check.
2. Precision fixes for the main unnecessary-escalation rules; Arabic verifier calibration or an independent verifier.
3. Plan-aware checks and "must mention" coverage for decisive constraints.
4. Booking and payment context in the refund review.
5. A time-and-quality study with agents; evaluation on real, consented data with several graders.

## Authorship and Contribution

Designed and developed by **Abdullah Kamal Aly** as an independent AI engineering project, with AI-assisted development.

The author's contributions include:

- Problem definition, project scope, and functional requirements.
- System design, architecture, and technical decision-making.
- Direction and oversight of AI-assisted implementation.
- Definition and approval of safety policies and human oversight mechanisms.
- Evaluation planning, evidence review, and failure analysis.
- Application testing and usability assessment.
- Technical documentation and professional project presentation.
- Preparation and approval of the demonstration video.

AI tools, including Claude Code and ChatGPT, supported implementation, testing, documentation, and evaluation throughout the development lifecycle under the author's direction and oversight.

The demonstration video features AI-generated narration using the author's own authorized voice.
