# Asterwick · Teleonomic

A private assistant should keep a project straight when the model changes, a second request interrupts it or the user changes their mind. We study how much can run on a consumer PC and which improvements survive a change of machine.

**Teleonomic** is the organization behind the research. **Asterwick** is the application and assistant. The local Windows build now uses the Asterwick name. Older records use Qwen Studio. Qwen and Inkling are models. The original Qwen'Nem repository address and historical measurements remain intact.

**January 1 · [What changed?](outputs/asterwick-7b2.md)** · [Try the eight decisions and compare memory costs](outputs/asterwick/7b2/index.html) · [Offline diagnostic](outputs/asterwick/7b2/README.md)

**January 1 · [The cost of a second answer](outputs/asterwick-7b1.md)** · [Read the 42 model replies](outputs/asterwick/7b1/index.html) · [Run the offline checks](outputs/asterwick/7b1/README.md)

[Qualification study](outputs/asterwick-7bc.md) · [Inspect the new cases](outputs/asterwick/7bc/index.html) · [Phase 7A + 7B findings](outputs/asterwick-7ab.md) · [Explore the 4060 trials](outputs/asterwick/7ab/index.html) · [Phase 7.0 findings](outputs/asterwick-phase7.md) · [Browse 56 study areas](docs/studies.md) · [Current brief](outputs/local-assistant-project-brief.md) · [154-item roadmap](outputs/local-AI-master-roadmap.md)

## Start with a problem

| What you’ve encountered | What you can try |
|---|---|
| Why does my assistant keep consulting the wrong record? | Try [eight paired decisions on your own model](outputs/asterwick/7ab/README.md#h-try-a-reply-and-a-record-on-equal-terms). The default self-test works offline. |
| How can I keep two revisions on the same PC? | Inspect the [archive comparison](outputs/asterwick/7ab/index.html#books) and the [admission rule](outputs/asterwick/7ab/coverage.rs). |
| My model keeps rereading a long project. | Run the [one-file interruption benchmark](outputs/studio-engine-kit/runtime-phase6/README.md) against a compatible local server. |
| Two models give different answers after a handoff. | Inspect the [communication and length-transfer experiments](outputs/asterwick/README.md). They run on CPU with synthetic data. |
| A promising improvement disappeared on my hardware. | Open the [offline register](outputs/asterwick/index.html) locally and filter 58 decisions by branch or trigger. |
| I want to evaluate the underlying research. | Read [25 research references and competing explanations](outputs/asterwick/representations.md) and [the hardware and migration plan](outputs/asterwick/architecture.md). |

To explore offline, clone or download this repository and open **OPEN.html**. To regrade the evidence, run `python -I -B -S scripts/verify.py` from the root. The live desktop application, account data and model files stay separate. The published measurements cover one computer. Independent reproductions are welcome.

## Studio Runtime

**Try it on your own server.** The [single Python file](outputs/studio-engine-kit/runtime-phase6/interrupt.py) measures whether your assistant has to reread a project after another request. On one interrupted register, two runs with the same five correct answers took **381 s and 167 s**. The faster build used more device memory. Try the workload, examine the control and see which part of the timing transfers.

[Phase 6 · What does an interruption cost?](outputs/studio-runtime-phase6.md) · [Run the local benchmark](outputs/studio-engine-kit/runtime-phase6/README.md) · [Compare results offline](outputs/studio-engine-kit/runtime-phase6/index.html)

[Phase 5 · Studio runtime and research](outputs/studio-runtime-phase5.md) · [Compare real projects](outputs/studio-engine-kit/runtime-phase5/index.html) · [Offline verification](outputs/studio-engine-kit/runtime-phase5/README.md)

[Phase 4 · context boundaries, entity search and recovery](outputs/studio-runtime-phase4.md) · [Explore the results](outputs/studio-engine-kit/runtime-phase4/index.html) · [Offline verification](outputs/studio-engine-kit/runtime-phase4/README.md)

[Phase 3 · research decisions and repeated recovery](outputs/studio-runtime-phase3.md) · [Inspect the results](outputs/studio-engine-kit/runtime-phase3/index.html) · [Replay the checks](outputs/studio-engine-kit/runtime-phase3/README.md)

[Phase 2 · web research and Auto](outputs/studio-runtime-phase2.md) · [Compare searches](outputs/studio-engine-kit/runtime-phase2/index.html) · [Provider research](outputs/studio-engine-kit/runtime-phase2/research.md) · [Offline checks](outputs/studio-engine-kit/runtime-phase2/README.md)

[Phase 1 · live Studio jobs](outputs/studio-runtime-phase1.md) · [Permission and recovery explorer](outputs/studio-engine-kit/runtime-phase1/index.html) · [Offline checks](outputs/studio-engine-kit/runtime-phase1/README.md)

[First hardware study](outputs/studio-runtime.md) · [Interactive results](outputs/studio-engine-kit/runtime/index.html) · [Architecture](outputs/studio-engine-kit/runtime/design.md) · [Research guide](outputs/studio-engine-kit/runtime/research.md) · [Standalone Rust component](outputs/studio-engine-kit/runtime/state.rs) · [Scenarios](outputs/studio-engine-kit/runtime/outlook.md)

## Windows Studio field check

[Installed profiles and 128K Inkling](outputs/studio-portable-profiles.md) · [Engine comparisons](outputs/studio-engine-kit/portable-profiles/index.html) · [Offline checks](outputs/studio-engine-kit/portable-profiles/README.md)

[Research and recovery](outputs/studio-research-recovery.md) · [Explore timing, reading and capacity](outputs/studio-engine-kit/research-recovery/index.html) · [Offline checks](outputs/studio-engine-kit/research-recovery/README.md)

[Shorter prompts and faster model switching](outputs/studio-lean-opening.md) · [Explore the tradeoffs](outputs/studio-engine-kit/lean-opening/index.html) · [Verify results](outputs/studio-engine-kit/lean-opening/README.md)

[Inkling on the RTX 4060](outputs/studio-inkling.md) · [Compare 72 answers](outputs/studio-engine-kit/inkling/index.html) · [Verify the results](outputs/studio-engine-kit/inkling/README.md)

[D3.5 · Studio agent research](outputs/studio-agent-research.md) · [Interactive field guide](outputs/studio-engine-kit/agent-research/index.html) · [Model choices and switching](outputs/studio-model-switching.md) · [Sources and proposed tests](outputs/studio-engine-kit/agent-research/README.md)

[D3 · When is a tool worth using?](outputs/studio-d3.md) · [Explore the four checkpoints](outputs/studio-engine-kit/d3/index.html) · [Verify offline](outputs/studio-engine-kit/d3/README.md)

[D2 · What survived a supervised weight update?](outputs/studio-d2.md) · [Compare working answers and tool choices](outputs/studio-engine-kit/d2/index.html) · [Verify offline](outputs/studio-engine-kit/d2/README.md)

[D1 · Isolating reasoning errors and testing the training path](outputs/studio-d1.md) · [Compare answers and activations](outputs/studio-engine-kit/d1/index.html) · [Verify offline](outputs/studio-engine-kit/d1/README.md)

[D0 · What 32 new projects revealed](outputs/studio-d0.md) · [Compare the replies and files](outputs/studio-engine-kit/d0/index.html) · [Verify offline](outputs/studio-engine-kit/d0/README.md)

[C2.4 · Windows handoffs and visual memory](outputs/studio-cross-app.md) · [Compare the four conditions](outputs/studio-engine-kit/cross-app/index.html) · [Offline verification and engine patches](outputs/studio-engine-kit/cross-app/README.md).

[C2.3 · Autonomy, interruption and recovery](outputs/studio-task-control.md) · [Replay the page states](outputs/studio-engine-kit/task-control/index.html) · [Offline checks](outputs/studio-engine-kit/task-control/README.md).

[Studio browser and app inspection](outputs/studio-browser-view.md) · [Synthetic checks and local engine observations](outputs/studio-engine-kit/browser-view/README.md).

[Restoring image history and checking Studio's own runtime](outputs/studio-cache-identity.md) · [Interactive results](outputs/studio-engine-kit/media-return/index.html) · [Synthetic inputs and offline checks](outputs/studio-engine-kit/media-return/README.md).

[Studio C2.1 from a regular chat](outputs/studio-chat-computer.md) adds inline permission and verified Windows actions. [Nine synthetic chat turns](outputs/studio-engine-kit/chat-control/turns.json) · [Check the evidence](outputs/studio-engine-kit/chat-control/verify.py).

[Studio C2 computer use](outputs/studio-operator.md) follows a local assistant from an offered action to a verified outcome. [Explore the choices](outputs/studio-engine-kit/computer/index.html) · [Skydive and Windows research](outputs/studio-engine-kit/computer/technical.md) · [Replay synthetic cases](outputs/studio-engine-kit/computer/README.md).

[Studio C1.1 availability](outputs/studio-availability.md) compares direct and deferred tools across chat types, including an explicit opt-out and a restart. [Offline check](outputs/studio-engine-kit/availability/verify.py).

[Updating interactive results](outputs/studio-actions.md) covers verified calculator changes, playable boards, timing and [twelve regradable decisions](outputs/studio-engine-kit/actions/positions.json). [Computer-use design](outputs/studio-computer-use.md) carries the reusable parts forward.

[One Studio with per-chat context](outputs/studio-chat-context.md) supersedes the workspace split. The local composer now selects Auto, 32K, 64K, 128K or 256K with a shared library and on-demand engine switching.

[Live 4060 results and Reading workspaces](outputs/studio-reading.md) cover restart accuracy, interrupted writes, two 128K projects and a 256K trial. [Explore](outputs/studio-engine-kit/live/index.html) · [Check the data](outputs/studio-engine-kit/live/README.md).

[Studio checkpoint and interactive view trial](outputs/studio-checkpoints.md) separates CPU checks from the pending GPU comparison. [Engine source changes and reproducibility](outputs/studio-engine-kit/idle/README.md).

[RTX 4060 inference and context comparison](outputs/studio-engines.md) uses identical abliterated Qwen weights across the daily engine, the Unsloth beta backend and optimized RustingStrata. [Explore the timings](outputs/studio-engine-kit/index.html) · [Rebuild the test inputs](outputs/studio-engine-kit/README.md).

[Studio research and source verification](outputs/studio-research.md) compares the same student on eight repeated projects and records live public page checks. [Inspect the replay kit](outputs/studio-research-kit/README.md).

[Memory, corrections and the Studio interface](outputs/studio-continuity.md) records the fresh-start policy, the four-chat preference pilot, two projects with two manual compactions each, and the remaining long-context checks.

[Local image generation and visual input](outputs/studio-media.md) covers both image models, same-chat variations, a video sequence, phone access and the delay when text inference returns.

[Session handling, registered images and tool results](outputs/studio-status.md) describes the current development app and verification limits. The personalized application and user histories remain local.

## Web retrieval before model inference

A separate CPU-only reader opened six public documents together and exposed all 3,148 indexed blocks through local navigation. Specialist directories improved the target count from 1 to 9 of 12 selected searches. Three general targets remained missing. No model ran and the everyday application still uses its existing tools.

[Report](outputs/Qwen4-web-research/report.md) · [Interactive comparison](outputs/Qwen4-web-research/explorer.html) · [Methods](outputs/Qwen4-web-research/methods.md) · [Offline audit](outputs/Qwen4-web-research/README.md)

## Qwen4 sampling on the desktop

[Windows session picker](work/qop32/README.md) · Daily and Sampling share history. Role Trial and the weight experiments have separate launchers.

Greedy 10/12, thinking sampler 29/36 across three seeds. Per set 468 vs 605 seconds. Same installed SC117 weights and RustingStrata 1.8.0. The comparison checked actual sampler settings, real project files and tool results. The normal configuration remains unchanged.

[Report](outputs/Qwen4-sampling/report.md) · [Explorer](outputs/Qwen4-sampling/explorer.html) · [Outside review and precision audit](outputs/Qwen4-sampling/review-audit.md) · [Recheck](outputs/Qwen4-sampling/README.md)

## Integrated assistant comparison

On 32 new Desktop projects, the original checkpoint and R4 each finished 24. R4 took 16 minutes 28 seconds, compared with 18 minutes 2 seconds for the original. Integrated R4 finished 19 despite having the fastest median. Six timeouts accounted for more than half its total time. The original remains the daily setup. R5 is on hold.

[Findings](outputs/Qwen4-integrated/report.md) · [Interactive comparison](outputs/Qwen4-integrated/explorer.html) · [Methods](outputs/Qwen4-integrated/methods.md) · [Local verification](outputs/Qwen4-integrated/README.md)

## Student R4

Can Qwen keep using the right source when a competing record arrives? R3 passed 48/64 subjects in both record orders. The four-block R4 passed 55/64, gaining 7 and losing 0. Starting with neither record, R3 finished 56 and R4 finished 57 of the 64 lookups. All seven R4 misses began in the local archive when the request called for public information. The original SC117 remains in daily use.

R4 trained 483,328 coefficients across 15 projections on the 8 GB desktop. The [report](outputs/Qwen4-student-r4/report.md) distinguishes the effect of weight changes from a separate tool parser repair. Explore all three trained variants, each action and evidence record, or replay the calculations offline.

[Interactive results](outputs/Qwen4-student-r4/explorer.html) · [Methods](outputs/Qwen4-student-r4/methods.md) · [Activation experiments](outputs/Qwen4-student-r4/authority.md) · [Teacher selection](outputs/Qwen4-student-r4/teachers.md) · [Verify](outputs/Qwen4-student-r4/README.md)

## Student R3

The original model finished 47 of 64 new synthetic lookups, complete-trajectory R3 finished 53, and an answer-only update finished 25. R3 took 110 seconds vs 146 for the original. R3 gained thirteen outcomes and lost seven. The uncertainty interval on exact delivery includes zero. After crediting correct answers with extra explanation, the difference narrowed to two projects.

We used the existing edited prefix and trained nine projections in the last two blocks at higher precision on the RTX 4060. Four teacher models supplied checked queries. The [study](outputs/Qwen4-student-r3/report.md) distinguishes tool choice from reading competing records. The original remains the daily model.

[Interactive results](outputs/Qwen4-student-r3/explorer.html) · [Training procedure](outputs/Qwen4-student-r3/methods.md) · [Teachers](outputs/Qwen4-student-r3/teachers.md)

## Student R2

We jointly trained 835,584 low-rank coefficients on the installed checkpoint and loaded the resulting 24 Q8 projections across 12 blocks on the RTX 4060. The daily model remains unchanged.

On a new 64-scenario comparison, first-tool accuracy went from 40 to 47 correct choices. Exact supported answers went from 43 to 47. Each scenario also had two tool-free reading questions. The 384 responses across both models still describe 64 scenarios. The [report](outputs/Qwen4-student-r2/report.md) separates choices, support and uncertainty from the earlier 40-position development improvement.

[Compare the runs](outputs/Qwen4-student-r2/explorer.html) · [Training and controls](outputs/Qwen4-student-r2/methods.md) · [Check the sample size](outputs/Qwen4-student-r2/power.json)

## Does a separate review earn its time?

The [selective assessment study](outputs/Qwen4-selective-assessment/report.md) ran 16 new synthetic evidence projects four ways on the same RTX 4060. Ordinary Qwen delivered 13 in 369 seconds. Immediate review delivered all 16 in 276 seconds. Selective review cut the number of reviewer calls from 21 to five and finished in 217 seconds. A short reminder delivered the same 16 in 209 seconds without a second model call. All four conditions made extra unsupported claims on two projects.

Two search loops explain most of the time advantage. See the [interactive results](outputs/Qwen4-selective-assessment/explorer.html), [controls and methods](outputs/Qwen4-selective-assessment/methods.md) and [eight further adaptive projects](outputs/Qwen4-selective-assessment/adaptive/results.json). The first experiment uses fixed expert placement. Keep the follow-up separate. The daily model is unchanged.

## Earlier live evidence assessment

Can a short, separate call help an agent finish from the evidence it already has? On 12 new synthetic projects, ordinary continuation delivered 8, review with history delivered 11, and independent evidence review delivered 11. The independent version took 233 seconds against 269 for ordinary continuation. One avoided timeout drove the advantage. On the eight common successes it added 33 seconds. The daily assistant remains unchanged.

[Read the December 15 report](outputs/Qwen4-live-assessment/report.md) · [Explore the decisions](outputs/Qwen4-live-assessment/explorer.html) · [Compare a teacher](outputs/Qwen4-live-assessment/teacher-guide.md)

## Earlier adaptive replication

The same edited SC117 Qwen4-35B-A3B UD-IQ4_XS checkpoint ran 18 new projects using ordinary adaptive expert placement and three reasoning policies. Each job had a 90-second limit.

| Policy | Delivered | Elapsed | Correct jobs/min |
|---|---:|---:|---:|
| Always Extra High | 13/18 | 585.3 s | 1.33 |
| Always direct | 12/18 | 419.4 s | 1.72 |
| Choose effort once | 12/18 | 502.9 s | 1.43 |

The earlier selector advantage did not replicate. The most promising change was preserving table labels and source links. On four deliberately difficult source tasks, the ordinary reader delivered two verified answers and the structured reader delivered four. That result needs independent replication.

Read the [report](outputs/Qwen4-evidence-policy/report.md), [methods](outputs/Qwen4-evidence-policy/methods.md), [trial table](outputs/Qwen4-evidence-policy/attempts.csv) and [prior fixed-placement comparison](outputs/Qwen4-phase-two/report.md). The [baseline](outputs/Qwen4-program/report.md) includes the 131,072-token archive check. These are local pilot studies. Broad parity with GPT-5 or Claude Opus 4 remains an open question.

## Verify the records

Clone the repository and run the following command from the root with Python 3.11 or newer.

```sh
python -I -B -S scripts/verify.py
```

The audit uses the standard library and runs offline. It checks the study indexes, experiment receipts, measurements, recorded outcomes and file digests. The baseline check covers the released catalog and labels. The private source history is intentionally absent. No model, API keys, GPU or paid services are required.

To explore the results interactively, open [OPEN.html](OPEN.html) in a browser from your local clone. The [adaptive replication viewer](outputs/Qwen4-evidence-policy/explorer.html) has seven views. GitHub displays the HTML source when browsing files.

## Repository guide

| Directory | What to use it for |
|---|---|
| [outputs](outputs) | Read reports, inspect frozen inputs, review results and open the offline viewers. |
| [work](work) | Trace the original research drivers and analysis programs. Start with [web retrieval](work/qop31), [the sampling trial](work/qop30), [the integration trial](work/qop29), [Student R4](work/qop28), [Student R3](work/qop27), [Student R2](work/qop26), [selective assessment](work/qop25), [the live reviewer](work/qop24) or [the effort selector](work/qop21/policy21.py). |
| [Local agent](outputs/Qwen4-local) | Study the Windows host, scoped tools, desktop bridge and launch scripts. |
| [App reference](app-reference) | Review the example configuration, working instructions and skills. |
| [Curriculum](outputs/Qwen4-training-data/curriculum-map.md) | Explore 108 coverage targets and the candidate data sources. |
| [Feedback rubric](outputs/local-RLHF-rubric-v1.md) | Keep human preferences, automated checks and instructor judgments separate. |

## Scope

This is a research repository. The live desktop installation stays on the original computer. Running the historical GPU drivers requires the matching binaries, model files, local environment and isolated profiles. Some drivers can unload an existing local inference service. Start with the offline audit above.

Weights, caches, personal conversations, credentials, account state, private media, human feedback exports and unopened evaluation reserves stay outside Git. Some older reports refer to separately stored artifacts. See [what is included](docs/repository.md), [contributing](CONTRIBUTING.md) and [third-party notices](NOTICE.md).

Uses RustingStrata by Vasyl Trefilov.
