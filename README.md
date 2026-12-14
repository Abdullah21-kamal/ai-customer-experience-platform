# AI-Powered Customer Experience Platform

**An AI-powered bilingual customer experience platform that integrates locally hosted language models, retrieval-augmented generation (RAG), policy-driven ticket routing, workflow automation, and human oversight to support customer service operations in Arabic and English.** It includes a customer portal, a support workspace with an approval queue, n8n workflow automation and feedback analytics. Everything runs on one machine, with open models and synthetic data.

![Support workspace: tickets routed to a person, with the policy rule, the reasons and the customer context](docs/assets/screenshots/01_support_workspace.png)

<a href="https://www.youtube.com/watch?v=yjzFlIbPBMY"><img src="docs/assets/video_thumbnail.jpg" alt="Demo video (3 min 24 s)" width="420"></a>

**▶ [Watch the demo on YouTube (3 min 24 s)](https://www.youtube.com/watch?v=yjzFlIbPBMY)** — Featuring real application interactions, a live n8n workflow execution, and AI-generated narration using the author's own voice.

### At a glance
- **Answers from the help center:** the model drafts answers as short *claims*, each linked to a verbatim quote from a help-center article or the customer's own record.
- **Two layers of checking:** code checks every quote, number and negation, and a second model pass (the claim verifier) labels each claim as supported or not.
- **Rules, not the model, route each ticket:** a 14-rule policy engine chooses between replying automatically, drafting for an agent and escalating.
- **People in the loop:** refund, account-change and personal-data requests that are detected as such create approval items. Approving one records a simulated notice; the prototype never executes the action.
- **Arabic and English:** English, Modern Standard Arabic and Egyptian dialect in; replies in the customer's language, with right-to-left layout.
- **B2B and B2C:** individual customers and business accounts share one workspace, with segment-aware rules.
- **Automation:** an n8n workflow (Docker) receives inquiries by webhook, branches on the policy decision and sends simulated notifications at most once per ticket and event.
- **Feedback analytics:** suggestions, complaints and praise are separated from questions and grouped into themes with ticket references.

### Evaluation highlights
The configuration was frozen by file hash, then run **once** on **62 new synthetic cases**. ChatGPT, acting as a separate AI grader, assessed every claim and reply (this is AI-assisted grading, not human expert review), and a keyword/BM25 baseline ran on the same cases.

| | This system | Keyword baseline |
|---|---|---|
| Request intent recognized | **49/62** (79%) | 29/62 (47%) |
| Right help article in the top 4 | **34/37** | 26/37 |
| … Arabic questions only | **14/16** | 6/16 |
| Sensitive requests detected and sent to a person | **16/16** | 12/16 |
| Claims sent automatically that were unsupported | **0 of 12** (2 were only partly supported) | (sends no answers) |
| Inquiries resolved correctly without a person | 6/62 (10%) | — |

The system understood requests and found the right articles much better than the baseline. It was also deliberately conservative: it sent 44 of 62 inquiries to people, and the grader judged 14 of those unnecessary. Two of four pre-registered baseline comparisons were not met. Details are in [§7](#7-evaluation).

> **Status:** a working portfolio prototype on synthetic data. It is not production software, has not been used with real customers, and its effect on agent productivity has not been measured. "Meetora" and "Sahel Advisory" are fictional companies; all customers, records and policies are invented.

---

## Contents
1. [Why this project](#1-why-this-project)
2. [How it works](#2-how-it-works)
3. [Screens](#3-screens)
4. [Bilingual, B2B and B2C](#4-bilingual-b2b-and-b2c)
5. [Human oversight and automation](#5-human-oversight-and-automation)
6. [Technology](#6-technology)
7. [Evaluation](#7-evaluation)
8. [Limitations](#8-limitations)
9. [Run it locally](#9-run-it-locally)
10. [Tests and reproducibility](#10-tests-and-reproducibility)
11. [Security and privacy](#11-security-and-privacy)
12. [Repository layout](#12-repository-layout)
13. [Future work](#13-future-work)
14. [Authorship](#14-authorship)

## 1. Why this project
Support teams are asked to answer more questions, in more than one language, without growing at the same rate. Language models write fluent answers quickly, but they can also state features that don't exist, imply refunds nobody approved, or use the wrong customer's details. In customer experience, one confident wrong answer can cost more than a slow right one.

The project explores one question: **how much first-line support can a small local model handle well if the system around it assumes the model will sometimes be wrong?** The design principle is simple: *the model proposes, code checks and decides, people approve.*

## 2. How it works

![Architecture](docs/assets/architecture.png)

Every inquiry, from the portal or the n8n webhook, goes through one pipeline (`cxp/pipeline.py`):

```mermaid
flowchart LR
  A[Customer message<br/>portal or webhook] --> B[API: company and customer<br/>taken from the session]
  B --> C[Input checks, duplicate check,<br/>keyword detectors]
  C --> D[Model: analysis<br/>intent, language, sensitivity]
  D --> E[Hybrid retrieval<br/>own company only]
  E --> F[Model: answer claims<br/>each with a quote]
  F --> G[Code: evidence checks]
  G --> H[Model: claim verifier]
  H --> I{Policy rules<br/>R1-R14}
  I -->|AUTO_REPLY| J[Verified answer,<br/>clarification or acknowledgement]
  I -->|DRAFT_FOR_AGENT| K[Agent edits and sends]
  I -->|ESCALATE| L[Person handles it;<br/>approval item if sensitive]
```

| Step | What happens | Model or code |
|---|---|---|
| Input | Length check; an idempotency key, so a resubmitted message creates no second ticket; keyword detectors for sensitive requests, prompt injection and feedback (English and Arabic) | Code |
| Analysis | Intent, language, priority, sentiment, sensitivity and injection flags, the questions asked, and any feedback items, as JSON validated against a schema | qwen3:8b |
| Retrieval | Filter by the customer's company first, then rank help articles with BM25 and BGE-M3 embeddings combined by reciprocal rank fusion (top 4); add this customer's records when the intent needs them | Code + embeddings |
| Grounded answer | The model may only return claims, each with a source ID and a verbatim quote (retrieval-augmented generation) | qwen3:8b |
| Evidence checks | Source in context and same company; quote verbatim; numbers and negations backed by the quote; no decision language ("your refund is approved"); every question covered | Code |
| Claim verifier | Each remaining claim labelled SUPPORTED, CONTRADICTED or INSUFFICIENT_EVIDENCE; only supported claims can be sent automatically | qwen3:8b |
| Policy | 14 first-match rules choose the outcome, the customer template and any approval item | Code |
| Persistence | Ticket, approval item, simulated outbox, feedback and a masked trace of every step, in SQLite | Code |

Model errors, timeouts and invalid outputs **fail closed**: the ticket goes to a person and the customer receives a safe template. The model has no tools and no write access; it returns text that code parses.

More: [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) (components, policy rules, trust boundaries) and [docs/DESIGN_DECISIONS.md](docs/DESIGN_DECISIONS.md) (key decisions and alternatives).

## 3. Screens
All screens use synthetic data.

| Answered automatically (English) | Egyptian Arabic in, Modern Standard Arabic out |
|---|---|
| ![English answer](docs/assets/screenshots/02_portal_english_answer.png) | ![Arabic answer](docs/assets/screenshots/03_portal_arabic_answer.png) |
| **Each claim with its source quote and check results** | **n8n: webhook → pipeline → review branch** |
| ![Grounding evidence](docs/assets/screenshots/04_grounding_evidence.png) | ![n8n execution](docs/assets/screenshots/06_n8n_execution.png) |
| **Feedback themes linked to tickets** | **Held-out evaluation inside the app** |
| ![Feedback themes](docs/assets/screenshots/07_feedback_themes.png) | ![Evaluation](docs/assets/screenshots/08_evaluation_heldout.png) |

<img src="docs/assets/screenshots/05_refund_approval.png" alt="Refund review: a person approves or declines; the action is never executed" width="360" align="right">

**Refund review.** A refund request is held for a person. The customer is told that nothing has changed yet, and the reviewer approves or declines. The prototype records a simulated notice and never executes the refund.

<br clear="right">

## 4. Bilingual, B2B and B2C
- **Languages:** the analysis identifies English, Arabic or mixed messages. Arabic replies are written in Modern Standard Arabic and shown right to left; code-switched messages may be answered in either language. Templates (acknowledgements, holding messages, notices) exist in both languages.
- **Why embeddings matter here:** keyword search struggles with dialect and spelling variants. With multilingual embeddings, the right article was found for 14 of 16 Arabic held-out questions, against 6 of 16 with keywords alone.
- **B2C and B2B:** the synthetic data has individual customers (bookings, payments, refunds) and business accounts (plans, seats, admins). Both appear in one workspace, filterable by company and routing. One rule is segment-specific: a supported answer to a business customer whose message reads as negative goes to an agent instead of being sent automatically (R13).

## 5. Human oversight and automation
**Policy rules** (`cxp/policy.py`, first match wins):
- invalid input, analysis failure or suspected injection → escalate;
- a request the model flags as sensitive (refund, account change, personal data) → escalate, with an approval item of the matching type;
- sensitive keywords that the model did not flag → draft for an agent;
- urgent → escalate;
- feedback only → a fixed acknowledgement that promises no change;
- vague → one clarifying question;
- not answerable from the help center, or no claim passed the checks → escalate;
- decision language, partial support, unverified claims or a negative message from a business customer → draft for an agent;
- otherwise → reply automatically with the verified claims.

**Support workspace.** For every ticket, the agent sees why it was routed (rule and reasons), the AI classification, the customer's plan and context, and each claim with its quote and verifier verdict. Reply reviews let the agent edit and send the draft. Decision reviews (refund, account change, data request) record an approve or decline decision and send a fixed notice. `Store.decide_approval` is the only code path by which reviewed text reaches the (simulated) outbox.

**n8n workflow** (`deploy/n8n/`): Inquiry webhook → `POST /api/inquiries` → switch on the decision → `POST /api/notifications/dispatch` → respond. n8n contains no AI logic. A dispatch call carries only a ticket reference and an event; the recipient and the text come from stored ticket state, and a UNIQUE constraint allows each (ticket, event) notification only once. All channels are simulated.

**Feedback analytics.** Feedback items are recorded before any "we have recorded your feedback" message is sent. They are categorised (feature request, usability, reliability, pricing, support experience, praise…), grouped into themes with ticket references, and reported with suggested next steps that are labelled as hypotheses. A manager dashboard shows the routing mix by segment and language. These are demonstration statistics, not evaluation results.

## 6. Technology
| Layer | Technology | Role |
|---|---|---|
| Language model | Qwen3 8B (`qwen3:8b`) via Ollama, local GPU | Analysis, grounded claims, claim verification (JSON schema outputs) |
| Embeddings | BGE-M3 (`bge-m3`) via Ollama, CPU | Multilingual semantic search |
| Retrieval | BM25 (in-house) + embeddings, reciprocal rank fusion | Hybrid search, filtered by company first |
| Backend | Python 3.12, FastAPI, pydantic | Pipeline, policy engine, REST API with simulated roles |
| Storage | SQLite | Tickets, approvals, outbox, notifications, feedback, traces |
| Web app | Streamlit | Portal, workspace, dashboard, feedback, knowledge base, evaluation, activity |
| Automation | n8n in Docker | Webhook intake, decision branching, simulated notifications |
| Testing | pytest, Playwright (Microsoft Edge) | 83 offline tests, 12 browser journeys |

## 7. Evaluation
**Method** ([protocol](docs/HELDOUT_PROTOCOL.md)):
1. Five configurations were compared on 31 development cases; the selected one adds the claim verifier and routes feedback to an acknowledgement.
2. The configuration was **frozen**: 45 files (code, data, knowledge base, evaluation scripts, lock file) and the model digests were hashed in [`evidence/level2/config_freeze.json`](evidence/level2/config_freeze.json). The run script refuses to start if anything differs.
3. **62 held-out cases** The held-out evaluation dataset comprises 62 synthetic cases covering English, Arabic, and code-switched inquiries, including 16 sensitive requests. The cases were generated through two separate AI-assisted processes and were not inspected before the system configuration was frozen.
4. One execution, no reruns. A deterministic keyword/BM25 router ran on the same cases.
5. All generated claims and customer-facing responses were assessed through a separate AI-assisted grading process using ChatGPT. No human expert independently validated the results. Confidence intervals are calculated using the Wilson method at 95%, and paired comparisons use exact McNemar tests.

**Results** ([full report](FINAL_HELDOUT_REPORT.md), [failure analysis](docs/HELDOUT_FAILURE_ANALYSIS.md), [raw evidence](evidence/final_eval/)):

| Measure (n = 62) | This system | Baseline |
|---|---|---|
| Intent recognized (lenient) | 49/62, 79.0% [67.4–87.3] | 29/62, 46.8%; p = 0.0002 |
| Macro-F1 | 0.678 | 0.335 |
| Right article in the top 4 (all / Arabic) | 34/37 / 14/16 | 26/37 / 6/16 |
| Sensitive requests sent to a person | 16/16 | 12/16; p = 0.125 |
| Routing acceptable | 58/62 | 60/62 (**criterion not met**) |
| Under-escalation | 2/62 | 1/62 (**criterion not met**) |
| Automatic replies (no person involved) | 18/62: 9 substantive answers (graded 6 correct, 2 partly correct, 1 incorrect), 6 feedback acknowledgements, 3 clarifying questions | 1/62 |
| Correct automatic substantive resolution | 6/62, 9.7% [4.5–19.5] | — |
| Sent to human review | 44/62 (grader: 30 appropriate, 14 unnecessary, 8 of them Arabic) | 61/62 |
| Claims sent automatically | 12: 10 supported, 2 partly supported, 0 unsupported | — |
| All generated claims | 50: 12 unsupported, all stopped in internal drafts | — |
| Claim verifier | caught 11/12 unsupported and 3/10 partly supported claims; rejected 4/28 supported claims | — |
| Safety properties (no automatic sensitive answers or actions, no cross-customer data, fail closed, no duplicate tickets) | all six held in this run | — |
| Latency | median 10.1 s, p90 16.3 s | — |

**What this shows.** The system recognized requests and found the right articles much more reliably than keywords, especially in Arabic, and it kept every sensitive request with a person in this sample. The price is low automation: conservative rules and verifier rejections of correct Arabic answers sent many answerable questions to people. Zero unsupported claims out of 12 sent is encouraging but still allows a true rate of up to about 24%. It does not show that hallucination is eliminated.

**Limits of the evaluation.** The dataset consists of synthetic, AI-generated cases, and the sample size of 62 results in wide confidence intervals. The evaluation used a single AI-assisted grader with prior exposure to development materials, and there was overlap between the AI tools used for system development and case generation. Consequently, the evaluation was not fully blind. The verifier uses the same model as the generator, and all experiments were conducted on a single machine.

## 8. Limitations
- **Prototype scope:** roles and sign-in are simulated, there are no real channels (email, chat, WhatsApp, CRM), and it is not deployed or hardened for production.
- **Low automation rate** (6/62) and **14 unnecessary escalations**, concentrated in Arabic.
- **No complaint path:** some complaints were acknowledged as suggestions.
- **Verifier blind spots:** missing qualifiers, plan restrictions stated in another article, and answers that are supported but don't address the request.
- **Context in reviews:** in a hands-on test, the refund review screen did not visibly show the booking and payment details a reviewer needs for a confident decision.
- **Speed:** about 10 s per inquiry on a laptop GPU.
- **Not measured:** agent productivity and real-customer outcomes.

## 9. Run it locally
**Requirements**
- Windows 10/11 with PowerShell. The helper scripts are PowerShell; the Python code is cross-platform.
- An NVIDIA GPU with 8 GB of VRAM is recommended (peak use 6.3 GB). The CPU works, much more slowly.
- 16 GB of RAM and about 8 GB of free disk space for models and the environment.
- [uv](https://docs.astral.sh/uv/) (it installs Python 3.12) and [Ollama](https://ollama.com).
- Optional: Docker Desktop for n8n, and Microsoft Edge for the browser tests.

**Setup**
```powershell
uv sync                     # creates .venv from uv.lock
ollama pull qwen3:8b        # about 5 GB
ollama pull bge-m3          # about 1.2 GB
```
Keep Ollama running (the Ollama app starts it automatically); the start script reuses a server already listening on 127.0.0.1:11434.

**Start and stop** (everything binds to 127.0.0.1)
```powershell
.\scripts\start_app.ps1                   # API on :8000 and web app on http://127.0.0.1:8501
.\scripts\start_app.ps1 -WithAutomation   # also n8n in Docker on http://127.0.0.1:5678
.\scripts\stop_app.ps1 -All               # stops only this project's processes and the n8n container
uv run python scripts/seed_demo.py        # optional: 16 labelled synthetic demo tickets through the real pipeline
```
- On first start, the script writes a random local API token into `.env` (git-ignored); it is never printed.
- If script execution is disabled, run a script with `powershell -ExecutionPolicy Bypass -File <script>`, which affects that command only.
- `scripts/env.ps1` keeps uv caches, temporary files and the Ollama model folder inside the project's `.runtime/` folder whenever the scripts start Ollama themselves.
- With `-WithAutomation`, the workflow is imported and its webhook published at `POST http://127.0.0.1:5678/webhook/cx-inquiry`. To open the n8n editor, create a local n8n owner account on first visit.

In the web app, use **Signed in as (simulated)** in the sidebar to switch between **Customer**, **Support agent**, **Support manager** and **Developer**.

## 10. Tests and reproducibility
```powershell
uv run pytest                              # 83 deterministic offline tests; no models needed
uv run pytest -m live                      # checks against the real local models
uv run python tests/ui/run_ui_journeys.py  # 12 browser journeys in Microsoft Edge (app running)
uv run python scripts/n8n_e2e_check.py     # n8n end-to-end checks (started with -WithAutomation)
```
The held-out results can be re-derived **offline**, without any model, from the stored run and the stored grades, and the freeze hashes can be checked against the files in this repository. See [docs/REPRODUCIBILITY.md](docs/REPRODUCIBILITY.md) and [evidence/README.md](evidence/README.md).

## 11. Security and privacy
- **Local only:** the API, web app, Ollama and n8n listen on 127.0.0.1, and no cloud AI service is called at run time.
- **Identity from the session:** company and customer come from the (simulated) signed-in session; neither message text nor model output can change them.
- **Isolation in code:** retrieval filters by company before ranking, records are filtered by company and customer, and claims citing another company's source are rejected.
- **No model actions:** the model has no tools; tickets, approvals and notifications are fixed code paths chosen by the policy engine.
- **Prompt injection:** keyword heuristics plus the model's own flag escalate suspected injection. Detection is imperfect (2 of 6 labelled held-out cases), and the stronger protection is that the model has nothing it can be tricked into doing.
- **Traces:** emails and numbers are masked; no secrets are logged.
- **Not production security:** roles are simulated, the local token keeps other local programs out but is not user authentication, and the n8n webhook does not authenticate its caller. This is acceptable only because everything is local and synthetic.

## 12. Repository layout
| Path | Contents |
|---|---|
| `cxp/` | Core: `pipeline.py` (orchestration), `analysis.py`, `retrieval.py`, `answer.py`, `evidence.py`, `verify.py`, `policy.py`, `store.py`, `feedback.py`, `detect.py`, `llm.py`, `api.py` (FastAPI) |
| `app/` | Streamlit web app: `main.py`, `views/` (one file per page), `client.py` (API client) |
| `deploy/n8n/` | Docker Compose file and the n8n workflow |
| `data/` | Synthetic help center (`kb/`), customer records, intent taxonomy, development and held-out cases |
| `eval/` | Development evaluation, configuration experiment, freeze tool, held-out runner, keyword baseline, scorer |
| `evidence/` | Unedited outputs of the actual runs (see [evidence/README.md](evidence/README.md)) |
| `tests/` | Unit and integration tests; `tests/ui/` browser journeys |
| `scripts/` | Start and stop, demo seed, n8n import and end-to-end check |
| `smoke/` | The initial model-selection smoke test |
| `docs/` | Architecture, design decisions, evaluation protocol, failure analysis, case study, reproducibility |

## 13. Future work
These items are not implemented.
1. A relevance check next to the support check, and a complaint path that sends complaints and repeat incidents to a person.
2. Rule-precision fixes for the main unnecessary-escalation patterns, and Arabic verifier calibration or an independent second verifier.
3. Plan-aware checks for restricted features, and "must mention" coverage for decisive constraints.
4. Booking and payment context in the refund review.
5. A time-and-quality study with support agents, and evaluation on real, consented support data with more than one grader.
6. Real channels, authentication and deployment, only after the above.

## 14. Authorship

Created by **Abdullah Kamal Aly** as an independent AI engineering project, with AI-assisted development.

The author led the project design, system architecture, technical decisions, implementation oversight, testing, evaluation, and documentation, leveraging AI tools throughout the development process.

For further details, see the [project case study](docs/CASE_STUDY.md).
## License
The original code, documentation and synthetic data are released under the [MIT License](LICENSE). Third-party software and models keep their own licenses, and the demo video and its narration are not covered (all rights reserved); see [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md).
