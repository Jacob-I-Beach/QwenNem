# Report a reproduction

[Benchmark instructions](../outputs/asterwick/7c/README.md) · [Experiment and startup limits](../outputs/asterwick/7c/protocol.md)

This form works for successes, partial runs and disagreements. Fill it in locally. Nothing is submitted automatically. In a public report, omit personal paths, account identifiers, keys, private instructions, attachments, unrelated logs and private model labels.

## Setup

- Repository revision and test script version
- OS, CPU, RAM, GPU, available VRAM and driver
- Server name, build, offload and caching settings
- Public model name, quantization, context and generation budget
- Family, number of rows, seed and profile
- Fresh or restored processes, trial order and changes made to the recipe

## Observation

| Clock or outcome | Plain | Interrupted |
|---|---|---|
| Ready time if measured | | |
| Initial read and revised read | | |
| Two follow-ups in milliseconds | | |
| Side questions in milliseconds | 0 | |
| Total request time | | |
| Correct codes | /4 | /6 |
| Cached prompt positions if reported | | |

Describe the first failure, unexpected delay, stale answer or unsupported setting. If you repeated the measurement, keep every result and the order of attempts. Say whether you were able to act on the finding. State which settings made a difference, including negative results. A locally reproduced pattern and a verified implementation improvement are separate claims.

Uses RustingStrata by Vasyl Trefilov.
