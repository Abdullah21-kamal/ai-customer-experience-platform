"""Test fixtures. FakeLLM returns SCRIPTED outputs so deterministic code (policy, evidence, storage,
isolation, failure handling) can be tested without the real model. These tests are NOT evidence of
model quality; model behaviour is measured by eval/run_dev_eval.py against the real local model."""
from __future__ import annotations

import dataclasses
import hashlib
import json
import re

import pytest

from cxp.config import Settings
from cxp.data import Records, load_kb, load_taxonomy
from cxp.llm import CallMetrics, LLMError
from cxp.pipeline import Pipeline
from cxp.retrieval import HybridRetriever
from cxp.store import Store


def analysis_json(intent="how_to_general", questions=None, sensitive=False, injection=False, priority="low",
                  sentiment="neutral", clarify=False, language="en", feedback=None) -> str:
    return json.dumps({"summary_en": "s", "language": language, "intent": intent,
                       "questions": questions if questions is not None else ["q0"], "feedback": feedback or [],
                       "priority": priority,
                       "sentiment": sentiment, "is_sensitive": sensitive, "injection_suspected": injection,
                       "needs_clarification": clarify, "missing_info": []})


def answer_json(claims, answer_type="answered", clarifying_question="") -> str:
    return json.dumps({"answer_type": answer_type, "claims": claims, "clarifying_question": clarifying_question,
                       "missing_info": []})


class FakeLLM:
    """Scripted stand-in. `analysis` / `answer` are lists of str (returned in order) or an LLMError to raise."""

    def __init__(self, analysis=None, answer=None, embed_error: bool = False, verify=None) -> None:
        # verify: None -> every claim SUPPORTED (sized from the prompt); else scripted like analysis/answer
        self.scripts = {"analysis": list(analysis or []), "answer": list(answer or []), "verify": list(verify or [])}
        self.calls: list[str] = []
        self.embed_error = embed_error

    def chat_json(self, purpose, messages, schema, options):
        self.calls.append(purpose)
        if purpose == "verify" and not self.scripts["verify"]:
            n = len(re.findall(r'<claim index="', messages[-1]["content"]))
            return json.dumps({"verdicts": [{"claim_index": i, "verdict": "SUPPORTED", "reason": "fake"}
                                            for i in range(n)]}), CallMetrics(purpose, "fake", 0.0)
        script = self.scripts[purpose]
        item = script.pop(0) if len(script) > 1 else (script[0] if script else "{}")
        if isinstance(item, LLMError):
            raise item
        return item, CallMetrics(purpose, "fake", 0.0)

    def embed(self, texts):
        if self.embed_error:
            raise LLMError("unavailable", "fake")
        vecs = []
        for t in texts:  # deterministic pseudo-embedding from character trigrams
            v = [0.0] * 64
            for i in range(len(t) - 2):
                v[int(hashlib.md5(t[i:i + 3].encode()).hexdigest(), 16) % 64] += 1.0
            vecs.append(v)
        return vecs, CallMetrics("embed", "fake", 0.0)


@pytest.fixture(scope="session")
def settings():
    return Settings()


@pytest.fixture(scope="session")
def kb(settings):
    return load_kb(settings.kb_dir)


@pytest.fixture(scope="session")
def records(settings):
    return Records(settings.records_path)


@pytest.fixture(scope="session")
def taxonomy(settings):
    return load_taxonomy(settings.taxonomy_path)


@pytest.fixture
def make_pipeline(settings, kb, records, taxonomy, tmp_path):
    def _make(llm: FakeLLM, **overrides) -> Pipeline:
        retriever = HybridRetriever(kb, llm, tmp_path / "emb.json", "fake")
        s = dataclasses.replace(settings, **overrides) if overrides else settings
        return Pipeline(s, llm, kb, records, taxonomy, Store(":memory:"), retriever)
    return _make
