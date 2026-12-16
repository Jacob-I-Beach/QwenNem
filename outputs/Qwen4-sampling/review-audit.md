# What the outside review changes

December 16, 2026 · Decision record for the sampling study

**Keep R5 paused.** The audit identifies testable explanations for the disappointing application result. It does not prove that training depth, curriculum or an execution loop is the single limiting factor. Our first spending decision is whether the failure persists under an appropriate inference setup.

## 1. Confirm the numerical bottleneck before a rental

We reread both GGUF tensor directories. All 912 entries matched the existing atlas by numeric storage type, shape, byte offset and span. The figures below describe stored weight matrices, not the precision of activations, accumulation or recurrent state during execution. [Header cross-check and calculations](tensor-check.json)

| Main model group | Actual stored representation |
|---|---|
| 40 router matrices and 40 shared-expert input gates | F32 |
| 120 shared-expert gate, up and down projections | Q8_0 |
| 40 query, key, value and output projections in the 10 full-attention blocks | Q8_0 |
| 30 recurrent output projections and 30 beta/alpha projections | Q8_0 |
| 30 fused recurrent input matrices | Q5_K |
| 40 routed expert banks each for gate and up | IQ4_XS |
| 40 routed expert down-projection banks | Q4_K |

A blanket instruction to promote the backbone to Q6 or Q8 would duplicate much of the existing setup. The 30 fused recurrent matrices are a cleaner hypothesis. They contain 754,974,720 elements and occupy 495 MiB in Q5_K. Replacing just these matrices with a properly produced Q6_K or Q8_0 version would add **95.625 or 270 MiB** of encoded weights. These estimates use the [GGML storage layouts](https://github.com/ggml-org/llama.cpp/blob/master/ggml/src/ggml-common.h). Actual resident memory, new kernel cost and expert eviction pressure require measurement.

The earlier matched stock audit flagged none of the 30 as modified. Verify the upstream revision, tensor orientation and numerical scale before using a higher-precision donor. Re-encoding the existing Q5 bytes cannot recover lost information. Verify a no-op loader first. A staged comparison should include previous successes, hard failures and matched variants, with precise control of the sampler and expert placement. A comparison of edited IQ4 against unmodified BF16 changes two things at once. A change of runtime, prompt template or budget adds more confounds.

## 2. Separate depth from data quality

The block 35 intervention showed that the instruction had influenced later positions by then. It did not locate a maximum depth at which the model could learn. The deeper R4 candidate gained just one primary subject over the narrower control. Their parameter counts changed along with depth. A useful future comparison could apply the same targets at separated depths, then distribute a comparable parameter budget across the network. Measure deployed behavior after export. Keep gates fixed initially and treat unfreezing as its own intervention.

Before paying for a larger fit, measure memory, throughput and optimizer state on the exact trainable lineage. Count the training and verification tokens, then estimate cost. The outside review's proposed dollar ranges and 2,000–5,000 trajectories are planning hypotheses. No rental or training was authorized by the review itself.

## 3. Teach the first wrong decision where it actually occurred

Use verified multi-turn corrections with the same observation the student had. Pair a complete observation with a nearly identical incomplete one. Keep an early answer correct unless later evidence overrides it. For a revision, label value, authority identifier and effective date together. Include controls in which the new item is a proposal. Vary whether the item appears early or late in a long document.

Cross tool names, descriptions, parameter order, menu positions and results. A position gap on a fixed exam establishes sensitivity and does not establish the cause of that sensitivity. Do not spend the next fit on variants of a single skeleton. Hold out whole unrelated projects and executable checks. Treat human choices, AI feedback and program results separately.

## 4. Keep verification distinct from redundant work

A duplicate-call mechanism is useful only after checking the operation's scope. A read of the same file after a user update or a write must be allowed. Cache identity needs the resource version, relevant context, arguments and tool identity. A stale receipt cannot establish a current fact. Give credit for checked completion. Penalize unnecessary repetition only between equally adequate results. Never turn an unconfirmed write or draft into an executed operation.

Prefer executable rejection sampling before attempting GRPO. Check that positive and negative outcomes exist in the same group. The full retry gains were retrospective, so charge every sampled candidate, verifier and intervention in live trials. Isolate the pending-message check, saved-function checker and reasoning/action separation before trying another large bundle. The earlier general routing screen tested eight versus twelve selected experts on fresh work. It does not rule out every other allocation.

## 5. Increase independent coverage economically

The [exact paired power calculation](tensor-check.json) uses independent project pairs, the two-sided exact sign test at 5%, and a hypothetical 25% disagreement rate. Power depends on that rate. These figures are illustrations, not expected treatment effects.

| Independent projects | Detect 5 percentage points | Detect 10 percentage points |
|---|---:|---:|
| 64 | 8.1% | 27.8% |
| 256 | 31.7% | 88.3% |
| 512 | 58.9% | 99.5% |
| 800 | 79.2% | >99.9% |

A frozen bank of at least 256 independently grouped tasks is a sensible first target for larger gains. Extra seeds measure run variability. They do not multiply independent subject count. Start with fast executable checks, a deliberately smaller real Desktop slice and a separate blind human panel on genuinely competing results. Collect enough labels to measure agreement on the target population before using them for preference training. No new preferences were collected here.

All of these recommendations remain conditional on the observed baseline. The immediate goal is to maximize correct, supported work per minute on the current desktop.
