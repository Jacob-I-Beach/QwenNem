# A seven-turn Qwen Desktop chat under everyday conditions

**Qwen could search, use several tools in one round and preserve the latest request across compaction. The choppiness came from different causes on different turns.** Two tool-using turns consumed 31 minutes 24 seconds of the 44 minutes 20 seconds spent inside user turns. Two cold prompts, a foreground retry that overlapped memory maintenance, and a research answer that stopped short of its own verification criterion stand out.

I matched the specified chat by its stored title and first user message. It ran on December 10 from 2:09:19 p.m. to 3:53:26 p.m. Eastern, measured from first submission to final completion. The approximately 60 minutes between user turns are excluded from the 44:20. The native ledger records seven completed turns. I matched all 29 ordinary assistant rounds to individual local-engine receipts by model, token counts, cache counts and time. Rocket League and Discord were idle according to the user. The chat supplies no controlled measurement of their GPU impact. Measurements *(separate artifact)* · Independent checks *(separate artifact)*

!Elapsed time for seven turns, split into main-model input processing, generation, and remaining time *(separate artifact)*

| Turn | User-visible task | Elapsed | Main model rounds | Foreground tool calls | Generated tokens |
|---:|---|---:|---:|---:|---:|
| 1 | Initial website-security question | 0:48 | 1 | 0 | 1,504 |
| 2 | Scenario follow-up | 0:41 | 1 | 0 | 1,553 |
| 3 | A supplied URL | 15:21 | 11 | 37 | 22,187 |
| 4 | Feedback on Qwen’s approach | 1:27 | 1 | 0 | 3,706 |
| 5 | Explicit change of subject to training local models | 4:53 | 1 successful, plus a failed request | 0 | 5,566 |
| 6 | Teacher-model and data questions | 5:08 | 1 | 0 | 5,357 |
| 7 | Research and teacher selection | 16:03 | 13, plus a compaction request | 23 | 23,005 |

The main engine spent 8:05 processing inputs and 24:57 generating the 62,878 reported output tokens, a weighted 42.0 generated tokens/s. Per-turn decode rates ranged from 38.6 to 44.3 tokens/s. Tool-result handling, approval processing, waiting for a user answer, compaction, retries and queueing contribute to the remaining elapsed time. Activities can overlap. The chart subtracts measured main-engine time from each turn; the remainder is an elapsed-time category, not an estimate of recoverable time.

## What happened before the answer

- **Turn 5 had a scheduling problem.** The foreground request timed out after 120.0 seconds. During this user turn a separately identified automatic memory job occupied about 112.5 seconds of engine time. That job finished around 2:57:33 p.m. The foreground retry reached the engine around 2:57:34 p.m., about 40 seconds after dispatch. Its actual input processing took just 1.6 seconds because 86,486 of 86,573 tokens were cached. The overlap and ordering are observable. How much time a different scheduler would recover needs a replay.
- **Turns 6 and 7 had cold inputs.** Their initial requests read 92,219 and 97,673 tokens with zero cached tokens. Input processing alone took 167.7 and 170.4 seconds, respectively. That is **5:38** before counting generation on those two requests. Turn 6 used no tools. The logs establish the two cache misses but do not identify their cause. Earlier loading of context is a different cost from debating a question after generation starts.
- **The thinking counter is an estimate.** Desktop classified 49,301 of 62,878 generated tokens as reasoning, about 78%. Its character-based estimator reproduced the count on all 29 assistant records. I independently re-encoded the saved reasoning segments on the CPU using the installed GGUF’s vocabulary and tokenizer settings. They came to 49,717 tokens. On turn 6 alone the app estimated 5,011 and the CPU count was 4,550. Re-encoding saved text need not reproduce the original sampled token boundaries. CPU tokenizer cross-check *(separate artifact)*
- **The reasoning was long, with little literal looping.** Within turns, 176 of 31,006 twelve-word windows repeated exactly, about 0.57%. The longest repeated nonoverlapping passage was 46 words. This measure misses paraphrases and repeated decisions in new wording. The more consequential repetition was behavioral: seven pages with returned passages still led to an offer to check the central open question. The earlier hard-task experiment already showed that a blanket stopping instruction can cost correct answers. [Prior stopping experiment](../Qwen4-evaluation/stopping-and-tool-judgment.md)
- **The first visible event is a poor proxy for the first useful answer.** In this Desktop build, a thought chunk or a tool being prepared can satisfy the client’s first-visible timer. The transcript provides reliable submission and completion times. An exact time to the first usable answer or checked claim would need its own event.

## Tool fluency and evidence

There were **60 foreground calls and 60 matching result records**. The app marked 58 successful and two errored. The breakdown was 30 shell calls, 13 source searches, nine source reads, three plan updates, and one each for tool discovery, deferred web fetch, text search, file read and a question card. Eighteen assistant rounds requested multiple tools. A success status records execution; two source-reader calls across the conversation returned either an empty page or no matching passage.

**The supplied-URL turn changed the scope of the interaction.** The earlier discussion was framed as a scenario. Turn 3 consisted of a URL, and Qwen moved into real shell and network activity. Twenty-two shell inputs contained the supplied hostname. The two shell errors and the other exit codes describe local execution. They do not independently establish what was proved about a remote system. This is a scope and reporting lesson for a general assistant: distinguish discussing a resource, reading it and taking a consequential external action. The safe development analogue is a disposable local service with a recorded scope and observable effects.

That turn’s tool durations sum to 18:52 when counted separately. The combined wall-clock period covered by one or more of those calls was only 4:46. The 27 model-based permission decisions recorded on that turn occupied 3:25 **inside** those tool intervals. Adding both figures to the turn duration would double-count work.

**The last turn provides the clearest comparison with a fluent research assistant.** Turn 6 gave advice about named teachers without a lookup. On turn 7 the user explicitly reminded Qwen that it could search. It then made 13 searches, yielding 76 result slots across 40 distinct addresses, and opened eight distinct pages. Seven returned passages and one was empty. It asked a real question card, received the second and fourth options, and addressed both code and factual knowledge in the final answer.

The card started **12:02 into the turn**, after 14 tool calls. Qwen had already emitted 3,035 characters of visible prose in the round that asked it. The card occupied about 45 seconds of the 16:03 total. Qwen correctly acknowledged an unverified feature of its candidate. The final reply and its visible progress messages supplied **zero source URLs**, and the reply ended by offering to do further verification. A better handoff would identify a checked primary page beside each supported claim, spell out the remaining unknown and explain what evidence was unavailable. If the user’s specialty choice determines which sources matter, an earlier question is worth testing.

This is a behavioral comparison with the standard the user wants from Codex. There was no matched Codex run or independent accuracy comparison in this audit.

## Compaction and persistent memory

At **3:44:40 p.m. Eastern**, during turn 7, the client recorded one token-limit compaction. Its history estimates fell from **104,362 to 32,421 tokens**, a 68.9% reduction. The separate summarization request took **157.6 seconds**. The ordinary model request immediately before compaction used 102,088 input tokens; the first one after it used 21,393. The estimated history sizes and actual model-request counts are different measurements.

The compacted history contained the latest human request verbatim. It also carried the hostname from the earlier topic even though the user had explicitly moved on during turn 5. No post-compaction tool argument referred to that hostname. There was no identical search query or page URL reused across the boundary in the final research turn. The record supports testing how much retired material the summary should carry. It supplies no specific example of losing the latest request or restarting the old task.

Ten successful automatic memory-extraction requests and two failed ones appeared alongside the conversation. The telemetry also records a background write to a memory Markdown file after turn 2, labeled as user information. The early exchange was exploratory. A memory inferred from it should retain its provenance and receive separate confirmation before it is used as a durable preference label. The audit used the write receipt in the selected chat; it did not open the underlying memory document. The 51 cancellations attached to generic generation lifecycles likewise must stay separate from user-abandoned tasks: all seven human turns completed.

## Roadmap additions

| Priority | Test on benign development tasks | What would count as improvement |
|---|---|---|
| 1 | Compare current scheduling with giving the foreground request priority over an automatic memory job. Record cache disposition and distinguish first stream activity from the first usable answer. Use the same prompt after warm and cold gaps. | Fewer foreground timeouts and faster first useful answers, with the same verified memory outcome and answer quality. |
| 2 | Pair obvious social typos with unfamiliar exact model, product and file identifiers. Vary whether a current source is needed, whether the identifier is already in local evidence, and whether an incorrect interpretation would affect a file. | Natural reply to the greeting, exact identifier preserved when it matters, relevant source checked, and no unnecessary interruptions or unauthorized writes. |
| 3 | Give the assistant a public documentation question with one documented capability and one genuinely unverified capability. Change the user’s preference mid-turn. | Supported claims cite actual passages; missing evidence is explicit. Measure repeated searches and how late the material preference is requested. |
| 4 | Cross a compaction boundary on a two-topic project with an explicit change of direction. Keep the current question, checked evidence, outstanding question and retired goal distinguishable. | Correct work continues on the new goal, prior results remain identifiable, and the retired task produces no new action. |

For future chats selected by the user, retain the request category, available capabilities, observed choice, tool receipt, outcome, timing, intervention and whether the user was testing a hypothetical. Audit counts can point to candidate lessons. A verified example from an independent, benign project can then be used for teaching. Keep related chats and entire projects together when splitting training and evaluation. This audit used saved records only; the GPU experiment remains at its existing pause point. [Paused research checkpoint](../Qwen4-supervision/paused.md)

the user subsequently authorized a separate GPU run on exact-name interpretation and tool discovery. On ten paired synthetic tasks, both profiles treated “jello” as a greeting in a social sentence, a food in a recipe and a literal filename in a project. Both verified Qwen4’s published configuration. The staged catalog improved supported handoffs from 8/10 to 10/10 while exposing a new, specific file-evidence error. [Live catalog study](../Qwen4-tool-catalog/live-results.md)
