# Research reading guide for the 8 GB assistant

December 12, 2026 · [Decisions](report.md) · [Experiment design](experiments.md) · [Offline replay](replay.md)

This is a targeted scan of 40 papers plus model and runtime records. Each paper was checked at abstract level. Selected sections were also checked for the calibration formula and reasoning-route study. Several are recent preprints. These are leads for experiments, with no claim of independent replication or exhaustive coverage. The [structured reading list](sources.json) preserves full titles and the level of review.

## Primary records for this installation

- The [Qwen4-35B-A3B model card](https://huggingface.co/Qwen/Qwen4-35B-A3B#model-overview) identifies the base dimensions, 40 blocks, eight selected experts, one shared expert and a separate draft module. The [SC117 release](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF) and our [local atlas](../Qwen4-divergence-study/tensor-atlas.json) identify the actual edited quantization. Use those exact identities when reporting the student.
- The [SGLang issue with the 210-item results](https://github.com/sgl-project/sglang/issues/57122) and the [author's community account](https://www.reddit.com/r/Qwen_AI/comments/1yi1ic3/ran_qwen435ba3b_at_k16_active_experts_instead_of/) describe the same study. The comment on 24 and 32 experts is a separate informal report with a different setup. No results from these sources are counted as local measurements.
- Inspect [CUDA routing](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/cuda/mod.rs#L2318-L2324), [selection and rescaling](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/cuda/kernels.cu#L6200-L6256), [expert placement](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/expert_cache.rs#L206-L218) and [serving defaults](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/gpu_model.rs#L4484-L4492). The [usage guide](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/docs/USAGE.md) documents tail dropping, fixed placement, cached prompts, grammar and draft interactions.
- The [GPU Unlock workload table](https://github.com/Zagitta/gpu-unlock#benchmarks) supplies claims for other software. It offers no timing measurement for this checkpoint and loader. Keep the [original hardware plan](../Qwen4-backend-study/precision-and-throughput.md) and the [actual service clocks](../Qwen4-selective-live/stock-timing.json) as the baseline.

## Expert selection and calibration

| Paper | What the authors investigated | Local use and limitation |
|---|---|---|
| [Elastic MoE](https://arxiv.org/abs/2509.21892) | Widening a fixed-width MoE can harm quality. Training across widths can change the curve. | Keep plain expansion and width-aware training separate. Different model sizes. |
| [Watch Your Norms](https://arxiv.org/abs/2612.13386) | Renormalizing a smaller selected set changes contribution scale. Equation 4 uses selected mass relative to the trained selection. | This tests reduction. Increasing Qwen4 to 16 is an extrapolation. Include multilingual checks. |
| [Halving activated experts](https://arxiv.org/abs/2609.04575) | Activation count and normalization reference can differ. The preferred reference can depend on the evaluation. | Include a matched fixed scalar and the native denominator. Do not choose a policy from loss alone. |
| [Alloc-MoE](https://arxiv.org/abs/2604.08133) | Layer sensitivity and per-token routing can allocate a shared activation budget. | Compare the same number of expert calls with measured time. Most published acceleration concerns other models. |
| [Elbow-based routing](https://arxiv.org/abs/2608.04401) | Sorted gate probabilities can support a variable cutoff. | Compare with a shuffled cutoff at equal average work. Scores describe selection, not certainty of the final answer. |
| [Zero-expert self-distillation](https://arxiv.org/abs/2605.18643) | A post-trained MoE can learn to skip work using a teacher and zero-output experts. | A training project on other families. It does not imply that our untrained weights support arbitrary widths. |
| [Routes of Reasoning](https://arxiv.org/abs/2611.05919) | Routing signals can track broad reasoning behaviors. The paper tests interventions that reduce redundant output. | Use a read-only probe first. Compare to simpler indicators and test whether correct answers get spoiled. |
| [Repair of routing errors](https://arxiv.org/abs/2612.12529) | Matched-noise controls help distinguish genuine recovery from ordinary attenuation. Downstream routes mediate some damage. | Cross frozen-route and free-route interventions on the modified checkpoint, stratified by layer. |

## Moving weights, drafting and numerical reliability

| Paper | What the authors investigated | Local use and limitation |
|---|---|---|
| [CCAMoE](https://arxiv.org/abs/2611.28550) | Resident target experts can make cheap proposals and inform cache refresh. | Use the regular model for verification. Compare with our existing adaptive expert placements and an empty draft. |
| [SP-MoE](https://arxiv.org/abs/2510.10302) | Speculative verification can amplify bandwidth pressure. A planned transfer cutoff can reduce overfetching. | Measure useful prefetches, bytes and critical-path stalls. Distinguish speed from a higher cache hit count. |
| [Specter](https://arxiv.org/abs/2511.14102) | A smaller quantized draft can predict future expert demand ahead of verification. | First test whether the existing draft predicts routing well enough. Charge any additional weights against 8 GB. |
| [DFlash](https://arxiv.org/abs/2602.06036) | Block drafting can propose several tokens from target features. | Treat reported speedups as specific to their runtime. A compatible draft for our edited model, memory and acceptance must be measured. |
| [Speculative sampling](https://arxiv.org/abs/2302.01318) | A target verification and correction rule can preserve the target distribution within numerical limits. | Do not equate unverified draft tokens with target output. Check greedy and sampled serving separately. |
| [LayerSkip](https://arxiv.org/abs/2404.16710) | Joint training can make earlier layers useful draft generators. | Compare against the built-in draft head before training for early exit. Blindly dropping layers is a different intervention. |
| [MoEQuant](https://arxiv.org/abs/2505.03804) | Unequal exposure can leave some experts poorly calibrated for low-bit operation. | Profile calibration coverage per layer and include infrequent cases. Historical hit frequency is a distinct signal. |
| [Routing-consistent quantization](https://arxiv.org/abs/2606.05688) | Preserving expert rankings and score boundaries can complement weight reconstruction. | Measure both route preservation and successful work. Additional precision can evict useful experts. |
| [Vosti](https://arxiv.org/abs/2609.38981) | Cache and scheduling choices can affect reproducibility even under controlled sampling. | Capture placement and state in addition to a seed. This does not diagnose our particular divergent request. |

## Reasoning, supervision and judges

| Paper | What the authors investigated | Local use and limitation |
|---|---|---|
| [Commitment boundary](https://arxiv.org/abs/2606.13603) | Answer stability can emerge before the end of a generation. | Compare stable-right and stable-wrong answers. An independent test is still necessary. |
| [When Does Learning to Stop Help?](https://arxiv.org/abs/2606.30852) | Learned stopping and fixed budgets can trade places depending on task and the price of a probe. | Recalibrate on new families. Include the real cost of measuring stability and static controls. |
| [When to solve or verify](https://arxiv.org/abs/2504.01005) | Under fixed inference budgets, generating alternative solutions can beat expensive generative verification. | Compare one fresh attempt, one targeted correction and a verifiable CPU check. The paper studies generative verification. |
| [Recurrent depth](https://arxiv.org/abs/2502.05171) | A model trained to iterate a shared block can spend internal depth instead of expanding the written sequence. | Use a small separately trained control. Repeating arbitrary pretrained Qwen layers has no such guarantee. |
| [SCoRe](https://arxiv.org/abs/2409.12917) | Multi-turn reinforcement on a model’s own error distribution can address failures of static correction examples. | Start with natural failed states, a verified fix and already-right examples. Budget every attempted rollout. |
| [Rewarding Progress](https://arxiv.org/abs/2410.08146) | The value of a step can be modeled by how it affects later success. | Estimate the benefit of a tool call using sibling continuations. Avoid rewarding calls or repeated critiques by count. |
| [Instruction privileges](https://arxiv.org/abs/2609.32201) | General advice targeted to recurring errors can transfer better than answer access in studied formal tasks. | Compare instruction, example and evidence privileges on novel project types. Test again with all help removed. |
| [Privileged Information Distillation](https://arxiv.org/abs/2602.04942) | Observable action trajectories can provide useful teaching signals even without an exposed deliberation stream. | Compare verified actions with concise reasons and permitted longer explanations. Keep teacher-only knowledge labeled. |
| [Direct Preference Optimization](https://arxiv.org/abs/2305.18290) | A policy can learn from paired preferences without a separate fitted reward model. | Use actual same-state preferences, keep human and AI labels distinct, and compare exported students. |
| [Judging LLM-as-a-Judge](https://arxiv.org/abs/2306.05685) | Presentation order, verbosity and model identity can bias model-based judgments. | Blind the model and policy, reverse a subset, and grade objective facts before style. |
| [Reward-model overoptimization](https://arxiv.org/abs/2210.10760) | Improving a proxy reward can stop improving an independent target. | Retain independent outcome tests and fresh human votes. The original measurement used a synthetic proxy setup. |

## Tools, personal memory and long-context evidence

| Paper | What the authors investigated | Local use and limitation |
|---|---|---|
| [How many tools?](https://arxiv.org/abs/2605.24660) | The right shortlist size depends on whether missing the correct tool or overwhelming selection is more costly. | Measure both tool recall and actual completion. Always allow an expansion path when the shortlist fails. |
| [Looking Is Not Picking](https://arxiv.org/abs/2606.16364) | In function selection, recognizing a relevant tool and choosing it can diverge. | Compare discovery, naming, schema review, invocation and recovery. Never use a grader-known correct tool at deployment. |
| [Information attrition in agent harnesses](https://arxiv.org/abs/2610.36114) | A tool result can lose decisive fields before the model sees it, even in a small context. | Log fields returned, fields delivered and the evidence supporting the answer. Exercise repaired and original readers. |
| [ToolSandbox](https://arxiv.org/abs/2408.04682) | Stateful tools, missing context and intermediate milestones reveal failures that a final response can hide. | Check the saved file, the source actually read and whether a question was justified. |
| [τ-bench](https://arxiv.org/abs/2406.12045) | A final environment state and repeated task success can assess more than single-turn tool syntax. | Score independent repeat reliability, including hard user-direction changes and duplicated side effects. |
| [EcoAssistant](https://arxiv.org/abs/2310.03046) | Code execution, escalating to another model and reusing successful solutions can be complementary. | Use one on-device student with multiple effort modes before introducing a paid teacher. Test copied mistakes. |
| [Grammar-Aligned Decoding](https://arxiv.org/abs/2405.21047) | A syntactic constraint can alter the token distribution. Grammatical output can still be wrong. | Compare late rendering, constrained fields and direct text. Count invalid claims inside valid JSON. |
| [Attention and recurrence](https://arxiv.org/abs/2609.04434) | Other hybrid models exhibit different sensitivities in retrieval and behavior when attention or recurrent state is perturbed. | Test exact values, instructions and user corrections separately. Verify the Qwen4 state format before experimentation. |
| [Evidence under KV compression](https://arxiv.org/abs/2608.01631) | Final answers and supporting evidence can degrade at different rates under eviction. | Score recoverable source spans, counterfactual updates and numerical answers together. |
| [CacheBlend](https://arxiv.org/abs/2405.16444) | Non-prefix reuse can require recomputation of cross-chunk dependencies. | Start with exact-prefix reuse. Hybrid recurrence, sparse indexing and prior token dependencies need separate compatibility checks. |

## Image generation and fidelity

| Paper | What the authors investigated | Local use and limitation |
|---|---|---|
| [Text Lives in the Guidance](https://arxiv.org/abs/2611.25382) | Some diffusion caching methods can alter words while standard image scores barely move. | Test literal text and geometry separately on approved materials. Verify guidance support on the installed Turbo path. |
| [CoBind](https://arxiv.org/abs/2607.16307) | Staged layout and attribute checks can improve compositional binding on tested image models. | Test correct relationships and opposing scenes separately on each installed backend. No assumption of direct compatibility. |
