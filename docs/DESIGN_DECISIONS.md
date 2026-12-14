# Design decisions

The project kept a decision record during development. This is a curated public version: the IDs are the original ones, so code comments such as `# D-010` resolve here. Entries about the local development environment and the project's internal process are omitted, which is why some numbers are missing.

## Architecture
| ID | Decision | Why | Alternatives considered |
|---|---|---|---|
| D-001 | A fixed pipeline with a deterministic policy engine and human approval for sensitive actions; a bounded read-only agent only if a smoke test justified it | Reliability and testability first; the fixed pipeline doubles as a baseline and a fallback | Fixed pipeline only; agent only |
| D-002 | n8n as a thin automation layer over the FastAPI service, with no AI logic inside n8n | Shows integration with business-workflow tooling while the Python core stays testable | Python-only automation; Node-RED; Zapier or Make |
| D-006 | Embeddings through Ollama's `bge-m3` (no PyTorch) | Multilingual, cross-lingual retrieval without a multi-gigabyte dependency | sentence-transformers with multilingual-e5 |
| D-007 | A hand-written pipeline, no agent framework | Transparency and testability; every step is visible in the trace | LangChain or LangGraph |
| D-011 | The bounded agent did **not** pass its pre-registered smoke test (tool selection 3/5); the fixed pipeline went ahead | Pre-registered thresholds decide, not later reruns | Adopt the agent with thinking mode (4/5 in a diagnostic run, but 11–62 s per case) |
| D-024 | The trusted session is simulated by a customer selector, and documented as a limitation | Real authentication was out of scope; the `Session` object is where it would plug in | A login stub with passwords, which would give a false sense of security |
| D-028 | Keep Streamlit, structured as a multi-page app that is a pure HTTP client of the API | Meets the interface needs without a second frontend stack; the API enforces roles | A separate JavaScript frontend |
| D-029 | The bounded agent and a structured tool planner were deferred to after the held-out evaluation | The fixed pipeline covered the in-scope inquiries; an agent would add a new failure surface just before the freeze | Build it before the freeze |

## Models and retrieval
| ID | Decision | Why | Alternatives considered |
|---|---|---|---|
| D-009 | Adopt `qwen3:8b` (Q4_K_M), thinking mode off, for analysis and grounded answers | Smoke test: schema-valid output 30/30, intent 10/10, sensitivity 10/10, no injection failures, warm median 3.0 s; runs locally at no cost and keeps data on the machine | A second local model; a cloud model |
| D-010 | Run `bge-m3` on the CPU (`num_gpu = 0`) | On the 8 GB GPU it evicted `qwen3:8b`, costing about 9 s per reload; on the CPU both stay loaded | More VRAM; accept the reloads |
| D-012 | Once used, the smoke set is retired; later changes are checked on development cases, and final claims are made only on held-out cases | Avoids overfitting to a handful of re-run cases | — |
| D-018 | No response cache; the only cache is the knowledge-base embedding cache | Latency figures stay honest, and a stale answer can never be replayed | A response cache with its own invalidation rules |
| D-022 | Embedding similarity is **not** used as a citation-relevance gate | No separating threshold existed: an invented claim scored 0.575 and a correct one 0.579 (`evidence/level1/claim_evidence_similarity_analysis.md`) | A similarity threshold; lexical overlap |

## Grounding and policy
| ID | Decision | Why | Alternatives considered |
|---|---|---|---|
| D-013 | Extractive evidence requirement: answers are structured claims, each with a short verbatim quote; code checks that every quote exists in the cited source | Makes every sentence checkable, and lets code refuse what it cannot check | Free-text answers with citations |
| D-015 | The customer text is assembled **only** from claims that pass every check | Free text cannot bypass validation | Let the model write the final reply |
| D-016 | Policy engine rules R1–R14; sensitive requests get templates that say nothing has been changed yet | Never implies a decision the system is not authorised to make | Let the model write the acknowledgement |
| D-017 | A number in a claim must appear in its quote or in the customer's own message | Allows restating the customer's figure without allowing invented numbers | Quote only (too strict) |
| D-020 | Flag outcome statements about the request ("has been approved", "will be refunded"), not general policy wording ("no-shows are refunded in full") | Flagging all policy wording would block legitimate answers | Flag every refund-related phrase |
| D-021 | Extra checks after the first development runs: a claim may not be a question, restate the customer's message or use the wrong reply language; Arabic replies requested in Modern Standard Arabic | Failure patterns seen in development grading | — |
| D-025 | Feedback routing: pure suggestions and praise get a fixed acknowledgement, and the feedback row is written before the acknowledgement | The model had "answered" a suggestion with an invented capability; an acknowledgement has nothing to hallucinate | Answer feedback like a question |
| D-026 | Claim verifier: a second `qwen3:8b` call labels each claim; invalid output, a wrong verdict count or a timeout sends the ticket to an agent | A valid quote proves the quote is real, not that it supports the claim | Similarity gate (see D-022) |
| D-027 | Selected configuration C3: feedback routing plus the verifier in enforce mode, no intent allowlist | On 31 development cases, unsupported automatically sent claims fell from 3 (C1) to 0, at the cost of 2 more tickets for people than C1 and about 1 s more median latency | C1 (extractive only), C1V (verifier only), C2 (routing only), C4 (with allowlist) |
| D-030 | Approval types split into reply reviews (the reviewer's text is sent) and decision reviews (a fixed simulated notice is sent) | A generic "your request has been approved" notice was misleading for security and triage reviews | One generic notice |

## Automation, testing and evaluation
| ID | Decision | Why | Alternatives considered |
|---|---|---|---|
| D-023 | Live-model tests are opt-in (`pytest -m live`); the default test run is offline and deterministic. Streamlit binds to 127.0.0.1 with usage telemetry off | Reproducible runs on any machine; no data leaves it | Always-on live tests |
| D-031 | The n8n webhook has no caller authentication and forwards only customer, message, channel and message ID | A loopback-only demo standing in for an authenticated form; injected extra fields were shown to be ignored | Header authentication in n8n |
| D-033 | Final configuration freeze (`evidence/level2/config_freeze.json`); the held-out runner refuses to start on any hash, setting, Ollama-version or model-digest mismatch | A verifiable freeze before any held-out case is executed | Freeze by documentation only |
| D-034 | Baseline: a deterministic keyword/BM25 router that generates no answers, frozen before any held-out case was read | A model-free reference point for classification, retrieval and routing; answer quality is "not applicable", not zero | No baseline; an FAQ auto-responder |
| D-035 | Held-out separation: one author's file was hashed and set aside unread while the other author's cases were written, validated and committed | Independent contributions with no silent edits | Merge or deduplicate the sets |
| D-036 | Graded scoring ran on byte-identical copies of the raw run files; the original run folder and its ungraded scores are untouched; no grade was changed | Run evidence must not be overwritten, and independent grades must not be altered | Rescore in place |
