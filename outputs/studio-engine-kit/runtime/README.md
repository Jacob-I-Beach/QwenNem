# Studio Runtime 0.1 · interrupted inference on an 8 GB workstation

[Report](../../studio-runtime.md) · [Interactive evidence](index.html) · [Design](design.md) · [Research](research.md) · [Scenarios](outlook.md)

## Run the independent parts

This directory has no external dependencies for its offline verification. From this directory use Python 3.10 or newer. Rust tests require a Rust toolchain that supports edition 2024.

```text
python -I -B -S validate.py
python -I -B -S policy.py
rustc --edition=2024 --test state.rs -o state-tests.exe
.\state-tests.exe
```

The executable command shown is for Windows. The same Rust source also has no OS-specific dependencies. The Rust tests are separate from Python verification. There is no download, inference launch or network access in these checks. Running these commands cannot reproduce the hardware experiment. That requires the correct model files, CUDA backend and private integration described below.

## Where each claim comes from

| File | Purpose |
|---|---|
| [Profile contract](contract.json) | Proposed worker identity, policy, invalidation and promotion requirements. |
| [state.rs](state.rs) | Original single-entry lifecycle module used inside the experimental worker. It handles ownership, time, size limits, deferred copy, one-shot consumption and exact token checks. Six standalone tests. |
| [policy.py](policy.py) | Separate executable design for future resource admission. Twenty synthetic policy checks. No live request is routed by this estimator. |
| [fixtures.py](fixtures.py) | Generation of the two small-answer project families, synthetic unrelated model requests and changed record. No personal inputs and no calls to actual side-effecting tools. |
| [protocol.md](protocol.md) | Initial short trial design. The order of execution was installed, disabled, enabled, native Qwen. |
| [supplement.md](supplement.md) | Second cohort with additional room to finish, decided after the first failed sequence. |
| [bounded-plan.md](bounded-plan.md) | Additional model-specific internal budget control. |
| [upstream-plan.md](upstream-plan.md) | Current-release comparison and a direct edit without a helper. |
| [Combination](combination.md) | Separate transfer of the unchanged lifecycle module to the newer backend with its own resident-edit logic. |
| [results.json](results.json) | Sanitized model receipts. Full project and interruption clocks, stop reasons and returned labels. Unknown text is represented as other. |
| [manifest.json](manifest.json) | Exact source, input and build identifiers. Only the independent implementation, synthetic tasks, data and checks are released here. |
| [field-clock.json](field-clock.json) | Aggregate return timings from one [earlier Studio experiment](../portable-profiles/README.md), with five previous-input size checks. No prediction that all of those positions can be restored. |

## Reproducing the design with an adapter

For each engine process select one mode. In the matched prototype use the same compiled binary with the experimental event handling disabled or enabled. Provide the original model's high-level tool declarations even though the tasks require no external operations. Both current Studio Inkling routes keep the separate temporary shared prefix. Use one owned process and an initially empty state directory per mode.

Submit the initial prompt. On an enabled lane arm the ID sequence and its trusted key. Before evaluating an unrelated request capture the original state once. Use a different helper without providing any project information. Append the actual prior answer and the second user question on return. Accept a restore only for a verified strict extension with all identities present. Recompute when a prior record or the owner differs. One control with a changed source keeps the test key constant on purpose, so the exact token check must independently reject it. The owner control changes only the owner field. The previous deterministic, non-personal system opening can still match.

Record a monotonic wall clock around each completion and the whole job. Match prompt, generated and reused positions and finish code with engine receipts. Keep transfer timing inside the requests that paid for it. The helper requests used no agent tools and made no permission decisions. The driver immediately submitted the next stage without human delay. Ordinary GPU testing used stop checks, an idle PC and an isolated inference endpoint. Device figures are whole-card samples, not per-process allocation peaks. Background OS work, memory history and adaptive expert placement can still vary.

The return input hash is reconstructible from an exact first response. On a failed first turn the scoreboard records the hash actually sent and verifies it across comparable runs, without publishing arbitrary model continuations. For all calls the engine counts are observed, not derived from the number of characters. The checks validate the recorded totals. They cannot prove hidden states, full numeric equivalence or general intelligence.

Uses RustingStrata by Vasyl Trefilov.
