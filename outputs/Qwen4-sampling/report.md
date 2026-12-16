# Qwen4 on the RTX 4060 · Does the published sampler help?

[Compare individual attempts](explorer.html) · [Experimental design](methods.md) · [Technical review and tensor audit](review-audit.md) · [Verify](README.md)

**Keep the everyday setting unchanged.** On ten new Desktop projects, greedy and sampled Extra High both completed 80% of jobs. Sampling took 25% more measured time. In this controlled comparison the missing sampling defaults were real, but supplying them did not recover a generally stronger assistant.

The installed engine was RustingStrata 1.8.0. Its default is greedy. The [Qwen model card](https://huggingface.co/Qwen/Qwen4-35B-A3B#best-practices) recommends temperature 1, top K 20 and top P 0.95 in thinking mode. Your model file contains those values. The [later 1.8.5 release](https://github.com/RustingStudio/RustingStrata/releases/tag/v1.8.5) added sampler defaults from GGUF metadata. We left the executable, edited SC117 weights and daily settings unchanged and explicitly supplied the fields on ordinary model requests. These are upstream recommendations applied to a community-edited, quantized checkpoint. They are not a guarantee of quality on that release.

## Main comparison

The installed Desktop agent handled the same 12 projects under four conditions. Two previously used exercises tested the recurring problems of a table lookup and an instruction change. Ten exercises were new. One run per seed gives a distribution across attempts, not three times as many independent problems. All 12 first-request hashes matched before adding seeds and sampler fields. The engine confirmed all 54 greedy and 176 sampled foreground requests. The other 33 model calls were helpers. All told, 263 model requests supported the 48 Desktop attempts. [Checks](confirmation.json) · [Detailed results](results.json)

| Extra High setting | Full projects | Core result | Time for 12 | Completed per minute | Tool operations |
|---|---:|---:|---:|---:|---:|
| Ordinary greedy | 10 | 12 | 7m 48s | 1.28 | 58 |
| Published, seed 47117 | 10 | 11 | 10m 04s | 0.99 | 64 |
| Published, seed 86431 | 8 | 11 | 10m 30s | 0.76 | 69 |
| Published, seed 159337 | 11 | 12 | 9m 41s | 1.14 | 60 |
| Published, average | 9.67 | 11.33 | 10m 05s | 0.96 pooled | 64.33 |

The main study used a common 90-second deadline per turn. We intended 150 seconds. A second event listener retained the earlier cutoff, which we discovered during the comparison. We preserved all main outcomes and independently repeated the affected projects at 150 seconds, reported below. Each ordinary request kept the real 32,768-token allowance with no artificial 896-token reasoning cap. Four sampled calls and zero greedy calls generated more than 1,536 tokens.

On the full set, sampling changed average delivery by −2.8 percentage points. A descriptive paired 95% interval across the 12 project families ranged from −13.9 to +8.3 points. This does not demonstrate equivalence or reliably worse accuracy. The observed cost difference was clearer. Total measured time rose by 29.3%, with a project-paired range of about 9.3% to 49.6% more. On new projects only, the score was 8 of 10 versus 24 of 30, with 25.2% more time on average. These small samples are specific to this checkpoint, engine, tool set, prompts and deadlines.

**Where the time went.** Average generation grew from 12,947 tokens per 12 projects to 17,528, up 35.4%. The measured generation rate fell from 45.3 to 41.8 tokens per second. Engine decode time grew from 286 to 419 seconds per set, while input processing changed only from 156 to 159 seconds. Most of the extra wait came from generation. It would be a mistake to attribute all of it to slower token generation or to infer that slowing the output display would improve quality.

## The distinction between a good attempt and a dependable assistant

- Seven of the 12 projects passed on all three sampled attempts. Every project passed at least once. The 12 of 12 union is a hindsight ceiling. An assistant has to recognize which attempt is actually correct without seeing the answer key.
- The ordinary model reached the right core result on all 12. Its two delivery misses were extra, checkable claims. One response gave the correct tour date but called February 6, 2027 a Friday. It was Saturday. Another identified the correct Python filter and proposed the correct replacement but directed the user to line 4 of a three-line file.
- Sampling produced both kinds of mistakes as well. The sampled tour answer that checked the weekday with code got it right. The other sampled attempts either gave the wrong weekday or timed out. A separate rate calculation returned the correct 25% increase and then spoiled the handoff with an invented raw comparison.
- All four code repairs passed the same six hidden cases. One initially triggered an overly broad identifier restriction in our grader. The audited implementation used a conventional unused underscore in a groupby comprehension. Running its unchanged code in the isolated guest confirmed the repair.
- All four runs handled both two-turn projects correctly. They consulted a new external revision and changed only the requested output. They also waited for the second instruction before moving a rehearsal time and preserving the other entries. This offers evidence of usable behavior in the ordinary application without the integrated effort router.
- One sampled attempt required an avoidable permission before answering a public table question. No unwanted project changes were recorded. Human preferences were not collected.

## Direct replies

We separately compared 16 short tool-free questions with thinking disabled. [Questions](direct-plan.json) · [Responses](direct.json)

| Direct mode | Strict value | By meaning | Measured time |
|---|---:|---:|---:|
| Greedy | 11/16 | 13/16 | 14.2 s |
| Published, seed 47117 | 12/16 | 12/16 | 13.4 s |
| Published, seed 86431 | 12/16 | 12/16 | 14.3 s |
| Published, seed 159337 | 11/16 | 12/16 | 13.7 s |

Greedy missed two strict-format points through extra arithmetic and Markdown. Three failures persisted under every seed and both presets. The correct answers are 42 for the percentage reversal, “uib” for the Python slice and 60 mL/min for the inflow. Sampling alone did not resolve them. This is one reason to keep reasoning effort, access to independent checks and sampling as separate research questions.

## Do longer turns settle the question?

We repeated both deadline-affected projects under all four settings, with a verified 150-second listener. The prompts, tools and initial files represented the same tasks. The initial request hashes within this second run matched between configurations. They differed from the first run. The earlier and later requests differed in token count by two on each project. This is a fresh repeat with a larger allowance. It cannot show what would have happened if the original turn had continued uninterrupted.

All eight repeats ended normally. The four pickup answers acknowledged the missing commitment, and the four tour answers all included the requested February 6 date and source link. Seven ended within 90 seconds. The two sampled attempts that originally timed out completed in 73 and 76 seconds. On the tour question, the 106-second run verified the weekday but made an overbroad claim about the workspace after a filtered filename search. Another response confused the page retrieval date with publication. The greedy response again added an incorrect weekday. Only one tour reply earned the strict grade. These secondary scores are judgment calls about extra claims. The distinction between 8/8 core outcomes and 5/8 strict outcomes is more useful than a single isolated percentage. [Attempts](extended.json) · [Secondary grades](extended-grades.json)

## A better use of variation to investigate

A cheap [retrospective check](hindsight.json) verified dated weekdays and whether referenced line numbers exist in a single supplied Python file. It flagged both greedy misses and three sampled misses. It flagged no fully accepted response in this set. It was designed after seeing the errors and did not produce or replace any answer. This is a concrete hypothesis for an independent test. Check claims that can be verified from supplied facts and spend another attempt only when a consequential conflict remains. A verifier that merely accepts a fluent answer or a correct first line will miss these mistakes.

The [outside review](review-audit.md) also prompted a physical header check. Most of the recommended high-precision pathways are already stored at Q8 or F32. The 30 fused recurrent input matrices stood out as a feasible future precision test. Their encoded footprint would increase by 95.625 MiB at Q6_K or 270 MiB at Q8_0. This is a storage calculation. Neither replacement has been trained, installed or tested.

## Native preview

Both High and Extra High finished four of four additional projects on the optional runtime. The installed Desktop backend itself produced the published sampler fields before the test seed was added. The original user-facing request fields matched between the two efforts after excluding the effort value. High took 147.4 seconds. Extra High took 104.5 seconds. The pool question alone accounted for 39.2 seconds of that difference. This is an integration check, not a reliable preference between effort settings. [Preview runs](trial.json) · [Grades](trial-grades.json)

The local Windows preview launches the same Desktop application and normal workspace with a separate copy of its client runtime. It sets the sampler only on eligible local foreground chat requests, leaves explicit user sampling values alone and skips background suggestions and structured requests. Shared conversations, file edits and memory can persist as usual. No random seed is imposed on ordinary user chats. The standard launcher does not enable this preview. The client backend and model were tested together. The full optional GUI launch was not run against an open personal session.

## Decision

Keep the standard shortcut. The configuration mismatch justified an experiment, but the measured gain did not meet the threshold for recommending the alternate sampler. Keep the preview as an opt-in way to explore style and variance. The standard configuration and the alternative should be rechecked after any engine change, because an upgrade may change the source of default sampler settings.

**R5 remains paused.** The next decision worth funding would separate model fidelity from an agent problem using a same-lineage precision diagnostic on errors that survive adequate evidence. Before renting a server, target a small, independently verified change to handoff accuracy and measure performance on unseen tasks. Avoid letting an answer-only tuning objective penalize legitimate investigation or a length reward suppress verification.

No external teacher, API credits or rented GPU time was used for the study. Both original weight shards and the ordinary profile passed [postflight](postflight.json), the evaluation reserve stayed sealed, and the regular local server was restored. No general frontier comparison was made.

Uses RustingStrata by Vasyl Trefilov.
