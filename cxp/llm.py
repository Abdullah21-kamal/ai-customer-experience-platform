"""Thin Ollama client: JSON-schema chat and embeddings, with timing metrics and typed failures.

Every failure is raised as LLMError(kind) so the pipeline can fail CLOSED (escalate to a human).
"""
from __future__ import annotations

import time
from dataclasses import asdict, dataclass
from typing import Any, Protocol

import httpx

from .config import Settings


class LLMError(Exception):
    def __init__(self, kind: str, detail: str = "") -> None:
        super().__init__(f"{kind}: {detail}")
        self.kind = kind  # unavailable | timeout | http | invalid_output
        self.detail = detail


@dataclass
class CallMetrics:
    purpose: str
    model: str
    wall_s: float
    load_s: float = 0.0
    prompt_eval_s: float = 0.0
    eval_s: float = 0.0
    total_s: float = 0.0
    prompt_tokens: int = 0
    output_tokens: int = 0

    @property
    def unexplained_s(self) -> float:
        """Wall time not covered by Ollama's own load+prompt+generation timers (HTTP, queueing, scheduling)."""
        return round(self.wall_s - (self.load_s + self.prompt_eval_s + self.eval_s), 3)

    def as_dict(self) -> dict:
        d = asdict(self)
        d["unexplained_s"] = self.unexplained_s
        d["tokens_per_s"] = round(self.output_tokens / self.eval_s, 1) if self.eval_s else None
        return d


class LLM(Protocol):
    def chat_json(self, purpose: str, messages: list[dict], schema: dict, options: dict) -> tuple[str, CallMetrics]: ...
    def embed(self, texts: list[str]) -> tuple[list[list[float]], CallMetrics]: ...


class OllamaClient:
    def __init__(self, settings: Settings) -> None:
        self.s = settings
        self.http = httpx.Client(base_url=settings.ollama_url, timeout=settings.llm_timeout_s)

    def _post(self, path: str, body: dict) -> tuple[dict, float]:
        t0 = time.perf_counter()
        try:
            r = self.http.post(path, json=body)
        except httpx.TimeoutException as e:
            raise LLMError("timeout", str(e)) from e
        except httpx.TransportError as e:  # connection refused, DNS, reset
            raise LLMError("unavailable", str(e)) from e
        wall = time.perf_counter() - t0
        if r.status_code == 404:
            raise LLMError("unavailable", f"model not found: {r.text[:200]}")
        if r.status_code >= 400:
            raise LLMError("http", f"{r.status_code}: {r.text[:200]}")
        return r.json(), wall

    def chat_json(self, purpose: str, messages: list[dict], schema: dict, options: dict) -> tuple[str, CallMetrics]:
        body: dict[str, Any] = {"model": self.s.chat_model, "messages": messages, "stream": False, "format": schema,
                                "think": self.s.think, "options": options, "keep_alive": self.s.keep_alive}
        d, wall = self._post("/api/chat", body)
        m = CallMetrics(purpose, self.s.chat_model, round(wall, 3), d.get("load_duration", 0) / 1e9,
                        d.get("prompt_eval_duration", 0) / 1e9, d.get("eval_duration", 0) / 1e9,
                        d.get("total_duration", 0) / 1e9, d.get("prompt_eval_count", 0), d.get("eval_count", 0))
        return d.get("message", {}).get("content", ""), m

    def embed(self, texts: list[str]) -> tuple[list[list[float]], CallMetrics]:
        body = {"model": self.s.embed_model, "input": texts, "keep_alive": self.s.keep_alive,
                "options": self.s.embed_options}
        d, wall = self._post("/api/embed", body)
        m = CallMetrics("embed", self.s.embed_model, round(wall, 3), d.get("load_duration", 0) / 1e9,
                        prompt_tokens=d.get("prompt_eval_count", 0), total_s=d.get("total_duration", 0) / 1e9)
        return d["embeddings"], m

    def ps(self) -> list[dict]:
        try:
            return self.http.get("/api/ps", timeout=5).json().get("models", [])
        except Exception:
            return []

    def unload_all(self) -> None:
        for m in (self.s.chat_model, self.s.embed_model):
            try:
                path = "/api/embed" if m == self.s.embed_model else "/api/generate"
                body = {"model": m, "keep_alive": 0}
                if path == "/api/embed":
                    body["input"] = "x"
                self.http.post(path, json=body, timeout=60)
            except Exception:
                pass
