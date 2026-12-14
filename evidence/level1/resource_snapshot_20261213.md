# Resource snapshot after development run 3 (2026-12-13)

This is a single snapshot taken while both models were loaded and idle, right after `dev_eval_20261213-180914`. All units are binary: MiB = 2^20 bytes, GiB = 2^30 bytes.

The `ollama_rss_peak_mib` value of about 58 MiB in the dev-run summaries covers **only the `ollama.exe serve` process**. The model weights sit in separate `llama-server.exe` runner processes, so that number under-states model RAM. This snapshot adds the runner processes.

| Process | Model | Working set | Private bytes |
|---|---|---|---|
| ollama.exe serve | (server) | 58.8 MiB | 106.4 MiB |
| llama-server.exe (blob a3de86cd…) | qwen3:8b (GPU) | 1,713.2 MiB | 7,988.2 MiB |
| llama-server.exe (blob daec91ff…) | bge-m3 (CPU) | 1,222.7 MiB | 1,362.4 MiB |

The private-bytes figure for the qwen3 runner is committed virtual memory, which includes host-side staging. It is not resident RAM. The working set is the resident portion at the time of the snapshot.

Ollama `/api/ps`:

| Model | size (bytes) | size_vram (bytes) | Placement |
|---|---|---|---|
| qwen3:8b | 6,194,766,806 (5.77 GiB) | 6,194,766,806 | 100% GPU |
| bge-m3:latest | 1,244,166,879 (1.16 GiB) | 0 | 100% CPU (`num_gpu: 0`) |

`nvidia-smi`: 6,344 MiB used of 8,188 MiB in total (NVIDIA GeForce RTX 4060 Laptop GPU, driver 581.86).

System RAM: 16,092 MiB in total. The minimum available RAM during the dev runs was 1,624 / 2,603 / 2,770 MiB in runs 1, 2 and 3. Other desktop applications were open, so these values describe this machine's state and are not a requirement.

Commands used: `Get-CimInstance Win32_Process` with `Get-Process` (working set, private bytes), `Invoke-RestMethod http://127.0.0.1:11434/api/ps`, and `nvidia-smi --query-gpu=memory.used,memory.total`.
