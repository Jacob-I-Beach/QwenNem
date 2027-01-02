# What can I reproduce?

[Start here](../README.md) · [Technical history](history.md) · [All study areas](studies.md) · [Source and rights](../NOTICE.md)

| Goal | Starting point | What it establishes |
|---|---|---|
| Check the released findings on my own CPU | Run [the offline verifier](../scripts/verify.py) from a fresh checkout with Python 3.11 or newer | The archived calculations, byte checks and selected grades agree with the released evidence. No live model is involved. |
| Measure interruptions on my own model server | Use [the paired diagnostic](../scripts/recovery.py) and [instructions](../outputs/asterwick/7c/README.md) | Local latency, answer changes and reported cache use in two text workflows. The optional live measurement requires a running compatible server. |
| Inspect model learning and transfer | Start with [D2](../outputs/studio-d2.md) and [D3](../outputs/studio-d3.md) | Transfer and reversibility on these tasks. The executable training environment and original weights stay local. |
| Check app behavior | Inspect the [7B.2 cases](../outputs/asterwick/7b2/index.html) and [study methods](../outputs/asterwick/7b2/protocol.md) | Historical observations and a replay of grading. The private Windows app is separate. |
| Explore the hardware decisions | See the [register](../outputs/asterwick/index.html) and [contract](../outputs/asterwick/architecture.md) | Decisions with explicit reasons, limits and conditions for repeating experiments. |

## End-to-end CPU replay

[Phase 7D](../outputs/asterwick/7d/README.md) includes two database clients, a new Python interpreter, shifted source editions, mistaken graders, model-profile decisions, a small rule library and a timing observer. Run the [complete offline check](../outputs/asterwick/7d/validate.py) or the [short example](../outputs/asterwick/7d/replay.py). The casebook replays outcomes with supplied observations. It cannot infer what a model would have said after an unobserved change.

## Verification boundaries

The [workflow](../.github/workflows/verify.yml) runs the Python standard library checks on Windows and Ubuntu using Python 3.11, 3.12 and 3.14. It requires read-only repository access. The jobs report every failing study, including failures after an earlier one. Each study runs in its own Python process. An isolated Python invocation still executes code, so review a checkout before running it.

In revision 7C, the historical scorers use stable floating-point sums for selected derived values. Whole-result equality and all action, identifier and answer checks remain in place. Only the relevant source entries in the four checksum lists changed. The [historical digests](../scripts/replay_hashes.json) pin eight output files from [the previous revision](https://github.com/Jacob-I-Beach/QwenNem/tree/d06512d875f2653129f1928cbfdf2aed34751795). The two image studies retain the original compressed PNG data blocks and check their decompressed scanlines against the independent pixel generators. The request hashes must match the historical requests too. [Negative tests](../scripts/test_portability.py) exercise altered pixels, changed encodings and multiple simultaneous failures.

The entry point is an explicit list. Many scripts in the working tree are copies or drivers for specific labs. For example, [the daily controls verifier](../outputs/Qwen4-daily-controls/verify19.py) expects the full kit including the omitted model tensor. [The field study resolver](../outputs/Qwen4-field-study/verify_archive.py) takes a ledger and titles as inputs. Neither is a standalone offline suite in this checkout. Full history, user data and model parameters remain outside this repository.

## From early work folders to results

Use these as navigation links. The working copies can differ from the frozen versions under each experiment. Prefer the specific study's verification instructions.

| Working source | Main released area |
|---|---|
| [qop1](../work/qop1) | [Routing research](../outputs/Qwen4-routing-research/report.md) |
| [qop2](../work/qop2) | [Routing observer](../outputs/Qwen4-routing-observer/report.md) |
| [qop3](../work/qop3) | [Routing observer/width pilot](../outputs/Qwen4-routing-observer/width-pilot/report.md) |
| [qop4](../work/qop4) | [Reasoning width](../outputs/Qwen4-reasoning-width/report.md) |
| [qop5](../work/qop5) | [Auto format](../outputs/Qwen4-auto-format/report.md) |
| [qop6](../work/qop6) | [Action study](../outputs/Qwen4-action-study/report.md) |
| [qop7](../work/qop7) | [Turns](../outputs/Qwen4-turns/report.md) |
| [qop8](../work/qop8) | [Evidence recovery](../outputs/Qwen4-evidence-recovery/report.md) |
| [qop9](../work/qop9) | [Selective answer](../outputs/Qwen4-selective-answer/report.md) |
| [qop10](../work/qop10) | [Initiative](../outputs/Qwen4-initiative/report.md) |
| [qop11](../work/qop11) | [Self correction](../outputs/Qwen4-self-correction/report.md) |
| [qop12](../work/qop12) | [Clarification 4060](../outputs/Qwen4-clarification-4060/report.md) |
| [qop13](../work/qop13) | [Phase memory](../outputs/Qwen4-phase-memory/report.md) |
| [qop14](../work/qop14) | [Adaptive verification](../outputs/Qwen4-adaptive-verification/report.md) |
| [qop15](../work/qop15) | [Tool discovery](../outputs/Qwen4-tool-discovery/report.md) |
| [qop16](../work/qop16) | [Shared transfer](../outputs/Qwen4-shared-transfer/report.md) |
| [qop17](../work/qop17) | [Activation stability](../outputs/Qwen4-activation-stability/report.md) |
| [qop18](../work/qop18) | [Expert stability](../outputs/Qwen4-expert-stability/report.md) |
| [qop19](../work/qop19) | [Daily controls](../outputs/Qwen4-daily-controls/report.md) |
| [qop20](../work/qop20) | [Program](../outputs/Qwen4-program/report.md) |
| [qop21](../work/qop21) | [Phase two](../outputs/Qwen4-phase-two/report.md) |
| [qop22](../work/qop22) | [Evidence policy](../outputs/Qwen4-evidence-policy/report.md) |
| [qop24](../work/qop24) | [Live assessment](../outputs/Qwen4-live-assessment/report.md) |
| [qop25](../work/qop25) | [Selective assessment](../outputs/Qwen4-selective-assessment/report.md) |
| [qop26](../work/qop26) | [Student r2](../outputs/Qwen4-student-r2/report.md) |
| [qop27](../work/qop27) | [Student r3](../outputs/Qwen4-student-r3/report.md) |
| [qop28](../work/qop28) | [Student r4](../outputs/Qwen4-student-r4/report.md) |
| [qop29](../work/qop29) | [Integrated](../outputs/Qwen4-integrated/report.md) |
| [qop30](../work/qop30) | [Sampling](../outputs/Qwen4-sampling/report.md) |
| [qop31](../work/qop31) | [Web research](../outputs/Qwen4-web-research/report.md) |
| [qop32](../work/qop32) | [Historical desktop picker](../work/qop32/README.md) |
| [sv1](../work/sv1) | [Source verification](../outputs/Qwen4-source-verification) |
| [sv2](../work/sv2) | [Decision stage](../outputs/Qwen4-decision-stage/report.md) |
| [sv3](../work/sv3) | [Selective follow-up](../outputs/Qwen4-selective-live/report.md) |
| [Studio engine kit](../outputs/studio-engine-kit) | [Desktop and runtime experiments](studies.md) |
| [Asterwick](../outputs/asterwick) | [Phase 7 program](../outputs/asterwick-phase7.md) |

The intentionally absent working folders include private or machine-local material. Never run historic deployment scripts as a general installation procedure.

Uses RustingStrata by Vasyl Trefilov.
