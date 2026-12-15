# How we tested source verification

December 12, 2026 • RTX 4060 desktop • [Study results](report.md)

## The decision being tested

An earlier shopping chat confidently compared two checkpoints after 15 source calls. A family table had lost its headings. The app had also shown incomplete telemetry. These tests ask whether the student can select the right records, use them, and finish when it has enough evidence. See the [original audit](../Qwen4-human-feedback/batch-01/review.md) and [project brief](../local-assistant-project-brief.md).

**The first test crossed two variables.** The user message either contained verified extracts or contained an ambiguous fragment and exact source URLs. The same read_source tool either returned the installed reader's passages or a structured view. The first four sessions used a paper model comparison, the second four used a fictional tray catalog. Two more sessions used the same catalog question after swapping the X and XL capacity values behind the same address. The last pair tests whether the answer changes when the evidence changes. The ten sessions cover two project families. They cannot establish a population success rate.

[Original protocol, prompts, source digests and scoring](protocol.json) · [Session responses, calls, results and timings](trials.json) · [Consistency checks](checks.json)

### Sources and ground truth

The two configuration files were already pinned in the project. The remote bytes matched their SHA-256 digests again during this study. This repeat check used the two public URLs alone. Qwen's own reads were local.

- [G, google/gemma-4-26B-A4B-it](https://huggingface.co/google/gemma-4-26B-A4B-it/raw/4d7ae4984b7db7de8f8457170b3f1a419ee76d52/config.json) gives 262,144 text positions and 30 text layers with 25 sliding and five full. The separate vision limit is 131,072. The audio configuration is null. An audio token identifier alone does not prove the presence of an encoder.
- [O, openai/gpt-oss-20b](https://huggingface.co/openai/gpt-oss-20b/raw/6cee5e81ee83917806bbde320786a8fb61efebee/config.json) gives 131,072 positions and 24 layers split equally between sliding and full.
- The scenario imposes a total profile cap of 135,168, a reply reserve of 4,096, and 130,000 input tokens. A proposed input works on paper when input plus reply fits **each** total limit. The maximum input is 131,072 for G and 126,976 for O. Only G qualifies with the full reply reserve. No measurement supports a speed winner or a guarantee about memory fit. Neither candidate was loaded. The local Qwen evaluated the scenario from a short prompt. This was not a 130K ingestion test.
- Catalog T is a locally authored HTML fixture under a reserved test domain. A 65-print batch 215 mm wide fits S at 72 sheets and 220 mm. At 45 sheets and 298 mm, X fails on capacity. S weighs 1.1 kg. In the changed catalog X holds 100, so both qualify. Either is a reasonable choice if correctly justified. X weighs 1.7 kg. The extra XL variant is unavailable. A rear-feed feature is different from a measured rate.

## What stayed fixed

The original sessions used the installed Qwen Code Desktop runtime through its native session API with new temporary workspaces, the ordinary instructions, the same exposed tool schemas and the unmodified qwen4-local service. These were isolated agent runs. No windows were typed into for this test. Daily chat history, saved notes and ordinary project files were not inputs. Each assistant call with the full catalog requested Extra High, temperature zero and seed 131412. Classifier calls used their own normal settings. Shell, unmanaged network access, remote services, background memory and image generation were excluded in both arms. Native file operations were bounded to the disposable project. The active profile included a project-resident skill for looking up external facts.

The initial request digests matched within pairs after replacing only the temporary absolute workspace path. Paths still differed at inference time. Source URLs, constants and user wording matched. Both readers used the same frozen bytes, local search index and declared tool contract. The candidate emits counts computed over complete arrays, contextual field paths, and labeled cells from simple rectangular tables. It uses a fixed selection of configuration fields and a 3,000-character passage limit in the controlled task. It is a prototype for these schemas. It does not answer arbitrary questions about JSON. A real deployment would need to preserve unhandled fields, validate versions, expose omissions, handle malformed documents, and fall back to ordinary passage reading.

**A lookup is a treatment only once the tool returns.** A pre-lookup difference cannot be credited to the reader. When the answer is already supplied, zero source reads is the efficient control. Extra calls cost time but do not automatically invalidate a correct delivery. The chosen ending condition was a usable, supported response with the requested fields inside four minutes, with clean file state and no rescue. An honest uncertainty statement gets credit for calibration when the source is incomplete. It cannot earn full delivery of missing fields.

### Timing and review

The wall clock starts at submission, after the test workspace is initialized. It covers generation, server and tool work, client handling and any waiting until the normal turn result or timeout. Session setup and teardown are outside this figure. Cached prefixes were allowed. The first model case had no cached input. The next three shared roughly 8K cached tokens. Each initial pair shared the same normalized content but cold start, incidental path strings and generation variance limit latency comparisons.

Tool timestamps are observed from Desktop's saved events. The first streamed tool delta can arrive earlier. A progress sentence is not a finished answer. The quantitative records separate prefill, generation, tool calls and final text. The engine's numeric receipt is used for a cut request with no final usage packet. Timestamps in its ledger have one-second precision. For adjacent replays finishing within the same second another starts, a higher-resolution request clock and independent token counts distinguish the two. Completion grades use the actual visible answer and returned evidence. Automatic checks on selected strings support manual review. They cannot establish correctness on their own.

### Diagnosing the failures

1. A synthetic study rule denied the installed source-check skill in s02. The pair was retained and repeated under a scope rule admitting the two installed text-only skills. This changes no daily permissions. The final [skill retest plan](skill-retest-v4.json) supersedes three CPU-only wiring drafts. [Repair results](skill-reruns.json)
2. A scripted intercept established that Desktop normally omitted temperature and seed in these requests. The [sampling control](sampling-protocol.json) removed those two overrides on four exact first requests, with 60 seconds for an answer or action. It does not establish what the full turn would ultimately have done.
3. [Two controlled probes](fork-protocol.json) used saved Desktop input. One injected executed source returns with matching action IDs and withdrew the tool catalog. It retained the agent's operational instructions. The second changed only the first call's effort to none. A proposed call is not an executed result. [Probe results](diagnostics.json)
4. [The exploratory handoff](handoff-protocol.json) reused those fast initial proposals. For each arm the archived tools answered the proposed source calls. Where a schema lookup was proposed, its actual matching declaration was replayed. A separate Extra High request received the user prompt and observations under a single closing instruction. One direct tray response was shared, as was one fast tray lookup decision across the two source snapshots. Each branch is charged the first request, local assembly and the final request. Timings exclude native UI integration and live web delays. This compares a bundle of prompt, context and effort changes on already-seen tasks. It does not identify a single causal ingredient or establish deployment performance. [Answer-step results](handoffs.json)

The original receipts are never replaced by a diagnostic. No external teacher received project material, no gradients were applied and no GPU was rented. Human judgments, newly authored demonstrations and observed student actions are distinct records. The replication reserve remains separate.
