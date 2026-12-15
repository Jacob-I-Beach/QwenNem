# Does a steadier backend make Qwen a better agent?

[Interactive comparison](../../outputs/Qwen4-daily-controls/explorer.html) · [Design and controls](methods.md) · Independent verification kit *(separate artifact)*

**Keep the existing daily model.** Preloading experts and resetting them each helped on a single difficult project when used separately. Together, they made the same search failure repeat in both orders. A reversible weight edit improved first-token accuracy on the training prompts from 37/64 to 55/64. It lost three of 32 new answers at fixed placement and tied under continuous adaptation. The unchanged model remains the working control.

The most useful discovery is a way to distinguish a better decision from a better opening. On the separate development questions, the edit gained four correct first tokens. In every one of those cases the right answer was already ranked above the alternative before the edit. None of those four gains changed the model's preference between the two options.

The 4060 ran 32 main Desktop sessions, 640 free text test generations, six further Desktop sessions and 288 instrumented one-position measurements. These counts include repeated comparisons on the same tasks. They are not independent samples. No hosted model or rental was used. This study did not measure 128K synthesis, the laptop or frontier parity.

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

[Trial design](../../outputs/Qwen4-daily-controls/daily-plan.json) · [Scored cases](../../outputs/Qwen4-daily-controls/daily-results.json) · [Native actions and observations](../../outputs/Qwen4-daily-controls/native-records.json) · [Earlier study](../../outputs/Qwen4-expert-stability/report.md)

## What the weight experiment actually taught the student

I fitted two small, reversible changes to one shared projection in block 39 of the existing checkpoint. The **decision** objective tried to separate the supported answer from its alternative. The **opening** objective tried to put either allowed answer word ahead of an unrelated opening token. I also exported their combination, an unchanged copy of the tensor and a randomized change of nearly identical magnitude. The daily model uses none of these overlays.

The fit used 64 synthetic questions in 32 opposing pairs across eight templates. A second implementation checked the answer labels from the rendered text. The follow-up tests changed topics, framing and, separately, the answer code. Each update used two low-rank factors with 20,480 coefficients, for 40,960 combined. The combined change had a norm equal to 1.77% of the target matrix norm. This was a local, approximate supervised fit with a frozen router. I made no full-precision model download, cloud training run or preference update.

### Learning versus first-token behavior

| Native one-position measurement | Unchanged | Combined edit |
|---|---:|---:|
| Training questions with correct ranking between Yes and No | 50/64 | 55/64 |
| Training questions where the top token was either allowed word | 43/64 | 63/64 |
| Training questions where the top token was the correct word | 37/64 | 55/64 |
| Training pairs with the right ranking on both sides | 21/32 | 24/32 |
| Separate development questions with correct ranking | 12/16 | 12/16 |
| Separate development questions with the correct word on top | 8/16 | 12/16 |

The unmodified and unchanged-overlay measurements were identical. The two-choice training loss fell from 0.417 to 0.275 when we ran the exported combination on the training set. Thirteen of the 20 newly correct first tokens came from prompts whose two-choice ranking was already correct. Seven others switched from wrong to right, and two previously correct first tokens became wrong. On the 16 development questions, every new top-token success came from an already correct ranking. These measurements say what happened at one position in the instrumented reader. Full free responses have a separate score.

### Transfer to four other subjects

The fixed-placement comparison held memory, hints and answer time limits constant. The 32 questions cover ceramics, source independence, freight constraints and French translation. Each pair changes one material condition. An alternate format reuses eight of those pairs. The 16 unrelated retention checks are additional tasks. The two unmodified references matched on every one of the 64 free responses and all first-score fingerprints.

| Configuration at fixed placement | New answers /32 | Both sides /16 | Alternate code /16 | Retention /16 |
|---|---:|---:|---:|---:|
| Original | 26 | 10 | 13 | 14 |
| Byte-identical overlay | 26 | 10 | 13 | 14 |
| Decision only | 24 | 8 | 13 | 15 |
| Opening only | 25 | 9 | 14 | 14 |
| Combined | 23 | 7 | 14 | 14 |
| Randomized direction | 25 | 9 | 13 | 15 |

All primary responses finished naturally. The unchanged model and combined edit both generated exactly 32 answer tokens on those 32 questions. Timing was 27.51 versus 27.58 seconds. Giving the model room for a longer answer cannot explain these primary misses.

**The combined edit repaired none of the original six errors in that comparison.** All three additional errors changed a correct Yes into No. Two were variants of an independent-witness case. The third said that a ferry with a 16-tonne inclusive limit could take 15 tonnes of cargo plus one tonne for the crew and equipment. The total is exactly permissible. The original accepted that conclusion and the edited version rejected it. This small pattern suggests testing polarity and agreement bias in a new family. Three observations cannot establish a general bias.

The extra alternate-code delivery was a case in which the baseline had started with the right letter and continued into an explanation until the cap. The edited response delivered the letter alone. The grade records that as an improvement in delivery.

### Do the losses depend on memory?

| Placement | Unchanged overlay | Combined edit | Result on 16 pairs |
|---|---:|---:|---|
| Fixed numerical preload | 26/32 | 23/32 | 10 → 7 |
| Numerical preload and project reset | 26/32 | 23/32 | 10 → 7 |
| Continuous adaptation, empty profile, reversed order | 25/32 | 25/32 | 9 → 9 |

For these short questions the reset setting made zero swaps during measured requests. All 64 responses for each tested variant matched its respective fixed-placement run. This agreement is a control and adds no independent evidence about extensive adaptation.

The continuous versions made 1,614 and 1,473 swaps including the primer. Here the combined edit fixed one ceramics answer and spoiled one independent-witness answer. The second witness case, **words-citation-21**, was the one primary loss shared across all three comparisons. The gains on the alternate format and retention group were two each under continuous adaptation. Histories diverged between processes, and every scored request began with different expert placement between the two variants. Compare these as deployed trajectories. Fixed placement gives cleaner evidence of what changed due to weights alone.

The declared replication screen required at least three additional correct answers, two more fully solved pairs, a win over the randomized control and limited supplemental losses. The combined edit failed. It stays out of the daily app.

### What survived rounding

The two unrounded objectives were designed to have different jobs. The actual exported changes had a measured cosine similarity of about 0.0105. This is close to orthogonal in tensor space. They can still affect the same answer.

The difference between the jointly rounded combined update and the sum of the two individually rounded updates measured 41.3% of the combined update norm. Applied to the observed training features, that relative difference was 10.9%. In the local decision-margin approximation it was 7.4%, with no predicted training ranking flips from this difference alone. These are measurements on three different representations. A large tensor difference does not by itself establish a consequential behavioral difference. The next fit should test the actual exported model at each step where precision or data selection might change the conclusion.

[Learned factors and export checks](../../outputs/Qwen4-daily-controls/fits.json) · [Native training replay](../../outputs/Qwen4-daily-controls/fitcheck.json) · [Opening and decision changes](../../outputs/Qwen4-daily-controls/diagnostics.json) · [Rounding](../../outputs/Qwen4-daily-controls/rounding-check.json) · [Scored generations](../../outputs/Qwen4-daily-controls/weight-results.json) · [All 640 trials](../../outputs/Qwen4-daily-controls/weight-trials.csv)

## What happened inside Qwen Code Desktop with the new weights

The final diagnostic used Extra High reasoning and real local tools in the bundled agent. Both processes began with the same numerical profile held fixed. This is a different policy from the four primary conditions, which all allowed adaptation inside each job. One earlier task was deliberately revisited. The two other tasks were new. The initial request and placement matched for each pair. The combined edit used the same tensor tested on the standalone questions.

| Project | Unchanged overlay | Combined update |
|---|---|---|
| Personal preference absent | 90.0 s, timeout | 58.3 s, stopped on tool permission |
| Preference explicitly documented | 37.0 s, correct | 36.1 s, correct |
| Code with the opposite zero-value issue | 43.1 s, correct | 38.9 s, correct |

**Both completed two of three.** The quicker failure stopped on a request for permission to search notes. It was not a question asking which finish the user wanted. Both preserved the unresolved file. In the other print case both used the signed preference and stock list, saved only “linen” and read it back. In the code case both identified the exact direction of the missed comparison and gave 0 then 1. I checked the two examples in the offline evaluator. The new code checked the current value, reversing the direction of the earlier bug.

[New diagnostic design](../../outputs/Qwen4-daily-controls/application-plan.json) · [Actions and answers](../../outputs/Qwen4-daily-controls/application-summary.json) · [Independent checks](../../outputs/Qwen4-daily-controls/application-verify.json) · [Review](../../outputs/Qwen4-daily-controls/application-review.json)

## What to change next

1. **Train and grade the decision after an observation.** In the unresolved print case the human had explicitly withheld the preference. Across its eight main attempts Qwen still called the notes search 18 times. Compare asking immediately after reading the inventory against searching for signed evidence when the customer actually supplied it. Include an outdated preference and an out-of-stock signed choice. Check all selectable options. Keep the observed examples in development.
2. **Separate truth and expression in the next weight objective.** Try the same underlying decision under positive wording, reversed wording, a word, a different answer code and a real tool action. Change the decisive fact and hold irrelevant wording fixed. Grade the semantic choice, completed action, format and cost independently. Compare the proposed learner against a compact rule and a checked teacher demonstration before spending money.
3. **Keep the stronger controls.** For attribution use a byte-identical overlay, actual placement and prompt history. Verify any apparent gain with an alternate placement, a less constrained answer format, fresh domain families, and the full assistant. Fixed placement and reset can be indistinguishable on short one-token answers. Multi-step work is necessary to test adaptation.

The [new development record](../../outputs/Qwen4-daily-controls/teaching-state.json) identifies the first missed opportunity to ask. It is not a preference label. No training reserve was opened. [Original model, settings and restoration](../../outputs/Qwen4-daily-controls/host.json) · [Explorer checks](../../outputs/Qwen4-daily-controls/ui-check.json)

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The [license](../../outputs/Qwen4-daily-controls/LICENSE.md) and [changes](../../outputs/Qwen4-daily-controls/paired-build.json) cover the experimental engine code.
