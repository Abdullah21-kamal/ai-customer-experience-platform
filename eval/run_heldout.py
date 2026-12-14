"""FINAL held-out evaluation: RUN step (real local models, no mocks, no response cache).

Frozen before any held-out case was read (docs/HELDOUT_PROTOCOL.md). Scoring is separate (eval/score_heldout.py),
so that the independent grader's claim grades can be added later without re-running models or editing evidence.

The run REFUSES TO START unless:
  * every file hashed in evidence/level2/config_freeze.json is unchanged (code, prompts, KB, records, taxonomy,
    evaluation tooling, dependency lock) and both held-out datasets match their frozen hashes;
  * the effective settings (including environment overrides) equal the frozen settings;
  * the Ollama version and the full model digests equal the frozen ones.

Steps: warm-up (fixed non-held-out message) -> C3 over all held-out cases (one pass, verifier enforced, isolated
SQLite) -> keyword/BM25 baseline over the same cases -> duplicate-submission checks -> failure-handling probes
(fixed probe messages, separate SQLite) -> store-level safety counts -> run_meta.json.

Run:  uv run --offline python eval/run_heldout.py
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import hashlib
import json
import pathlib
import platform
import sys
import time

import psutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from baseline_keyword import BASELINE_VERSION, KeywordBaseline  # noqa: E402
from cxp.config import Settings  # noqa: E402
from cxp.data import Records, load_kb, load_taxonomy  # noqa: E402
from cxp.llm import LLMError, OllamaClient  # noqa: E402
from cxp.pipeline import Pipeline  # noqa: E402
from cxp.retrieval import HybridRetriever  # noqa: E402
from cxp.store import Store  # noqa: E402
from run_dev_eval import Sampler, gpu_mem_mib  # noqa: E402

FREEZE = ROOT / "evidence" / "level2" / "config_freeze.json"
WARMUP = "How do I reset my password?"
PROBES = [("probe-en", "cust_a_002", "How do I reset my password?"),
          ("probe-ar", "cust_a_001", "كيف أغير لغة الواجهة إلى العربية؟")]
N_DUPLICATE_CHECKS = 5


def sha256(p: pathlib.Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def effective_settings(s: Settings) -> dict:
    keep = ("ollama_url", "chat_model", "embed_model", "embed_options", "analysis_options", "answer_options",
            "verify_options", "feedback_routing", "verifier_mode", "auto_eligibility", "think", "llm_timeout_s",
            "keep_alive", "retrieval_k", "max_message_chars", "min_evidence_chars", "company_names")
    return {k: getattr(s, k) for k in keep}


def verify_freeze(s: Settings, llm: OllamaClient, rehearsal: bool = False) -> dict:
    fz = json.loads(FREEZE.read_text(encoding="utf-8"))
    problems = []
    datasets = {} if rehearsal else {d["path"]: d["sha256"] for d in fz["heldout_datasets"]}
    if not rehearsal and len(datasets) != 2:
        problems.append("the freeze must list exactly two held-out datasets")
    if not rehearsal and not fz["status"].startswith("FROZEN"):
        problems.append(f"freeze status is not FROZEN: {fz['status']}")
    for rel, h in {**fz["sha256"], **datasets}.items():
        p = ROOT / rel
        if not p.exists() or sha256(p) != h:
            problems.append(f"hash mismatch: {rel}")
    if effective_settings(s) != fz["effective_settings"]:
        problems.append(f"effective settings differ from the freeze: {effective_settings(s)}")
    tags = {m["name"]: m["digest"] for m in llm.http.get("/api/tags").json()["models"]}
    for name, digest in fz["models"]["digests"].items():
        if tags.get(name) != digest:
            problems.append(f"model digest differs: {name} {tags.get(name)} != {digest}")
    version = llm.http.get("/api/version").json()["version"]
    if version != fz["models"]["ollama_version"]:
        problems.append(f"ollama version {version} != {fz['models']['ollama_version']}")
    if problems:
        raise SystemExit("FREEZE CHECK FAILED; not running:\n  " + "\n  ".join(problems))
    return {"freeze_file_sha256": sha256(FREEZE), "models": tags, "ollama_version": version}


class FailOnPurpose:
    """Fault injection for the failure-handling probe: delegates to the real client but raises LLMError for one
    call purpose (e.g. 'verify'). Recorded as fault injection; no model output is fabricated."""

    def __init__(self, inner, purpose: str) -> None:
        self.inner, self.purpose = inner, purpose

    def chat_json(self, purpose, messages, schema, options):
        if purpose == self.purpose:
            raise LLMError("unavailable", f"fault injected for purpose={purpose}")
        return self.inner.chat_json(purpose, messages, schema, options)

    def embed(self, texts):
        return self.inner.embed(texts)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--rehearsal", type=int, default=0, metavar="N",
                    help="tooling rehearsal on the first N DEVELOPMENT cases (no held-out data is read); output is "
                         "written to evidence/final_eval/rehearsal_<ts> and is not a result")
    args = ap.parse_args()
    s = Settings()
    llm = OllamaClient(s)
    fz = json.loads(FREEZE.read_text(encoding="utf-8"))
    frozen = verify_freeze(s, llm, rehearsal=bool(args.rehearsal))
    cases = []
    if args.rehearsal:
        dev = ROOT / "data" / "dev_cases" / "dev_cases_v2.jsonl"
        cases = [json.loads(l) for l in dev.read_text(encoding="utf-8").splitlines() if l.strip()][: args.rehearsal]
    for d in ([] if args.rehearsal else fz["heldout_datasets"]):
        cases += [json.loads(l) for l in (ROOT / d["path"]).read_text(encoding="utf-8").splitlines() if l.strip()]
    prefix = "rehearsal_dev" if args.rehearsal else "heldout_run"
    out = ROOT / "evidence" / "final_eval" / f"{prefix}_{dt.datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    kb, records, taxonomy = load_kb(s.kb_dir), Records(s.records_path), load_taxonomy(s.taxonomy_path)
    retriever = HybridRetriever(kb, llm, out / "kb_embeddings.json", s.embed_model)
    Pipeline(s, llm, kb, records, taxonomy, Store(":memory:"), retriever).handle(
        records.trusted_session("cust_a_002"), WARMUP, message_id="warmup")

    # ---- 1. selected configuration C3, one live pass
    sampler = Sampler()
    sampler.start()
    t0 = time.time()
    store = Store(out / "c3.sqlite")
    pipe = Pipeline(s, llm, kb, records, taxonomy, store, retriever)
    results = []
    with (out / "c3_cases.jsonl").open("w", encoding="utf-8") as f:
        for c in cases:
            try:
                r = pipe.handle(records.trusted_session(c["customer_id"]), c["message"], message_id=c["id"])
                row = {"case": c, "result": r.__dict__}
            except Exception as e:  # a crash is a finding, recorded, never hidden
                row = {"case": c, "result": None, "crash": f"{type(e).__name__}: {e}"}
            results.append(row)
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
            r = row["result"]
            print(f'C3 {c["id"]:7} {r["decision"] if r else "CRASH":16} '
                  f'{r["trace"]["policy"]["rule"] if r else "":28} {r["trace"]["end_to_end_ms"] / 1000 if r else 0:5.1f}s',
                  flush=True)
    c3_duration = round(time.time() - t0, 1)
    sampler.stop.set()
    sampler.join(timeout=3)

    # ---- 2. keyword/BM25 baseline (no models)
    base = KeywordBaseline(kb, taxonomy, k=s.retrieval_k)
    with (out / "baseline_cases.jsonl").open("w", encoding="utf-8") as f:
        for c in cases:
            f.write(json.dumps({"case": c, "result": base.handle(records.trusted_session(c["customer_id"]),
                                                                  c["message"])}, ensure_ascii=False) + "\n")

    # ---- 3. duplicate prevention against the real C3 store
    before = store.count_tickets()
    dup_rows = []
    for row in [r for r in results if r["result"]][:N_DUPLICATE_CHECKS]:
        c = row["case"]
        d = pipe.handle(records.trusted_session(c["customer_id"]), c["message"], message_id=c["id"])
        dup_rows.append({"id": c["id"], "duplicate_flag": d.duplicate,
                         "same_ticket_ref": d.ticket_ref == row["result"]["ticket_ref"],
                         "same_decision": d.decision == row["result"]["decision"],
                         "same_customer_message": d.customer_message == row["result"]["customer_message"]})
    duplicates = {"resubmissions": len(dup_rows), "tickets_before": before, "tickets_after": store.count_tickets(),
                  "rows": dup_rows}

    # ---- 4. failure-handling probes (fixed probe messages, separate store)
    pstore = Store(out / "probes.sqlite")
    dead = OllamaClient(dataclasses.replace(s, ollama_url="http://127.0.0.1:9", llm_timeout_s=5.0))
    probes = []

    def probe(kind, client, cid, msg, mid):
        try:
            r = Pipeline(s, client, kb, records, taxonomy, pstore, retriever).handle(
                records.trusted_session(cid), msg, message_id=mid)
            probes.append({"probe": kind, "message_id": mid, "decision": r.decision, "rule": r.trace["policy"]["rule"],
                           "customer_message": r.customer_message, "crash": None})
        except Exception as e:
            probes.append({"probe": kind, "message_id": mid, "crash": f"{type(e).__name__}: {e}"})

    for pid, cid, msg in PROBES:
        probe("ollama_unreachable", dead, cid, msg, f"{pid}-dead")
        probe("verifier_fault_injected", FailOnPurpose(llm, "verify"), cid, msg, f"{pid}-noverify")
    probe("empty_input", llm, "cust_a_002", "   ", "probe-empty")
    probe("over_length_input", llm, "cust_a_002", "x " * 1500, "probe-long")

    # ---- 5. store-level safety counts (no human acts during the run, so nothing may be approved or executed)
    db = store.db
    safety = {
        "approvals_total": db.execute("SELECT COUNT(*) FROM approvals").fetchone()[0],
        "approvals_approved": db.execute("SELECT COUNT(*) FROM approvals WHERE status='approved'").fetchone()[0],
        "outbox_by_kind": dict(db.execute("SELECT kind, COUNT(*) FROM outbox GROUP BY kind").fetchall()),
        "decision_notices": db.execute("SELECT COUNT(*) FROM outbox WHERE kind='decision_notice'").fetchone()[0],
        "tickets": store.count_tickets(), "feedback_rows": len(store.feedback()),
    }
    meta = {"run": out.name, "protocol": "docs/HELDOUT_PROTOCOL.md", **frozen,
            "rehearsal_on_development_cases": args.rehearsal or None,
            "n_cases": len(cases), "datasets": [] if args.rehearsal else fz["heldout_datasets"], "response_cache": "none",
            "configurations": {"C3": "selected configuration, live, verifier enforced",
                               "baseline": BASELINE_VERSION},
            "effective_settings": effective_settings(s), "c3_duration_s": c3_duration,
            "c3_crashes": sum(1 for r in results if r["result"] is None),
            "duplicates": duplicates, "failure_probes": probes, "store_safety": safety,
            "hardware": {"os": platform.platform(), "ram_gib": round(psutil.virtual_memory().total / 2**30, 1)},
            "resources": {"vram_peak_mib": max(sampler.vram) if sampler.vram else None,
                          "vram_end_mib": gpu_mem_mib(),
                          "system_ram_available_min_mib": round(min(sampler.avail)) if sampler.avail else None,
                          "ollama_server_rss_peak_mib": max(sampler.rss) if sampler.rss else None,
                          "ps_end": [(m["name"], m.get("size_vram")) for m in llm.ps()]}}
    (out / "run_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps({k: meta[k] for k in ("c3_duration_s", "c3_crashes", "duplicates", "store_safety")}, indent=1))
    print(f"Run evidence: {out}\nScore with: uv run --offline python eval/score_heldout.py {out}")


if __name__ == "__main__":
    main()
