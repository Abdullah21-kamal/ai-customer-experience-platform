"""Central settings. Values can be overridden by environment variables (see .env.example)."""
from __future__ import annotations

import os
import pathlib
from dataclasses import dataclass, field

ROOT = pathlib.Path(__file__).resolve().parents[1]


@dataclass(frozen=True)
class Settings:
    ollama_url: str = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434")
    chat_model: str = os.getenv("CHAT_MODEL", "qwen3:8b")
    embed_model: str = os.getenv("EMBED_MODEL", "bge-m3")
    # D-010: bge-m3 on CPU so qwen3:8b stays resident in the 8 GB of VRAM (no swap reloads).
    embed_options: dict = field(default_factory=lambda: {"num_gpu": 0})
    analysis_options: dict = field(default_factory=lambda: {"temperature": 0.1, "top_p": 0.8, "num_ctx": 8192, "seed": 0})
    answer_options: dict = field(default_factory=lambda: {"temperature": 0.2, "top_p": 0.8, "num_ctx": 8192, "seed": 0})
    verify_options: dict = field(default_factory=lambda: {"temperature": 0.0, "top_p": 0.8, "num_ctx": 8192, "seed": 0})
    # ---- Level 2 grounding configuration (selected by the development experiment; see DECISION_LOG)
    feedback_routing: bool = os.getenv("CXP_FEEDBACK_ROUTING", "1") == "1"
    verifier_mode: str = os.getenv("CXP_VERIFIER_MODE", "enforce")      # enforce | shadow | off
    auto_eligibility: bool = os.getenv("CXP_AUTO_ELIGIBILITY", "0") == "1"
    think: bool = False                  # D-009: thinking off for the fixed pipeline
    llm_timeout_s: float = float(os.getenv("LLM_TIMEOUT_S", "180"))
    keep_alive: str = "30m"
    retrieval_k: int = 4
    max_message_chars: int = 2000
    min_evidence_chars: int = 6
    kb_dir: pathlib.Path = ROOT / "data" / "kb"
    records_path: pathlib.Path = ROOT / "data" / "records" / "records.json"
    taxonomy_path: pathlib.Path = ROOT / "data" / "taxonomy.json"
    runtime_dir: pathlib.Path = ROOT / "data" / "runtime"
    db_path: pathlib.Path = pathlib.Path(os.getenv("CXP_DB_PATH") or ROOT / "data" / "runtime" / "cxp.sqlite")
    company_names: dict = field(default_factory=lambda: {"tenant_a": "Meetora (fictional)",
                                                         "tenant_b": "Sahel Advisory (fictional)"})
