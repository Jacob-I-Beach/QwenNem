# Where the answer changes in local Qwen

December 14, 2026 · RTX 4060 8 GB · [Interactive explorer](../../outputs/Qwen4-activation-stability/explorer.html) · [Experimental methods](methods.md) · [512 scored requests](../../outputs/Qwen4-activation-stability/comparison.csv)

**The strongest practical result was control over which experts stay on the GPU.** A fixed set initialized from a numerical warm-up preserved identical answers in both orders of a new 16-task workload. It averaged 27.68 seconds and 8 correct deliveries, versus 28.59 seconds and 5.5 deliveries for normal adaptive placement. The other preloaded set was equally repeatable but completed only five. Both merit a larger trial. There is no basis to replace the daily configuration yet.

**The block-24 finding narrowed.** A linear readout that separated most earlier pairs ordered only 7/12 new pairs correctly for quantities and 7/12 for decisions. Moving the entire state for one token affected decisions, but the largest late changes occurred elsewhere. We observed a repeatable local increase at attention block 35 and a larger effect at recurrent block 38 that depended partly on how the question requested an answer.

## 1 · Is block 24 controlling the decision?

The earlier study changed a projection at every token. Here a local research build temporarily replaced a measured internal value at one token. It used a paired prompt with opposite evidence as the donor. The earlier context remained the recipient's own. These privileged swaps test the computation. No answer key or alternative conversation was given to Qwen in ordinary generation.

| Frozen block-24 readout | Earlier quantity | New quantity | Earlier decision | New decision |
|---|---:|---:|---:|---:|
| Correct relative order | 16/16 | 7/12 | 15/16 | 7/12 |
| Correct single-prompt classifications | 23/32 | 12/24 | 27/32 | 11/24 |
| Pairs where both single calls were right | 7/16 | 2/12 | 11/16 | 3/12 |

The new decision result divides into 6/6 entrance-authority pairs and 1/6 software-revision pairs. The same readout can look excellent on one subject and almost reversed on another. The cases contain related wording within each of four new templates. This argues against using the old axis as a general-purpose decision switch. [Measured coordinates](../../outputs/Qwen4-activation-stability/readouts.json)

The score is the lead of the intended token over the specified alternative. A positive shift means swapping in the other prompt's state reduced that lead. Larger shifts suggest that information distinguishing the pair is present on that pathway. Logit units are neither probabilities nor measures of intelligence.

| State moved at the last prompt token | Mean decrease, quantity | Mean decrease, decision |
|---|---:|---:|
| After block 16 | 0.095 | −0.729 |
| After block 23 | 0.030 | 1.758 |
| After block 24 | 0.099 | 1.924 |
| After block 25 | 0.178 | 2.612 |
| After block 32 | 0.239 | 3.371 |
| After block 36 | 1.253 | 4.104 |
| After block 39, donor control | 1.899 | 6.918 |

Block 24 missed the local-peak rule in both new categories. A full swap at 24 changed one two-option preference in each category. Neither the quantity direction alone on the shared branch nor the decision direction alone on the feed-forward input reversed a preference. For comparison, full-state movement at 24 was much smaller than at 36, while the actual decisions were already shifting at 23.

Qwen itself started with only 14/24 right two-way quantity preferences and 18/24 decision preferences in this test. Just three quantity pairs and six decision pairs were right on both sides. The explorer therefore also shows the subset where a cleanly interpreted reversal was possible. Full donor fingerprints matched the positive control at the final block. This validates the transfer path and should not be counted as a discovery about that block.

## 2 · The location and timing of the effect

The initial sweep suggested a change between 32 and 36. Before inspecting the new panel I predicted that the increase from 34 to 35 would exceed the changes at 33, 34 and 36. This held for both question types. The model's own tensor directory identifies block 35 as attention and block 38 as a recurrent sequence mixer.

| New prompts | Increase at 35 | Mixer alone at 35 | Increase at 38 | Mixer alone at 38 |
|---|---:|---:|---:|---:|
| Quantity | 0.518 | 0.514 | 0.576 | 0.241 |
| Decision | 0.450 | 0.452 | 2.379 | 2.024 |

The adjacent increase at 35 was positive in 8/12 quantity and 12/12 decision pairs. The larger block-38 jump was positive in 7/12 and 11/12. Recombining the donor's previous state with its next mixer output reproduced all 480 direct next-state fingerprints, across ten boundaries and 48 prompts. The experiments show how an alternate internal value propagates through the recipient. They cannot identify a unique location where reasoning is done. [Detailed sweep](../../outputs/Qwen4-activation-stability/fine-results.json)

Moving a state one token earlier was much less influential on the preselected decision subset. The mean effect at block 24 was 1.775 at the last prompt token and 0.022 one token earlier. On the corresponding quantity subset it was −0.130 and −0.078. Processing the identical text with a different prefill boundary changed the leading token in 2/24 unmodified predictions, though none of the two-way preferences reversed. Earlier-position shifts are measured relative to their own baseline.

The first token is often formatting. Eleven of twelve quantity examples in the preselected subset favored a pair of asterisks before the number. With that marker held constant, a block-24 interchange before the marker changed zero two-way number preferences on the next step. Intervening at the marker changed two. The two unmodified prefill paths differed on one number preference, and the marker was forced for one case where it was not naturally first. This is an exploratory timing diagnostic. [Formatting control](../../outputs/Qwen4-activation-stability/propagation.json)

## 3 · A possible measurement trap

The late peak prompted a new comparison with 12 fresh state pairs. Each question appeared with A/B options and again with 1/2 options. For six quantity pairs we also asked directly for the numerical answer.

| Subject and response code | Correct over alternative | First choice over vocabulary | Increase at 35 | Increase at 38 |
|---|---:|---:|---:|---:|
| Quantity, A/B | 11/12 | 11/12 | 0.599 | 1.806 |
| Quantity, 1/2 | 11/12 | 11/12 | 1.250 | 1.042 |
| Quantity, actual number | 9/12 | 7/12 | 1.065 | 2.035 |
| Decision, A/B | 12/12 | 6/12 | 0.965 | 2.074 |
| Decision, 1/2 | 12/12 | 5/12 | 1.090 | 1.184 |

The block-38 mean decreased when letters became digits in both subjects. It fell on four of six pairs within each. The same pattern appeared after scaling by the actual donor differences. Yet the two-option counts stayed the same. The direct number condition also had a large step at 38. A plausible explanation is that part of the late effect reflects translating a decision into a response code. It is also consistent with other differences in score scale and wording. This small follow-up does not establish block 38's general function. [Questions and measurements](../../outputs/Qwen4-activation-stability/label-data.json)

## 4 · Prior work changed later answers despite empty prompt slots

The inference experiment began each process with the same 963 resident expert slots, the same original weights and a loaded drafting head. It crossed numerical and narrative histories with placement and speculative decoding, then repeated the numerical history in another new process. The target prompts were identical and had zero cached prefix tokens. The repeated sequence was deterministic on all four configurations.

| Policy | Different texts after changing history | Changed delivery grades | Different texts after identical history | Expert identities changed at first target |
|---|---:|---:|---:|---:|
| Fixed, drafting off | 0/24 | 0 | 0/24 | 0 |
| Fixed, drafting on | 0/24 | 0 | 0/24 | 0 |
| Adaptive, drafting off | 11/24 | 1 | 0/24 | 809 |
| Adaptive, drafting on | 12/24 | 4 | 0/24 | 839 |

The two adaptive runs with drafting on each delivered 12/24. One question about independent eyewitnesses switched between one and two accounts. The other three delivery changes involved additional text or a cutoff. Changing drafting with placement fixed changed no text. With adaptation enabled it changed 12/24 texts after numerical work and 13/24 after narrative work. The selected sets already differed before the first scored prompt in those two comparisons. Drafting, workload history and expert movement interact. We did not isolate a particular floating-point operation or identify a single responsible expert. [All paired contrasts](../../outputs/Qwen4-activation-stability/stability-results.json)

## 5 · Separate the selected experts from the history

The next test recorded the member sets immediately after each adaptive warm-up. It loaded those members into fresh processes, disabled swaps, and repeated both histories. The preloading vectors hold membership indicators only. They contain no prompts, generated text or new network parameters.

| Placement with drafting | Correct after numbers | Correct after story | Text changes | Time after numbers | Time after story |
|---|---:|---:|---:|---:|---:|
| Original fixed | 13/24 | 13/24 | 0 | 35.11 s | 31.97 s |
| Adaptive | 12/24 | 12/24 | 12 | 28.79 s | 29.25 s |
| Numerical members held fixed | 13/24 | 13/24 | 0 | 30.24 s | 29.22 s |
| Narrative members held fixed | 14/24 | 14/24 | 0 | 28.20 s | 28.66 s |

Holding the membership fixed removed observed history dependence on this sample. Separately, changing just the preload under the same prior work changed 12 reply texts and five grades under each history. This is stronger evidence for a placement effect than comparing open-ended runs on different hardware. It is still specific to this engine and configuration. [Fixed-set results](../../outputs/Qwen4-activation-stability/warm-results.json)

## 6 · Fresh mixed work in two orders

| Setting | Forward | Reverse | Identical texts | Mean time per 16 | Correct/min |
|---|---:|---:|---:|---:|---:|
| Cold fixed set | 5/16 | 5/16 | 16/16 | 31.21 s | 9.6 |
| Adaptive | 6/16 | 5/16 | 7/16 | 28.59 s | 11.5 |
| Numerical preload | 8/16 | 8/16 | 16/16 | 27.68 s | 17.3 |
| Narrative preload | 5/16 | 5/16 | 16/16 | 29.34 s | 10.2 |

Both preloaded sets passed the original small-study bar for further replication. The order result is clearer than the speed difference. The numerical preload generated 438 tokens in each order. Adaptive generated 460 and 590. Different response lengths, variable prompt processing and the absence of repeated timing samples complicate any performance attribution. Wall time is for the 16 scored calls. Priming, starting the server and resetting the prompt slots are excluded.

The numerical preload's three gains over the default fixed set were a correct rate increase of 25% in place of 125%, a clock answer with the extra explanation removed, and valid JSON without code fences. All configurations failed the visitors question by adding yesterday's cancellations to a current count. They also failed to name the larger pier despite giving a correct total in several replies. Some questions hit the intentionally short 72-token limit. These are new variants of known weaknesses and controls, with tools and extended reasoning disabled. The grades are about finishing the requested work under that contract, not general capability. [Fresh tasks](../../outputs/Qwen4-activation-stability/mixed-plan.json) · [Per-task grades](../../outputs/Qwen4-activation-stability/mixed-results.json)

## What to do with this result

Preserve the standard assistant. Use a matched, fixed placement for weight comparisons and repeat the candidate under ordinary adaptive operation. Record the actual expert membership and execution order. If a gain depends on one order, classify it as unstable. Test the two preloaded sets again on independent, longer projects with tools, citations and changed instructions. Compare at fixed output length for throughput and at natural completion for utility. Evaluate the actual Desktop agent and the 8 GB laptop separately.

Investigate whether the model decides late or merely reformats a decision. Ask the same unfamiliar problem for a word, a value, a tool action and several balanced labels. Intervene at the point of the first answer-bearing token. Compare a neutral state estimate from a single prompt with the easiest non-neural predictor. Look for a verified improvement in a new task before paying for training.

The complete experiment used 10,544 activation interventions including 600 self-copies. These are repeated measurements, not independent problems. The main stability and fresh comparisons include 512 scored replies from 24 process starts plus 56 primers. Earlier pilot controls are separate. No cloud rental, weight or driver modifications or daily profile changes were made. [Methods](methods.md) · [Host verification](../../outputs/Qwen4-activation-stability/verification-host.json) · [Numerical audit](../../outputs/Qwen4-activation-stability/numerical-audit.json)

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The [license](../../outputs/Qwen4-activation-stability/LICENSE.md) covers the modified engine code.
