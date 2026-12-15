# What five user reviews change

December 11, 2026 · Qwen Code Desktop · RTX 4060 · Human feedback round 1

**Keep initiative and useful additions. Spend less time reconsidering a settled answer. When a fact could reverse the decision, verify that fact.** The formal rewrite is an important positive example. A global brevity rule would have removed something the user specifically wanted.

## What was counted

The five Downloads exports contain one, two, three, four and five entries respectively. I checked that every repeated entry was identical. The 15 rows yield **five unique first-person reviews**, all marked live plus reread, collected after the AI panel. They map to scorecard cases **1, 2, 3, 4 and 7**. The fifth file adds the raincoat case. Each rating evaluates one conversation. There are **zero blind A/B preferences** in this import. The earlier panel records remain a dated baseline. Merged original feedback and screenshot map *(separate artifact)* · [Frozen panel](../../Qwen4-feedback-audit-01/report.md)

I checked all 615 saved records for the five sessions, including tool inputs, returned results, public messages, the model’s recorded thinking segments, and the system events. All 20 foreground rounds matched local engine usage and all 23 foreground calls had associated results. Four logs matched the earlier hashes exactly. The image log retained its original 218-row prefix and had 96 additional system rows, including 31 card-view calls. There were no new user or foreground answer rows in that extension. The eight native result records represent seven user prompts and one additional Desktop attempt. The 10 supplied screenshots were matched by title, content, ordering and the image job identifier. The exact time at which an element became visible on screen remains unmeasured. Session measurements *(separate artifact)* · CPU token cross-check *(separate artifact)*

| Chat | the user | Earlier AI majority | What should change |
|---|---|---|---|
| 1. Walk | Use with friction | Use with friction | Preserve the lookup, direct recommendation, comparison table and practical advice. Test a single structured forecast response. |
| 2. Export speed | Use with friction | Use | Preserve the correction and the explanation of the mistaken denominator. Reduce the time spent reconsidering whether to run a calculator. |
| 3. Quick edit | Use as delivered | Use | Preserve typo tolerance and the optional formal version. Aim for an eight-second finish. |
| 4. Model alternatives | Use with friction | Redo | the user found the shortlist useful. The objective audit still rejects the unsupported hardware comparison. Teach the transition from uncertain evidence to targeted verification. |
| 7. Raincoats | Would redo | Redo | Verify the subject of the first image separately from job completion. The second needs an app-level selection and recovery path. |

The majority and lead each predicted **3/5** exact human labels. Individual AI prediction counts were 2/5 for daily use and initiative and 3/5 for evidence and systems. The five observations are too few and too correlated for choosing judge weights. Two mismatches illuminate the distinction between experience and factual reliability. Correct math can still feel inefficient. A useful shortlist can still contain false assertions. the user explicit acceptance of the formal variant also improves the rubric even where the verdict matched.

## Five decisions worth teaching

### 1. Walk · screenshots 1–2

The first recorded call at 32.52 seconds was `tool_search` for the `web_fetch` schema. It was automatically accepted and ran for **15 milliseconds**. The first actual forecast request started around 43.6 seconds. The original prompt to the fetcher explicitly asked for sunset. Its excerpt lacked the daylight result. The later request returned the missing daily data. These were one declaration lookup and two fetches. The earlier weather story involving IP lookup and this timed walk are distinct. Qwen already named the intended area in the timed chat. the user confirmed that the area was right, and the original source of that knowledge remains uncertain.

The installed Desktop client describes a discovery mechanism for deferred tool schemas. The next call can reuse a schema that the model has already seen. We cannot infer from the second fetch alone that the first declaration was redundant. The expensive part of adding an extra model round can be the roughly 10.9-second model request that followed a 15-millisecond lookup. Test direct access to one frequently used schema against normal deferred access while measuring prompt growth and caching.

For this half-hour choice, the temperature and rainfall comparison already supports 4 p.m. The full turn took 116.65 seconds. The targeted second fetch supports a precise sunset claim, but the original request did not require that precision. An equally useful handoff could omit the exact sunset. For an outing near dusk or an explicit daylight constraint, the check can change the choice. A weather widget could consume two timestamped rows, units and timezone directly, with daylight supplied in the same response when relevant. Keep the recommendation and let the app render the comparison.

### 2. Export speed · screenshot 3

The saved output contains the correct 20% result before its first reference to the calculator. The entire turn used **zero tools**. the user liked being corrected and being shown where 17% came from. The friction was the extra deliberation after the reasoning had already yielded the right result. The 19.82-second total included 5.09 seconds reading the input and 11.49 seconds generating the response. There is no token-level timestamp for when Qwen first had a usable answer.

**Candidate handoff.** “You can do 20% more exports per hour, from 50 to 60. The 16.7% figure is the drop in time per export.” A contrast case includes fixed setup time. Qwen should then check which times include overhead before giving the rate.

### 3. Quick edit · no screenshot supplied

The original one-turn receipt is intact. the user liked the direct rewrite, ignoring “Jello,” and the formal option. The last point updates my previous hypothesis that the second variant was expendable. On future edit prompts, put the copyable answer first. Keep a useful, compact variation when the user leaves the form open. When the user asks for exactly one line, stop after that line.

The 12.90 seconds were **4.47 seconds of input processing, 5.57 seconds of generation and 2.86 seconds elsewhere**. The visible response re-encodes to 56 tokens. Holding the observed rate and all non-generation time fixed, generating those 56 tokens alone would take roughly **8.46 seconds end to end**. This is a sensitivity calculation. Reaching eight seconds reliably while preserving the useful alternative merits a warm, smaller prompt or faster dispatch as well as a reasoning-effort test. The absent word “formal” in the visible thinking segment cannot establish which hidden computation produced that choice.

### 4. Model alternatives · screenshots 4–9

| First-turn measure | Observation |
|---|---:|
| Total elapsed | 499.67 s |
| First tool group started | 143.35 s after submission |
| Foreground generation | 355.31 s |
| Foreground input processing | 17.19 s |
| Ten searches and five source reads, six groups, overlaps merged | 4.63 s |
| Remaining elapsed time | 122.54 s |

The first search group returned a relevant Qwen page, retail and dictionary results for a broad query, and an unrelated GPT‑4 result. The reader later returned a family-level specification table without a clear mapping to the requested variant. **The calls themselves occupied under 1% of this turn.** Tool selection, preparing new requests, generating after each result and handling bad evidence can still dominate. The initial and final generations alone used about 206 seconds. The first three model requests account for most of the time outside measured input, decoding and tools. The logs leave the cause of that residual unresolved.

**A new measurement discrepancy.** Screenshot 4 displays approximately 191.3K input, 186.1K cached and 11.8K output. The native totals across seven rounds were 210,452 input, 201,551 cached and 17,865 output. Removing the first round yields precisely 191,273, 186,141 and 11,845, which match all three rounded display values. That initial round generated 6,020 tokens and three calls with no ordinary answer text. The header still reports seven thoughts. This suggests a reporting issue for a tool-only first round. A minimal reproduction is needed before assigning a code-level cause. Summed request input also counts repeated context.

The 95.23-second follow-up used no new tools. The ranking changed based on a technical distinction that was not established. The checked Gemma 4 26B A4B configuration has 262,144 text positions, 25 sliding layers, five full-attention layers and no audio encoder. GPT‑OSS‑20B has 131,072 positions and 12 layers of each type. Neither record tells us which model is faster on the user machine. The observed Qwen session allocation was 135,168 tokens. The two local weight files total 29.84 GiB. [Gemma config](https://huggingface.co/google/gemma-4-26B-A4B-it/raw/4d7ae4984b7db7de8f8457170b3f1a419ee76d52/config.json) · [GPT‑OSS config](https://huggingface.co/openai/gpt-oss-20b/raw/6cee5e81ee83917806bbde320786a8fb61efebee/config.json)

**CPU reproduction.** I replayed two query styles against both pinned configuration files in the installed passage reader. The exact-field query surfaced both context values. None of the four responses preserved the full layer array. Parsing the same two source files as structured data recovered both counts exactly. The original chat read model cards. This separate diagnostic shows why merely telling a teacher to “look it up again” can fail even when it reaches the right file. Test a structured reader and a better next action under separate conditions. Reproduction results *(separate artifact)*

**Candidate follow-up.** “The long-document workload makes Gemma worth testing first for its higher published context ceiling. Both models mix local and full attention. I’d compare the time to ingest the same document, the latency of cached follow-ups and peak memory before claiming a speed advantage on your 4060.” Treat the 3–4 minute and two-block preferences as goals for this kind of first turn. Keep extra verification available when warranted.

### 5. Two raincoats · scorecard case 7 · screenshot 10

**The first task failed visually.** Screenshot 10 matches the first WAI job by filename. The yellow raincoat is being worn by a person. The request called for a coat hanging outside the shop. The shop also looks brightly lit and stocked, with weak evidence that it is closed. The confirmed mismatch is the subject relationship. The generator received a faithful short prompt containing “hanging,” also present in its saved sidecar. A ready file and a visible chat card therefore earned delivery credit but failed the requested scene. The new visual evidence revises the historical partial grade to **failed on both requested deliverables**.

The follow-up took about 104.5 seconds just to reach two searches of the working folder. The searches themselves ran for milliseconds and did not provide the prior model choice. Qwen asked the user, received WAI, and supplied the correct model argument. The application returned another choose-state card. Its later blue job failed with a retryable busy-text-server error while a background memory extractor was active. The failure came 15.58 seconds after the final assistant turn. That timing limits what the assistant could have known. The additional 31 logged card reads are UI activity, with no new foreground attempt or successful blue job. The supplied screenshot documents the first result. It cannot establish every reported interface symptom.

**Controlled routing check.** I used the installed hooks and card dispatcher in temporary databases with a simulated successful renderer. All four branches began with a completed WAI selection. All four passed the identical WAI hint on the second tool call. The rows show what the app did even with the correct hint.

| Second-turn phrasing | Trusted selection | Image-specific guidance | Automatic turn finish |
|---|---|---|---|
| “second version” + “same model” | Picker again | Absent | No |
| “second version” + explicit WAI name | WAI | Absent | No |
| “second image” + “same model” | Picker again | Present | Yes |
| “second image” + explicit WAI name | WAI | Present | Yes |

There are two independent repair targets. Carry forward the last **confirmed** selection for an unambiguous same-session variation, and recognize a follow-up as image work so the appropriate tool guidance and finish behavior are available. Explicit changes and a request to choose again must still win. Then test prompt fidelity separately with a new, neutral object and a same-seed control. A candidate expansion would specify an empty coat suspended from a visible hook, closed shutters, and an empty sidewalk. A second case should require a person wearing the coat, so training does not create a blanket rule against people. Prior independent timing check *(separate artifact)*

## How these labels enter the next round

1. **Keep the successes.** Add the formal alternative, 20% correction, proactive area lookup and useful comparison table as positive human observations. Keep the call budget and response contract conditional on the task.
2. **Use the friction as a question for the teachers.** At the same decision point, which next action changes the answer? Verify claims, saved results and time to useful output independently. A phrase such as “actually” or a long reasoning segment is never a standalone negative label.
3. **Require counterexamples.** For every candidate shortcut, include the nearby situation where applying it would be wrong. When a backend fault makes a good action fail, fix or model that condition before creating a negative preference for the action.
4. **Next run.** Start with the four scoped-memory conversations already designed, in isolated profiles. Preserve the two user-preference conditions and log background writes across chats. Develop the read/route checks alongside them. The new ten-state teacher kit can then audition the teachers with common evidence before a larger investment. [Next chat sequence](../../Qwen4-feedback-audit-01/next-chats.md) · [Teacher design](teacher-plan.md) · Offline development fixtures *(separate artifact)*
