# Finding more useful work per second on 8 GB

December 12, 2026 • Qwen4-35B-A3B • SC117 UD-IQ4_XS • Desktop research, laptop target

**Test the decision to spend extra compute before making every token more expensive.** Keep the native eight routed experts and shared expert as the daily control. First compare three ways to fix the same rejected draft. On the backend, verify the unmodified behavior of an instrumented build, then measure what experts 9–16 would have contributed to the router's selection scores. Test 12 and 16 before 24 and 32. No GPU time, rental or weight updates were used for this research pass.

[Master program](../local-AI-master-roadmap.md) · [40-paper reading guide](evidence.md) · [CPU measurements](replay.md) · [Experiment designs](experiments.md) · [Interactive cost comparison](explorer.html)

## Where the evidence points

| Decision | Evidence | What would change the decision |
|---|---|---|
| Keep the existing model and placement policy for everyday use | The [last live test](../Qwen4-selective-live/report.md) gave nine finished deliverables in eleven answerable jobs for both selective and ordinary behavior. The speed projection against the stronger always-synthesize control failed. | More verified work on new projects without new scope errors, or equally reliable work materially faster, repeated independently. |
| Give expert calibration a high-priority backend test | There is a specific 210-item report for the same base architecture. Our edited model, expert placement, quantization and desktop are different. | A gain over the unmodified 8-expert control and an equal-time retry, after controlling for sampling and placement. |
| Test the cost of moving weights before buying more compute | Our offline history blend improves locality with one set of priors and collapses with a badly mismatched prior. The pinned engine already adapts placement. | A live comparison to current behavior showing lower time to correct output, including cold starts, swaps and lost speculative acceptance. |
| Retain the roughly $100 rental budget | Our [small adapter](../Qwen4-weight-transfer/Student-R1.md) improved likelihood and missed its delivery target. A better diagnostic is currently cheaper. | A repeated failure with complete evidence, a verified teacher correction, an export-parity control and a candidate update whose result changes a real decision. |

## A wider model can be useful in two different ways

The [Qwen model description](https://huggingface.co/Qwen/Qwen4-35B-A3B#model-overview) and our [tensor atlas](../Qwen4-divergence-study/tensor-atlas.json) agree on the main routing structure. At 16 selected experts the main forward pass involves about one billion more routed parameters than at eight. At 24 it adds about two billion, and at 32 about three billion. The checkpoint file stays the same size. Extra selected weight volume, intermediate buffers, CPU work and cache pressure may still make a wider route too slow.

A [community experiment reported to SGLang](https://github.com/sgl-project/sglang/issues/57122) tested the NVFP4 model with a 96 GB RTX PRO 6000. At High effort, baseline runs solved 139 and 144 of 210 items, plain 16 solved 150, and token-calibrated 16 solved 157. The calibrated run averaged 847 generated tokens compared with 984 and 1,029 for the two baselines. Task categories did not improve uniformly. At Extra High, the uncalibrated 16 result on AIME was better than calibrated 16. The training-free scaling idea merits replication. The effect size on our machine is unknown. The [author's other account](https://www.reddit.com/r/Qwen_AI/comments/1yi1ic3/ran_qwen435ba3b_at_k16_active_experts_instead_of/) is the same evidence.

**The practical break-even test.** At equal answer quality and unchanged other costs, generation time is token count divided by tokens per second. To offset 847 instead of 984 or 1,029 output tokens, the wider model would need to retain approximately **86.1% or 82.3%** of the original decode rate. That permits a 13.9–17.7% rate loss under these assumptions. Extra input processing, transfers or review time narrow the allowance. If the wider model slows further but solves hard tasks uniquely, it can still earn a job as a teacher or as a limited fallback.

The [norm paper](https://arxiv.org/abs/2612.13386) concerns reducing expert count. Applying its reference normalization to expansion is a hypothesis. [Elastic MoE](https://arxiv.org/abs/2509.21892) found that ordinary widening can degrade performance and studied training for variable width. The first live test must vary count and coefficient scaling separately. Do not attribute both effects to the number of parameters.

## Six combinations worth testing

These are proposals for this installation. They combine published ideas and observed local failure modes. We have not established novelty or measured a combined speedup.

### 1. Ask a smaller question when the answer fails

In the [badge quote](../Qwen4-selective-live/post-study-guard.json), the model and its Python calculation agreed because both treated the wrong cap as exclusive of setup. The second answer also failed verification. Instead of regenerating the whole answer immediately, ask a narrowly checkable question such as “Which cap includes setup, and what is the total at 29 units?” Resolve it using the original record. If the inputs are complete, evaluate the boundary and its neighbor independently. If a required label is absent, get it or state the gap. Keep the final wording tied to the verified result. This separates a bad interpretation, bad arithmetic, unavailable information and presentation drift.

### 2. Spend the same 320 selections in different layers

A uniform eight across 40 layers and the proposed 6/8/16 schedule both select 320 experts. In both saved placements the historical layer ranking slightly reduced the weight removed from the observed top eight compared with random donors. The gains were only about **0.47 percentage points of routed mass**. No data establish whether additional experts would help. Use this as a cheap candidate generator. Measure causal sensitivity and compare shuffled layers before treating any layer as dispensable. [Local analysis](replay.md) · [Alloc-MoE](https://arxiv.org/abs/2604.08133)

### 3. Use routing as a measurement before changing it

Record selected weights, the eighth–ninth score gap, tail mass, device residency and changes across a stable prefix. Test whether these predict **the benefit of another action** beyond prompt length, output count, a failed constraint and duplicated tool calls. A source conflict can justify a second read even if the router is confident. A technically stable answer can still be wrong. Only investigate steering after a read-only prediction improves held-out decisions. [Routes of Reasoning](https://arxiv.org/abs/2611.05919) · [Early exit and transfer risks](https://arxiv.org/abs/2606.30852)

### 4. Let history earn its memory allocation

Our [CPU stress test](replay.md) caught a design risk. Under two placement budgets, a historical blend raised simulated coverage from 47.08% to 48.56% and from 56.03% to 58.96% versus recent-only placement. When historical identities were deliberately mismatched, mean coverage was just 29.76% and 38.09%. Before paying for large swaps, compare a prior with current demand. Test a tiny transfer budget, and use the draft only as a scheduling hint until the exact target confirms its proposals. Compare against normal adaptation, since the existing implementation already learns expert demand. [CCAMoE](https://arxiv.org/abs/2611.28550) · [SP-MoE](https://arxiv.org/abs/2510.10302)

### 5. Verify that the assistant sees the same evidence the tool saw

Put a harmless decisive field near the beginning, middle and end of the same source. Rotate units, revision IDs and column order. Track its presence at extraction, tool return, final request and answer. Then add a semantically similar tool name and see whether discovery or action selection changes. The [source study](../Qwen4-source-verification/report.md) lost rows and the [decision study](../Qwen4-decision-stage/report.md) found sensitivity to “linked records.” Only errors with accessible decisive evidence justify a lesson about model judgment. [Tool-result attrition](https://arxiv.org/abs/2610.36114) · [Tool selection](https://arxiv.org/abs/2606.16364)

### 6. Borrow a stronger decision without paying for it every day

Once a wider route wins an actual job, compare the very same failure given to the eight-expert student, a wider teacher, a stronger eligible external model, and a short corrective instruction drawn from earlier failures. Grade independently and keep successful alternatives. A correction that depends on a secret answer is a privileged example. Teach the observable decision and checked result first. Measure the ordinary student's independent behavior after removing every aid and after re-export. Wider self-teaching only matters if it transfers. [Self-distillation research](https://arxiv.org/abs/2605.18643) · [Privileged information](https://arxiv.org/abs/2602.04942) · [General correction instructions](https://arxiv.org/abs/2609.32201)

## Four shortcuts that would spoil the result

- **Reusing an incompatible state.** A k=8 prefill followed by k=16 decoding is a valid experimental hybrid. Full 16 requires recomputing the prefix with that policy. Include recurrent state, the sparse index, previous tokens, cache precision and source version as well as KV data. [Hybrid model study](https://arxiv.org/abs/2609.04434)
- **Assuming one seed makes trials identical.** A recent [byte-identical final request](../Qwen4-selective-live/grades.json) finished once and hit a deadline once. The pinned runtime adapts placement. Its [profile filename](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/expert_cache.rs#L93-L96) is derived from architecture, layer count, total expert count and GGUF tensor count. The active width and checkpoint digest do not appear explicitly in that key. Isolate the profile in every research arm, and log the real effective map. No evidence establishes the cause of that specific timeout.
- **Adding speed percentages.** On the pinned [runtime](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/docs/USAGE.md), grammar or logit bias can turn off drafts. A draft can also evict target experts. Price both changes in combination. Use application time alongside kernel timings. The [GPU Unlock report](https://github.com/Zagitta/gpu-unlock#benchmarks) cannot supply a speed estimate for our local engine.
- **Optimizing the score alone.** A ready image can show the wrong relationship. A well-formatted answer can cite the wrong variant. A wider model can become more willing to answer while losing calibration. Evaluate clarity, initiative and legitimate-request candor separately from verifiable correctness and side effects. Keep actual human judgments distinct from AI reviews.

## The next decision

Use the same-state correction study as the primary live investigation. Prepare a no-op k=8 research build and passive rank capture as the first backend milestone. Once those controls are stable, test k=12 and k=16 as the first true width experiments. Leave 24 and 32, adaptive layer allocation, weight training and system modifications behind their own decision gates. The [experiment matrix](experiments.md) specifies controls, comparisons and stopping conditions. No GPU rental is justified by the current evidence alone.
