# Inference research for a persistent Windows assistant

29 December 2026 · [Design](design.md) · [Local evidence](../../studio-runtime.md) · [Experiment](protocol.md)

**The important boundary is the moment an assistant stops generating to do something else.** An engine sees another request. Studio knows whether it is a temporary review, a person's correction or an unrelated job. Sharing that information creates a research opportunity. Only the engine can establish which computation is safe to reuse.

The review uses release code, documentation and primary research, including preprints. Each row pairs an observed mechanism with my proposed use or limiting test for this desktop. Performance reports from other machines are excluded from the local results.

## 1. Establish what upstream already does

| Primary source | Mechanism | Studio decision |
|---|---|---|
| [RustingStrata 1.8.6](https://github.com/RustingStudio/RustingStrata/releases/tag/v1.8.6) and [model guide](https://github.com/RustingStudio/RustingStrata/blob/main/docs/MODELS.md) | Different architectures share a server interface but have different loaders, memory controls and generation paths. | Treat each modified local binary as a separate baseline. Check the actual loaded capacity and observed allocation. Identical flags alone cannot establish identical behavior. |
| [RustingStrata 1.9.1](https://github.com/RustingStudio/RustingStrata/releases/tag/v1.9.1) | Placement considers pending buffers. Failed context growth can leave the prior cache usable. The release mentions separate histories for chats that share system instructions. | Check the exact model implementation. A Vulkan change cannot establish a CUDA benefit. Make memory changes reversible until the replacement is verified. |
| [Pinned Inkling loop](https://github.com/RustingStudio/RustingStrata/blob/5090dc56fc3c2c7c2618be8ec08003255ce6c7ca/src/inkling2/chat.rs) | A long text reset can make intermediate checkpoints near quarter boundaries. A subsequent reset replaces these marks. Only the terminal snapshot also stores final scores. | Separate a late edit in a resident document from a totally unrelated intervening request. The former may already benefit from upstream. The latter can replace the marks the main task needed. |
| [Pinned Inkling device code](https://github.com/RustingStudio/RustingStrata/blob/5090dc56fc3c2c7c2618be8ec08003255ce6c7ca/src/inkling2/forward/device.rs) | Growing and rolling attention data, convolution histories and an expert pool compete for space. | Rewinding within still-resident data differs from restoring overwritten rows. Verify every state component needed by the next forward pass. |
| [llama.cpp API](https://github.com/ggml-org/llama.cpp/blob/master/include/llama.h) and [server controls](https://github.com/ggml-org/llama.cpp/blob/master/tools/server/README.md) | Sequence state can be sized and transferred through public interfaces. Checkpoint spacing and count are configurable. | Next independent adapter. Begin with a supported model and one full sequence. Test exact retries, strict extensions and edits separately. Partial exports may leave required data elsewhere. |
| [GGML backend API](https://github.com/ggml-org/llama.cpp/blob/master/ggml/include/ggml-backend.h) | Graph reservation precedes execution across devices. | Ask for a size estimate before allocating. The backend controls actual placement. Preserve a fallback when it cannot honor the plan. |
| [Ollama scheduler](https://github.com/ollama/ollama/blob/main/server/sched.go), [model recipes](https://docs.ollama.com/modelfile) and [loaded models](https://docs.ollama.com/api/ps) | Scheduling, template selection, parameter settings and runner residency have distinct interfaces. | Adopt explicit ownership and residency receipts. A loaded model does not prove that any given task's state survived. Separate imported data from trusted run settings. |

## 2. Decide which work should survive

| Primary source | Mechanism | Studio decision |
|---|---|---|
| [PagedAttention](https://arxiv.org/abs/2309.06180) | Logical attention blocks map to physical storage as demand changes. | Eventually share immutable pages within one compatible scope. First measure copying one complete snapshot. |
| [SGLang](https://arxiv.org/abs/2312.07104) | Program structure can inform execution and radix trees can index reusable prompt prefixes. | Keep stable declarations early and branch from an exact shared boundary. Avoid reorderings that change the task. |
| [SGLang session-aware cache](https://docs.sglang.io/docs/advanced_features/session_radix_cache) | Active session references influence eviction under pressure. They are revocable and do not reconstruct a prompt. | Give an active turn a finite claim on resources. Retain the current transcript independently and explicitly release on close. |
| [vLLM prefix caching](https://docs.vllm.ai/en/latest/features/automatic_prefix_caching/) and [isolation](https://docs.vllm.ai/en/latest/design/prefix_caching/) | Earlier blocks affect later identity. Reuse can be separated by an application-provided scope. | Bind a cache entry to its actual owner and execution lineage. No global lookup by similar words. Charge any unmatched suffix and all generation. |
| [vLLM hybrid manager](https://docs.vllm.ai/en/latest/design/hybrid_kv_cache_manager/) and [SGLang hybrid pools](https://docs.sglang.io/docs/advanced_features/hybrid_model_memory) | Global attention, limited windows and recurrent structures have different coverage and allocation constraints. | The earliest common valid restoring boundary across all components limits reuse. Report bytes by group and reject incomplete combinations. |
| [TensorRT-LLM retention](https://developer.nvidia.com/blog/introducing-new-kv-cache-reuse-optimizations-in-nvidia-tensorrt-llm/) and [reuse](https://nvidia.github.io/TensorRT-LLM/advanced/kv-cache-reuse.html) | Retention priority and duration can be attached to token ranges. Cache events support routing. | Use explicit task state and duration. Log whether a requested save actually succeeded before estimating savings. |
| [SGLang HiCache](https://docs.sglang.io/docs/advanced_features/hicache_best_practices) and [LMCache](https://github.com/LMCache/LMCache) | Storage can be managed across accelerator memory, host memory and persistent tiers. | Start with volatile RAM. On this PC the memory used for saved state competes with model weights and the OS file cache. Do not persist private conversations by default. |

## 3. Make interruption and eviction decisions from the work

| Primary source | Mechanism | Studio decision |
|---|---|---|
| [Continuum](https://arxiv.org/abs/2511.02230) | Keep a claim on state during short waits. Price eviction against reloading and queue pressure. | Compare a fixed expiry with a cost-based one. Human deliberation can last minutes while a local tool might take milliseconds. Long waits must not hold the device hostage. |
| [KVTether](https://arxiv.org/abs/2609.39819) | Convert agent-level activity into hints about which data is active, temporarily idle or finished. | The host already knows when an internal review is borrowing the worker. Give that event an explicit type. Treat a cancelled task as a release. |
| [Ask the Tool, Don't Guess](https://arxiv.org/abs/2609.18849) | Tool progress can give a better return signal than its name or historical mean time. | Read download progress or a subprocess completion event when it exists. A percentage is only a scheduling hint. It is never proof the requested change happened. |
| [EfficientAgent](https://arxiv.org/abs/2609.33762) | Host offload pays when the data survives until reuse. A pool too small for the useful working set can spend all its time copying disposable state. | One protected foreground task first. Measure bytes saved and restored versus abandoned and displaced. Test two chats before enlarging the pool. |
| [TokenCake](https://arxiv.org/abs/2510.18586) | Scheduling accounts for both dormant periods and relative importance inside a task graph. | Delay optional work until the foreground is safe. A mandatory review belongs to the critical path and must run. A second agent must justify its extra copies. |
| [The Storage View of KV Cache](https://arxiv.org/abs/2611.10178) | Block reuse and lifetime vary by workload. | Build separate traces for short chat, code, images, research and model switches. Do not train one eviction setting on average prompt length. |
| [Marconi](https://arxiv.org/abs/2411.19379) | Partial overlap in a hybrid model can require a complete earlier recurrent snapshot. Admission decisions matter as much as eviction. | Place a boundary where the next message is likely to branch. Reward saved work per resident byte, with negative credit for invalidation. |
| [Sparse Prefix Caching](https://arxiv.org/abs/2605.05219) | Placement can use the distribution of actual branching points to spend a small snapshot budget. | Compare quarter cuts, end-of-document and a learned distribution on held-out document families. Avoid an evaluation that always edits exactly at a favored boundary. |
| [HiState](https://arxiv.org/abs/2610.41508) | Recurrent checkpoints and attention payloads may favor different storage tiers. | Record independent costs. A tiny recurrent snapshot helps only when compatible attention pages also survive. Keep storage experiments isolated and opt-in. |
| [StateTier](https://arxiv.org/abs/2612.07603) | Compression at rest and reduced precision inside every recurrent step have different error paths. | Keep an exact baseline. If memory forces a choice later, first test a compressed idle copy and explicitly measure logit changes and long-horizon drift. |
| [AgentKVShift](https://arxiv.org/abs/2607.21604) | Non-prefix reuse can involve approximate repair of representations after context changes. | A separate accuracy experiment. Never describe similarity or an approximate repair as an exact cache hit. Production recovery starts from an exact earlier boundary. |

## 4. Spend scarce memory on useful computation

| Primary source | Mechanism | Studio decision |
|---|---|---|
| [KTransformers KT-Kernel](https://github.com/kvcache-ai/ktransformers/blob/main/kt-kernel/README.md) and [CPUInfer host management](https://github.com/kvcache-ai/ktransformers/blob/main/kt-kernel/python/experts_base.py) | Expert execution and the CPU worker pool can be specialized separately. Different implementations depend on instruction sets and hardware. | Measure bandwidth, transfer and thread contention on the i7-13700F before assuming a server-oriented CPU kernel will help. Reuse bounded pools, reserve time for the interface and test actual worker counts. |
| [Fiddler](https://arxiv.org/abs/2402.07033) | Executing experts on CPU can avoid moving the weights for every miss. | Compare CPU computation against copying a cold expert. Log elapsed time per layer and how often transfers are hidden by useful work. |
| [HybriMoE](https://arxiv.org/abs/2504.05897) | Heterogeneous scheduling and cache allocation respond to changing activation patterns. | First vary placement with routing fixed. Run an unchanged-placement control because CPU and GPU arithmetic can diverge on this model. |
| [DuoServe-MoE](https://arxiv.org/abs/2509.07379) | Input processing and generation can justify different expert policies. | Train no new predictor yet. Compare simple recent use against a phase-aware policy, charging interruptions and missed predictions. |
| [MoE-Lightning](https://arxiv.org/abs/2411.11217) | Page weights and overlap CPU, GPU and I/O for batches. | Use the bottleneck analysis. A batch throughput gain has to be re-tested at one active desktop conversation. |
| [SGLang Paged Experts](https://docs.sglang.io/docs/advanced_features/paged_experts) | A bounded subset of expert weights sits on the GPU and missing experts can be brought from pinned host storage. | Compare against native hybrid computation. Pinning a large fraction of 32 GB can hurt desktop responsiveness. Budget host RAM as carefully as VRAM. |
| [PowerInfer](https://arxiv.org/abs/2312.12456) | Persistent hot activations can make specialized placement worthwhile. | Use activation traces to test stability across projects. Do not assume sparse-neuron results apply to a different routed-expert architecture. |
| [ExLlamaV3](https://github.com/turboderp-org/exllamav3) | Consumer GPU inference with its own quantization and cache precision choices. | Separate model conversions from runtime changes. A different weight encoding requires its own matched correctness baseline. |
| [FlashInfer](https://docs.flashinfer.ai/api/attention.html) | Batched attention wrappers have planning, workspace and paged-state requirements. | Test a single attention operation against a reference with actual shapes and cache precision. Include setup cost, synchronization, and warm reuse. |

## 5. Design for the operating system and the user

| Primary source | Mechanism | Studio decision |
|---|---|---|
| [Sarathi-Serve](https://arxiv.org/abs/2403.02310) | Long prompt processing is divided into smaller work units to make scheduling more responsive. | Measure the longest interval during which cancellation cannot be honored. On one lane, smaller chunks create opportunities for yielding only if the backend supports safe suspension. |
| [DeepSpeed-FastGen](https://arxiv.org/abs/2401.08671) | Dynamic SplitFuse combines prompt processing with token generation to improve utilization. | Keep a wall-clock budget for user-visible work. Do not trade a responsive first answer for aggregate throughput without a measured use case. |
| [Windows DXGI budget](https://learn.microsoft.com/en-us/windows/win32/api/dxgi1_4/ns-dxgi1_4-dxgi_query_video_memory_info) | Windows tracks a process memory budget and actual usage. Pressure beyond the budget can degrade responsiveness. | Read process-level headroom in the worker that owns the allocations. Also sample whole-device use to detect other applications. Total device use alone is insufficient to plan allocations. |
| [CUDA transfer guidance](https://docs.nvidia.com/cuda/cuda-c-best-practices-guide/index.html#pinned-memory) | Pinned memory can speed transfers. It is scarce and costly to allocate. | Benchmark a small reusable staging area against pageable copies with actual sizes. Verify system responsiveness and cancellation before pinning more memory. |
| [RustingStrata terms](https://github.com/RustingStudio/RustingStrata/blob/v1.8.6/LICENSE.md) and [llama.cpp license](https://github.com/ggml-org/llama.cpp/blob/master/LICENSE) | The releases have different rights, attribution and redistribution requirements. | Keep third-party implementation, original runtime logic and user-acquired model assets separate. Publish a dependency manifest and review each license when distributing binaries. This study ships no engine fork or weights. |

## What is worth inventing here?

**A transaction for a temporary interruption.** The agent can tell the runtime that return is expected. The runtime records the exact current prefix identity. It pays the major copy cost just before a different job overwrites the device, validates on return and releases the snapshot at the first use. A cheap arm-and-abandon path is essential for conversations without a helper. The literature above contains related scheduling and caching ideas. This is a local engineering combination, with no priority claim.

**Evidence boundaries that survive edits.** Put potentially revised source material after stable instructions and retain checkpoints at actual document or table boundaries. Select boundaries using measured re-read cost and how often that position changes. Compare against upstream quarter cuts. A changed source must invalidate all dependent conclusions and the affected computation. The approach may save little if the system prompt changes first.

**Reclaim temporary memory only while it is idle.** Plan a large scratch region for a cold read, then lend it to the expert cache or to vision when input processing ends. On the next large read release borrowed slots before growth. Compare the cost of reloading displaced experts with the benefit of more room. For the first pass keep routing and precision fixed.

**Trace-guided qualification.** A new model package should provide a state inventory and an executable set of invalidation checks. A new machine should run a short calibration before accepting capacities. Ship one agent contract and a set of independently qualified policies. A name, declared context length or nominal VRAM size cannot unlock a capability.

## What to postpone

- Rewriting tensor primitives before measuring a dominant kernel. In the [prior short screen](../../studio-portable-profiles.md) similar input rates and different output lengths made response time an unreliable measure of kernel speed.
- General multi-GPU dispatch. The target is one Windows GPU. Save distributed scheduling as an optional later backend.
- Persistent private KV archives, automatic semantic reuse or a separate always-resident reviewer. Require measured memory and privacy evidence first.
- Weight updates intended to repair a host timing error. Keep the [model training program](../../local-AI-master-roadmap.md) separate and preserve the original checkpoint for comparison.

Uses RustingStrata by Vasyl Trefilov.
