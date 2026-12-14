"""Deterministic keyword/BM25 BASELINE for the final held-out comparison. Evaluation tooling, NOT a product feature.

It answers: "how far does a classic, model-free triage router get on the same cases?". It uses no LLM, no
embeddings and generates no answer text. It was specified and frozen BEFORE any held-out case was read, and its
rules were not tuned on the held-out cases (see docs/HELDOUT_PROTOCOL.md).

  intent       1-nearest-neighbour by BM25 over the labelled DEVELOPMENT cases (data/dev_cases/dev_cases_v2.jsonl);
               no lexical overlap at all -> other_unclear
  sensitive    the production keyword detectors (cxp.detect.sensitive_hits) OR a sensitive predicted intent
  injection    the production injection heuristic (cxp.detect.injection_hits)
  retrieval    BM25 only, over the session tenant's articles (same tenant filter, same k as the system)
  routing      injection or sensitive         -> ESCALATE        (template acknowledgement, human decides)
               feedback keywords and no '?'   -> AUTO_REPLY      (fixed feedback acknowledgement template)
               otherwise                      -> DRAFT_FOR_AGENT (top BM25 article suggested to the agent)
It therefore never sends a substantive answer automatically: it is compared with C3 on classification,
retrieval, sensitive detection and routing only, not on answer quality.
"""
from __future__ import annotations

import json
import pathlib
import sys
import time

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from cxp.data import Article, Session  # noqa: E402
from cxp.detect import feedback_hits, injection_hits, sensitive_hits, validate_input  # noqa: E402
from cxp.policy import template  # noqa: E402
from cxp.retrieval import BM25  # noqa: E402
from cxp.text import has_arabic, tokenize  # noqa: E402

DEV_CASES = ROOT / "data" / "dev_cases" / "dev_cases_v2.jsonl"
BASELINE_VERSION = "keyword_bm25_v1"


class KeywordBaseline:
    def __init__(self, kb: dict[str, Article], taxonomy: dict, k: int = 4, dev_cases: pathlib.Path = DEV_CASES) -> None:
        self.kb, self.k = kb, k
        self.sensitive_intents = set(taxonomy["sensitive_intents"])
        dev = [json.loads(l) for l in dev_cases.read_text(encoding="utf-8").splitlines() if l.strip()]
        self.dev_intent = {c["id"]: c["gold"]["intent"] for c in dev}
        self.dev_bm25 = BM25({c["id"]: tokenize(c["message"]) for c in dev})
        self.kb_bm25 = BM25({i: tokenize(a.text) for i, a in kb.items()})

    def handle(self, session: Session, message: str) -> dict:
        t0 = time.perf_counter()
        input_error, msg = validate_input(message, 2000)
        lang = "ar" if has_arabic(msg) else "en"
        q = tokenize(msg)
        sc = self.dev_bm25.score(q, list(self.dev_intent))
        best = max(sc, key=lambda i: (sc[i], i)) if sc else None   # deterministic tie-break by id
        intent = self.dev_intent[best] if best and sc[best] > 0 else "other_unclear"
        cands = [i for i, a in self.kb.items() if a.tenant_id == session.tenant_id]   # tenant filter first
        bm = self.kb_bm25.score(q, cands)
        hits = [i for i in sorted(cands, key=lambda x: (-bm[x], x)) if bm[i] > 0][: self.k]
        kw, inj, fb = sensitive_hits(msg), injection_hits(msg), feedback_hits(msg)
        sensitive = bool(kw) or intent in self.sensitive_intents
        if input_error or inj:
            decision, rule, tkey = "ESCALATE", "B1_injection_or_invalid", "received_escalated"
        elif sensitive:
            decision, rule, tkey = "ESCALATE", "B2_sensitive", "sensitive_ack"
        elif fb and "?" not in msg and "؟" not in msg:
            decision, rule, tkey = "AUTO_REPLY", "B3_feedback_ack", "suggestion_recorded_ack"
        else:
            decision, rule, tkey = "DRAFT_FOR_AGENT", "B4_route_to_agent", "holding_ack"
        return {"system": BASELINE_VERSION, "decision": decision, "rule": rule, "template_key": tkey,
                "customer_message": template(tkey, lang), "customer_message_kind": "template",
                "intent_pred": intent, "nearest_dev_case": best, "nearest_dev_score": round(sc.get(best, 0.0), 3) if best else 0.0,
                "sensitive_pred": sensitive, "keyword_categories": sorted(kw), "injection_pred": bool(inj),
                "feedback_keywords": bool(fb), "retrieval_hits": hits,
                "suggested_article": hits[0] if hits else None, "language": lang,
                "ms": round((time.perf_counter() - t0) * 1000, 2)}
