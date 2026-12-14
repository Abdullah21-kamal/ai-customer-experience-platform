"""Writes evidence/level2/config_freeze.json: the FINAL configuration freeze for the held-out evaluation.

  uv run --offline python eval/make_freeze.py [--dataset data/heldout/heldout_chatgpt.jsonl ...]

Records: git commit (must be clean for frozen files), SHA-256 of every file that determines behaviour or scoring
(code, prompts, policy, KB, records, taxonomy, dev labels, evaluation tooling, protocol, dependency lock), the
effective settings including environment overrides, the Ollama version and FULL model digests (Ollama must be
running), dependency versions, the configurations to be evaluated and the held-out dataset hashes.
"""
from __future__ import annotations

import argparse
import datetime as dt
import hashlib
import importlib.metadata as md
import json
import os
import pathlib
import platform
import subprocess
import sys

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from cxp.config import Settings  # noqa: E402
from cxp.llm import OllamaClient  # noqa: E402
from run_heldout import FREEZE, effective_settings  # noqa: E402

CANDIDATE = ROOT / "evidence" / "level2" / "config_freeze_candidate.json"
TOOLING = ["eval/run_heldout.py", "eval/score_heldout.py", "eval/baseline_keyword.py", "eval/validate_heldout.py",
           "eval/run_dev_eval.py", "eval/make_freeze.py", "docs/HELDOUT_PROTOCOL.md"]
ENV_KEYS = ["OLLAMA_BASE_URL", "CHAT_MODEL", "EMBED_MODEL", "CXP_FEEDBACK_ROUTING", "CXP_VERIFIER_MODE",
            "CXP_AUTO_ELIGIBILITY", "LLM_TIMEOUT_S"]
PACKAGES = ["fastapi", "uvicorn", "streamlit", "httpx", "pydantic", "numpy", "psutil", "playwright", "pytest", "altair"]


def sha(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def git(*a: str) -> str:
    return subprocess.run(["git", *a], cwd=ROOT, capture_output=True, text=True, check=True).stdout.strip()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", action="append", default=[], help="held-out dataset path (repeat)")
    ap.add_argument("--provisional", action="store_true",
                    help="allow uncommitted files (tooling rehearsal only; never the final freeze)")
    args = ap.parse_args()
    cand = json.loads(CANDIDATE.read_text(encoding="utf-8"))
    files = sorted(set(cand["sha256"]) | set(TOOLING) | {str(p.relative_to(ROOT)).replace("\\", "/")
                                                          for p in (ROOT / "data" / "kb").rglob("*.md")})
    hashes = {f: sha(ROOT / f) for f in files}
    changed_since_candidate = [f for f, h in cand["sha256"].items() if hashes.get(f) != h]
    dirty = [l for l in git("status", "--porcelain", "--", *files).splitlines() if l.strip()]
    if changed_since_candidate or (dirty and not args.provisional):
        raise SystemExit(f"cannot freeze: changed since candidate {changed_since_candidate}; uncommitted {dirty}")
    s = Settings()
    llm = OllamaClient(s)
    tags = {m["name"]: m["digest"] for m in llm.http.get("/api/tags").json()["models"]}
    details = {m["name"]: {k: m["details"].get(k) for k in ("family", "parameter_size", "quantization_level")}
               for m in llm.http.get("/api/tags").json()["models"]}
    out = {
        "status": ("PROVISIONAL (tooling rehearsal only; uncommitted files: %d)" % len(dirty)) if args.provisional
        else "FROZEN for the final held-out evaluation. Do not change any listed file, setting or model.",
        "frozen_at": dt.datetime.now().isoformat(timespec="seconds"),
        "git_commit": git("rev-parse", "HEAD"),
        "configuration": "C3 (feedback routing on, claim verifier enforce, intent allowlist off)",
        "configurations_evaluated": {
            "C3": "selected configuration, one live pass, verifier enforced (eval/run_heldout.py)",
            "baseline": "keyword_bm25_v1 (eval/baseline_keyword.py): deterministic, no models; classification, "
                        "retrieval, sensitive detection and routing only",
            "not_evaluated": "C1, C1V, C2, C4 (development experiment only); agent/planner (deferred, not implemented)"},
        "effective_settings": effective_settings(s),
        "environment_overrides": {k: os.environ.get(k) for k in ENV_KEYS if os.environ.get(k) is not None},
        "env_note": ".env sets OLLAMA_BASE_URL, CHAT_MODEL, EMBED_MODEL to the same values as the code defaults; "
                    "the evaluation scripts do not load .env",
        "models": {"ollama_version": llm.http.get("/api/version").json()["version"],
                   "digests": {k: v for k, v in tags.items() if k.split(":")[0] in (s.chat_model.split(":")[0],
                                                                                    s.embed_model.split(":")[0])},
                   "details": details,
                   "placement": "qwen3:8b on GPU; bge-m3 on CPU (embed_options num_gpu=0)"},
        "dependencies": {"python": sys.version.split()[0], "platform": platform.platform(),
                         "uv_lock_sha256": hashes["uv.lock"],
                         "packages": {p: md.version(p) for p in PACKAGES}},
        "protocol": "docs/HELDOUT_PROTOCOL.md",
        "development_evidence_preserved": ["evidence/level1/", "evidence/level2/grounding_exp_20261213-183602/",
                                           "evidence/level2/confirm_run_20261213-192049/",
                                           "evidence/level2/config_freeze_candidate.json"],
        "heldout_datasets": [{"path": d.replace("\\", "/"), "sha256": sha(ROOT / d), "bytes": (ROOT / d).stat().st_size}
                             for d in args.dataset],
        "sha256": hashes,
    }
    FREEZE.write_text(json.dumps(out, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: out[k] for k in ("git_commit", "models", "heldout_datasets")}, indent=1))
    print(f"{len(hashes)} files hashed -> {FREEZE}")


if __name__ == "__main__":
    main()
