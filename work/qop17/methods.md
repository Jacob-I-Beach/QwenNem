# Experiment design and limitations

December 14, 2026 · Desktop RTX 4060 8 GB · [Measured results](report.md) · [Interactive explorer](../../outputs/Qwen4-activation-stability/explorer.html)

## One token, two versions of a problem

Suppose that a record says a passenger count was taken before a stop. A companion prompt swaps the two events so the same count was taken afterward. The right answer changes. We call the companion the donor, and the model answering the original the recipient. The model does not see an answer key or the other prompt. The test apparatus temporarily moves a measured internal value from one run to another.

This is a diagnostic with privileged access to a related prompt. A real user usually provides only one version. For tasks with ambiguous phrasing, a simple mechanical grade can miss useful information. All prompts and target labels are included for inspection.

1. Use the released model's template with separate thinking disabled, greedy selection, a single text slot, Q8 KV, 135,168 positions, eight CPU workers and a 2,048-token input chunk. The measurement runs disable multi-token prediction (MTP) and hold 980 expert slots fixed.
2. Process up to the chosen token. Save the recurrent, convolution, attention position, n-gram and other runtime state that the pinned backend restores. Rewind to that exact state before each alternative continuation. Earlier text and the recipient's stored history are never replaced with donor history.
3. Measure one token using the ordinary recorded graph. Repeat using direct execution and read back selected tensors. Later trials perform an interchange during that token only. Where specified, one fixed additional token is consumed before scoring. This asks whether the effect persists through the following step.
4. Save the first two specified token scores, top vocabulary IDs and a 64-bit fingerprint over the complete output logit vector. Check observations and self-copies against the baseline and both unmodified endpoints. At block 39 the last-token full-state copy must reproduce the donor fingerprint. An earlier intervention can be overwritten by the next step, so the donor identity test is deliberately limited to a last-token swap.
5. Repeat in both directions. The two answers are opposite alternatives. For quantities they begin with distinct digits, for decisions distinct labels. A first-token preference between two alternatives is separate from the actual first word a free-running model would generate.

## Measurements and controls

**Absolute score.** A margin is the logit of the supplied correct first token minus that of the other specified token. A positive margin favors the intended answer. A top-token hit is stricter because that token must also outrank every other token, including a formatting marker.

**Interchange effect.** Subtract the margin after the swap from its unmodified value. Larger positive shifts mean movement toward the competing answer, in logit units. This is not a probability or an accuracy improvement. Both pair members contribute equally. When the donor itself gives a wrong answer, moving toward it can make a wrong recipient right. The explorer reports direction separately for that reason. The secondary donor slope compares each score change with the difference that an exact replacement of the last state would produce, including when the donor is wrong.

**Full state.** The research implementation copies four 2,048-element residual streams, the combined feed-forward output awaiting the next fused write and the four injection values. This recreates the donor's effective residual at that boundary. The copies do not include a different prompt's KV or recurrent history.

**Local paths.** The sequence mixer, feed-forward input, shared-expert result plus its gate, and full feed-forward result plus injection values are separate interventions. The input copy is requantized through the existing native path. Effects can interact. They cannot be added together as a percentage decomposition. The block numbers are zero-based.

**Learned directions.** Directions were reconstructed exclusively from the prior 80 training prompts and their pair structure. Each was fitted by regularized least squares to normalized paired differences. For the shared path, transfer the input coordinate difference along the learned unit direction multiplied by its down projection. For the feed-forward input, transfer the coordinate difference before the feed-forward transformations. The injection uses raw feature differences, while the standalone classifier uses normalized features and a fixed training center. Reverse-sign perturbations and equally long perpendicular shifts provide controls. These tests touch one path, so even a null result cannot prove the absence of the underlying information elsewhere in the model.

**Pair versus single.** The quantity probe estimates whether a change should be applied. The decision probe scores the second authored state, usually sufficient evidence or authorization. Ordering two known alternatives, thresholding one prompt and changing the model's behavior are three different tests.

## Samples and order of research

| Stage | Material | Purpose |
|---|---|---|
| Earlier | 64 prompts in 32 pairs | Repeat the previous layer study on a new instrument. These prompts were already exposed. |
| New | 48 prompts in 24 new pairs | Four topic templates covering passenger counts, credited amounts, entrance choices and revision validity. |
| Timing and format | The same 24 prompts from 12 preselected new pairs | Compare one token earlier and a two-asterisk prefix. The marker is a single token in this tokenizer. |
| Late blocks | All 48 new prompts | Resolve the interval where the earlier quantity effect rose. The prediction for block 35 was recorded before reviewing the new sweep outcomes. This is a follow-up on the same prompts. |
| Propagation | 12 of the quantity prompts | Replay the original intervention, force the same marker and examine the following prediction. Processing the prefix in another batch changes the unmodified scores too. |
| Response labels | 60 prompts in 12 new state pairs rendered in multiple ways | A/B versus 1/2 in both subjects and direct numerical values for the quantity examples. This was designed after seeing block 38. |

The direct comparison around a later block transfers the previous state alone, the mixer alone, both from the donor, or the previous state with the recipient mixer held constant. Recombining the donor inputs must recreate the later direct swap. The logged increase from block k−1 to k measures the added effect of changing the boundary. It is not a unique attribution of the whole decision to k. The jump in a raw score also depends on the scale and certainty of the alternatives.

The first instrument was built from the verified local upstream archive. The finer instrument was built while the earlier activation work continued. Both used CPU resources during that overlap. Activation runtimes are therefore excluded from performance conclusions. All timed serving comparisons began after compilation had finished.

[Activation plan](../../outputs/Qwen4-activation-stability/activation-plan.json) · [Late-block plan](../../outputs/Qwen4-activation-stability/late-plan.json) · [Marker test](../../outputs/Qwen4-activation-stability/propagation-plan.json) · [Label plan](../../outputs/Qwen4-activation-stability/label-plan.json)

## Serving stability

The independent serving experiment used a fresh authenticated localhost process per condition. Every process began with its own empty learned profile apart from the deliberate preloads. All used identical model files, the same 1,600 MiB expert budget and 963 initial expert slots with the draft head loaded. A runtime switch determines whether the server actually uses drafting. The experimental interception is absent from the installed server. The difference from 980 in the one-token activation jobs is expected because those did not load the draft head.

Each process first received a primer and either two numerical prompts or two story prompts. The 24 scored targets followed in identical order. Eight targets were selected from prior answer changes, eight from other prior test prompts and eight from the current activation panel. The sample is intentionally sensitive to variation. Generation used temperature zero, a fixed seed, a 64-token cap and no separate reasoning or tools. Before every request, including each primer, the prompt slot was erased. The usage ledger must show zero prefix reuse.

We saved a membership bitset and placement fingerprint before processing, after reading and after generating. The bitset identifies resident experts across the main and loaded draft layers. A set gap counts identities present in one equal-size set and absent from the other. It does not count how many times memory was copied. Slot hashes also account for slot assignment. No actual prior user data or personal expert-cache profiles entered the study.

The 12 initial processes cross fixed or adaptive placement, drafting enabled or disabled, and three histories. R is an exact repeat of N. The numerical and narrative primers differ in both prompts and generated text. This measures dependence on prior work jointly. It does not prove that the subject matter alone causes the effect or that the previous words have leaked into the prompt.

In four further processes, the native profile loader received only a synthetic binary membership vector derived from the placement immediately before the first scored request in the numerical or narrative adaptive run with MTP. Target question contents and results were excluded from that choice of expert set. Loading uses the adaptive interface because the built-in fixed mode skips profiles. The research launcher disables both input-time swaps and decoding-time updates, then checks that the requested membership and within-run placement really stayed fixed. The new slot ordering need not match the original adaptive process. Neither expert routing width nor weights were changed.

A follow-up used 16 new tasks under four policies and two opposite orders. All had the same short primer and no extra warm-up. The numerical and narrative memberships came from the preceding study. Delivery requires an answer that finishes naturally and matches its requested form, with narrow normalization or exact parsed JSON. Failure from excess text and wrong substance are different. The explorer shows the actual outputs. The timing sums target request wall time, including model reading, generation and our logging. It excludes startup, priming, resetting the prompt slot and user reading time. Small timing differences are exploratory.

[Serving design](../../outputs/Qwen4-activation-stability/stability-plan.json) · [Preloading design](../../outputs/Qwen4-activation-stability/warm-plan.json) · [Fresh workload](../../outputs/Qwen4-activation-stability/mixed-plan.json)

## Boundaries

These are within-desktop, model-specific diagnostics. They do not evaluate the complete Desktop agent, 128K synthesis, the laptop, rented training or another model family. No result here implies general frontier parity. No fine-tuning, new expert routing width, driver change or production profile change was made. The prior research reserve stayed separate.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. The research patches add single-token readback, activation interchange, placement telemetry and experimental drafting controls. See the [upstream license](../../outputs/Qwen4-activation-stability/LICENSE.md).
