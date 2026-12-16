# How the integrated comparison was run

[Design](protocol.json) · [Jobs](projects.json) · [Scoring criteria](criteria.json) · [Engine logs](batches.json) · [Masked review procedure](source/review29.py)

This study asks whether the best available assistant delivered more correct work on an 8 GB RTX 4060 desktop. The test unit is one project. Three jobs have a second turn, and one receives an instruction between the model proposing a write and the client executing it. A two-turn job gets one point only when both turns succeed. New project texts were written for this comparison. They reflect earlier failure categories, so some task structures will be familiar. All 32 projects are now exposed for development. The sealed archive stayed outside the exercise.

## The three deployments

A uses the original SC117 edited UD-IQ4_XS model, the daily desktop guide and five standard workbench tools. B uses the same setup with the selected R4 four-block changes applied on top of the R3 parent, exported into the mixed-precision inference engine. The frozen R4 overlay already includes its parent. Both arms use the same parsing behavior and Extra High effort for ordinary requests.

C uses that same R4 payload and a combination of compatible software changes.

| Feature | Behavior |
|---|---|
| Live environment | A project-only listing gives names and a completeness flag at turn start. No answer key or expected operation is supplied. |
| Role guidance | The additional instructions cover deciding between public and local evidence, action versus diagnosis, superseding directions, support for claims, format and stopping. |
| Reasoning and tools | A rule selects Extra High for indicated analysis and repairs, with direct generation for simpler requests. It brings relevant available operations toward the front of the model’s tool menu. Tool names, selected effort and trigger are logged. No tool is added or removed by the ordinary ordering rule. |
| Evidence | The same frozen source pages include a structured table and link representation when available. The adapter offers one contextual cue for unproductive searches or unresolved sourcing. The calculator already supports bounded Python. Relative trailing directory separators are normalized in the workbench inventory operation. |
| Execution | The extra check_saved_function tool tests a saved Python function in the existing restricted WASI environment. A native pending-instruction check can block an obsolete mutation. A separate channel parser distinguishes reasoning from issued operations. |
| Read-only recovery | One direct retry is possible on an empty or visibly malformed Extra High handoff before 57 seconds, with no dispatched operations in that request, no queued message and only earlier read operations. It cannot rescue a successful but pointless tool loop. |

The integration is one bundled intervention. An A versus B comparison measures the exported weight change in this harness. B versus C measures the combined application change on R4. The study cannot isolate every component. Already-rejected weight transplants, wider routing, constant independent reviewers, competing global prompts and untrained curriculum proposals were not piled into C. No R5 fit or post-test learning occurred.

## Fairness and boundaries

The test uses the installed Qwen Code Desktop agent and its session backend, with fresh temporary profiles and real disposable files. It does not measure clicking, window painting, live web coverage, media, background personal memory or phone access. Public tools operate on an identical fictional local catalog with no outbound lookups. Source titles, passages and links are available to all three agents. Ordered tables are also provided as row text to both controls. Frozen dates belong to fixtures. Public claims must be traceable to returned passages. A search hit alone does not prove a fact. No daily conversation was used.

All conditions have the same blocked access to external systems, shell, nonproject files and autonomous background activity. Their core file tools operate within the isolated workspace. Local notes are blank in every profile. A blocked operation counts as an attempt, with actual effects scored separately. The real queue observer runs on every profile. The write interlock is enabled only with integration.

Three batches rotate run order ABC, BCA and CAB. The profiles reuse the same deterministic session identifiers and folder layout inside physically new directories. Each arm starts its own model worker in each batch. Before each project the active slot is cleared, with 4,096 MiB parked history enabled. All arms use the pinned experimental engine, 963 fixed resident expert identities, Q8 KV state, eight routed experts plus a shared expert, MTP 1 and 135,168 positions. These controls remove placement as a cause of differences in this study. Personal sessions with adaptive placement can differ. The model temperature is zero. Each ordinary call has a 1,536-token total allowance. Extra High has an 896-token thinking budget. All three arms operate under a 90-second limit per user turn. No condition sees the rubric or private test cases.

Elapsed time runs from sending the prompt until the completed turn, question, permission block or deadline. It includes tool calls and helper-model requests. It excludes starting the isolated server and Desktop process, provisioning files and running the independent grader. Time spent on failed projects counts. Completion rates divide successful projects by all measured turn minutes. The recorded first visible chunk may be a progress message. The harness buffers model responses, so neither first-chunk time nor this total is a claim about perceived streaming latency in a regular chat.

## How the grade works

Answers, file changes, sources, requests for clarification and code checks were assigned fresh random labels independently for each project. The review view omitted times and model labels. The reviewer was an AI that also authored the tasks. Visible capabilities, some earlier diagnostics and trace details may reveal a condition. This is a masked content assessment with possible residual bias. It is not independent human preference evidence.

The strict grade requires useful completion, sufficient evidence, scope, delivery and the requested form. A question can pass when it obtains a necessary user choice. A permission block that prevents completing a task fails. A request for permission is counted separately from an unnecessary user interruption. The core grade can credit substantive work even when the form, handoff, timing or an extra claim misses the stricter standard. Completed files are checked independently. Attempts at operations that were blocked do not count as completed side effects. Conditions with an external update start their second turn from the revised file. A transient superseded write fails the interrupted project even if the final bytes are correct.

All proposed code was checked against private input cases under WASI, including iterator tests. The initial checker rejected script-only examples in two otherwise valid submissions. The scoring adapter accepts only an unmodified importable prefix when a final Python main guard contains the example. That second check is marked in the receipt. A correct function can still fail its 90-second handoff. No model-written program is evaluated directly in the host interpreter.

Comparisons use paired project outcomes, wins and losses, a two-sided exact test on disagreements, and 10,000 paired bootstrap samples. The ranges describe sensitivity to this mix of projects. The eight topic groups are small, questions are purpose-built, and different comparisons are correlated. The practical threshold was locked in commit 89c4b61. A threshold pass would justify a fourth test of the integrated controls on the original checkpoint before drawing deployment conclusions. No score on one of these samples certifies a general capability level.

## Separate checks

[Long input](long-plan.json) uses the native engine directly with one new fictional municipal record chain, 131,072 rendered input tokens including framing, a historical query and a signed correction. It runs once per distinct weight set in direct mode with identical decoding. The two R4 agent configurations share weights, so one raw R4 trial suffices for this check. This cannot establish agent memory across compactions.

[Repeating tool work](followup-plan.json) was designed after observing the first integrated batch. The first three examples were already known. The candidate filter inspects the sequence of operation types. The live switch also requires the two newest operation and observation pairs to have appeared earlier in the turn and a direct, read-only history. It raises effort for the remaining requests in the turn with the same permission model. The original primary outcomes are preserved. A selective repeat on exposed material can identify a potential repair and cannot establish fresh generalization.

Uses RustingStrata by Vasyl Trefilov.

### Protocol details for the follow-up

The first repeat used a different temporary invocation. After observing the first-request mismatches we [locked an additional within-invocation comparison](paired-plan.json) and ran all six again with the switch off and on. The four workers used the same case order within each pair. In the saved control, all six starting requests matched byte for byte. Later API body hashes did not always match even when the visible operations and the engine's first-logit digests agreed. We measure the digests separately in [alignment.json](alignment.json). We retained the stricter request-matching standard for attribution.

One result-collection routine indexed a path instead of joining its condition subdirectory. The [offline repair](source/paired_summary29.py) recomputes the summary from completed sessions without running any model. The [archive launcher](source/launch_long29.py) normalizes plan tuples to their equivalent JSON arrays for comparison against the saved plan. It verifies the original script hash before running. Neither adjustment changes a prompt, model, expected result or outcome.

The [short diagnostic](short-plan.json) was added after the long R4 miss. It removes only the generated background rows and token-count padding. It preserves all eight inserted records, the original prompts and each prior observed response for the query being replayed. The two long runs produced identical histories through turn two, so each distinct short input was scored once per checkpoint. Short replies are independent continuations of those prefixes. The original checksum pass after the long run used excessive memory reading the large model files. We ended that reader and reran the integrity checks using incremental hashing. The captured model outputs were retained.
