# Asterwick · Teleonomic

[![Verify published research](https://github.com/Jacob-I-Beach/QwenNem/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/Jacob-I-Beach/QwenNem/actions/workflows/verify.yml)

How much work does a local assistant lose when another chat interrupts it? What happens when you change the document before you return? This repository contains runnable diagnostics, anonymized results and engineering notes from a Windows assistant running on a consumer PC.

**Phase 7D.1 · [One slip, two models](outputs/asterwick-7d1.md)** · [Replay a correction across two compactions and a model switch](outputs/asterwick/7d1/index.html) · [Recreate the 128K test inputs](outputs/asterwick/7d1/README.md)

**[What the app can handle without a model](outputs/asterwick-interface.md)** · Reading position, draft controls and verifiable activity in the development client.

**Phase 7D · [Resume a job after a lost reply](outputs/asterwick/7d/README.md)** · [Interactive casebook](outputs/asterwick/7d/index.html) · [Results](outputs/asterwick-7d.md) · [Decision tests](outputs/asterwick/7d/assessment/README.md)

**[Run the paired interruption test](outputs/asterwick/7c/README.md)** · [Read the results](outputs/asterwick-7c.md) · [Explore the timings offline](outputs/asterwick/7c/index.html) · [Report a reproduction](docs/reproduction.md)

[![Paired return timings and answer checks](docs/return-time.png)](outputs/asterwick/7c/index.html)

## Try it in a minute

Open **[OPEN.html](OPEN.html)** from a local checkout. Or use Python 3.11 or newer to run the single-file self-test from the repository root.

```sh
python -I -B -S scripts/recovery.py
```

The default run uses synthetic fixtures and makes no network calls. For a real measurement, the [guide](outputs/asterwick/7c/README.md) uses two fresh runs of a compatible local server. It separates side-question time, cost of returning, changes to the source and answer accuracy. The optional report works without a hosted service.

**What you get here.** Teleonomic is the research organization and Asterwick is the assistant. Qwen and Inkling are models used in the trials. The public research kit includes the tests and findings. The daily Windows application, models, accounts and personal history stay separate. Qwen Studio and Qwen'Nem are historical names.

## One interrupted save

Two clients try to resume the same change. A signed revision replaces the original value and a manual edit arrives after a lost acknowledgment. The offline example checks the journal after two compactions. It uses disposable files. The result distinguishes a proposed change from its observed effect.

```sh
python -I -B -S outputs/asterwick/7d/replay.py
python -I -B -S outputs/asterwick/7d/replay.py --events outputs/asterwick/7d/example.json
```

[Try a different future](outputs/asterwick/7d/research/README.md) · [Check the source edition](outputs/asterwick/7d/evidence/README.md) · [Compare candidate model profiles](outputs/asterwick/7d/product/README.md) · [Plan independent tests](outputs/asterwick/7d/assessment/plan.md)

## Start with a problem

| What you’ve encountered | What you can try |
|---|---|
| Why does my assistant keep consulting the wrong record? | Try [eight paired decisions on your own model](outputs/asterwick/7ab/README.md#h-try-a-reply-and-a-record-on-equal-terms). The default self-test works offline. |
| How can I keep two revisions on the same PC? | Inspect the [archive comparison](outputs/asterwick/7ab/index.html#books) and the [admission rule](outputs/asterwick/7ab/coverage.rs). |
| My model keeps rereading a long project. | Measure [the delay after a second chat](outputs/asterwick/7c/README.md), or use the [earlier single-server diagnostic](outputs/studio-engine-kit/runtime-phase6/README.md). |
| Two models give different answers after a handoff. | Inspect the [communication and length-transfer experiments](outputs/asterwick/README.md). They run on CPU with synthetic data. |
| A promising improvement disappeared on my hardware. | Open the [offline register](outputs/asterwick/index.html) locally and filter 58 decisions by branch or trigger. |
| I want to evaluate the underlying research. | Read [25 research references and competing explanations](outputs/asterwick/representations.md) and [the hardware and migration plan](outputs/asterwick/architecture.md). |

## Explore the research

- [Current project brief](outputs/local-assistant-project-brief.md) and [roadmap](outputs/local-AI-master-roadmap.md) cover the installed configuration, unresolved findings and next questions.
- [What changed after a tool result?](outputs/asterwick-7b2.md) separates selecting a good answer from executing a valid operation and reporting the actual effect.
- [Why did it repeat a whole response?](outputs/asterwick-7b1.md) compares a generation retry with a narrow evidence correction.
- [Does a weight update survive deployment?](outputs/studio-d3.md) tests an apparent gain on new projects with changed tool formats.
- [All 56 study areas](docs/studies.md) · [Code-to-study map](docs/replication.md) · [Earlier project history](docs/history.md) · [Architecture](outputs/asterwick/architecture.md)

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
