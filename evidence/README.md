# Evidence

These are the outputs of the actual runs, copied **byte-identical** from the development repository (the one exception is this README). Nothing here was edited after it was written; where a run needed a correction, the correction sits next to it in an `ERRATA.md`. Run databases and other git-ignored binaries are not included; every row they contained is also in the JSON Lines files.

## Final held-out evaluation: `final_eval/`
| Path | What it is |
|---|---|
| `heldout_run_20261213-203005/` | **The single held-out execution.** `c3_cases.jsonl` holds each case with its full result and execution trace. `baseline_cases.jsonl` holds the keyword/BM25 baseline results. `run_meta.json` holds the freeze check, models, settings, duplicate checks, failure probes and resources. `score.*` holds the preliminary scores, before grading |
| `heldout_run_20261213-203005_console.txt` | Console log of that execution |
| `grading_heldout_run_20261213-203005/` | The grader's files (`grades_chatgpt.jsonl`, `response_grades_chatgpt.jsonl`), the templates and the instructions given to the grader |
| `graded_score_heldout_run_20261213-203005/` | **Final graded scores:** the frozen scorer run on byte-identical copies of the raw files with the grades. `score.md` gives all measures; `supplementary.md` and `response_grades_summary.md` give the descriptive analyses added after execution |
| `dataset_validation_*/` | Schema validation of the two held-out case files, first one alone and then both |
| `rehearsal_dev_20261213-201802/` | A tooling rehearsal on six development cases. **Not a result** |
| `EVIDENCE_INDEX.md` | The index written at the time |

## Configuration and development: `level2/`, `level1/`, `smoke/`
| Path | What it is |
|---|---|
| `level2/config_freeze.json` | **The freeze:** SHA-256 of 45 files, both held-out datasets, effective settings, model digests and dependency versions |
| `level2/selected_configuration.json` | The configuration choice (C3) as recorded *before* the freeze; its `status` field predates the freeze |
| `level2/grounding_exp_20261213-183602/` | The five-configuration experiment on 31 development cases (development data: not accuracy results) |
| `level2/confirm_run_20261213-192049/` | Confirmation run of C3 on the development cases |
| `level2/n8n_e2e_20261213-191748/` | n8n end-to-end checks (8/8), the exported workflow and the container log |
| `level2/ui_journeys_20261213-212940/` | The final browser-journey run (12/12) with screenshots |
| `level2/resources/` | Memory and GPU snapshots during development runs |
| `level1/` | First development evaluations of the fixed pipeline, a manual grading file and a claim-to-evidence similarity analysis |
| `smoke/` | The pre-registered model-selection smoke test (`qwen3:8b`) and the retrieval check (`bge-m3`). The tool-calling section of that test failed its pre-registered threshold, so the bounded agent was not adopted (see `docs/DESIGN_DECISIONS.md`, D-011) |
| `eval_index.json` | The index read by the app's AI evaluation page, built from these files by `eval/build_eval_index.py` |

## Notes for readers
- **"Independent" grading** in the original reports means grading by ChatGPT, separate from the AI assistant (Claude Code) that built the system and wrote half of the cases. It is AI-assisted grading, not validation by a human or external expert.
- Some files contain absolute paths of the original project folder, and some contain process wording from development (for example "owner review" or "gate"). They are kept unchanged so that the hashes stay valid.
- Earlier browser-journey runs, presentation screenshots and an implementer's commentary on the grades are not included in this public release. Their substance is covered by the final run, the screenshots in `docs/assets/` and `docs/HELDOUT_FAILURE_ANALYSIS.md`.
- How to re-check the freeze and re-derive the graded scores offline: [`docs/REPRODUCIBILITY.md`](../docs/REPRODUCIBILITY.md).
