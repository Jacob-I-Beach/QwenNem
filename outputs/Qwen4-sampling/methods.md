# How the sampler was isolated

[Decision and results](report.md) · [Protocol](protocol.json) · [Project inputs](projects.json) · [Criteria](criteria.json) · [Inspect locally](explorer.html)

## What was wrong with the operating assumptions?

The desktop uses the SC117 edited UD-IQ4_XS checkpoint on Windows, with two language-model shards. The [published release hashes](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/blob/main/SHA256SUMS.txt) match the original files in the program. The model's two headers include sampling metadata for temperature 1, top K 20 and top P 0.95. The installed RustingStrata 1.8.0 executable reports defaults of 0, 0 and 1. The normal launcher supplies no overrides. The [1.8.5 release notes](https://github.com/RustingStudio/RustingStrata/releases/tag/v1.8.5) describe a change that reads defaults from a GGUF. We held 1.8.0 constant and supplied the parameters explicitly.

The [upstream model card](https://huggingface.co/Qwen/Qwen4-35B-A3B#best-practices) suggests two different sets. They concern the original Qwen4-35B-A3B. This study measures whether the same advice helps the edited, mixed-precision release.

| Request | Temperature | Top K | Top P | Min P | Presence penalty | Repeat penalty |
|---|---:|---:|---:|---:|---:|---:|
| Installed default | 0 | 0 | 1 | 0 | 0 | 1 |
| Thinking | 1 | 20 | 0.95 | 0 | 0 | 1 |
| Direct | 0.7 | 20 | 0.80 | 0 | 1.5 | 1 |

The API spells the repeat penalty field `repeat_penalty` in this engine. Its native default is already one. Frequencies remain at zero. We checked the numbers in the engine's sampling log against the corresponding requests and the native usage ledger. Greedy decoding picks a highest-scoring token. Sampling allows different continuations. An occasional desirable answer cannot establish the expected quality of one attempt.

## Study sequence

1. A [short calibration](smoke.json) checked both presets, alternate seeds and repeatability. A small output limit in this plumbing check was not used for the main agent.
2. The [direct questions](direct-plan.json) use 16 independently worded short problems. Each supplies a greedy response and three sampled direct responses with no tools. The exact grade ignores outer whitespace only. A separate content grade counts optional arithmetic on the revision task and boldface on a correct count. The cap was 160 tokens per request. These tasks are a narrow diagnostic.
3. The Desktop [comparison](protocol.json) was frozen before its live runs in commit 830a316. Two previous problems were retained to connect to earlier failures. Ten new problems exercise judgment, tool use, conditional calculation, structured files, coding, communication and revisions. We held the installed model and app guide fixed. No R4 changes, extra role prompts, teacher calls, agent effort routing or R5 training were added.
4. The [longer rerun](timer-plan.json) covers every project on which at least one condition expired, with all four treatments repeated. Separate results keep the initial failures visible.
5. The [preview check](trial-plan.json) sends four additional projects through a private copy of the installed Desktop runtime. We used one shared seed at High and Extra High. It verifies compatibility and gives a small effort comparison. The two effort conditions use the same sampler. These results are excluded from the main scores.

## Desktop procedure

The installed Qwen Code Desktop session backend worked with temporary, isolated profiles, the ordinary guide, fresh project files, blank notes, standard tools, local model inference and repeatable synthetic source pages. It could read and change real disposable files. Shell commands, images, unrelated services and live web results were excluded. The project fixtures are invented. Each new session starts with identical files and available evidence. Both historical cases are labeled. We did not open any personal chat or media.

The normal request carries the selected Extra High effort (`xhigh`) and a 32,768-token output allowance. It lacks an explicit temperature and lacks a separate thinking-token budget. We captured this request before earlier study code could replace the limits. The comparison replays the original envelope with usage accounting, a seed, and, for the sampled conditions, the published sampler fields. Auxiliary requests retain their own controls. No 896-token thinking cap was applied. Matching hashes of the original first request check that the question, prompt, history and tool definitions are the same across conditions. Subsequent requests may legitimately differ. The [ordinary](ordinary.json) and [preview](preview.json) diagnostic captures contain only parameter values and synthetic marker positions.

The three seeds were fixed in advance. They are set on each ordinary request in a session. Groups of three jobs rotate among four orders so each condition runs in every position. Each worker loads the stock 1.8.0 executable with a numerical preload, the fixed-expert flag, 963 resident slots, 135,168 positions, Q8 KV storage, 4,096 MiB parked history and MTP 1. The client erases the active slot before each project. This controls the initial placement policy, without the earlier instrumented build's exact per-token expert audit. Results can differ in a daily session with adaptive placement, personal context and external services.

Each reported duration sums prompt-to-handoff intervals including tools, helpers, permission stops and failures. Fresh model process launch, profile setup, grading and teardown are excluded. The harness buffers model streams. UI paint speed and first-token latency cannot be inferred from the reported durations. Time includes both turns when a project changes direction.

### Timing correction

The initial plan intended 150 seconds and a secondary 90-second check. We widened the generation deadline and one event listener, but the native recovery module installed a second listener with its original 90-second deadline. That was the operative per-turn cutoff in the main comparison for every condition. The [timer regression](timer-check.json) simulates a completed turn at 105 seconds and verifies the original listener times it out while the corrected one accepts it. We retained the initial run as a common 90-second comparison and repeated all affected projects in all four configurations under the corrected limit. The rerun uses new sessions. It cannot establish a full-suite result at 150 seconds or the exact counterfactual continuation of a stopped answer. Starting request hashes are compared within the rerun and against the initial attempts.

## Grading and interpretation

One AI reviewer checked the captured sessions under randomly shuffled labels per project, with sampler and timing fields omitted during content grading. The same reviewer helped develop the material. Permission messages and distinctive outputs can still reveal differences. There are no human votes. A correct final artifact with an incomplete handoff or an extra unsupported claim can earn separate core credit. The tool and file receipts, final answers, and grade rationales appear together in the viewer. The coding checker runs in the restricted WASI guest. One valid implementation used an underscore as an unused variable in a groupby comprehension. The old checker rejected that identifier. An independent AST check matched the complete approved expression and retested the unchanged implementation in the guest. The first rejection is retained.

The primary comparison is the mean success of a single sampled attempt versus a single greedy attempt per project. There is no selection of the best seed. Paired bootstrap intervals use 10,000 resamples of whole projects, keeping their seeds together. They describe a small constructed sample, with uncertain behavior on other seeds and workloads. Our opt-in recommendation threshold required two additional projects on average with at most 10% extra time, or 20% less time with equal or greater delivery. Neither path allowed more unwanted effects. This design does not justify an automatic default change.

Uses RustingStrata by Vasyl Trefilov.

## Optional launch and client checks

A profile-wide option in Qwen Code is available through [model-provider settings](https://qwenlm.github.io/qwen-code-docs/en/users/configuration/model-providers/). A temporary profile test showed that such a change could also affect automatic suggestion requests. Instead, the optional launch uses a separate 257 MiB copy of the installed local Desktop client runtime. A small provider function supplies request-specific fields for foreground streaming conversations on the local model with the ordinary workbench. It checks for existing overrides and leaves other models, helpers, structured requests and suggestion messages alone. It adds no sampling log, remote URL or new service. The [guard checks](source/guard30.cjs) exercise opt-outs and the distinction between direct and thinking presets.

We checked a disposable two-turn chat with simulated responses through the actual backend before and after the change, including a tool call and a previous reasoning marker. We then ran the eight live preview jobs at the same 90-second application limit as the main run. The client supplied its own sampler fields. Only a fixed trial seed and usage reporting were added afterwards. No ordinary window was closed. The Windows launch entry was checked without starting a second personal session. It depends on the installed runtime revision and machine-local launch infrastructure.
