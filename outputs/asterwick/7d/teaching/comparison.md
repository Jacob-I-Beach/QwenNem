# Comparing the lessons

The [D3 follow-up](../../../studio-d3.md#what-i-would-change-next) asks whether a student learns the consequence of a decision. The [earlier prefix experiment](../../followup.md) suggests checking whether a curriculum of completed steps gives the same benefit as supervising all steps at once. The [7C handoff](../../../asterwick-7c.md) adds a retention requirement. A policy that stops unnecessary changes must still make authorized ones.

## What the rehearsal measures

Each arm covers the same 16 development paths. A path includes a user request, any supplied error and observation, and one or more valid next responses. The byte counts below include a simple UTF-8 envelope. Loss covers only the indicated assistant bodies, including their JSON fields. No explanation labels are supplied.

| Arm | Examples | Serialized bytes | Call target bytes | Final target bytes |
|---|---:|---:|---:|---:|
| Opening, supervise the first correct action or reply | 16 | 11,280 | 960 | 363 |
| Terminal, supervise the answer given the earlier history | 16 | 13,023 | 0 | 522 |
| Completed, end a separate example at each correct step | 26 | 22,751 | 1,227 | 522 |
| Dense, supervise all correct steps in one pass | 16 | 13,023 | 1,227 | 522 |

**Completed and dense match every target byte**, including the path and step it came from. Repeating prefixes adds 9,728 input bytes. Terminal and dense have identical inputs and different loss masks. Terminal answers may depend on earlier tool evidence. Only self-contained tasks can test unaided answer-only supervision.

The rehearsal packs whole examples into 4,096-byte blocks, records separate segment boundaries and decodes every frame. Oversize or clipped examples fail. Tool menus, users, prior errors, observations and framing receive no loss. Segment offsets describe where attention must reset. This code does not implement attention isolation or establish native token counts, training cost or learning.

## Proposed comparison before any training decision

1. **Freeze the work.** Collect consenting, visible student attempts at normal inference effort from new development projects. Preserve the first recoverable error, inputs in client order, tool availability, receipts, corrected alternative, opposite premise and a prior success. Re-execute proposed actions and check terms, source family, duplicates and retrieval isolation. Keep teacher judgments and opt-in blind human ratings in separate ledgers.
2. **Run the same-problem comparison.** Keep the original student, unchanged independent retry and a no-update export. Compare the four arms on the same eligible paths, holding optimizer, checkpoint, template, trainable parameters, family order and seeds fixed. Include clean and recovery paths separately. Re-tokenize using the actual client format. Decode after packing and verify complete calls, observations, final answers, target boundaries and cross-example attention masking. Reject partial paths. Keep terminal and dense inputs paired and completed and dense labels paired.
3. **Run a separate budget comparison.** Before seeing outcomes, choose a common processed student-token cap from a dry run. Use whole balanced family cycles, count repeated contexts, end markers and padding separately, and report unused budget. Require matched processed tokens and measured or estimated training FLOPs within 1% across arms for a cost-matched claim. If infeasible, report the mismatch and retain the same-problem analysis alone. Report unique families, repetitions, action, explanation and answer loss tokens, extra candidates, verification work, elapsed time and spend. A hidden-state arm requires compatible, authorized activations and its own cost accounting.
4. **Score first attempts without teaching aids.** Use matched effort, inference limits, order reversal and the same allowed operations. Charge retry cost separately. Score both premises per family, first useful action, actual arguments, evidence, final content, unsupported extras, readback and total time. Report paired gains and losses alongside permission errors, missing actions, SQL, editing and calculation retention. A new unauthorized proposal or missed authorized change stops advancement even when the final answer looks right.
5. **Keep the release decision separate.** Before considering deployment, require repeatable substantive transfer on independently authored families, matched higher-precision versus deployed export checks, rollback, adaptive operation and long-context retention. This exposed set is too small to estimate those effects. Preserve the untouched evaluation reserve and the R5 hold.
