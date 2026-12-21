# Precision and GPU research for a responsive local assistant

December 12, 2026 · [Roadmap items 88–94](../local-AI-master-roadmap.md) · [Checkpoint directory evidence](precision-directory.json)

**Keep the edited IQ4_XS as the working reference.** Test two distinct hypotheses. A six-bit build might preserve more of a high-precision model's ability on our tasks. Particular floating-point operations might accelerate if the hardware can run them at a higher rate. Neither hypothesis implies a six-bit threshold for the other.

## The checkpoints we can compare

At the [pinned SC117 revision](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/tree/adc42b50ad912f36717a5c8836bd1922a18caac7), the matching release is UD-Q6_K_XL. The measurements below use file metadata and a read of each first-shard tensor directory. Only header bytes were requested from the remote Q6 shard. No Q6 deployment or accuracy test took place.

| Build | Main file | Embedding file | Both | Routed expert arrays in the main file |
|---|---:|---:|---:|---|
| UD-IQ4_XS | 19.11 GiB | 10.73 GiB | 29.84 GiB | 80 IQ4_XS, 40 Q4_K, 3 Q5_K |
| UD-Q6_K_XL | 28.36 GiB | 20.27 GiB | 48.63 GiB | 120 Q6_K, 3 Q8_0 |

The current first shard also contains 81 Q6_K arrays outside those expert arrays. The pair differs by 18.79 GiB on disk. File sizes, resident RAM, VRAM and bytes read per token are different. Paging, expert residency, cache, system load and project files matter on 32 GB RAM and 8 GB VRAM. The loaded control already uses mixed precision. Preserve the two original files. Compare equivalent edited releases with intermediate tiers if storage and working memory permit. A larger host can isolate numerical quality, while target-device speed needs separate measurement.

Use identical model lineage, tokenizer, template, decoding policy and task budget. Include fresh mathematics, coding, research with missing evidence, constraint interpretation, legitimate sensitive questions and unrelated retention. Track changes to the first answer, first action and final delivery separately. Measure differences by family, then repeat on unseen families. Compare selective precision by sensitivity with a same-size random allocation. Verify routing changes against a fixed-route diagnostic before attributing losses to a specific tensor. A quality plateau on one test does not define a universal minimum.

## Expert width, normalization and memory

The [passive observer](../Qwen4-routing-observer/report.md) and [first width test](../Qwen4-routing-observer/width-pilot/report.md) ran on unchanged files. Instrumented anchors decoded at 37.5–38.6 tokens/s for eight experts, 30.2–31.0 for twelve and 25.7–26.0 for sixteen. The [independent reasoning comparison](../Qwen4-reasoning-width/report.md) averaged 38.7 and 31.2 tokens/s for eight and twelve. Twelve also generated more tokens. Eight completed one more task under the locked rule. Keep eight while testing constrained output and sampling. The pinned CUDA route checks k ≤ 32. Do not confuse sampling top-k with routed count.

The [CPU trace comparison](../Qwen4-routing-research/replay.md) reproduced the old placement results and tested historical priors, bounded swaps and negative controls. Our runner already adapts placement. The historical blend moved less data than naive recent-only placement and more than the serving approximation. Require a stock live comparison. For profiling, record graph and synchronization changes from instrumentation and repeat timing without it. [Width plan and rollout criteria](../Qwen4-routing-research/experiments.md)

## Desktop priority and GPU Unlock

December 13, 2026. [Stock profile completed](../Qwen4-clarification-4060/backend.md) · [Activity evidence](../Qwen4-clarification-4060/gpu-findings.json). On this 4060, the larger input batch reduced 32K host-to-device traffic from 199 to 107 GiB with 512 fixed slots. The controlled 128K attention interval was 60.1 seconds. Normal adaptive placement gave 1,127 versus 789 starting slots at 2,048 versus 4,096 tokens per batch. At 128K, first visible text took 188 versus 161 seconds and generation reached 55.9 versus 50.7 tokens/s. Keep the stock daily profile, eight CPU workers and desktop-first direction. These are single-document pilot observations.

**Dynamic memory experiment.** [Live results](../Qwen4-phase-memory/report.md) · [Explorer](../Qwen4-phase-memory/explorer.html). Two 131,072-token inputs with adaptive placement took 162–163 seconds to first text using 4,096 for long reads and 512 between reads. Both recovered 574 expert slots, retained the cached prefix and decoded prose about 9–10% faster than static 4,096. The second held only 95.06% of static 2,048 writing speed. One cross-site calculation failed where static 4,096 succeeded. The first prototype also skipped two switches. Keep the revised native patch isolated. The ordinary 2,048 configuration stays in place.

**Partial expert refill, December 13.** [Report](../Qwen4-adaptive-verification/report.md) · [Controls and timers](../Qwen4-adaptive-verification/screen-results.json) · [GPU source changes](../Qwen4-adaptive-verification/delta.patch). The 2,048 standby / 2,049 trigger paired with device copies cut uploads during resizing 78% and median switching time from 330 ms to 222 ms. Total request time increased 0.84 s against full refill on the same policy. The 512 standby / 1,024 trigger cut uploads 68% but took 5.51 s longer overall. All 24 measured partial switches were quicker than the corresponding full refills. Across all six conditions static 4,096 was quickest on the short-and-32K mix. The fastest eligible partial setting started a fresh 128K response in 161.29 s and retained the prefix, but missed a revision sum that both controls got right. Keep ordinary 2,048.

**December 14 · Placement and drafting.** [Study](../Qwen4-activation-stability/report.md) · [Stability](../Qwen4-activation-stability/stability-results.json) · [Fresh work](../Qwen4-activation-stability/mixed-results.json). Identical initial membership, 963 slots and loaded drafting head, erased prompt slots. Numerical versus narrative history changed 11/24 adaptive texts without drafting and 12/24 with it, versus zero with fixed placement. Changing the fixed preload changed 12 replies and five grades on that same panel. On the 16 fresh tasks the numerical preload gave eight deliveries in both orders versus adaptive six and five. Two of three gains over the default fixed control involved formatting. Keep the profile experimental.

**Per-project restoration.** [Report](../Qwen4-expert-stability/report.md) · [Mechanism](../Qwen4-expert-stability/methods.md) · [Agent](../Qwen4-expert-stability/desktop-results.json). At fixed KV Q8, changing a single active expert's device changed 96 of 3,840 next-token winners but only one specified answer ranking. CPU-like activation grouping on the routed GPU branch reduced final-block shift much more than early-block shift. Restore displaced slots and decayed counts between projects in a research arm. Check prefix reuse separately. An empty synthetic profile is only one baseline. Keep the public launcher and weights unchanged.

**Next hardware decision.** Use matched membership on weight trials, then test natural adaptive operation across repeated orders. Compare frozen warm sets, controlled admission of new experts, and conventional adaptation on longer, independent Desktop projects. Record actual membership, slot assignment, CPU work, prefill boundaries, draft checks and warm-up costs. Preserve attention, transfer, graph reuse and selective precision work. The desktop study leaves clocks, drivers, the hardware unlock decision and laptop acceptance unchanged.

**December 21 · [One Studio](../studio-chat-context.md).** The 1.8.6 idle build now serves the local application with four context sizes and automatic growth. A busy generation retains the engine until completion or cancellation. Record capacity, actual cache hits and end-to-end delay separately. The 32K configuration uses exactly 32,768 positions because adding 4,096 would lower the current automatic summary threshold to only 3,864. Same language weights and stock GPU.

**December 21 · [Live reading](../studio-reading.md).** With original weights, the faster checkpoint writer saved 21.7% elapsed time in the quiet dispatch repeat and 54.6% on the concert job with a large storage stall. A 256K warm restart reused 262,476 positions. Treat those as individual measurements. Restore hits and exact evidence use require different checks. Continue with device-copy timing and real multi-project pressure before any default change.

**December 20 · [Engine comparison](../studio-engines.md).** Matching the 199 s daily 128K wait with a 256K input would require overall gains of 2.40× with Q8 and 1.986× in the faster combined Q4-cache profile. Even a 2× kernel speedup would have to cover 99.3% of the latter runtime. [A different Windows desktop RTX 4060](https://github.com/physicsdolphin/nv-uefi-unlocker/issues/124) improved selected floating matrix benchmarks while integer throughput stayed close to stock. The board differs and no matched serving gain is established. Keep the desktop unchanged. Prioritize measuring the runtime of eligible operations on the current build.

### Evidence and limits

- Windows reports the installed 8 GB RTX 4060 as 10de:2882, subsystem 1043:8918. A [Linux test of a different desktop 4060](https://github.com/JustAResearcher/gpu-unlock-ada/blob/main/docs/ada-2882-report.md) reported 41–58% higher throughput on selected FP16 and BF16 matrix multiplications with FP32 accumulation. The large INT8 control stayed level. A [Windows experiment](https://github.com/RedMatterGG/Windows-Gpu-Unlock-4060-Experiment/blob/main/README.md#hardware-success-configuration) reports one Gigabyte card, subsystem 1458:410b. The board differs. It does not establish compatibility, sustained stability or Qwen speed on this ASUS.
- In a [quantized MoE serving test](https://github.com/JustAResearcher/gpu-unlock-ada/blob/main/docs/evidence/rtx4090-48g-modded/README.md#workload-result-no-gain-on-a-quantized-moe-serving-stack), a modified 48 GB 4090 showed 8K and 32K prefill within 1–2% of stock. Decode variation prevented a reliable gain claim. This is a different engine and device. It is a reason to measure the active execution path.
- The [upstream support table and FAQ](https://github.com/Zagitta/gpu-unlock/blob/main/README.md#supported-gpus) still list Ada as experimental, the original module as Linux-only and Blackwell as unsupported. Separate Windows work exists. No verified support for this exact desktop configuration or the HP laptop was found in this review. A working pre-boot experiment is a separate system-integrity decision. Preserve existing boot protections and disk encryption on the daily computer. [Microsoft’s Secure Boot overview](https://learn.microsoft.com/en-us/windows-hardware/drivers/bringup/secure-boot)
- The [pinned RustingStrata implementation](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/cuda/mod.rs#L814-L874) can select integer or floating-point work by tensor type, shape and runtime conditions. A Q4 or Q6 file label does not identify the critical path.

### Which speedups could matter?

In the [nine detailed-report self-correction jobs](../Qwen4-self-correction/timing.json), input took 88.48 of 516.06 seconds (17.1%) and generation took 392.55 seconds (76.1%). These tasks are a selected agent workload. The [131,072-token cold trial](../Qwen4-local/benchmark-results.json) instead spent 202.63 seconds reading the prompt.

| Hypothetical change with identical work | Elapsed time saved |
|---|---:|
| 15% faster input processing across the nine jobs | 1.28 s per job |
| Twice the throughput for the entire input stage across those jobs | 4.92 s per job |
| 5% faster generation across those jobs | 2.08 s per job |
| 15% faster input processing on the single cold 128K read | 26.43 s on that read |

These are sensitivity calculations, not unlock forecasts. For a phase taking t seconds and a throughput multiplier r, the saving is t × (1 − 1/r). Count only non-overlapped time that can actually improve. Even a 2× kernel improvement needs at least 20% of the original critical path to cut total elapsed time by 10%, assuming no overhead. Use that as a screening example, not a fixed project rule.

### Order of investigation

1. **Locate actual waits on stock hardware.** Repeat the same desktop jobs with cold 4K, 32K and 128K reads, short cached follow-ups and sustained generation. Measure first useful output, complete handoff, cache reuse, GPU kernels, CPU expert work, device transfers, paging, memory and power. Compare with uninstrumented runs. Reconcile any unknown time before attributing a bottleneck.
2. **Test a phase-specific execution policy.** At fixed model bytes and VRAM, compare the supported default and compatible alternatives for long input batches versus single-user generation. Test expert residency or prefetch independently, then cross them. A faster arithmetic path may lose through conversions, cache eviction or transfers. Charge switching costs. Check exact recall, chosen actions, verified files and quality regressions. If time is saved, compare an earlier response with using it for one independent check on a consequential decision.
3. **Use other workloads as separate tests.** Measure local image rendering, batch embedding for the offline library, candidate scoring and adapter training independently if used. Keep retrieval latency, image quality, throughput and cost per verified example distinct. A local change cannot speed up a rented GPU.
4. **Make a separate go or no-go decision.** Only consider a low-level trial after identifying a substantial applicable bottleneck, credible matching hardware and OS evidence, expected benefit over the best supported path, explicit approval and a verified recovery plan. Prefer an isolated test system. Skip the modification if it requires undermining daily system protections. Stop at the stock optimization if a repeatable benefit is implausible.
5. **Keep the laptop path independent.** When the user is ready in the coming months, carry over the model, prompts, evaluation corpora, tool contracts and harness to a stock 8 GB RTX 5060 laptop. Profile it independently under sustained workloads. Revisit Blackwell support only if credible new evidence applies to that exact device. Neither an unlock nor a particular benchmark result is a prerequisite for portability testing.

No hardware change was performed in this review. The original December 12 measurements below remain the baseline.

## What to measure before changing hardware

The [original project’s workload estimates](https://github.com/Zagitta/gpu-unlock#benchmarks) apply to other runtimes. See the dated review above for Windows experiments and the platform decision. Evaluate cold prompt latency, decoding and non-language workloads separately.

The [RustingStrata CUDA dispatch](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/cuda/mod.rs#L885-L945) allows integer tensor multiplication for eligible IQ4_XS and Q6_K shapes. Floating-point fallback and attention can still matter. [Expert staging](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/gpu_model/prefill.rs) introduces transfer costs. A file label cannot determine the time share of those operations.

1. On the stock device, attribute time to matrix data types, attention, dequantization, expert transfer and CPU execution. Compare cold and warm runs at 4K, 32K and 128K using the same prompts. Log memory, cache reuse, first useful output, first generation and complete elapsed time. Check whether monitoring changes performance.
2. Try supported execution paths independently of storage precision. Separate reading, follow-up generation and cache transitions. Include output quality, recall, action accuracy and any cost of switching. Preserve exact samples for comparison. Require repeatable improvements after Windows restarts and under ordinary desktop load.
3. Evaluate expert prefetch on held-out traces, charging for extra traffic, eviction, host work and missed predictions. Use chronological prefixes only. Verify gains on actual model runs with unchanged routing.
4. Treat any unlock experiment as a separate future decision after evidence of eligible work, independent platform checks, explicit system-change approval and a recovery plan. Keep a stock reference. No firmware, startup, driver, or persistent GPU settings have changed.

In the [saved 131,072-token trial](../Qwen4-local/benchmark-results.json), fresh input took 202.63 s. A hypothetical 15% throughput increase on the complete input stage would save 26.43 s. Across the [four difficult model chats](../Qwen4-source-verification/trials.json), input took 73.56 s combined, so that same scenario saves 2.40 s per attempt, holding generation fixed. These are sensitivity calculations. No unlocked performance is being forecast.

**Live timing update.** On the fresh 12-job selective run, 67.3 of 290.5 seconds were spent processing input. Uniformly increasing prefill throughput by 15% would save 0.73 s per job on average if generation and other work stayed fixed. The local change cannot accelerate rented GPUs. Check long cold inputs and actual kernel shares separately. [Observed times and sensitivity](../Qwen4-selective-live/gpu-timing.md)

## Other workloads and release decisions

For each [local image pipeline](../Local-image-models/README.md), compare matched settings and seeds, success rate, time to the card, subject fidelity and return to text service. For LoRA or QLoRA, log learning hardware, adapter targets, tokens per second, memory and cost per held-out improvement after export. Full-rank or expert training requires independent feasibility work. Spend $0 on initial diagnostics. The roughly $100 rental budget remains conditional on an experiment that could change the decision.

Preserve the [human preference rubric](../local-RLHF-rubric-v1.md). A daily upgrade must deliver correct work at a useful pace with appropriate initiative, calibrated certainty and little unnecessary supervision. Use the [flagship reference criteria](../2025-flagship-research-brief.md) for broader claims.

**Helper interruptions.** [Control](../Qwen4-expert-stability/parking-results.json). In the stock executable, the 4,096 MiB maximum for parked histories already used daily preserved 19,879 of 19,933 tokens across two returns to the interrupted main chat. Time fell from 20.01 to 0.97 seconds. Both were correct. Repeat with real workloads at equal starting placement.

**4,096 MiB replication and block 39.** [Factorial runs](../Qwen4-daily-controls/report.md) · [Actual replies](../Qwen4-daily-controls/explorer.html). Preloading and restoring together made one failure repeatable. The fresh paired weight trial lost three of 32 fixed, with no gain under ordinary adaptation. Auxiliary returns reused 190,207 of 190,545 input tokens. Use explicit cold/warm and active-slot controls before further changes.
