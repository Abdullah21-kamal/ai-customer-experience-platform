# Tooling rehearsal (NOT a result)

A run of `eval/run_heldout.py --rehearsal 6` on the first six **development** cases (D01–D06). It was made before the tooling was committed and before any held-out case was read. Its only purpose was to exercise the frozen runner, the duplicate and failure probes, and the scorer end to end with the real local models.

Limitations:
- It ran against a *provisional* freeze record, which was regenerated after the tooling commit. `freeze_file_sha256` in `run_meta.json` therefore refers to that provisional record.
- The baseline's intent numbers are meaningless here, because D01–D06 are in its own nearest-neighbour index.
- Nothing from this rehearsal was used to change prompts, thresholds, models, retrieval or policy. The evaluation tooling was committed unchanged after it.
