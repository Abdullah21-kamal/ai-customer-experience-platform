# Third-party notices

The MIT License in [LICENSE](LICENSE) covers the original code, documentation and synthetic data in this repository. It does **not** cover the third-party software and models below, which are **not included** in this repository: they are installed or downloaded separately by the user, under their own licenses. Nor does it cover the demo video (see the end of this file).

## Models (downloaded with `ollama pull`)
| Model | License | Use here |
|---|---|---|
| Qwen3 8B (`qwen3:8b`) | Apache License 2.0 | Language model for analysis, grounded claims and claim verification |
| BGE-M3 (`bge-m3`) | MIT License | Multilingual embeddings for retrieval |

The license first lines were recorded from the installed models in `evidence/smoke/*/results.json`.

## Runtime tools (installed separately)
| Tool | License | Use here |
|---|---|---|
| Ollama | MIT License | Local model server |
| uv | MIT or Apache-2.0 | Python environment and dependency management |
| n8n (Docker image `n8nio/n8n:2.50.9`) | Sustainable Use License (fair-code; not an OSI open-source license) | Optional local workflow automation. This repository contains only a Docker Compose file and an original workflow definition; it does not redistribute n8n |
| Docker Desktop | Docker subscription terms | Optional container runtime for n8n |
| Microsoft Edge | Microsoft terms | Browser used by the optional UI tests and the diagram renderer |

## Python dependencies (declared in `pyproject.toml`, resolved in `uv.lock`)
| Package | Version in `uv.lock` | License |
|---|---|---|
| streamlit | 1.68.0 | Apache-2.0 |
| fastapi | 0.168.0 | MIT |
| starlette | 1.10.0 | BSD-3-Clause |
| uvicorn | 0.56.0 | BSD-3-Clause |
| pydantic | 2.14.4 | MIT |
| httpx | 0.29.0 | BSD-3-Clause |
| numpy | 2.5.5 | BSD-3-Clause (with 0BSD, MIT, Zlib, CC0-1.0 components) |
| psutil | 7.2.2 | BSD-3-Clause |
| pandas, pyarrow, altair (installed by Streamlit) | 3.1.2, 26.0.1, 6.4.0 | BSD-3-Clause, Apache-2.0, BSD-3-Clause |
| playwright (development) | 1.66.0 | Apache-2.0 |
| pytest (development) | 9.2.0 | MIT |

Licenses are taken from the installed package metadata. Other transitive dependencies are listed in `uv.lock` and carry their own licenses.

## Synthetic data
The companies "Meetora" and "Sahel Advisory", their customers, records, help-center articles and policies, and all test cases are fictional. They were written for this project and are covered by the MIT License. Any resemblance to real organisations or people is unintended.

## Images in `docs/assets/`
The screenshots, the architecture diagram and the video thumbnail show this project's own application and synthetic data, and are covered by the MIT License. `06_n8n_execution.png` shows the author's workflow running in the n8n editor: the n8n name, logo and interface design belong to n8n and are not licensed here. Some screenshots are cropped stills from the demo video; their inclusion here does not license the video itself.

## Demo video
The demo video and its narration are **not** part of this repository or its license; all rights are reserved by the author. The narration is an AI-generated clone of the author's own voice, created by the author with a commercial voice-synthesis service under the author's own paid account. The video is hosted on YouTube. No video file, voice recording or narration audio is included in this repository.
