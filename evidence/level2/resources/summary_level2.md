# Level 2 resource and latency summary (2026-12-13, i7-14700HX, 16 GiB RAM, RTX 4060 Laptop 8 GiB)

| Component | Measured | Source |
|---|---|---|
| qwen3:8b (GPU) | VRAM used 6,428 MiB of 8,188 at peak (run) and at idle; size_vram 6.19 GB in `ollama ps` | `confirm_run_*/run_meta.json`, nvidia-smi |
| bge-m3 (CPU) | size_vram 0 (CPU-only, as configured) | `run_meta.json` ps_end |
| Model reloads | none observed: both models stayed resident (keep_alive 30m) | `run_meta.json` ps_end |
| API (uvicorn + pipeline) | 82 MiB working set (launcher + children) | Get-Process, app idle after the journeys |
| Web app (Streamlit) | 147 MiB working set | Get-Process |
| n8n container | 402 MiB of a 1 GiB limit, CPU 0.3 % idle | `n8n_e2e_*/results.json` docker stats |
| Docker Desktop VM (vmmemWSL) | about 3.1 GiB while running, even with the container stopped | snapshot note |
| System RAM available | lowest 395 MiB during the confirmation run (Docker resident); 2,270 MiB with app running and n8n stopped | `run_meta.json`, CIM |
| Headless Edge for the UI tests | about 0.5 GiB while the tests run | snapshot note |

| Latency (development cases, warm, no cache) | Median | p90 |
|---|---|---|
| End to end, C3 live (confirmation run) | 8.1 s | 12.5 s |
| Verifier call alone | 1.85 s | 4.7 s |
| Experiment pass B, with verifier vs estimated without | 9.6 s vs 8.5 s | 14.8 s vs 10.8 s |
| Portal round trip in the browser journeys (J02–J05) | 10–18 s per journey, including UI navigation | `ui_journeys_20261213-192649/results.json` |

**Recommendation:** on 16 GiB machines, quit Docker Desktop when the n8n automation is not being demonstrated.
