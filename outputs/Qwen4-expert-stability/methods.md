# How to read the stability experiments

[Results](report.md) · [Interactive view](explorer.html) · [Audit kit · study record](report.md)

## Constants and safeguards

The model was the installed two-shard SC117 Qwen4-35B-A3B abliterated UD-IQ4_XS. The serving tests used the RTX 4060, 135,168 configured positions, 2,048-token input chunks, Q8 KV, eight CPU workers and one loaded draft head. All experiments used the original eight routed selections per layer. A resident expert executes on the GPU during ordinary single-token generation. An expert that is absent is normally computed on the CPU in this configuration. Prompt ingestion can use a different batched path. Residence is separate from selection.

Before a group of live tests the controller checked that the normal server was idle, that no request was queued, and that the game was absent. It unloaded the idle model, left the normal service process in place, started disposable authenticated loopback workers, and reloaded the original service in a cleanup block. A separate cache directory held each synthetic profile. No previous personal profile or conversation was used. The tests never used the sealed training reserve. [Host checks](verification-host.json)

The study binary adds a device intervention, snapshots of placement, per-layer protection, and selective restoration. A second binary also adds a CUDA routine to change activation scaling for the routed gate, up and down calculations. The source archive, compiler and build identities are in [the first build](study-build.json) and [the second build](scale-build.json). The main binary's seven control completions matched the installed release under matched test options. Both executed with blank disposable profiles. The daily app may have a different learned profile, more room for parked prompt histories and unrelated foreground loads.

## Same selected expert, different execution device

1. Prefill a synthetic prompt up to the last prompt token. Save the backend's recurrent, attention-position and other applicable state. Use a one-token forward on that last token to record the original scores and the 40 × 8 routed choices, coefficients and GPU slots. Drafting is idle. Placement cannot adapt.
2. At one layer, take the highest-weighted selected expert. Exchange its GPU residence with an unselected expert in the same layer on the other device. Keep the total memory allocation fixed. Rewind and recompute the same one-token position. Check every prior selection and coefficient, and check the tested layer's full selection, coefficient bits and device change. Then restore the two slots. Repeat for the eighth-ranked selection and for an inactive-to-inactive exchange. A rank is assigned separately on each input.
3. Count changes in later selected **sets**, ignoring order within a set. Record the full vocabulary score fingerprint, the top prediction, the top two scores' gap, and the margin between two named options. A top prediction can be a formatting symbol. For a question with a numerical answer, comparing the first digit alone may miss the eventual answer. These scores describe sensitivity at a specific position. They do not grade a completed task.
4. Require inactive swaps and a final unmodified repeat to reproduce all score bits and routing observations. Compare every resident tensor byte and every GPU lookup table to the source or host mirror at the beginning and end of each process. For the server reset test, do the same full comparison at the start of each of seven control requests. The readbacks are excluded from performance runs.

The [first plan](probe-plan.json) uses 24 exposed prompts from the earlier answer-label experiment, then 24 different exposed prompts changing the topic mix, label format and starting membership together. Both groups comprise 12 pairs of related questions. The main 40 layers share 10 pools of four consecutive layers with 256 experts per layer. A separate draft pool is loaded. The one-token process has 973 GPU slots. The server's capacity check reduced the allocation to 963. In the probes all 963 membership indicators for the specified preload were present, along with ten extra members. A server delivery is a separate test.

The measurement of greatest interest was the mean absolute shift in the intended-minus-alternative score after one switch. Centered RMS is the square root of the mean squared difference between the original and altered vocabulary scores after subtracting their mean change. This removes a constant shift across all possible words. Neither metric has units of accuracy. A small change can reverse a close choice. Many changes can concentrate on the same underlying question.

The [protection list](layers.json) selects the two most sensitive main layers within each pool using only first-group rank-one shifts. The remaining two give an opposing control. The two policies consequently protect equal numbers of layers. They can protect different numbers of slots and different amounts of routing mass. They leave the draft pool adaptable. No weights were rewritten.

## Rounding experiment

The CPU code packs activations with one signed scale per 256 values in `src/cpu_moe.rs`. On the original routed GPU path the usual `quant8` routine in `src/cuda/kernels.cu` shares a scale over 32 values. The native whole-engine alternative also changes attention and excludes this Q8 KV setup. The research kernel targets only the routed computation during token execution. It preserves the existing packed layout and repeats the group scale in the eight 32-value slots. The stock shared-expert pathway and ordinary bulk input path remain intact.

| Mode | Input to routed gate and up | Input to down | Interpretation |
|---|---:|---:|---|
| Original | 32 | 32 | Existing operations |
| 1 | 32 | 32 | Repack using new kernel and original scale |
| 2 | 256 | 32 | Change input only |
| 3 | 32 | 256 | Change intermediate activation only |
| 4 | 256 | 256 | Change both |

The [plan](scale-plan.json) took six complete pairs from each group. Mode 1 reproduced all baseline and intervention records on its 12 calibration questions. An initial comparison required exact elapsed microseconds as well as identical placements. The [amendment](scale-amendment.json) keeps both timings and excludes that timer from the placement equality check. The completed control was retained. The one-time CUDA compilation is excluded from serving comparisons.

Each arithmetic mode has **its own unperturbed forward**. A difference between modes can therefore reflect a change in the starting decision or its margin as well as the sensitivity to moving an expert. Matching the grouping alone leaves dot product, activation and summation differences possible. A proposed deeper comparison would hold the entire earlier path fixed and change arithmetic at one selected block, with measurements directly on both sides of its output.

## Cache and agent studies

In a reset arm, the first request snapshots the synthetic starting ownership table and the decayed routing counters. At each new synthetic project, synchronize the device, restore only slots whose owner differs, synchronize affected lookup tables and restore the counters. Preloaded sets are the two indicators from the [earlier stability test](../Qwen4-activation-stability/report.md). During the project, normal adaptation can continue. A local driver marks the boundary. There is no automatic classifier deciding when a daily user changed projects. Separate prompt-slot clearing is common to every arm. Disabling or invalidating a real user's useful prefix cache at each turn would be a different policy.

The [serving plan](work-plan.json) starts one worker per policy. It sends a short warmup, a 240-token numerical request, a 112-token speed check and 12 fresh questions. The same worker then receives a 240-token narrative request, the same 112-token speed check and the same projects in reverse. Each scored question is a project of its own. Prompt history was erased before every call. All ten policies use the same prompts in the same order. History and order vary together. Pairwise comparisons use the same prompt text, temperature zero, fixed seed, no tools and no separate thinking. The 144-token ceiling and requested formats deliberately test prompt delivery. A length stop fails. Parsed JSON must equal the target, literal cases require exact text, and other short replies allow small differences in emphasis and punctuation.

The primary comparison is exact repeated text and delivery over both orders. Timing uses the interval from submitting the model request to receiving the result, including any internal restoration. It excludes the harness's prompt-slot erasure, startup, and the explicit warmup and speed calls. We report those calls separately. Two 112-token trials do not establish a reliable throughput difference. Timing is affected by offload, background work, generated length and draft acceptance. There is one process per policy and no randomized timing repeat. The first-line diagnostic was added after inspecting outputs. It can reward a correct beginning followed by a contradiction. It is never used for candidate selection.

The [Desktop plan](desktop-plan.json) uses the bundled agent via its native session APIs in isolated profiles. The interface is exercised through these APIs without clicking the visible window. Each new project gets the same initial bytes in the same temporary path across arms. The live search protocol uses a frozen synthetic catalog, and a local WASI evaluator runs generated code. Current user files, account credentials and private conversations never enter the fixtures. The assistant has the usual local guide and discovery tools. It runs with Extra High effort, temperature zero, 896 thinking tokens and 1,536 total tokens per foreground call, with a 90-second wall limit per user turn. No human completed the unresolved preference. The check includes ordinary chat, inputs requiring evidence or a file change, and a second user message revising a measurement. One project counts once including both turns.

The study tests a particular deployment and two brief output regimes. It does not measure 128K synthesis, general frontier equivalence, changed checkpoint quality, laptop speed or resistance to every workload. The one-token, short-answer and agent results have different denominators and must stay separate.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The modified portions of RustingStrata 1.8.0 retain the [original license](LICENSE.md).
