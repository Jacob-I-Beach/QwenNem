# What should cross the boundary between two decisions?

Teleonomic · Asterwick · Research guide · 31 December 2026

**Use explicit records for facts and permissions. Investigate learned channels where exact records lose something a recipient actually needs.** The practical question is whether the next decision changes correctly under a revision, with less cost or better accuracy than a short message and access to the source.

This guide reviews primary research reports and their stated limitations. Links point to the versions reviewed. Several recent results are preprints. Effect sizes below belong to those papers' experiments. Our [CPU pilots](README.md) test selected mechanisms on synthetic data. We made no change to either installed language model.

## Four different mechanisms

1. **Working inside one model.** Feed a previous representation back in, mix embeddings or run a shared block again. A generated text trace and the amount of computation are different observables. Hiding a trace says nothing about whether the model used tokens.
2. **Transmitting information.** One model receives an observation unavailable to its partner. The receiver can read text, a formal record, learned symbols or aligned vectors. The new information must be useful for the task.
3. **Reusing an execution state.** Copy exactly matching recurrent, attention and auxiliary state to resume a specific task under its verified owner. This can save prompt processing. It does not translate meaning between models.
4. **Operating an application.** A host owns current files, user authority, external effects and verification. A model can propose a change. An opaque vector cannot grant approval, assert a file write, supersede a user instruction or confer another session's access.

## 1 · Computation inside a model

| Primary evidence | What it motivates | Discriminating comparison |
|---|---|---|
| [Pause tokens](https://arxiv.org/abs/2310.02226v3) | Learned delay can be useful even with no task-specific text in the delay positions. Training matters. | Hold extra compute fixed. Repeat a constant input, then compare feedback carrying information. |
| [Coconut](https://arxiv.org/abs/2412.06769v4) | Feeding a hidden representation back as the next embedding helped some search-heavy logical problems. | Compare a true prior state, a same-position constant and a donor state with an opposite answer. Score retrieval separately. |
| [Soft Thinking](https://arxiv.org/abs/2505.15778v1) | A probability-weighted token mixture can replace a discrete intermediate input on some existing models without a fit. | Require a one-hot identity test, entropy-matched sampling, a plain retry and the same elapsed allowance. Include wrong extra claims and tool calls. |
| [CODI](https://arxiv.org/abs/2502.21074v3) | Matched hidden targets can compress explicit procedures through self-distillation. Its GPT-2-scale GSM8K result is bounded by task and architecture. | Match training tokens and labels. Compare answers alone, verified intermediate states, compact demonstrations and aligned interior activations. |
| [Recurrent depth and Huginn](https://arxiv.org/abs/2502.05171v2) | A purpose-trained model can trade repeated block evaluations for additional internal computation. | Use a compatible recurrent checkpoint as a reference. Repeating arbitrary layers of the deployed Qwen would change the computation and requires its own validation. |
| [Decoding the depth-recurrent transformer](https://arxiv.org/abs/2507.02199v2) | More iterations brought limited gains relative to written reasoning in that analysis. Decoding a state depends on layer and probe. | Measure final answers, steps, feature readout and instruction adherence separately. |
| [Loop, Think, & Generalize](https://arxiv.org/abs/2604.07822v2) | More recurrence can enable deeper compositions and can also degrade settled predictions. | Measure an accuracy curve at several budgets, retaining correct answers lost at later steps. Test a stopping rule prospectively. |
| [Recurrence across lengths](https://arxiv.org/abs/2611.29171v1) | Transfer depends on reuse of the computation across sequence lengths. Additional depth has limits. | Use mixed lengths, unseen operation sets, changes of representation, and the worst seed as well as the mean. |
| [Algorithmic length generalization](https://arxiv.org/abs/2310.16028v1) | Inductive bias and task representation affect whether training behavior extends to larger inputs. | Change instruction names and order. Include a second family before inferring a general rule from our four-position task. |

### What could make a positive result misleading?

An answer decoded before the latent steps begin can still be present afterward. Replacing states and removing them test different properties. A 21-configuration audit found both placeholder-like and content-dependent behavior across tasks. [Causal taxonomy](https://arxiv.org/abs/2610.21182v1)

A December study of quantized latent steps retained much of the measured accuracy even when each position effectively used a single code. This suggests a cheap control. Compare the actual states with a position-indexed constant learned on the training split. A tie supports testing reusable computation or training effects before storing per-example latent messages. [Continuity intervention](https://arxiv.org/abs/2612.26220v1)

On the 4060, a soft input must account for token-dependent lookup tables, recurrent state, position, cache identity and quantized embedding scale. **First stop condition** — if a one-hot distribution fails to reproduce the native embedding route at a controlled token, isolate that mismatch before running the soft condition. Preserve exact identifiers and plain decoded calls at any external boundary. No production engine flag enables this experiment.

## 2 · Communication between systems

| Primary evidence | Interpretation for Asterwick |
|---|---|
| [Symbol games](https://arxiv.org/abs/1705.11192v2) | A sender and receiver can develop an effective sequence of symbols. Require new combinations and a new receiver before calling that a portable language. |
| [Overfitting in Lewis games](https://arxiv.org/abs/2209.15342v2) | Partners can fit each other's behavior too closely. Report pair success, swaps and inference on unseen records separately. |
| [Relative representations](https://arxiv.org/abs/2209.15430v2) | Coordinates relative to common anchors offer another way to connect models. Compare public anchors to direct projections and a canonical factual representation. |
| [Cache-to-Cache](https://arxiv.org/abs/2510.03215v2) | Learned projection and layer selection gave reported improvements over text in the authors' setup. The paper reports an average 2.5× latency speedup. Charge alignment, movement, memory and restore in our own configuration. |
| [Interlat](https://arxiv.org/abs/2511.09149v6) | Continuous hidden outputs and learned compression offer a route across heterogeneous models. Compare with a short, task-aware textual summary given equal evidence. |
| [LatentMAS](https://arxiv.org/abs/2511.20639v4) | Reusing internal state across roles can reduce generated output. Compare against one model given the total budget and an ordinary second pass with identical access. |
| [Vision Wormhole](https://arxiv.org/abs/2602.15382v5) | A visual input interface can carry an adapted message across frozen vision-language systems. Asterwick's existing projector alone does not establish compatibility. Test only on synthetic scenes and guard visual fidelity. |
| [Dense latent transfer](https://arxiv.org/abs/2606.13594v3) | Evidence visible only to a sender is harder to preserve under pruning. Test private and shared observations separately. A synthetic private fact here is visible to just one component within the same authorized task. |
| [Causal communication audit](https://arxiv.org/abs/2607.26773v1) | Measure sensitivity to receiving anything, to the right content and to unique help from a second model. These effects can have different signs. |
| [LatentCommBench](https://arxiv.org/abs/2612.03355v2) | Across seven tested methods the paper found no average win over its simple baselines in either evaluation setting. Its strongest learned interface trailed text by 11.81 points and sent roughly 12,700 times the payload in that comparison. |
| [Hidden-state structure](https://arxiv.org/abs/2612.49102v1) | Whether a feature appears private can depend on the threshold used to define it. Validate with a known synthetic causal variable, alternative thresholds and an intervention. |

These results can coexist. A fixed pair trained together, independent architectures, a sender with unique evidence and two agents sharing the same passage pose four different problems. A paper measuring generated token count can find a saving even when movement of internal arrays dominates bytes. Compare the best single model, short text, source pointers, typed state and learned messages on the same machine.

## 3 · The agent and the engine change the economics

- Step supervision has a precedent in mathematics. Test whether the next verified operation can serve as a label in a real project. Keep teacher suggestions, actual effects, approvals and human preferences distinct. [Process supervision](https://arxiv.org/abs/2305.20050v1)
- A workflow with a known future request can prioritize the state that will be needed next. Studio must also handle a user changing direction. Test an alternating static sequence and a changed destination separately. [KVFlow](https://arxiv.org/abs/2507.07400v1)
- Conservative predictions about likely reuse motivate a queue that can still yield immediately to human input. Replay a wrong prediction and charge displaced work, including any lost opportunity to restore another session. [PBKV](https://arxiv.org/abs/2605.06472v1)

**Implementation leads reviewed for feasibility.** The [Coconut reference code](https://github.com/facebookresearch/coconut), [Huginn checkpoint](https://huggingface.co/tomg-group-umd/huginn-0125) and [EGG communication toolkit](https://github.com/facebookresearch/EGG) provide starting points. No third-party code or weights from these leads were installed or executed. Pin revisions, check the selected license and isolate custom code before any run.

## 4 · The test that would change the architecture

Freeze new, unrelated tasks in document reconciliation, code maintenance, visual state and ordinary scheduling. Each has a revised and an unrevised version, a missing-evidence case, and a complete case. Expose just the authorized source to a sender. Give a receiver the question and a competing record. Repeat with the source available to both. Withhold the answer from every model. Keep all variants in one split.

1. Compare single agent with complete evidence, no message, short text, natural-language summary plus source pointer, typed state, discrete learned code, continuous message and typed state plus an optional learned hint. Include native and swapped partners. Use fixed tasks, access, deployment precision and total wall budget.
2. Remove the message, substitute the receiver's own prior state, replace it with another valid record, scramble it within a batch, and change one controlling fact. Predict the correct change before evaluation. Test an unrelated fact that must leave the decision unchanged.
3. Measure the verified answer and action, controlling source, all fields correct together, unintended changes, latency through the last acknowledgement, bytes, model switches, device peak, lowest free host memory and cost to train a new interface. Count abstentions and manual rescues. Treat seeds, labels within a record and partner directions as dependent observations.
4. Reject any representation that changes authority, crosses an owner boundary or loses rollback. At equal safety require a useful gain over the strongest simple control on independently authored projects. A model that recovers a fact but gives the wrong instruction still fails.

The [pilot protocol](protocol.md) and [follow-up](followup.md) are narrower. Their results are reasons to run these comparisons, without a claim about model-level intelligence.
