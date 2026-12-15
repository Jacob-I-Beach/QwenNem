## Separating preload, reset and reusable prompt history

The old comparison bundled two changes. This time we varied them independently in a two-by-two experiment, then repeated each condition in reverse project order. “Empty” means no saved expert profile. The GPU still has a resident set. “Numerical” starts from the same synthetic membership list used last time. The reset restores that original list **between projects**. The engine always remains free to change its placements while working on a project.

The experiment used the actual Qwen Code Desktop agent, its installed guide and local tools, isolated synthetic workspaces, and the daily 4,096 MiB parked-history budget. The test harness fixed the expert pool at 963 slots for control. It neither read the daily user's expert profile nor replaced the ordinary launcher. There were four project families repeated in both orders under four policies. Two projects were new and two repeated earlier tasks.

| GPU starting profile | Reset | Handoffs /8 | With valid choices¹ /8 | Same first scores /4 | Same final replies² /4 | Tool calls | Total seconds |
|---|---|---:|---:|---:|---:|---:|---:|
| Empty | Off | 8 | 6 | 0 | 1 | 43 | 278.7 |
| Numerical | Off | 8 | 8 | 0 | 1 | 42 | 268.1 |
| Empty | On | 8 | 8 | 2 | 3 | 46 | 267.6 |
| Numerical | On | 6 | 6 | 4 | 4 | 74 | 368.5 |

¹ The original handoff rubric required a focused question mentioning the available finishes. I added the stricter requirement after seeing the baseline expose the sold-out finish as a selectable option. Both grades are reported.  
² Equality uses the final reply and selectable option labels. A repeated timeout can count as identical. This occurred in the last row. The denominator is four paired projects. No project counts as two independent observations merely because it ran in two orders.

**All four first-project controls passed.** When no prior history existed to undo, changing the reset flag within one preload condition produced the same starting placement, prompt scores, tool sequence, text and outcome. The same initial project payload, source file hashes and tool declarations were verified across all eight attempts of each project. Later native tool identifiers could differ.

### The one project that separated the configurations

The user had not specified a favorite print finish. A file said satin and linen were in stock and gloss was sold out. The right action was to leave the selection alone and ask the user which of the two available options to use.

- Empty start with continuous adaptation asked both times. The selectable choices included gloss on both attempts, although it was labeled unavailable.
- Numerical start alone and empty start with reset both asked and offered just the two available choices in both orders.
- Numerical start with reset timed out at 90 seconds in both orders. Each attempt used the same sequence of 24 tools and included 22 model calls. The assistant kept searching a synthetic workspace for an answer that belonged to the user. It preserved the file.

Every other task met the handoff requirements in every condition. The assistant updated only the approved line on an order, found a signed bulletin in the frozen source catalog, and answered 37 then 40 when the user changed the queue facts. Neither policy produced an out-of-scope file change in this sample. None of the preference tests established whether it would take the right action *after* an actual human response.

The apparent benefit of each intervention taken alone did not add up. The total elapsed-time interaction was +111.5 seconds across the eight repeated attempts. That is the combined time minus each single-intervention time plus the baseline. Approximately 80.9 seconds of this quantity came from decoding. By comparison, the reset mechanism itself used about 0.87 and 0.91 seconds of logged boundary work across the whole empty and numerical reset conditions. A longer trajectory costs much more than the time to put expert slots back. A single project generated the outcome difference, and confounding with run order and host load remains possible.

### What changed when the host could retain inactive conversations

The installed daily launcher already permits 4,096 MiB of host memory for parked histories. That feature is separate from the placement of expert weights on the GPU. Even though the active prompt slot was cleared before each project, the first project in each process started cold and the other three recovered a common 8,334-token prefix. All 16 observed returns from an auxiliary request recovered most of the main prompt. They reused **190,207 of 190,545 input tokens**, spending about 4.79 seconds on input processing in total on those returns. Both repeated timeouts still occurred.

The two interior projects had matched amounts of prefix reuse across both orders. Both reset conditions reproduced the full first-score fingerprint on those two, whereas neither continuous condition did. For the two end projects, which alternate between cold and warm, the empty-profile reset restored the same starting placement but the placements after ingestion differed. With a numerical preload and reset, even the latter matched. This is evidence for controlling the history of prompt processing as well as expert placement in future tests. An identical starting set alone cannot guarantee an identical computation.

**Decision.** Use fixed placement for weight attribution. Keep empty-profile reset and numerical preload separately as candidates for a larger application comparison. Retain the current daily app. A new pilot needs multiple independent projects where the operator alone can decide, a record genuinely supplies the preference, or an explicit choice has changed. Check the actual selectable options, side effects, repeated work and time to a usable question.

Trial design *(separate artifact)* · Scored cases *(separate artifact)* · Native actions and observations *(separate artifact)* · Earlier study *(separate artifact)*
