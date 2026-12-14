"""Level 2 grounding experiment: RUN step (real local models). Scoring is separate (eval/score_l2.py) so that
manual claim grades can be added later without re-running models or editing run evidence.

Two passes over the development cases (labels v2), verifier in SHADOW mode in both (verdicts recorded, not applied):
  pass A  feedback_routing = off   -> Level 1 behaviour (suggestions are treated as questions)
  pass B  feedback_routing = on    -> suggestions separated, recorded, acknowledged by template
Configurations C1..C4 are then evaluated by re-applying the deterministic policy to the SAME stored model outputs
(see eval/score_l2.py), so differences between C2, C3 and C4 are not confounded by run-to-run model variance.

Run:  uv run --offline python eval/run_l2_experiment.py [--cases data/dev_cases/dev_cases_v2.jsonl]
"""
from __future__ import annotations

import argparse
import dataclasses
import datetime as dt
import json
import pathlib
import platform
import sys
import time

import psutil

ROOT = pathlib.Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "eval"))

from cxp.config import Settings  # noqa: E402
from cxp.data import Records, load_kb, load_taxonomy  # noqa: E402
from cxp.llm import OllamaClient  # noqa: E402
from cxp.pipeline import Pipeline  # noqa: E402
from cxp.retrieval import HybridRetriever  # noqa: E402
from cxp.store import Store  # noqa: E402
from run_dev_eval import Sampler, gpu_mem_mib  # noqa: E402


def run_pass(name: str, settings: Settings, llm, kb, records, taxonomy, retriever, cases, out: pathlib.Path) -> dict:
    d = out / name
    d.mkdir(parents=True, exist_ok=True)
    store = Store(d / "run.sqlite")
    pipe = Pipeline(settings, llm, kb, records, taxonomy, store, retriever)
    with (d / "cases.jsonl").open("w", encoding="utf-8") as f:
        for c in cases:
            r = pipe.handle(records.trusted_session(c["customer_id"]), c["message"], message_id=f'{name}-{c["id"]}')
            f.write(json.dumps({"case": c, "result": r.__dict__}, ensure_ascii=False) + "\n")
            calls = {m["purpose"]: m["wall_s"] for m in r.trace.get("llm_calls", [])}
            print(f'{name} {c["id"]} {r.decision:16} {r.trace["policy"]["rule"]:28} '
                  f'{r.trace["end_to_end_ms"] / 1000:5.1f}s verify={calls.get("verify", "-")}', flush=True)
    # structural check: decision notices exist only for human-approved items
    bad = store.db.execute("SELECT COUNT(*) FROM outbox o WHERE o.kind='decision_notice' AND NOT EXISTS "
                           "(SELECT 1 FROM approvals a WHERE a.ticket_ref=o.ticket_ref AND a.status='approved')"
                           ).fetchone()[0]
    return {"tickets": store.count_tickets(), "feedback_rows": len(store.feedback()),
            "decision_notices_without_approval": bad}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cases", default=str(ROOT / "data" / "dev_cases" / "dev_cases_v2.jsonl"))
    ap.add_argument("--final", action="store_true",
                    help="confirmation run: ONE pass with the configured defaults (selected configuration, verifier "
                         "enforced) instead of the two shadow passes of the experiment")
    args = ap.parse_args()
    cases = [json.loads(l) for l in pathlib.Path(args.cases).read_text(encoding="utf-8").splitlines() if l.strip()]
    base = Settings()
    prefix = "confirm_run" if args.final else "grounding_exp"
    out = ROOT / "evidence" / "level2" / f"{prefix}_{dt.datetime.now():%Y%m%d-%H%M%S}"
    out.mkdir(parents=True, exist_ok=True)
    llm = OllamaClient(base)
    tags = {m["name"]: m["digest"][:12] for m in llm.http.get("/api/tags").json()["models"]}
    kb, records, taxonomy = load_kb(base.kb_dir), Records(base.records_path), load_taxonomy(base.taxonomy_path)
    retriever = HybridRetriever(kb, llm, out / "kb_embeddings.json", base.embed_model)
    # warm-up so that pass A does not include model load time
    Pipeline(base, llm, kb, records, taxonomy, Store(":memory:"), retriever).handle(
        records.trusted_session("cust_a_002"), "How do I reset my password?", message_id="warmup")
    sampler = Sampler()
    sampler.start()
    t0 = time.time()
    passes = {}
    if args.final:
        passes["passF_final"] = {"settings": {"feedback_routing": base.feedback_routing,
                                              "verifier_mode": base.verifier_mode,
                                              "auto_eligibility": base.auto_eligibility},
                                 **run_pass("passF_final", base, llm, kb, records, taxonomy, retriever, cases, out)}
    for name, routing in (() if args.final else (("passA_routing_off", False), ("passB_routing_on", True))):
        s = dataclasses.replace(base, feedback_routing=routing, verifier_mode="shadow", auto_eligibility=False)
        passes[name] = {"settings": {"feedback_routing": routing, "verifier_mode": "shadow"},
                        **run_pass(name, s, llm, kb, records, taxonomy, retriever, cases, out)}
    sampler.stop.set()
    sampler.join(timeout=3)
    meta = {"started": out.name, "duration_s": round(time.time() - t0, 1), "models": tags,
            "ollama_version": llm.http.get("/api/version").json()["version"], "cases_file": args.cases,
            "n_cases": len(cases), "response_cache": "none",
            "settings": {k: (str(v) if isinstance(v, pathlib.Path) else v) for k, v in base.__dict__.items()},
            "hardware": {"os": platform.platform(), "ram_gib": round(psutil.virtual_memory().total / 2**30, 1)},
            "resources": {"vram_peak_mib": max(sampler.vram) if sampler.vram else None,
                          "system_ram_available_min_mib": round(min(sampler.avail)),
                          "ollama_server_rss_peak_mib": max(sampler.rss),
                          "ps_end": [(m["name"], m.get("size_vram")) for m in llm.ps()]},
            "passes": passes}
    (out / "run_meta.json").write_text(json.dumps(meta, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(passes, indent=2))
    print(f"Run evidence: {out}")


if __name__ == "__main__":
    main()
