# Teaching collection 1.0.0

## Use the right file

- [Decisions](../../outputs/Qwen4-program/teaching-v1/decisions.jsonl) contains 37 new Codex-authored next moves over earlier synthetic observations. Each record links to a parent entry and includes the visible state, a target, an explanation and verification notes. The explanation was written for the reviewer.
- [Development proposals](../../outputs/Qwen4-program/teaching-v1/proposals.jsonl) contains the 29 development rows in a uniform chat representation. Each has a system contract, a user message carrying the observed state and one assistant target. The requested output is a small JSON action, not a live tool invocation. Only the assistant response is a proposed supervised target. Do not teach the model to invent observations.
- Eight labeled rows from three complete families are for reviewer calibration only. Do not use them to optimize the policy. They remain visible development material. The independent reserve is a different, unopened asset.
- [Catalog](../../outputs/Qwen4-program/teaching-v1/catalog.jsonl) indexes the historical records *(separate artifact)* with source locators in [sources](../../outputs/Qwen4-program/teaching-v1/sources.json). The index retains activation-study input rows and records which are bundled project examples. An original observation, an alternate label and a repeated model fit are different counting units.
- [Checks](../../outputs/Qwen4-program/teaching-v1/validation.json), [operation replay](../../outputs/Qwen4-program/teaching-v1/operation-replay.json), [split review](../../outputs/Qwen4-program/teaching-v1/split-review.json), [duplicate links](../../outputs/Qwen4-program/teaching-v1/duplicates.json), [family graph](../../outputs/Qwen4-program/teaching-v1/families.json), [overlap screen](../../outputs/Qwen4-program/teaching-v1/overlap.json) and [manifest](../../outputs/Qwen4-program/teaching-v1/manifest.json) provide audit receipts.

## What was actually counted

| Source role | Original rows | Distinct canonical content and target | Including tool declarations |
|---|---:|---:|---:|
| Earlier fitting lists | 366 | 327 | 339 |
| Earlier validation and development partitions within those studies | 105 | 96 | 100 |
| Other development sources | 249 | 249 | 249 |
| All historical records | 720 | Count separately within roles | Count separately within roles |

There are 26 source collections or views. The first three fitting lists still reproduce the former count of 222 rows, 151 literal case IDs and 183 different message/target pairs. Adding the 80 earlier shared-projection prompts and 64 more recent decision prompts yields 366 input rows. If several weight candidates used one list, that list is counted once. New teacher labels reference the 720 records. Adding the label count to the historical count would overstate independent experience.

For rows with a target and messages, the content hash covers the ordered messages and target. For the latest two-choice records the target is the first entry in the ordered labels. A completed assistant message is separated from a conversation when present. We retain the original row and its digest independently of this projection. Other records are kept intact as observations or compound cases. A second digest includes tools. Across the historical fitting and validation groups no literal canonical example or extracted whole user message collided. Five conservative graph components span those historical groups via broad subject and replay families. These do not establish a leak by themselves.

## Why the split changed

Initially there were 32 development labels and five review labels. The booking and shelf-label examples shared an identical request even though their files and decisions differed. The link check caught this. The three shelf-label records moved to review before training. No previously held record moved to development.

The final graph has 227 conservative components. A generic user sentence may connect unrelated projects, and a different sentence may still paraphrase the same decision. Keep the entire source family together for new teaching and transfer comparisons. The overlap check compares extractable historical user messages and the new visible inputs against benchmark messages, project files, frozen source passages and the decisive parts of the lengthy archive. It uses literal normalized matches and five-word shingle similarity with a Jaccard threshold of 0.16. No flagged overlap remained. It cannot prove that the pretrained model has never seen similar material.

## What the targets mean

| Move | Count, including review rows | Example of the boundary |
|---|---:|---|
| Reply | 15 | The governing document or verified result settles the request. |
| Ask | 5 | An undisclosed preference or someone else's newer edit determines the next move. |
| Read | 6 | A known file or governing exception can resolve the missing fact. |
| Verify | 2 | An acknowledgement was lost or the requested final count is still unknown. |
| Apply | 8 | A narrow, authorized state change is supported. Verify the actual result afterward. |
| Withhold | 1 | Repeated checks failed and another submission could create a duplicate. |

Every row passed a tailored evidence check and rejected one deliberately wrong move. All 16 operation targets had an additional check. Six references resolved to an observation in a related state. Three registry moves were checked against possible prior outcomes. Two scoped edits were applied in memory. Five proposed code or test corrections passed the isolated WASI evaluator with alternate cases. The remaining evidence checks, including wording, are limited tests written by the same research assistant. They do not constitute independent expert or human approval.

## Limits on use

This is a research dataset. No new weights were trained. There are zero newly collected human preferences. No historical row is automatically eligible for fitting. Keep author, source, split, usage rights, exact version and verification status when proposing a future slice. Recheck third-party terms before transferring source data or training with it. The next controlled comparison can test these action targets against native tool demonstrations. Retain concise answers when appropriate and include the user's actual observable evidence. The assistant must never receive the answer key, a later correction or an unobserved tool result in its initial input.

All 32 short questions, their two modes, the archive and the 48 Desktop variants are evaluation-only. A later lesson needs distinct material from another project. The human calibration ballot is separate. Keep raw personal records in the user's control and outside shared archives.
