# How the local shared-expert study works

## What changed

Qwen4-35B-A3B is the baseline already installed on this machine. The local language weights are the two SC117 abliterated UD-IQ4_XS GGUF shards. Their [recorded identity](../../outputs/Qwen4-shared-transfer/checkpoint.json) was checked in the preceding local study. The candidate matrices are Q8_0 blocks inside this mixed-precision model. For the four fitted versions, every changed matrix is a 2,048 by 512 shared feed-forward down projection from a late block. The full model remains intact. Each experiment points a separate inference process at a read-only overlay. Nothing is merged into the daily files.

The research software is a modification of RustingStrata 1.8.0. The first patch adds readback at eight blocks, native token scoring and a same-layout overlay loader restricted to the four late matrices. The second patch uses the same clean upstream revision. It only admits a single shared down or up projection from block 24 for a different diagnostic. The two patches are alternatives. Base source, lockfile, build identity and significant modifications are recorded in [the late build](../../outputs/Qwen4-shared-transfer/reader-build.json) and [the block-24 build](../../outputs/Qwen4-shared-transfer/signal-build.json). CUDA remained stock.

## Cases and separation

The [primary plan](../../outputs/Qwen4-shared-transfer/plan.json) preceded collection. Each [training example](../../outputs/Qwen4-shared-transfer/learning.json) is a short synthetic request with a correct answer and an opposite-state alternative. Two prompts form a contrast by changing the active fact. One question might place a count before a change and its partner after the change. In the decision cases, the options also appear in reversed order on another version. The model receives the user message. Grading labels and alternatives are used by the measurement code after prediction. Choice options written in the request are naturally visible.

| Role | Prompts | What repeats |
|---|---:|---|
| Fitting | 80 | Eight quantity templates with three value settings and eight decision templates with two option orders. Each has two states. |
| Development | 32 | Four new templates of each type. Native validation selects the strongest edited candidate for diagnosis. |
| Transfer | 64 | Eight further templates of each type, with distinct subject matter or source framing. The decision procedure remains related. |
| Format check | 12 | Paired instructions using action words, yes/no and larger numbers. Some reuse related subject matter. |
| Retention | 16 | Small unrelated questions, including exact copying, Python, elementary science, timing, words and arithmetic. |
| Follow-up | 64 | New state-order and binding examples with the same vocabulary and token length within each pair. This set was authored after the first representation result. |

The split is by authored template family, not a random division of individual prompts. Variations of an example count as related. The labels were created with the project, not bought, drawn from a hidden answer bank or supplied by a human rater. The examples do not establish general transfer across entire academic subjects. No sealed future replication project was used.

## From a hidden state to an edited matrix

For one prompt let the margin be the logit of the intended first token minus the logit of the competing token. The implementation captures the deployed model's quantized inputs to the shared down projection, its output, the shared gate, four injection values, input to the feed-forward stage and router scores. It also captures the four residual streams at the terminal readout, their normalized values, the low-dimensional gate activation, gate logits, mixed vector and selected rows of the native vocabulary projection.

A small numerical model differentiates the local output margin through a smooth, value-anchored approximation to stream normalization, the output gate and the final mix. For a shared weight matrix W, the predicted first-order change has the form

    change in margin ≈ aᵀ ΔW b

Here b is the measured 512-element input and a is a 2,048-element sensitivity to a change in shared-expert output, including the shared gate and the stream injection factors. The late block is closest to the output. The earlier-block proposal carries the signal through the identity residual path while ignoring response from later attention, routing, gates and other transformations. Even the final-block fit approximates quantization with smooth functions. The true model determines all validation and transfer scores.

For 80 training positions the linearized loss can be fitted with an 80 by 80 matrix. Its entries are products of inner products between the corresponding input and output sensitivity vectors. The code solves a regularized logistic objective in this small space with L-BFGS, then factors the proposed change by singular value decomposition, clips its norm per layer and exports Q8 blocks. The selected last-block rank-eight representation has 20,480 factor entries. The optimization itself uses an example-space coefficient vector. Learning does not update 20,480 independent parameters via full-network backpropagation.

The paired treatments remove three common components of the within-pair average input before the fit. They penalize changes that favor one fixed option across two prompts whose right answers are opposite. The treatments also vary layer, rank and allowed scale. Their relative performance does not isolate any single cause. [Fit specification](../../outputs/Qwen4-shared-transfer/fits-plan.json) · [Numerical checks](../../outputs/Qwen4-shared-transfer/derivatives.json) · [Fit receipts](../../outputs/Qwen4-shared-transfer/fits.json)

For each Q8_0 block the exporter compares reusing its current scale with estimating a new half-precision scale, choosing the lower squared reconstruction error. At exactly zero change it returns the original bytes. Quantization can increase the algebraic rank of the realized difference. Rank describes the pre-quantization parameterization.

## Controls and observable outcomes

The four calibration prompts give equal recorded logits with activation collection on and off. The same-layout no-op loaded four original tensors and reproduced all 48 recorded calibration and validation outputs used during selection. The metric saved for each position includes the top 32 token alternatives and specified candidate tokens, with log normalization. Equality here concerns the recorded data and does not claim bytewise equality of every model activation or logit.

Selection used both members ranked correctly first, full-vocabulary top-token count second, then mean pair logistic loss. Only the learned candidates were eligible for this diagnostic comparison. The selected edit did not beat unchanged development performance. The [selection receipt](../../outputs/Qwen4-shared-transfer/pick.json) precedes transfer. A random sign per output row rotates the learned update. The norm is matched again after Q8 re-encoding. This control tests sensitivity to perturbing a comparable amount of weight. It does not control every qualitative feature of an update.

Generation used the text server at 135,168 positions, Q8 KV, eight workers, 2,048-token processing chunks and MTP 1. The trials use ordinary adaptive caching or the explicit 512-slot fixed control. They do not use parked conversations. Every task begins with an erased prompt slot. The server process and its expert placement persist between requests within an arm. Temperature is zero, separate thinking is off, the cap is 64 generated tokens and there are no tools. These are deliberately short tasks. First-token measurements use a different controlled path with 980 slots and MTP disabled.

A delivered answer must finish naturally and match the requested response after normalizing edge emphasis, quotes, case, punctuation and spacing. Additional explanation can fail this measure. Literal counts are also available. The leading-value check matches a numeric or A/B token at the start of a response after limited formatting cleanup. It can miss a correct late answer or overlook a later contradiction. It is not a full semantic grade. The [manual AI review](../../outputs/Qwen4-shared-transfer/review.json) describes changes between the no-op and the learned edit on the first adaptive run. No human votes are inferred.

The fixed-placement repeat was added after discrepancies between the two untrained references. An interrupted measurement write left a complete prefix of 64 scored answers and one primer in the temporary receipt. The save interruption was not a model answer failure. The failed start was preserved separately, the entire learned block was rerun in a fresh directory and all 64 replies matched byte for byte. The second adaptive order was added when the first large difference appeared. Both reuse exposed cases and are stability checks, not new exams. [Fixed plan](../../outputs/Qwen4-shared-transfer/fixed-plan.json) · [Recovery](../../outputs/Qwen4-shared-transfer/fixed-recovery.json) · [Shuffled plan](../../outputs/Qwen4-shared-transfer/repeat-plan.json)

## What the internal readouts measure

At each measured depth the readout is a simple regularized linear direction fitted to training pair differences. The question is whether the model represents a change of state in a similar direction on new prompts. For quantities the higher side requires applying a change. For decision examples it corresponds to the second authored state, typically a settled choice or sufficient evidence. This is not a general measure of truth, uncertainty, authorization or consciousness.

Pair ordering compares two nearly identical prompts directly. Independent classification uses a fixed threshold derived from the training center. The latter is closer to a user asking one question. Prompt length, word features, position-sensitive word features and 256 possible family-level sign assignments provide checks. The number of families and follow-up constructions is small. Correlated repetitions and examination of multiple layers preclude treating a single favorable count as definitive.

Block 24 was nominated in the representation plan before the first transfer read. Both follow-up tests met the [threshold for intervention](../../outputs/Qwen4-shared-transfer/counter-plan.json). For a unit direction v and a trained matrix W, the intervention uses

    W₋ = W − (Wv)vᵀ
    W₊ = W + (Wv)vᵀ

In exact arithmetic those set this matrix's response to v to zero and double it respectively. For the control, v on the right is replaced by an orthogonal unit vector u, preserving the output direction Wv. Control selection matches the size of the change and the local output perturbation energy on the training inputs before quantization. Actual values after export are recorded. Quantity interventions change the shared down matrix. Decision interventions change only the shared up matrix. These changes affect every token at this branch. Other pathways can carry the same information.

The primary comparison subtracts the control's add-versus-subtract margin difference from the corresponding learned-direction difference and averages both sides of a pair. Positive values mean the edited branch moved the intended first token in the predicted direction relative to that control. Interpret subgroups, unrelated tasks and actual ranking changes together. [Intervention plan](../../outputs/Qwen4-shared-transfer/ablation-plan.json) · [Measured results](../../outputs/Qwen4-shared-transfer/ablation-results.json)

Uses RustingStrata by Vasyl Trefilov. The [upstream license](../../outputs/Qwen4-shared-transfer/LICENSE.md) and copyright apply to the modified inference code.
