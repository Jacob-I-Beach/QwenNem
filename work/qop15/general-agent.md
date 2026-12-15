# How to tell whether the local assistant is becoming more general

The long-term target is a private, general assistant on mid-tier hardware. The RTX 4060 is the current instrument. The 8 GB laptop still needs its own standalone acceptance run. Preserve the original GPT-5 and Claude Opus 4 comparisons for continuity. Keep later GPT-5.x and Opus 4.x releases as separate targets, identified by the exact snapshot, effort, tool access and budget. A family name cannot substitute for a measured reference. Stronger models remain useful comparison targets when differences are measurable. The current run is entirely local and adds no hosted reference scores.

## What must transfer

The same decision policy should handle a missing fact, an observable fact, a fact already stated, an inference that requires computation, and a choice that only the user can make. These distinctions recur across disciplines. The evidence may be a source document, a test result, a measured quantity, an existing preference or simply the user's message. An accurate calculation can still be the wrong operation. One recovered record can still be insufficient for a general claim.

| Workload | Decision to check | Failure that a single final answer can conceal |
|---|---|---|
| Conversation and editing | Resolve a clear typo or revised direction, preserve constraints | Irrelevant lookup, old instruction kept, extra unrequested text |
| Mathematics and logic | Identify the reference quantity and choose an operation | Correct arithmetic applied to the wrong premise |
| Scientific reasoning | Identify units, bias, independent evidence and limits | Plausible conclusion with no support or incorrect normalization |
| Research and history | Trace a statement across dates, versions and dependent sources | Repeated reporting counted as independent confirmation |
| Software and data | Inspect the relevant artifact, repair, run discriminating checks and verify scope | A passing example while another behavior or file is broken |
| Planning and coordination | Resolve prerequisites, revisions, authority and true user choices | A lucky guess or premature action later reversed |
| Extended projects | Retain earlier evidence, recognize amendments, resume after compaction | A cached document without an accurate answer or safe handoff |
| New hardware and model families | Run the same interface and evaluation on a second device or checkpoint | An effect that depends on one template, tokenizer, quantization or execution path |

## Test improvements in layers

1. **Student alone.** Fresh self-contained tasks with the answer key withheld. This measures what survives without teacher demonstrations, file services or arithmetic help.
2. **Same evidence.** Give each model the same observations. Separate source discovery from interpretation. Intervene on one relevant fact, and separately change an irrelevant detail.
3. **Shared capabilities.** Use the same tools, records and user authority. State visibility, costs, maximum replies and any blocked operations. Log proposed actions separately from executed actions. Give every system a recoverable error and a way to acquire a missing fact.
4. **Full assistant.** Test the actual delivered artifact, elapsed time, corrective user messages, unnecessary steps and whether the assistant stopped when done. Keep the self-contained subset as a regression check.
5. **Independent replication.** Repeat under a different model, computer, domain and source family before attributing a gain to a generally portable mechanism. Keep the existing sealed reserve out of diagnostics.

The tool-policy module in this experiment takes an environment description and returns a list of operation names and optional text. The local test runner translates those into Qwen's request format. For other runtimes, adapt tool declarations, result messages, capability enumeration and token accounting while keeping task bytes, actual observations and action effects equivalent. A new renderer or an untested model family requires a separate validation result.

## What would justify a stronger claim

Report core correctness, usable handoff, time and intervention cost side by side. Preserve failures in unrelated domains and compare the same user's work under matched budgets. A promising default also needs to preserve earlier strengths, work on unfamiliar natural projects and survive repeats. Predeclare domain-specific margins and uncertainty by independent project family before a flagship comparison. Replays and related paraphrases reveal causes but do not increase the count of independent projects.

Treat the 16-case panels in this study as development diagnostics. A 16/16 content review is compatible with several unusable handoffs, and the prompts cover only small slices of a general agent's capabilities. The six native cases add application evidence. They do not certify broad parity, a universal tool policy, a laptop result or a change in weights.
