"""Level 1 fixed support pipeline.

intake -> validate -> idempotency -> detectors -> LLM analysis -> hybrid retrieval (tenant-filtered)
       -> customer records (session-scoped) -> LLM grounded claims -> evidence validation
       -> deterministic policy -> ticket / approval / simulated outbox -> trace

Fail-closed: any model failure, timeout or invalid output ends in ESCALATE with a template message.
"""
from __future__ import annotations

import hashlib
import json
import re
import time
from dataclasses import dataclass, field

from . import analysis as analysis_mod
from . import answer as answer_mod
from . import verify as verify_mod
from .config import Settings
from .data import Article, Records, Session
from .detect import feedback_hits, injection_hits, mask_pii, sensitive_hits, validate_input
from .evidence import EvidenceReport, assemble, has_decision_language, validate_answer
from .llm import LLM, LLMError
from .policy import PolicyInput, decide, template
from .retrieval import HybridRetriever
from .store import Store
from .text import has_arabic, normalize

# Which of the customer's own records are provided as sources, by intent (deterministic context policy).
RECORD_KINDS = {
    "booking_scheduling": {"bookings"}, "refund_request": {"bookings", "payments"},
    "payment_billing": {"bookings", "payments"}, "live_session_technical": {"bookings", "tickets"},
    "complaint_feedback": {"tickets"}, "b2b_onboarding_rollout": {"tickets"},
}


def idempotency_key(session: Session, channel: str, message: str, message_id: str | None) -> str:
    basis = f"id:{message_id}" if message_id else f"text:{normalize(message)}"
    return hashlib.sha256(f"{session.tenant_id}|{session.customer_id}|{channel}|{basis}".encode()).hexdigest()


@dataclass
class InquiryResult:
    ticket_ref: str
    duplicate: bool
    decision: str
    customer_message: str
    customer_message_kind: str
    internal_draft: str | None
    approval_type: str | None
    language: str
    trace: dict = field(default_factory=dict)


class Pipeline:
    def __init__(self, settings: Settings, llm: LLM, kb: dict[str, Article], records: Records, taxonomy: dict,
                 store: Store, retriever: HybridRetriever) -> None:
        self.s, self.llm, self.kb, self.records, self.taxonomy = settings, llm, kb, records, taxonomy
        self.store, self.retriever = store, retriever

    def handle(self, session: Session, message: str, channel: str = "chat", message_id: str | None = None) -> InquiryResult:
        t_start = time.perf_counter()
        steps: list[dict] = []
        llm_calls: list[dict] = []

        def step(name: str, t0: float, **info) -> None:
            steps.append({"step": name, "ms": round((time.perf_counter() - t0) * 1000, 1), **info})

        t0 = time.perf_counter()
        input_error, msg = validate_input(message, self.s.max_message_chars)
        lang = "ar" if has_arabic(msg) else "en"   # language of templates
        # Reply language for generated claims: code-switched messages (Arabic + several Latin words) accept either.
        reply_lang = "mixed" if lang == "ar" and len(re.findall(r"[A-Za-z]{2,}", msg)) >= 3 else lang
        step("validate_input", t0, error=input_error)

        # ---- idempotency: an identical submission returns the stored result; no second ticket, no LLM call
        key = idempotency_key(session, channel, msg, message_id)
        existing = self.store.get_by_key(key)
        if existing:
            if existing["result_json"]:
                stored = json.loads(existing["result_json"])
                stored["trace"]["duplicate_submission_at"] = time.strftime("%Y-%m-%dT%H:%M:%S")
                return InquiryResult(**{**stored, "duplicate": True})
            # Ticket row exists but its result was never stored (e.g. interrupted mid-persist): still no new ticket.
            return InquiryResult(existing["ticket_ref"], True, existing["decision"], existing["customer_reply"] or "",
                                 "stored_ticket", existing["internal_draft"], None, existing["language"] or "en",
                                 {"note": "duplicate of a ticket without a stored result"})

        company = self.s.company_names.get(session.tenant_id, session.tenant_id)
        p = PolicyInput(segment=session.segment, input_error=input_error, feedback_routing=self.s.feedback_routing,
                        verifier_enabled=self.s.verifier_mode == "enforce", eligibility_enabled=self.s.auto_eligibility)
        verified_text: str | None = None
        trace: dict = {"session": {"tenant_id": session.tenant_id, "customer_id": session.customer_id,
                                   "segment": session.segment, "note": "simulated trusted session"},
                       "channel": channel, "message_masked": mask_pii(msg), "language_detected": lang,
                       "reply_language": reply_lang}
        analysis = None
        report: EvidenceReport | None = None
        grounded = None
        hits = []
        sources: dict[str, str] = {}

        # ---- deterministic detectors (independent of the LLM)
        t0 = time.perf_counter()
        kw = sensitive_hits(msg)
        inj = injection_hits(msg)
        fb = feedback_hits(msg)
        p.keyword_categories, p.heuristic_injection, p.feedback_heuristic = sorted(kw), bool(inj), bool(fb)
        step("detectors", t0, sensitive_keywords=kw, injection_patterns=inj, feedback_patterns=fb)

        if not input_error:
            # ---- stage 1: analysis
            t0 = time.perf_counter()
            try:
                analysis, metrics, errs, attempts = analysis_mod.run_analysis(
                    self.llm, msg, company, self.taxonomy, self.s.analysis_options)
                llm_calls += [m.as_dict() for m in metrics]
                p.intent, p.priority, p.sentiment = analysis.intent, analysis.priority, analysis.sentiment
                p.llm_sensitive, p.llm_injection = analysis.is_sensitive, analysis.injection_suspected
                p.needs_clarification = analysis.needs_clarification
                if not self.s.feedback_routing and not analysis.questions:
                    analysis.questions = [analysis.summary_en]   # Level 1 behaviour: everything is a question
                p.n_questions, p.n_feedback = len(analysis.questions), len(analysis.feedback)
                p.feedback_only_praise = bool(analysis.feedback) and all(f.category == "praise" for f in analysis.feedback)
                step("analysis", t0, attempts=attempts, errors=errs, result=analysis.model_dump())
            except LLMError as e:
                p.llm_error = e.kind
                step("analysis", t0, error=f"{e.kind}: {e.detail[:300]}")

        # Pure feedback (no questions) gets no generated answer: nothing to answer, nothing to hallucinate.
        run_answer = (analysis is not None and not (p.llm_injection or p.heuristic_injection)
                      and bool(analysis.questions))
        if run_answer:
            # ---- retrieval: tenant filter happens inside, before ranking
            t0 = time.perf_counter()
            queries = [msg] + [q for q in analysis.questions if q.strip()]
            hits, emb_metrics, notes = self.retriever.search(session.tenant_id, queries, self.s.retrieval_k)
            llm_calls += [m.as_dict() for m in emb_metrics]
            step("retrieval", t0, queries=len(queries), notes=notes,
                 hits=[h.__dict__ for h in hits])
            # ---- sources = retrieved articles + this customer's own records (scoped by session in code)
            t0 = time.perf_counter()
            sources = {h.article_id: self.kb[h.article_id].text for h in hits}
            sources.update(self.records.source_lines(session, RECORD_KINDS.get(analysis.intent, set())))
            step("context", t0, source_ids=list(sources))
            # ---- stage 2: grounded claims
            t0 = time.perf_counter()
            try:
                grounded, metrics, errs = answer_mod.run_answer(
                    self.llm, company, self.records.data["reference_date"], sources, analysis.questions, msg,
                    self.s.answer_options, reply_lang=reply_lang)
                llm_calls += [m.as_dict() for m in metrics]
                p.answer_type = grounded.answer_type
                step("answer", t0, errors=errs, result=grounded.model_dump())
            except LLMError as e:
                p.answer_error = e.kind
                step("answer", t0, error=f"{e.kind}: {e.detail[:300]}")
            # ---- evidence validation
            if grounded is not None:
                t0 = time.perf_counter()
                report = validate_answer(grounded.claims, sources, self.kb, session.tenant_id, msg,
                                         n_questions=len(analysis.questions), min_evidence_chars=self.s.min_evidence_chars,
                                         reply_lang=None if reply_lang == "mixed" else reply_lang)
                p.n_valid_claims, p.n_invalid_claims = report.n_valid, report.n_invalid
                p.coverage_complete, p.decision_language = report.coverage_complete, report.decision_language
                cq = (grounded.clarifying_question or "").strip()
                p.clarifying_question_ok = bool(cq) and len(cq) <= 300 and "http" not in cq and not has_decision_language(cq)
                step("evidence_validation", t0, report=report.as_dict())
                # ---- experimental semantic verification of the claims that passed the deterministic checks
                valid_claims = [ch.claim for ch in report.checks if ch.valid]
                if self.s.verifier_mode in ("enforce", "shadow") and valid_claims:
                    t0 = time.perf_counter()
                    try:
                        verdicts, vmetrics, verrs = verify_mod.verify_claims(self.llm, valid_claims, sources,
                                                                              self.s.verify_options)
                        llm_calls += [m.as_dict() for m in vmetrics]
                        supported = [c for c, v in zip(valid_claims, verdicts) if v.verdict == "SUPPORTED"]
                        p.n_not_supported = len(valid_claims) - len(supported)
                        verified_text = assemble(supported)
                        step("verification", t0, mode=self.s.verifier_mode, errors=verrs,
                             verdicts=[{**v.as_dict(), "claim": c["text"], "source_id": c["source_id"]}
                                       for c, v in zip(valid_claims, verdicts)])
                    except verify_mod.VerifierError as e:
                        p.verifier_error = e.kind
                        llm_calls += [m.as_dict() for m in getattr(e, "metrics", [])]
                        step("verification", t0, mode=self.s.verifier_mode, error=f"{e.kind}: {e.detail[:300]}")

        # ---- policy (deterministic)
        t0 = time.perf_counter()
        pol = decide(p)
        step("policy", t0, input=p.__dict__, decision=pol.as_dict())

        customer_message = compose_customer_message(pol, report, grounded, lang)
        draft_text = verified_text if (p.verifier_enabled and verified_text is not None) else (
            report.assembled_text if report else None)
        internal_draft = draft_text if (draft_text and pol.decision != "AUTO_REPLY") else None

        trace.update({"steps": steps, "llm_calls": llm_calls, "policy": pol.as_dict(),
                      "end_to_end_ms": round((time.perf_counter() - t_start) * 1000, 1)})
        result = InquiryResult("", False, pol.decision, customer_message, pol.customer_message_kind, internal_draft,
                               pol.approval_type, lang, trace)

        # ---- persistence (idempotent), approval queue, simulated outbox
        ref, created = self.store.create_ticket(
            key, tenant_id=session.tenant_id, customer_id=session.customer_id, channel=channel, message=msg,
            language=lang, intent=p.intent, priority=p.priority, decision=pol.decision, rule=pol.rule,
            status=pol.ticket_status, customer_reply=customer_message, internal_draft=internal_draft,
            segment=session.segment, e2e_ms=trace["end_to_end_ms"],
            sensitive=p.llm_sensitive or bool(p.keyword_categories))
        result.ticket_ref = ref
        if not created:  # lost a race with an identical submission
            stored = json.loads(self.store.get_by_key(key)["result_json"] or "null")
            if stored:
                return InquiryResult(**{**stored, "duplicate": True})
        # Feedback is recorded BEFORE any acknowledgement is written to the outbox, so an acknowledgement saying
        # "we have recorded it" is only ever sent after the record exists.
        if self.s.feedback_routing and analysis is not None and (analysis.feedback or p.feedback_heuristic):
            items = [{"text": f.text, "category": f.category, "source": "analysis"} for f in analysis.feedback]
            if not items:
                items = [{"text": analysis.summary_en, "category": "other", "source": "keyword_heuristic"}]
            n_fb = self.store.add_feedback(ref, items, tenant_id=session.tenant_id, customer_id=session.customer_id,
                                           segment=session.segment, language=lang)
            trace["feedback_recorded"] = n_fb
        if pol.approval_type:
            self.store.add_approval(ref, pol.approval_type, internal_draft)
        self.store.add_outbox(ref, "auto_reply" if pol.decision == "AUTO_REPLY" else "acknowledgement", customer_message)
        payload = {k: v for k, v in result.__dict__.items() if k != "duplicate"}
        with self.store.db:
            self.store.db.execute("UPDATE tickets SET result_json=? WHERE ticket_ref=?",
                                  (json.dumps(payload, ensure_ascii=False), ref))
        self.store.save_trace(ref, trace)
        return result


def compose_customer_message(pol, report: EvidenceReport | None, grounded, lang: str) -> str:
    """What the customer may receive automatically. Pure function (reused by the evaluation harness)."""
    if pol.customer_message_kind == "generated_claims":
        msg = report.assembled_text
    elif pol.customer_message_kind == "generated_clarification":
        msg = grounded.clarifying_question.strip()
    else:
        msg = template(pol.template_key, lang)
    if pol.append_template_key:
        msg = f"{msg}\n\n{template(pol.append_template_key, lang)}"
    return msg


def build_default(settings: Settings | None = None, db_path=None) -> Pipeline:
    """Wires the real components (Ollama, KB, records, SQLite)."""
    from .data import load_kb, load_taxonomy
    from .llm import OllamaClient
    s = settings or Settings()
    llm = OllamaClient(s)
    kb = load_kb(s.kb_dir)
    retriever = HybridRetriever(kb, llm, s.runtime_dir / "kb_embeddings.json", s.embed_model)
    return Pipeline(s, llm, kb, Records(s.records_path), load_taxonomy(s.taxonomy_path),
                    Store(db_path or s.db_path), retriever)
