# Should GPU Unlock go first?

**Keep this desktop on its stock configuration for now.** Profile the eligible operations in our actual runtime before considering a separate hardware test. Training on a rented device uses that remote GPU. A change to the local 4060 would not change its throughput. A speed improvement can fund another inference attempt inside a deadline. It does not train the weights.

The [project's workload table](https://github.com/Zagitta/gpu-unlock#benchmarks) lists a small range for certain quantized GGUF runtimes relative to larger gains on floating-point math. Its original implementation targets Linux, lists the 40-series as experimental, and excludes Blackwell. The author cautions about third-party Windows installers. These are material constraints for a Windows 4060 desktop and a 5060 laptop. [RustingStrata's CUDA selection](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/src/cuda/mod.rs#L885-L945) includes paths using integer math for eligible model operations. The share of the current workload spent in affected floating-point kernels has not been established.

## What our current time budget allows

These observations come from the fresh native Desktop runs. The last column is a sensitivity calculation. It assumes a 15% increase in throughput of the entire prefill stage, with identical subsequent work and all other times unchanged. Neither the assumed gain nor the result is an unlocked benchmark.

| Twelve-prompt policy | Elapsed | Prompt processing | Generation | Mean potential saving per job at +15% prefill |
|---|---:|---:|---:|---:|
| Ordinary Extra High | 462.5 s | 92.7 s | 349.5 s | 1.01 s |
| Fast plus old check | 177.6 s | 71.9 s | 89.2 s | 0.78 s |
| Selective | 290.5 s | 67.3 s | 209.1 s | 0.73 s |

The hypothetical saving for selective is 8.78 seconds across all twelve jobs, about 3% of elapsed time. A prior cold 131,072-token input took 202.63 seconds to ingest. The same scenario saves 26.43 seconds on that one long read. This is a different workload, and the stronger case for a carefully controlled prefill experiment. The simulation does not predict the response that might have been produced after a deadline.

[Numeric sensitivity](stock-timing.json) · [Long input benchmark](../Qwen4-local/benchmark-results.json) · [Precision and GPU plan](../Qwen4-backend-study/precision-and-throughput.md)

## Order of work

1. Split latency by prompt length, caching, native tool loops and generation. This study supplies a service-level breakdown.
2. Measure the GPU kernel mix on stock hardware, including memory traffic and CPU expert work. Explore supported runtime settings separately for cold reads and cached follow-ups. Check quality at the same time.
3. Treat image generation and local BF16 training as separate workloads. Compare a representative task on controlled hardware before trading stability for a potential gain. Keep the desktop stock and require a specific system-change decision before any boot or driver intervention.
4. Revisit Q6 only as a precision experiment. The edited Q6 files total 48.63 GiB, compared with the current 29.84 GiB. A higher bit count does not establish that a floating-point acceleration method will help.

No hardware, security, driver, startup, or personal model settings were modified by this experiment.
