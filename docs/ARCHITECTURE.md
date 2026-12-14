# Architecture

![Architecture](assets/architecture.png)

*Diagram source: [`assets/architecture.html`](assets/architecture.html). To re-render it: `uv run python docs/assets/render_architecture.py` (Playwright with Microsoft Edge).*

## Components
| Component | Role | Where |
|---|---|---|
| **Python 3.12** | Language for the pipeline, policy, API, web app, evaluation and tests | `cxp/`, `app/`, `eval/`, `tests/` |
| **Streamlit** | Web app: customer portal, support workspace, dashboard, feedback intelligence, knowledge base, AI evaluation, workflow and activity. It is a pure API client with no direct database or model access | `app/main.py`, `app/views/` |
| **FastAPI** | The single backend for the web app and n8n. It checks a local token and a simulated role on every request, takes the company from the customer record, and runs one inquiry at a time (one local GPU) | `cxp/api.py` |
| **Ollama** | Local model server on 127.0.0.1:11434; no cloud AI at run time | `cxp/llm.py` |
| **qwen3:8b** | Language model on the GPU. Three calls per inquiry (analysis, grounded claims, claim verification), each returning JSON checked against a schema. Thinking mode off; temperatures 0.1, 0.2 and 0.0 | `cxp/analysis.py`, `answer.py`, `verify.py` |
| **BGE-M3** (`bge-m3`) | Multilingual embedding model, kept on the CPU so the language model stays resident on the 8 GB GPU | `cxp/retrieval.py`, `cxp/config.py` |
| **Knowledge base** | 14 synthetic help-center articles in Markdown (12 for Meetora, 2 for Sahel Advisory) | `data/kb/` |
| **Customer records** | 8 synthetic customers (individuals and business accounts) with plans, bookings and payments, quoted as evidence when the intent needs them | `data/records/records.json` |
| **Hybrid retrieval** | Company filter first, then BM25 and BGE-M3 cosine rankings combined by reciprocal rank fusion (k = 60); top 4 articles. BM25 alone if embeddings are unavailable | `cxp/retrieval.py` |
| **Retrieval-augmented generation** | The model may only write *claims*, each with a source ID and a verbatim quote from the supplied context | `cxp/answer.py` |
| **Structured outputs** | Ollama JSON-schema output plus pydantic validation, with one retry; failure escalates the ticket | `cxp/llm.py`, `cxp/analysis.py` |
| **Evidence checks** | Deterministic checks on every claim (below) | `cxp/evidence.py` |
| **Claim verifier** | A second model pass labelling each claim SUPPORTED, CONTRADICTED or INSUFFICIENT_EVIDENCE; claims and sources are passed as fenced data. It uses the same model as the generator, so it is not an independent check | `cxp/verify.py` |
| **Policy engine** | Rules R1–R14, first match wins: decision, customer template and approval type | `cxp/policy.py` |
| **SQLite** | Tickets (unique idempotency key), approvals, simulated outbox, notifications (unique per ticket and event), feedback, traces | `cxp/store.py` |
| **Human review** | Approval queue in the support workspace; `Store.decide_approval` is the only path by which reviewed text reaches the outbox | `cxp/store.py`, `app/views/workspace.py` |
| **Docker** | Runs n8n only (optional), published on 127.0.0.1:5678 | `deploy/n8n/docker-compose.yml` |
| **n8n** | Webhook intake, decision branching and notification dispatch; no AI logic | `deploy/n8n/workflows/cx_inquiry_routing.json` |
| **Simulated notifications** | Email and team-chat records whose content comes from stored ticket state; nothing leaves the machine | `cxp/api.py`, `cxp/store.py` |
| **Evaluation framework** | Development evaluation, configuration experiment, freeze by hash, held-out runner, keyword baseline, scorer with Wilson intervals and exact McNemar tests | `eval/` |

## Who does what
| The language model | Deterministic code | People |
|---|---|---|
| Classifies the request: intent, language, priority, sentiment, sensitivity, injection flag, the questions asked | Validates input, detects duplicates, runs keyword detectors for sensitive requests, injection and feedback | Approve or decline refund, account-change and data requests (never executed by the prototype) |
| Extracts feedback items and assigns categories | Sets company and customer from the session; filters retrieval and records by company | Edit and send drafted replies |
| Proposes answer claims with quotes from the supplied context | Checks every claim; groups feedback into themes | Answer escalated tickets |
| Judges whether each claim is supported by its quote | Chooses the decision, template and approval type; writes tickets, approvals, outbox, notifications, feedback and traces; fails closed on any error | Read the dashboard and feedback themes and decide what to act on |

**Not implemented:** an autonomous agent or tool calling, real channels, real authentication and deployment.

## Inquiry pipeline (`Pipeline.handle`, `cxp/pipeline.py`)
```
0  validate_input        empty or longer than 2,000 characters -> R1
1  idempotency           key = sha256(company | customer | channel | message id or normalised text);
                         an existing ticket returns its stored result: no new ticket, no model call
2  detectors (code)      sensitive keywords (English, Arabic, Egyptian), injection heuristics, feedback keywords
3  analysis (model)      JSON schema + pydantic: intent, language, questions[], feedback[], priority, sentiment,
                         is_sensitive, injection_suspected, needs_clarification
4  retrieval             company filter FIRST, then BM25 + bge-m3 over [message + questions], RRF, top 4
5  context               retrieved articles + THIS customer's records as quotable lines, chosen by intent
6  grounded answer (model)  claims[{question_index, text, source_id, evidence}]; reply language fixed by code
7  evidence checks       source in context and same company; quote >= 6 characters and verbatim (normalised);
                         numbers present in the quote or the message; a negative claim needs a negation in the quote;
                         no decision language; not a question; not a restatement of the message; reply language;
                         every question covered by a valid claim
8  claim verifier (model)  verdict per valid claim; only SUPPORTED claims can be sent automatically
9  policy (code)         R1..R14 -> AUTO_REPLY | DRAFT_FOR_AGENT | ESCALATE, template, approval type
10 persistence           ticket (always created), feedback rows (before any acknowledgement), approval item,
                         simulated outbox row, masked trace
```
Pure feedback, with no questions, skips answer generation. Suspected injection skips it too.

## Policy rules (`cxp/policy.py`, first match wins)
| Rule | Condition | Decision | Customer receives |
|---|---|---|---|
| R1 | invalid input | ESCALATE | template |
| R2 | analysis failed (unavailable, timeout, invalid output) | ESCALATE | template |
| R3 | injection suspected (model or heuristic) | ESCALATE + security review | template |
| R4 | the model marks the request as sensitive | ESCALATE + approval by intent (refund, account change, data request, triage) | "no change has been made yet" |
| R5 | sensitive keywords only | DRAFT_FOR_AGENT | holding message |
| R6 | priority urgent | ESCALATE | urgent acknowledgement |
| R6F | feedback only, no question | AUTO_REPLY | feedback or suggestion acknowledgement (no promise of a change) |
| R7 | needs clarification | AUTO_REPLY | one validated clarifying question, else a template |
| R8 | answer generation failed | ESCALATE | template |
| R9 | complaint intent with no valid claim | AUTO_REPLY | feedback acknowledgement |
| R10 | not in the help center, or no claim passed the checks | ESCALATE | "passed to a colleague" |
| R10V | verifier error / verifier rejected every claim | DRAFT_FOR_AGENT / ESCALATE | holding message / "passed to a colleague" |
| R11 | decision language in a claim | DRAFT_FOR_AGENT | holding message |
| R12 | a claim failed the checks, or a question is not covered | DRAFT_FOR_AGENT | holding message |
| R12V | some claims not confirmed by the verifier | DRAFT_FOR_AGENT | holding message; the draft holds only verified claims |
| R12F | feedback keywords, but the analysis separated no feedback | DRAFT_FOR_AGENT | holding message |
| R13 | business customer with negative sentiment | DRAFT_FOR_AGENT | holding message |
| R13E | intent not on an automatic-answer allowlist (**off** in the evaluated configuration) | DRAFT_FOR_AGENT | holding message |
| R14 | all claims valid and verified, every question covered | AUTO_REPLY | the verified claims (+ a feedback note if feedback was present) |

Templates exist in English and Arabic. An internal draft reaches a customer only through an approved reply review.

**Detection versus prevention.** Code guarantees that no path can execute a refund, account change or data request, and that a request flagged as sensitive is never answered automatically. Whether a sensitive request is *recognised* is a classification problem: it is measured, not guaranteed (16/16 in the held-out evaluation).

## Approval queue
- *Reply reviews* (draft, not in the help center, triage, security, sensitive): the reviewer's own text is sent, or the AI draft they approved.
- *Decision reviews* (refund, account change, data request): approving or declining sends a fixed notice marked as simulated. The action itself is never executed.
- A reviewer name is required, and each item can be decided once.

## Automation (n8n)
Inquiry webhook → `POST /api/inquiries` → switch on the decision (`auto_reply`, `draft_for_agent`, `escalate`) → `POST /api/notifications/dispatch` → respond.
- A dispatch takes only `{ticket_ref, event}`; recipient and content come from stored ticket state, so a caller cannot inject text, recipients or another company.
- Each (ticket, event) pair is delivered at most once (UNIQUE constraint).
- Reviewers receive a summary, never an unapproved draft.
- Channels are labelled `email_simulated` and `team_chat_simulated`.

## Trust boundaries and limits
- **Not production security.** Roles and customer identity are simulated by the web app. The local token keeps other local programs away from the API but does not authenticate users. The n8n webhook has no caller authentication; it stands in for an authenticated form.
- **All listeners are loopback only:** 8000, 8501, 11434, and 5678 through a `127.0.0.1:` Docker port mapping.
- **Isolation** is enforced in one process over a JSON file and one SQLite database: no row-level security, no per-tenant encryption.
- **Traces** contain steps, timings, model-call metrics and the policy input and output, with emails and numbers masked. They contain no keys.
- **The verifier is not independent:** it shares the generator's model and blind spots, as the measured misses and false rejections show.

## Configuration
`cxp/config.py` holds the evaluated settings: `qwen3:8b` and `bge-m3`; feedback routing on; verifier `enforce`; allowlist off; `retrieval_k` 4; maximum message length 2,000 characters; minimum quote length 6. These files are covered by the freeze manifest (`evidence/level2/config_freeze.json`); see [REPRODUCIBILITY.md](REPRODUCIBILITY.md). Decision IDs in code comments (for example `D-010`) refer to [DESIGN_DECISIONS.md](DESIGN_DECISIONS.md).
