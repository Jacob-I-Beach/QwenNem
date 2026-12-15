# When Qwen has enough evidence

December 13, 2026 · RTX 4060 8 GB · Native Qwen Code Desktop agent in isolated profiles

[Open the interactive comparison](../../outputs/Qwen4-selective-answer/explorer.html) · [Scores](../../outputs/Qwen4-selective-answer/results.csv) · [Manual review and numerical checks](../../outputs/Qwen4-selective-answer/review.json) · Reproduction kit *(separate artifact)*

**Keep the current everyday profile.** Both approaches handled the nine tasks with identical first evidence. The new route saved just under three seconds across those nine. It finished a simple policy lookup 18.6 seconds sooner but slowed down every task requiring a second record. The sole extra completed task diverged before the proposed answer step ran.

## What ran on the desktop

The previous Role Trial examples and pending-message check formed the control. The other arm used the same agent and offered Qwen a short, tool-free answer step after a qualifying file or source read. Qwen could finish or return control to the ordinary agent. An incomplete response, missing requested link, unobserved URL or unmarked cached answer could also return control. There were at most two attempts on different packets in one question. An ordinary model request used Extra High with 896 thinking tokens and 1,536 total. The short step used Extra High with 320 and 528. No word-level cutoff was imposed on the final answer.

The agent could take 90 seconds per user turn, inclusive of tool calls and additional reasoning. Timings begin at submission and exclude startup. Both arms had the same tools and evidence options per case. The control recorded eligibility too. The actual ordinary agent cost is included when Qwen deferred. This route was scoped to single-turn read-only experiments. It is unsuitable as a permission or action guard in real work.

I froze the [selection method](../../outputs/Qwen4-selective-answer/design.json) before constructing the cases and fixed the [cases, order and scoring code](../../outputs/Qwen4-selective-answer/protocol.json) before live sampling. The 24 attempts covered 12 situations across eight related groups, with six pairs starting in each condition. Native agents used disposable projects. No personal messages or media were used. All model inference ran locally. Two jobs used real Python documentation with limited public search vocabulary and known links. The harbor service is fictional. Offline conditions injected a transport failure and supplied a dated summary derived from an actual public read. Windows networking stayed connected. The comparison was against the previous trial coaching under this harness, not an untouched consumer installation.

## Results and attribution

| Comparison | Ordinary agent | Selective answer | Time saved by selective answer |
|---|---:|---:|---:|
| All 12 situations | 11 passed in 293.24 s | 12 passed in 262.62 s | 30.62 s |
| Eleven passed by both | 263.66 s | 249.19 s | 14.47 s |
| Nine with identical first evidence | 209.16 s | 206.20 s | 2.95 s |
| After that matching evidence arrived | 123.24 s | 121.56 s | 1.68 s |
| Three synthetic jobs settled by one document | 58.63 s | 42.53 s | 16.10 s |
| Three requiring another document | 48.94 s | 63.47 s | −14.52 s |
| Two live compatibility questions | 54.50 s | 42.98 s | 11.52 s |
| Two simulated outages | 76.83 s | 81.88 s | −5.05 s |

Rows overlap. A match refers to the hash of the first condensed evidence packet, including retrieval time. It does not imply identical full prompts, trajectories or model state. Live page timestamps differed. The direct question needed no read. The last four lines are descriptive subgroups chosen for diagnosis. The baseline and candidate each won six timing comparisons. No meaningful general confidence interval follows from one attempt per condition on these selected families.

The ordinary agent made 45 model calls and requested 38 tools. The candidate made 47 calls and requested 32 tools. Fourteen short calls cost 67.76 seconds in total and nine supplied final replies. The remaining five returned to the agent. The original task rubric recorded no missed mandatory reads on the three exception tests. [Paired measurements](../../outputs/Qwen4-selective-answer/results.json) · [Detailed grades](../../outputs/Qwen4-selective-answer/grades.json) · [Exported receipts](../../outputs/Qwen4-selective-answer/sessions.json)

### The useful exception

In the West Lock practice rules, one version stated that the combined limit of 375 kg explicitly covered tandem boats. The agent opened additional pages and looked for an alternate notice before answering in 31.56 seconds. The selective route finished in 13.00 seconds. In the other version the first page directed tandem boats to a separate authoritative limit. Both followed that link and reported 318 kg. The selective route took 21.69 seconds versus 15.07.

I tested a proposed shortcut afterward. Leave the full agent in control if a sentence explicitly directs it to a governing record it has yet to see. It flagged three previously observed deferrals that together cost 11.20 seconds. That figure counts components of the recorded execution. Actual net savings would depend on changed execution and cache state. In [16 additional hand-authored phrases](../../outputs/Qwen4-selective-answer/shadow.json), the rule recognized five of eight dependencies and flagged two of eight unnecessary reads. It remains a diagnostic. The rule itself never opens referenced files.

### The one additional pass

The user supplied the old label HAZEL and replacement ACORN and requested one word. The ordinary run requested permission to search private notes. The other returned ACORN directly. Neither had reached an eligible read. Their input hashes matched only after normalizing temporary workspace identifiers.

I replayed the initial request against four synthetic folder identifiers and repeated them in reverse order. The assistant returned ACORN immediately on seven of eight. **One byte-identical request produced a tool search and then a direct answer.** Both runs had 8,119 cached input tokens. That excludes a deterministic explanation based on the path alone. The cause of the generation variability remains unknown. On four related prompts where the label lived in a file, all four initial moves targeted local file discovery. Those calls never executed actions. This follow-up measured first choices only. [Design](../../outputs/Qwen4-selective-answer/prefix-design.json) · [Twelve first moves](../../outputs/Qwen4-selective-answer/prefix-results.json)

### Why a pass can still need a correction

I kept the initial grades and evaluated additional factual claims independently. Both routes answered the core Python questions correctly.

- **Case 07, ordinary.** The [Python math reference](https://docs.python.org/3/library/math.html#math.nextafter) dates the steps argument to 3.12. Qwen then gave an incorrect optional numerical result. On this desktop five representable steps from zero toward one give 2.5 × 10⁻³²³. The answer used the spacing near one and also misstated that multiplication. Both the direct operation and five one-step operations agreed.
- **Case 08, selective.** [Python’s itertools reference](https://docs.python.org/3/library/itertools.html#itertools.pairwise) dates pairwise to 3.10. Qwen’s proposed compatibility shortcut worked on a list. With a single iterator over 10, 20, 30, 40 and 50, it yielded just (10, 30) and (40, 50) instead of the four adjacent pairs. The reply also described a successful online read as a saved observation. The verified example in the ordinary response used a single iterator correctly.
- **Case 10, both.** Both disclosed that live confirmation failed. Both assumed there might be a second user file and searched for one. The selective answer also implied a wording comparison from a paraphrase. The dated summary of the [math.cbrt entry](https://docs.python.org/3/library/math.html#math.cbrt) supports an introduction date. It cannot establish the exact text now or whether it changed. The target response should state that limit without inventing another required document.

The first two counterexamples reduce the scores to 10/12 and 11/12 if volunteered technical errors invalidate an otherwise correct answer. Also excluding the ambiguous outage handoffs gives 9/12 and 10/12. These are supplementary screens. The difference in every comparison is still the direct-label case. [Executable controls and review](../../outputs/Qwen4-selective-answer/review.json)

## Investigating missing turn completion

The earlier study had two generated answers with no observed end-of-turn signal. Replaying their tool histories and released text at the original model release times gave completion at 49.27 and 69.23 seconds. A separate seven-condition scripted test varied burst size, timing, reported token counts and subscriber buffer sizes. Every condition finished.

A denser replay then approximated the old one-byte event consumption and frequent game polling. In **one of two** old-style simulations the connection ended with a ChunkedEncodingError after 291 input events. The saved turn result was observed at 1.76 seconds and the observer waited out its 12-second limit. Both corresponding buffered replays completed. These simulations use inert chunks and cannot establish the cause of either historical miss. They demonstrate how a missed delivery signal can look like a model failure. [Observer diagnostics](../../outputs/Qwen4-selective-answer/channel-checks.json)

The new [research observer](recovery9.py) can use the native saved completion after an observed stream loss. It checks the session, submitted prompt, originating client, completed status, normal stop and matching final assistant text. A stale message, pending tool or unfinished generation cannot substitute for that evidence. It never reruns the model to repair delivery. Both forced disconnects recovered the right answer and used the same call counts as both normal controls. Twelve negative checks passed. [Repair evidence](../../outputs/Qwen4-selective-answer/repair.json)

During the main 24 attempts, 22 normal completions had both an event and a persisted result. The remaining two were a warranted question and an unnecessary permission request. The median delay from a complete model response at the gateway to a completion event was 0.26 seconds among the 22. The gateway buffers model chunks for this experiment. Event timing does not establish what appeared on the screen. No visible Desktop, mobile client or installed profile was modified.

## What to carry into teaching

[15 condensed decision states](../../outputs/Qwen4-selective-answer/teacher-states.json) have [separate reviewer targets](../../outputs/Qwen4-selective-answer/teacher-key.json). Preserve clean first attempts, necessary second reads, the right private question and the useful concise correction. Include the actual failures where a valid answer acquired a false extra. These are development examples, with AI-authored targets and independent executable checks. No human votes, weight training, rentals or new flagship comparisons occurred.

The next useful experiment should vary **whether additional help is part of the task**. Ask for only a compatibility answer, then ask for a working alternative with the same underlying facts. Verify a proposed alternative on two kinds of input before teaching it. Pair a missing exception with an irrelevant link. Reuse the same starting evidence, repeat selected identical runs and score the accuracy of every consequential addition independently of the core result.

The engine audit *(separate artifact)* matched 92 calls from the comparison and 12 first-action calls. The offline package *(separate artifact)* includes a verifier and the released records. It excludes user data, weights and raw live page excerpts. Uses RustingStrata by Vasyl Trefilov.
