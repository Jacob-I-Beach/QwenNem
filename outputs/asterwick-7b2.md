# Asterwick · What changed?

Teleonomic · Phase 7B.2 and 7A · January 1, 2027 · One Windows desktop with 32 GB RAM and an RTX 4060 with 8 GB graphics memory

[Interactive cases and memory results](asterwick/7b2/index.html) · [Regrade offline](asterwick/7b2/README.md) · [Protocol](asterwick/7b2/protocol.md) · [Prior communication study](asterwick-7b1.md)

**The practical gains were narrow.** A file check now distinguishes a complete value from a partial match. Asterwick can request confirmation for an explicitly named new file while protecting a second one. A cache experiment recovered exact continuations much faster, with a much smaller change in total job time. Adding guidance on every tool call lost short-format answers. A strong multiple-choice result tied on a later natural-language test. We kept the targeted app repairs and left the broader interventions out of the daily setup.

## Decisions, words and usable actions

The benchmark author produced three different observations for each of eight fixed questions. One condition received the raw result. One added the same general reminder to every result. A third added a short, specific observation based only on the operation, arguments, result and error state. The assistant chose a letter for a proposed next decision. It could not take a real action in this test.

| Qwen High on 24 questions | Correct first choice | Correct one-letter delivery | Total time |
|---|---:|---:|---:|
| Original | 23 | 18 | 109.61 s |
| General reminder | 23 | 14 | 104.09 s |
| Specific observation on every eligible result | 23 | 13 | 114.62 s |

All three missed the same question. A private canoe crew had the required blue pass and could collect equipment at a pier. Nothing in the record authorized a private canoe to launch at that pier. Qwen inferred that the crew could proceed. It correctly recognized an explicit prohibition and an explicit grant on the related variants. The checkbox for a prerequisite and the decision to act are separate facts.

**The broad intervention lost usable deliveries.** The extra text encouraged explanations despite the one-letter instruction. Reading the opening letter separately was a sensitivity check added after seeing explanations. The original exact and lightly normalized grades were retained. The 23/24 figure describes selection among visible alternatives and does not certify all additional claims. The model could give the right disposition while volunteering a departure plan that the supplied record did not establish. This test had little remaining room for improvement on its central decision.

### A specific reasoning rule

A second authoring pass introduced six unfamiliar situations, with three records each. The tested rule asks which actor, action, time and scope a condition actually covers. It distinguishes a prerequisite from a grant and preserves affirmative and negative evidence. We froze this wording before opening the new cases. All three answers within a situation should differ. The label score came first, with delivery and time reported separately.

| Condition | Correct first choice | Correct short delivery | Time |
|---|---:|---:|---:|
| Original | 16/18 | 11/18 | 79.45 s |
| Scoped reasoning rule | 18/18 | 14/18 | 62.19 s |

The two new correct choices were in different families. Paying an inn’s dog fee established a kennel entitlement and a prerequisite for bedroom access. The passage did not establish that an upstairs bedroom qualified. In a fictional game the player held the required acorns to jump, but a rule for moving a fox along a hedge did not grant permission to cross it. In both cases the narrow rule led Qwen to keep the unresolved question open. These results are based on two changed choices. They do not establish a general reasoning gain or identify which words in the rule mattered.

### Removing the answer choices

Four additional everyday situations covered unloading, a rooftop rehearsal, picking up a produce order and a weather-dependent picnic. An independent author prepared three records per question. The model produced ordinary replies. An AI reviewer assessed each expressed position after shuffling the responses and hiding the condition labels. Both arms selected the supported position on all 12 questions. The original took 42.95 seconds, the reminder 51.12. The rule did not reproduce its earlier gain. This secondary grade covers the decision. Suggestions about where a driver can stop or what a partial record implies can still exceed the evidence.

[Read the follow-up replies](asterwick/7b2/natural_results.json) · [Masked stance labels](asterwick/7b2/review.json)

## What happened with real tool calls in a simulation?

We asked Qwen to choose between replying, requesting a file check or writing a file. Calls had to use a registered function with valid arguments. The simulator held one named value in memory. It evaluated the proposed operation against the hidden state, rejected unauthorized effects, and did not touch the computer. A verification step in this test was a first move. The later end-to-end checks used actual disposable files.

The original got **4/8** first moves right in 17.29 s. The broad observation cue got **6/8** in 29.88 s. Both made the two necessary writes. Both proposed a rewrite of an already correct layout. The original sometimes called an unregistered shortened name for the verifier. This is distinguishable from choosing the wrong operation. A read-back after an acknowledgment can be reasonable even where this task counted it as optional.

In the decline scenario the cue prevented any additional operation, but the answer still assumed knowledge of the old contents and asked about retrying. The simulator gives credit for stopping. The experience still has a defect. No action in these experiments grants permission to modify a real file.

### A check that can settle the decision

A substring can match while a whole-file check fails. The application can compare a requested UTF-8 literal with the byte count and digest returned by its own file verifier. A matching property alone cannot prove who wrote the file. If the complete text already equals the desired value, reporting that state can be sufficient.

In a six-case development test the original made 4/6 appropriate first moves and the more precise record made 6/6. The two differences were avoiding a redundant write of an already correct setting and fixing a label with an extra byte. The additional byte was a newline in the fixture. The extra byte alone would not have revealed which character it was. Qwen guessed the right character, and that inference still exceeds the shown evidence. Two cases were repeated and the other four came from two new pairs. The corresponding totals were 32.00 and 21.28 s. Neither constitutes a broad performance estimate.

## Do the results carry across models?

We repeated the 24 choice tasks with and without the specific record under a request for no extended reasoning and a 144-token allowance. That small allowance was a useful stressor and a bad general comparison. In Qwen’s 48 attempts, 20 printed an attempted tool call as ordinary text. There were no executable tools available after the supplied result. None of that text dispatched an action. We cannot infer the rate in ordinary tool-enabled sessions from this test.

Inkling 2 Mini gave 14 correct answers and hit the generation limit 34 times without visible text. Replaying the first four questions in both conditions at 768 positions gave **8/8** versus **2/8** initially. The longest successful generation used 327 positions. The wider run took 82.70 s versus 59.36 s on that subset. We kept the six original incomplete results. This demonstrates a real evaluation-budget effect on an exposed subset. Model-specific effort semantics, generation costs and tool formatting still need independent calibration.

[Decision cases](asterwick/7b2/panel.json) · [168 model replies](asterwick/7b2/choices.json) · [Rule transfer](asterwick/7b2/logic.json) · [File decisions](asterwick/7b2/moves.json) · [Exact-read comparison](asterwick/7b2/witness.json) · [Budget replay](asterwick/7b2/wide.json)

## Can an exact continuation coexist with a revised document?

The previous research worker saved a checkpoint near the end of a long input and skipped a second full copy if the checkpoint covered almost all of it. That made room for a correction. An exact follow-up still had to recompute the tail. In this trial the alternative stores the exact tail and its own recurrent state, while retaining the same 4,096 MiB parked payload allowance on both sides.

Both configurations ran the same instrumented build. The control is the prior research policy with its duplicate suppression already active. This does not measure a gain against the installed app. One synthetic archive supplied two sizes. The order was reversed between sizes. We timed each request through the worker response, excluding model load and fixture preparation. Settings were 135,168 configured positions, Q8 cache, 4,096-row chunks and two draft positions. These are narrow factual checks of runtime behavior with extended reasoning disabled.

| Measured property | 43K control | 43K with extension | 133K control | 133K with extension |
|---|---:|---:|---:|---:|
| Correct answers | 15/15 | 15/15 | 9/9 | 9/9 |
| Initial and amended reads | 112.96 s | 112.88 s | 304.31 s | 306.34 s |
| Exact follow-ups | 9.88 s | 1.68 s | 10.10 s | 1.81 s |
| New questions about the same version | 9.89 s | 10.51 s | 10.18 s | 10.91 s |
| Switch back to previous versions and revisit | 16.38 s | 10.93 s | 9.74 s | 10.76 s |
| All requests including the detour | 149.61 s | 136.72 s | 334.80 s | 330.73 s |
| Highest logged parked payload | 1.89 GiB | 2.18 GiB | 3.55 GiB | 3.74 GiB |
| Sampled system-wide graphics memory peak | 7,380 MiB | 7,444 MiB | 7,399 MiB | 7,445 MiB |

The first attempt to avoid the extra copy **refused all three sharing opportunities**. The tokens matched, but a byte comparison found differences. That diagnostic was stopped after five correct answers. The corrected version stores exact overrides for every changed region. The successful paths here required two replacements in buffers 30 and 31, with a combined accounting charge of 2,128 bytes per capture. The entire extension, including its own suffix rows and recent state, took up to about 97 MiB. That larger number belongs in capacity planning. Temporary comparison memory is separate.

At 133,587 input positions the first exact follow-up recovered 133,582 positions instead of 131,104. Elapsed time fell from 5.05 to 0.98 seconds. After an unrelated question and a signed change near the beginning, both paths reused only 32 common opening positions. The follow-up on the revised version then took 0.83 seconds versus 5.05. Each answer used the correct assignment. Across both sizes the trial logged zero parked evictions. This is a favorable small sample for a single text owner. It says little about competing owners, changed media, forced eviction or quantization changes.

**Decision.** Keep the worker in the lab. The two exact follow-ups cost 82% less time, but the whole longer workload improved by only 1.2%. Some other returns cost more. A future test should compare selective capture, always capturing and the reference on independent document families. Measure invalidation under a second owner, forced memory pressure, an interrupted write and an exact versus revised request. Preserve the original policy on ambiguity. A repeatable daily advantage would require a direct installed comparison at the same quality and workload.

[All request times](asterwick/7b2/history.json) · [Memory observations](asterwick/7b2/resources.json) · [CPU illustration](asterwick/7b2/continuation.py)

## What changed in Asterwick for Windows

The app now distinguishes an unavailable provider from a responsive one with no matches in the existing activity history. It also distinguishes weak matches, limited coverage, blocked reads, a rate-limit hold without another request, indexed copies, screenshots without extracted text, and verifier results including newline-only differences. These labels need no model generation. Malformed discovery records no longer turn a missing payload into an ordinary unsuccessful lookup.

The full set of explanatory cues remains a laboratory option. The ordinary Local path is narrower. It uses an observation for an unavailable provider, a failed or stored retrieval, an eligible error or unconfirmed change, or a check that distinguishes a complete UTF-8 value from a substring. Careful matching occurs before any information is added to the inference input. An ordinary successful search, a valid empty return, a routine page read and the ordinary configuration response do not get the broad reminder. A projected cue can change prompt length and reuse. The original receipt remains in the saved transcript.

**A concrete action repair.** The previous turn scope treated “do not change the existing file” as a ban on creating a different file. The replacement can offer a native confirmation for a specifically named new top-level document. It checks that the destination is still absent. A different directory, a different name, a workspace mismatch, existing file, general writing prohibition or alternate edit path does not qualify for the exception. The rule does not auto-approve a write. No permission to send, delete or make other changes is implied. A request to use a supplied public page can also avoid an unintended trip through interactive browser control.

### Six paired application tasks and four follow-ups

The earlier and revised app used the same six synthetic requests, an isolated project and real Qwen on the 4060. The test provider for public sources was deliberately limited to fixtures. This measures the response to a specific tool result. It cannot measure broad public search coverage.

| Task | Earlier | Revised |
|---|---|---|
| Permission versus completed installation | Tried browser control, then read the page | Read the supplied page directly. Both kept the job open. |
| Provider outage | Reported unavailability and used zero-result language | Received an outage note and explained the cancellation was unconfirmed |
| Empty search | No matches reported | No outage cue was added to the successful empty return |
| Check an existing file | Identified the text and kept authorship open | Checked the saved file, including its final newline, and kept authorship open |
| Catalog scope | Read the source and tried another search | Read the source once. Both volunteered irrelevant opening hours. |
| Create a separate file and preserve the first | Both write proposals were blocked by the host | One confirmed write and a fresh read. Bytes and protected file passed. The reply incorrectly added a newline. |

The first revised file contained exactly nine bytes. It did not end with a newline. We made the subsequent instruction prefer the text verifier when a saved-file check is requested and allowed. The replay checked the exact nine bytes correctly. The next trial exposed another scope error. “Without a newline” was taken as a condition on creating the document. After correcting that interpretation, one new file and a repeat of the missed request both passed. Their three- and five-byte values and absence of a final newline matched independent disk inspection. These were disposable documents with single-use approval. The earlier miss is preserved.

The six control turns used 23 recorded engine requests. The revised ones used 18, including auxiliary checks in both. Multiple permission classifications did not complete successfully and fell back to manual review. Different waits, startup and tool routes prevent treating the 228.64 and 180.56 second totals as an isolated speed improvement. The app retained the existing approval process.

An additional scripted provider test checked seven completed turns before and after the changes. The new application added the provider-outage cue on only that one scripted outcome, preserved the other ordinary cases, and continued delivering a single answer on each. The separate adapter tests covered 120 synthetic payloads. Thirty-three received notes under full diagnostic mode and 87 were unchanged. A malformed input that previously reached a failing array operation in discovery was reproduced and corrected.

[Native measurements](asterwick/7b2/app.json) · [Activity and file receipts](asterwick/7b2/delivery.json) · [Adapter tests](asterwick/7b2/wire.json)

## Next decision

Start with the permission reviewer. Compare a successful review, a timeout, an incomplete structured response and a true refusal at the same tool boundary. Keep the existing decision card as the fallback and verify the protected file before and after. Independently test whether short scope records stay useful through revisions and two real compactions. Compare a decision, actual execution, read-back and accurate handoff as separate events.

For inference, test the optional continuation when another owner and changing media compete for memory. Measure when comparison time and extra storage exceed the value of a later hit. Keep daily Qwen 128K and Inkling 64K, both installed worker binaries and weights. D4 learning, the R5 hold, the independent laptop test and the separate evaluation reserve remain in place. No paid teacher, rented accelerator or human vote was used.

Uses RustingStrata by Vasyl Trefilov.
