# Can a small change to Qwen’s shared experts improve reasoning?

December 13, 2026 · RTX 4060 8 GB · [Interactive comparisons](explorer.html) · [Methods and controls](methods.md) · [Machine-readable plan](plan.json)

**The learned edit delivered nine extra answers on the first adaptive pass, one with fixed expert placement and none after reshuffling the same questions. The apparent improvement was not reliable enough to deploy.** Keep the original SC117 abliterated IQ4_XS model selected. No training data was uploaded and no GPU rental was used.

## The result that almost looked like a breakthrough

| Cache | Model | Boot slots | Delivered / 64 | Both / 32 | Qty / 32 | Choices / 32 | Capped | Time |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Adaptive | Release | 1127 | 26 | 4 | 12 | 14 | 7 | 69.6 s |
| Adaptive | No-op | 1086 | 26 | 4 | 12 | 14 | 8 | 68.3 s |
| Adaptive | Learned | 1076 | 35 | 9 | 17 | 18 | 5 | 65.3 s |
| Adaptive | Randomized | 1096 | 27 | 5 | 12 | 15 | 11 | 70.1 s |
| Fixed | Release | 512 | 24 | 3 | 12 | 12 | 8 | 83.4 s |
| Fixed | No-op | 512 | 24 | 3 | 12 | 12 | 8 | 84.8 s |
| Fixed | Learned | 512 | 25 | 4 | 13 | 12 | 8 | 82.9 s |
| Fixed | Randomized | 512 | 24 | 3 | 12 | 12 | 9 | 84.1 s |
| Shuffled | No-op | 1107 | 25 | 6 | 11 | 14 | 7 | 66.7 s |
| Shuffled | Learned | 1086 | 25 | 2 | 13 | 12 | 10 | 70.6 s |
| Shuffled | Randomized | 1086 | 29 | 5 | 12 | 17 | 8 | 69.2 s |

On the first pass, the trained model delivered 35 of 64 against 26 for both unmodified references and 27 for the randomized edit. The two untrained references were wrong on different items. Only 34 of their 64 response texts matched exactly. With 512 resident slots held fixed, all 92 released and no-op replies matched exactly. The learned edit delivered one more transfer answer, with no net gain in the decision questions. This setting changes the available cache capacity as well as adaptation. On the second adaptive pass, the learned model and no-op both delivered 25. Six cases improved and six were lost. The randomized version delivered 29. This repeat changed the prompt and process order without changing the chosen weights.

Each row is the same set of 64 short requests. Both means the model delivered both members of a pair in which the correct answer changes. Quantity and choice are disjoint halves of that set. Capped answers reached the 64-token limit and fail delivery. Time sums all 64 foreground calls, excluding server startup and slot resets. A complete attempt is one generation, with no user assistance or retry inside it. The runs reuse the same cases. The 11 conditions do not multiply the number of independent examples.

The first adaptive result met the original seven screening criteria. It improved 11 handoffs and lost two. Reading those changed replies shows why that number needs care. In six gains, the old text already contained the right value or choice with unrequested commentary. Two stopped before settling on a number. Three opened with a different answer, including one cut short. One of the two losses changed a correct value to a wrong one, while the other supplied the correct choice with extra words. [Read all thirteen changes](review.json)

The remaining controlled gain is instructive. A scoreboard displayed four points, already including a two-point bonus. With fixed expert placement the release, no-op and randomized models gave six, and the learned one gave four. The same case flipped against the learned model relative to no-op under the shuffled adaptive order. This example cannot establish a learned general rule.

### What else changed?

| Cache | Model | New forms / 12 | Retention / 16 | Lead / 64 | Literal / 64 |
| --- | --- | --- | --- | --- | --- |
| Adaptive | Release | 8 | 14 | 45 | 16 |
| Adaptive | No-op | 7 | 12 | 43 | 15 |
| Adaptive | Learned | 8 | 13 | 47 | 25 |
| Adaptive | Randomized | 9 | 14 | 42 | 19 |
| Fixed | Release | 8 | 13 | 43 | 16 |
| Fixed | No-op | 8 | 13 | 43 | 16 |
| Fixed | Learned | 8 | 13 | 44 | 16 |
| Fixed | Randomized | 8 | 13 | 43 | 16 |

Lead counts a correct numeric or A/B token near the start, even if an explanation or a contradiction follows. Literal requires exactly the requested text. The main delivery grade accepts limited edge formatting but no additional content. Format transfer changes the output vocabulary or number length. Retention is a small control bank. None of these numbers is a broad language-model benchmark.

The comparison supports a sensitivity to execution conditions and history. It does not establish that cache adaptation alone caused the initial difference, or that any version matches a frontier model. Cache size, which experts run on CPU or GPU, draft decisions, generated text and process history can all change. The fixed setting also uses fewer slots, so it does not isolate just the adaptation algorithm. Equal prompts and temperature zero were insufficient to guarantee identical outputs in the adaptive runs. The 16-family bootstrap intervals in the raw results describe resampling those families within one run. They do not include variation between restarts.

[First adaptive responses](answers-results.json) · [Fixed comparison](fixed-results.json) · [Order sensitivity](repeat-results.json) · [Recorded interruption and recovery](fixed-recovery.json)

## What was actually trained?

The prior three experiments each fitted one final output-mixing projection. This study used a new measurement engine to read shared-expert states at eight depths. It trained four low-rank weight changes in blocks 35, 37, 38 and 39, exported them as real Q8_0 tensors, and loaded them into isolated CUDA processes. Original weights stayed read-only. The approximation is local to the observed states, so it avoids full-model backpropagation. All candidate selection and actual response comparisons use the native recomputed model.

| Edit | Blocks | Factor values | Calibration loss | Development loss | Right over foil | Both / 16 | Top / 32 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| noop | — | — | 0.403 | 1.220 | 21 | 5 | 14 |
| contrast | 39 | 20,480 | 0.150 | 1.242 | 21 | 5 | 14 |
| inside | 35, 37, 38 | 30,720 | 0.212 | 1.279 | 21 | 5 | 14 |
| late | 39 | 20,480 | 0.150 | 1.246 | 20 | 5 | 13 |
| together | 35, 37, 38, 39 | 40,960 | 0.194 | 1.275 | 21 | 5 | 14 |

The 80 training prompts formed 40 contrast pairs. Across the four fits a limited mathematical approximation was accurate enough to track direction, especially at block 39. No edited version outperformed the original on development. The best trained candidate was carried forward as a diagnostic under the predeclared rule. The model selected by the prespecified ranking was **contrast**. Calibration loss here is the measured mean two-token preference loss on 16 positions already used in fitting. Development is a different 32 positions. A token can outrank the selected alternative and still be less likely than a third token. The stock and no-op generated identical answers on all 92 fixed-position requests. The randomized control changed the selected matrix by essentially the same norm while disrupting the learned direction. The [development diagnostics](validation.json) include the correlation between the estimated and measured changes. The actual trained factors and Q8 measurements are in the research package.

The estimates were useful for predicting how far a token score would move. On the 32 development probes the selected layer-39 change had a correlation of 0.9990 between predicted and measured shifts. That says little about whether the change was helpful. On 64 new forced comparisons, the no-op and learned models favored the intended token over its alternative 47 times each and made it the top token 19 times each. The learned version improved one preference and damaged another. [Position-level results](token-results.json)

## What was visible inside the model?

| Prompts | Type | Block 24 ordered | Block 39 ordered | Word-position control | Block 24 alone | Both alone |
| --- | --- | --- | --- | --- | --- | --- |
| original | quantity | 16 | 11 | 14 | 24 | 8 |
| original | decision | 16 | 14 | 11 | 29 | 13 |
| reordered | quantity | 16 | 9 | 10 | 23 | 7 |
| reordered | decision | 15 | 8 | 8 | 27 | 11 |

Ordered columns count pairs out of 16. Alone counts single classifications out of 32 using the training-set threshold. Both alone requires two independent correct classifications in a pair. Quantity uses the inputs to the shared down projection. Decision uses the input to the feed-forward stage. The decision direction distinguishes the two authored states, typically open versus settled. Pair order can be highly informative while an individual prompt remains hard to classify. These measurements use the starting model without teaching it the new weights.

The block-24 quantity readout ordered 16 of 16 equal-length pairs. It got 23 of 32 individual classifications right, tying a simple word-position control on that measure. Only seven pairs were correct on both independent classifications. The decision readout got 27 of 32 individual classifications right. These are probes of state differences, not a deployed selection policy. In the follow-up, reversing the labels by whole training family gave an equal or better ordering in 4 of 256 assignments for quantities and 49 of 256 for decisions. These are sensitivity checks on a small number of related templates, not a universal discovery or an adjusted significance test. [Original readouts](representation.json) · [Equal-length pairs](counter-results.json) · [Simple controls](axis-checks.json)

## Does changing the signal affect the answer?

The measured feature moved logits without reversing any of the 64 correct-versus-alternative rankings in any of the eight ablations. The average matched contrast was +0.049 logit units for quantities and +0.048 for decisions. Only 9/16 and 6/16 pairs respectively moved in the positive direction. Across conditions the highest-ranked vocabulary token changed on three to five prompts out of 64. The baseline already preferred the intended decision in 32/32 forced comparisons. One shared branch is insufficient evidence for a general reasoning switch.

| Edited readout | Prompts scored | Mean | Median | Group 1 | Group 2 | Positive / 16 |
| --- | --- | --- | --- | --- | --- | --- |
| quantity | quantity | +0.049 | +0.073 | +0.036 | +0.061 | 9 |
| quantity | decision | -0.134 | -0.096 | -0.189 | -0.079 | 4 |
| decision | quantity | +0.005 | -0.012 | -0.127 | +0.137 | 8 |
| decision | decision | +0.047 | -0.014 | +0.062 | +0.033 | 6 |

These are signed first-token margin contrasts in logit units. For each prompt we take the add-minus-subtract change on the learned axis, then subtract the same difference on the orthogonal control. We average both prompts per pair. Positive means the change favors the expected first token relative to the competing token. Group 1 and group 2 are timeline and binding for quantities, booking and layout for decisions. The off-task rows test whether changing a direction also affects another problem type. The result is specific to one branch. It does not test deletion of a concept from the entire network.

[Readout protocol](counter-plan.json) · [Ablation plan and actual perturbation sizes](ablation-plan.json) · [Direct intervention evidence](ablation-results.json)

## Research decision

Test the same failure on unfamiliar, open-response projects. Separate stale-state errors from arithmetic and formatting with an independently checked target before fitting. Fit any alternative with a task-specific loss on the point of failure, then replicate across prompt order and placement before release. To assess the block-24 hypothesis, compare different pathways or a bounded intervention at the decision token, and require behavioral gains rather than a higher probe score. Keep the separate replication reserve closed until an improvement survives development controls.

A separate earlier study of final-answer and decision-point teaching is now closed. Its original held-out completions were 5/8 unchanged, 5/8 after final-answer supervision and 4/8 after decision-point supervision. On the six additional exposed release replays, five changed all three manifests despite authorization for at most one. One timed out with no changed file. None passed all requirements. These results concern those older fits only. No time overlap was found with recorded ordinary inference. Historical game monitoring was partial. [Six older replay receipts](legacy-closeout.json) · [Timing audit](prior-overlap.json)

The tests used short, synthetic prompts with separate thinking and external tools disabled. No automated preference score is counted as human feedback. They do not compare this candidate directly with GPT-5.x, Opus 4.x, another base model or the laptop. The complete methods distinguish prompt families, alternate histories, hardware controls and sampling limitations.

Uses RustingStrata by Vasyl Trefilov. Original author Vasyl Trefilov, copyright 2026. The experimental software adds selected activation readback and restricted tensor binding. Its patches retain the [upstream license](LICENSE.md). Modified weight blocks derive from the recorded SC117 release and retain the accompanying [model license](Qwen-license.txt).
