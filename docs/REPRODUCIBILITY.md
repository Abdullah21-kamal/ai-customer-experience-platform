# Reproducibility

Every check below runs **offline**: no model and no network. The commands assume `uv sync` has been run.

## 1. Tests
```powershell
uv run pytest            # 83 passed, 1 deselected (the live-model test)
```

## 2. Check the configuration freeze
`evidence/level2/config_freeze.json` records the SHA-256 of the 45 files that defined the evaluated system (code, development data, knowledge base, records, taxonomy, protocol, evaluation scripts, `pyproject.toml`, `uv.lock`). All 45 are byte-identical in this repository:
```powershell
uv run python -c "import json,hashlib,pathlib; d=json.load(open('evidence/level2/config_freeze.json',encoding='utf-8'))['sha256']; bad=[p for p,h in d.items() if hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()!=h]; print(len(d)-len(bad),'/',len(d),'match',bad)"
```
Expected output: `45 / 45 match []`. The two held-out datasets also match the hashes in `evidence/final_eval/heldout_run_20261213-203005/run_meta.json`.

`.gitattributes` disables line-ending conversion (`* -text`), so a checkout on any platform keeps these files byte-identical.

## 3. Re-derive the graded held-out scores
The frozen scorer recomputes every measure from the stored raw run and the stored grades. Run it on a copy, because it writes its outputs next to the run:
```powershell
New-Item -ItemType Directory -Force rescore | Out-Null
Copy-Item evidence/final_eval/heldout_run_20261213-203005/run_meta.json, evidence/final_eval/heldout_run_20261213-203005/c3_cases.jsonl, evidence/final_eval/heldout_run_20261213-203005/baseline_cases.jsonl rescore/
uv run python eval/score_heldout.py rescore --grades evidence/final_eval/grading_heldout_run_20261213-203005/grades_chatgpt.jsonl
```
The resulting `rescore/score.json` is identical to `evidence/final_eval/graded_score_heldout_run_20261213-203005/score.json`, except the `run` field, which holds the folder name. This was verified for this release. Delete `rescore/` afterwards.

## 4. Rebuild the evaluation page index
`uv run python eval/build_eval_index.py` regenerates `evidence/eval_index.json` from the evidence files. Only the `generated_at` timestamp changes.

## 5. Re-running the models (optional, not offline)
- `uv run pytest -m live`, the browser journeys and the n8n checks need the local models, and the n8n checks need Docker (see the README).
- `eval/run_heldout.py` refuses to run if any frozen hash, setting, Ollama version or model digest differs. The held-out cases are now public, so they are no longer "held out": any future version should be evaluated on new cases.
- Model outputs vary slightly between runs even with fixed seeds and low temperatures. The published results come from the single recorded execution, not from a rerun.

## 6. How this public repository differs from the development repository
This repository is a curated release with a fresh history. It was built from an allowlist of tracked development files.

**Byte-identical to the development repository:**
- all 45 frozen files, `cxp/`, `app/`, the evaluation and test code, `data/`;
- the included `evidence/` files;
- `docs/HELDOUT_PROTOCOL.md` and `docs/HELDOUT_FAILURE_ANALYSIS.md`;
- `.gitattributes`, `.streamlit/config.toml`, `pyproject.toml` and `uv.lock`.

**Edited for the public release** (none of these is frozen):

| File | Change |
|---|---|
| `FINAL_HELDOUT_REPORT.md` | One evidence-table row removed (it pointed to a private review archive and a development commit), and a one-line note added. All results and text are otherwise unchanged |
| `scripts/env.ps1`, `scripts/start_app.ps1`, `scripts/start_ollama.ps1`, `deploy/n8n/docker-compose.yml` | Comments only: references to the original machine's drive letters were generalised. No behaviour changed |
| `docs/assets/architecture.html` and `architecture.png` | Wording refined ("requests detected as refund, account or data requests are routed to a person"; Markdown articles and JSON records) and rendered at 2× |

**Written for the public release:** `README.md`, `LICENSE`, `THIRD_PARTY_NOTICES.md`, `.gitignore`, `.env.example` (an unused optional cloud-model key line removed), `docs/ARCHITECTURE.md`, `docs/DESIGN_DECISIONS.md`, `docs/CASE_STUDY.md`, this file, `evidence/README.md`, and the screenshots in `docs/assets/screenshots/`. The screenshots are cropped from real captures of the application and from stills of the demo video, with the video's caption band removed.

**Not included:**
- the development logs and the raw decision record (a curated version is `docs/DESIGN_DECISIONS.md`);
- working notes, development instructions and intermediate reports;
- the demo-video production tooling and media;
- earlier browser-journey runs and presentation screenshots;
- run databases, model files and local runtime data.

**Comments in frozen code** that mention `DECISION_LOG` or decision IDs (`D-009`, `D-010`, `D-013`…) refer to the development decision record. The matching entries are in `docs/DESIGN_DECISIONS.md`. Several references point to the development history, which is not published: the git tag `v1.0-evaluated`, which the AI evaluation page shows; the commit `2995066` in `config_freeze.json`, `EVIDENCE_INDEX.md` and `data/heldout/LABEL_NOTES.md`; and "Level 3", a planned next phase mentioned in a code comment. These references were left unchanged so that the hashed and evidence files stay byte-identical. The freeze hashes above are the check that does not depend on that history.
