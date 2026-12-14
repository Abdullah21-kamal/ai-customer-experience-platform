# Resource snapshot during the confirmation run (2026-12-13 ~19:30)

Taken with Get-CimInstance / Get-Process / nvidia-smi / Get-Counter while `eval/run_l2_experiment.py --final` was running. The API, web app and n8n container were stopped; Docker Desktop was still running.

| Item | Value |
|---|---|
| Physical RAM free | 815 MiB of 16,092 MiB |
| Docker Desktop WSL VM (`vmmemWSL`) working set | 3,105 MiB (n8n container stopped; VM still resident) |
| Docker Desktop processes (UI + backend) | ~600 MiB |
| GPU memory used | 6,428 / 8,188 MiB; GPU utilisation 80 % (qwen3:8b resident) |
| CPU (total) | 17 % |
| Ollama server process | 28 MiB (model runners measured separately in run_meta.json) |

**Effect:** the confirmation run took noticeably longer per case than the grounding experiment, which ran without Docker Desktop. Its latency figures are therefore **not comparable** with the experiment's. Under memory pressure, bge-m3 on the CPU and the Python process compete with the Docker VM.

**Recommendation (documented in README / demo script):** quit Docker Desktop when the n8n automation is not being demonstrated. Run the app without `-WithAutomation` for normal use.

## Correction (added after the run finished)
The "Effect" paragraph above was wrong. It was based on a misjudged progress check. The confirmation run took **268 s** for 31 cases, with a median end-to-end time of **8.1 s** (p90 12.5 s) with the verifier enforced, which is not slower than the grounding experiment (9.6 s median). Lowest available RAM during the run was 395 MiB (`run_meta.json`), so memory was tight but did not measurably slow the pipeline. The recommendation to quit Docker Desktop when automation is not needed stands, for memory headroom.
