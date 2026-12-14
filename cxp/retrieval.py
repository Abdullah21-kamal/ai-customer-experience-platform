"""Hybrid retrieval: BM25 (lexical) + bge-m3 embeddings (semantic, cross-lingual), fused with RRF.

Tenant isolation: candidates are filtered to the session's tenant BEFORE any scoring, so another tenant's
article can never be ranked, returned or shown to the model.
"""
from __future__ import annotations

import hashlib
import json
import math
import pathlib
from collections import Counter
from dataclasses import dataclass

import numpy as np

from .data import Article
from .llm import LLM, CallMetrics, LLMError
from .text import tokenize


class BM25:
    def __init__(self, docs: dict[str, list[str]], k1: float = 1.5, b: float = 0.75) -> None:
        self.docs, self.k1, self.b = docs, k1, b
        self.avgdl = sum(len(t) for t in docs.values()) / max(1, len(docs))
        df = Counter(term for toks in docs.values() for term in set(toks))
        n = len(docs)
        self.idf = {t: math.log(1 + (n - f + 0.5) / (f + 0.5)) for t, f in df.items()}
        self.tf = {d: Counter(t) for d, t in docs.items()}

    def score(self, query: list[str], doc_ids: list[str]) -> dict[str, float]:
        out = {}
        for d in doc_ids:
            tf, dl, s = self.tf[d], len(self.docs[d]), 0.0
            for q in query:
                if q in tf:
                    f = tf[q]
                    s += self.idf[q] * f * (self.k1 + 1) / (f + self.k1 * (1 - self.b + self.b * dl / self.avgdl))
            out[d] = s
        return out


@dataclass
class Hit:
    article_id: str
    rrf: float
    bm25_rank: int | None
    dense_rank: int | None
    cosine: float | None


class HybridRetriever:
    RRF_K = 60

    def __init__(self, kb: dict[str, Article], llm: LLM, cache_path: pathlib.Path, embed_model: str) -> None:
        self.kb, self.llm = kb, llm
        self.bm25 = BM25({i: tokenize(a.text) for i, a in kb.items()})
        self.vectors: dict[str, np.ndarray] = {}
        self.index_metrics: CallMetrics | None = None
        self.dense_available = True
        self._load_or_build(cache_path, embed_model)

    def _load_or_build(self, cache_path: pathlib.Path, embed_model: str) -> None:
        # Cache of KB *document* embeddings (not of model answers), keyed by model + exact text.
        keys = {i: hashlib.sha256(f"{embed_model}\n{a.text}".encode()).hexdigest() for i, a in self.kb.items()}
        cache = json.loads(cache_path.read_text(encoding="utf-8")) if cache_path.exists() else {}
        missing = [i for i, k in keys.items() if k not in cache]
        if missing:
            try:
                vecs, self.index_metrics = self.llm.embed([self.kb[i].text for i in missing])
                for i, v in zip(missing, vecs):
                    cache[keys[i]] = v
                cache_path.parent.mkdir(parents=True, exist_ok=True)
                cache_path.write_text(json.dumps(cache), encoding="utf-8")
            except LLMError:
                self.dense_available = False  # degrade to BM25 only; recorded in traces
        for i, k in keys.items():
            if k in cache:
                v = np.asarray(cache[k], dtype=np.float32)
                self.vectors[i] = v / (np.linalg.norm(v) or 1.0)

    def search(self, tenant_id: str, queries: list[str], k: int) -> tuple[list[Hit], list[CallMetrics], list[str]]:
        notes: list[str] = []
        candidates = [i for i, a in self.kb.items() if a.tenant_id == tenant_id]  # isolation first
        if not candidates:
            return [], [], ["no articles for tenant"]
        fused: dict[str, float] = {i: 0.0 for i in candidates}
        best_bm25: dict[str, int] = {}
        best_dense: dict[str, int] = {}
        best_cos: dict[str, float] = {}
        metrics: list[CallMetrics] = []
        qvecs: list[np.ndarray | None] = [None] * len(queries)
        if self.dense_available and all(i in self.vectors for i in candidates):
            try:
                vecs, m = self.llm.embed(queries)
                metrics.append(m)
                qvecs = [np.asarray(v, dtype=np.float32) / (np.linalg.norm(v) or 1.0) for v in vecs]
            except LLMError as e:
                notes.append(f"dense retrieval unavailable ({e.kind}); BM25 only")
        else:
            notes.append("dense index unavailable; BM25 only")
        for q, qv in zip(queries, qvecs):
            bm = self.bm25.score(tokenize(q), candidates)
            for rank, i in enumerate(sorted(candidates, key=lambda x: -bm[x]), start=1):
                if bm[i] > 0:
                    fused[i] += 1.0 / (self.RRF_K + rank)
                    best_bm25[i] = min(best_bm25.get(i, rank), rank)
            if qv is not None:
                cos = {i: float(self.vectors[i] @ qv) for i in candidates}
                for rank, i in enumerate(sorted(candidates, key=lambda x: -cos[x]), start=1):
                    fused[i] += 1.0 / (self.RRF_K + rank)
                    best_dense[i] = min(best_dense.get(i, rank), rank)
                    best_cos[i] = max(best_cos.get(i, -1.0), cos[i])
        ranked = sorted(candidates, key=lambda x: -fused[x])[:k]
        return [Hit(i, round(fused[i], 5), best_bm25.get(i), best_dense.get(i), round(best_cos[i], 4) if i in best_cos else None)
                for i in ranked], metrics, notes
