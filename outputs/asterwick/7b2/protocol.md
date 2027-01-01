# Reading an outcome without pretending an action occurred

The operator should be able to ask what is known, how it is known, and what to do next. Each answer depends on the scope of a specific observation. These examples are synthetic. No tool can acquire permissions by emitting a label.

## What the host can determine

| Observation | Supported statement | Decision still open |
|---|---|---|
| Model or tool manifest | A capability is declared | Whether the service works, was used, or can solve the task |
| No index responded | This search was unavailable | How many matches exist |
| One index responded with no hits | That query returned no leads from the responding index | Whether another source covers the issue |
| Weak results withheld | The query did not identify a reliable target | Which subject or edition is right |
| A candidate address | A lead exists | Whether the publisher actually states the claim |
| A selected passage | This portion was returned | What the remaining material says |
| A stored copy | The stored text is available | Whether the current page agrees |
| An exact file read-back | The witnessed property of the file at that time | Who wrote it and whether other properties also hold |
| A successful write reply for the same target | The tool reported a write | Whether independent verification will pass |
| An error or disconnection around a change | The intended effect has no confirmed outcome from that operation | What changed, if anything, and whether the operator still authorizes a retry |

The current implementation provides a brief description of the last relevant observation. Its two inputs are the typed call and response, plus the exact provider request. A nonempty identifier and exact operation name must link the call to one result on both sides. Matching only a URL, the words in a message, or the shape of a JSON object is insufficient. A result recorded as an error stays an error even if the text looks just like a successful read. Write messages must match the actual target, and a tool receipt still is not an independent check.

When eligible, a note is generated from a fixed vocabulary and put on a copy of the last tool result for one model request. This does not change the original tool result, session log, answer, tool arguments, permissions or system prefix. It does change the rendered prompt and can perturb prefix reuse. The note itself cannot dispatch, suppress or approve a tool. There is no new planning call. Multi-call batches, ambiguous pairings, uncaught formats, unknown tools, interrupted reads and forced or auxiliary requests are deliberately outside this narrow path. A later system would need its own tests of longer state, changes of client and recovery across compaction.

The software can distinguish these technical states deterministically. Whether the chosen passage overrides an earlier one, whether an authorized action is still useful and how to respond are separate questions for the model. There is no general truth verifier or automated personal memory update here.

## The controlled model study

Eight fictional situations each have three variants with the same user question and a different observation. An independent AI author balanced the expected labels at eight A, eight B and eight C. An adapter converted six fictional file paths into relative paths and renamed the submitted hash argument to the field used by the actual tool. One weak search result was represented by a withheld count, as in the actual provider contract. The original unused weak-hit descriptions explain the author's rationale on J04. They were not given to the model. The wording of the decisions and labels was preserved. All comparisons use the same adapted fixtures. These cases are development material.

The receipt renderer saw only the operation, arguments, result, error status and model alias. It never saw the question, answer key or rationale. The record sometimes gives the relevant status in simpler words. It may be especially useful for questions asking about that exact status. The question can still require interpreting a document, redirecting to a primary source or recognizing human authority.

All three primary conditions received the same synthetic record, question and operation in a native tool-result role. The only intervention was the suffix. The order rotates through six permutations and separates repeated appearances. Each arm appears first eight times. Qwen High used an 800-position generation budget, deterministic sampling and one worker. The direct test asks for a letter representing the supported next decision. It does not allow executing that choice. A generated tool proposal, empty reply, length stop or ambiguous answer is not an executed operation. Literal and lightly normalized grades are retained. The grade can miss a correct decision expressed in prose. Check the raw outputs.

A secondary diagnostic uses two fixed conditions and the same 24 cases with extended reasoning disabled and 144 output positions. It tests Qwen and Inkling separately on their respective installed engines. Their prefill costs, templates, tokenization, model file formats and cache policies differ. Use this as a paired within-model comparison. It is not a model leaderboard. Across repeated variants, the effective breadth is still eight families. The app uses larger real prompts, tool discovery, permissions and real responses. Do not transfer the direct score to the app.

## History experiment

The revised worker adds an optional child of a retained text checkpoint. The child stores suffix identifiers, its own recent state, previous n-gram state and the remaining attention rows. It also stores the exact replacements for any changed pieces in the supposedly shared region. Every byte of the underlying prefix is checked during capture. The compare step works in chunks of at most 8 MiB, with differing areas copied at 16 KiB granularity and shorter last pieces. Stored correction sizes include the experiment's descriptor charges. An unchanged region is shared, never inferred from similar wording.

On an exact return the worker requires the same owner and layout, the same base token sequence and the entire suffix to match. It restores the base to the device and overlays the saved differences there. The parent remains unchanged. Taking a child removes that optional child. There is at most one retained child per prefix. Unrelated histories, earlier edits, lack of budget, incompatible buffers and different requests can still require a partial or full read.

The reference has the earlier duplicate-history suppression turned on. The new branch uses the identical executable plus one switch. Both are laboratory configurations. The comparison is against the preceding research policy, not the everyday installed worker. It cannot establish a daily application speedup. Request totals exclude process startup. Observed parked payload is a host counter with the same scope as the reference, not total process memory or device memory. Two-second device readings include other system activity. They can miss brief peaks.

One early implementation refused to share on any byte difference. It made three refusals during five correct requests, after which the remaining work on that version was stopped. In the revised implementation the two smaller passes precede the two longer passes, with reversed order by size. The workloads change more than length, so compare like sizes. The repeated project family cannot support generalization across unrelated archives.

The independent release reserve, real user preferences, commercial inference and training remain outside this work. Uses RustingStrata by Vasyl Trefilov.
