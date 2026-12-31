# Replay Studio Runtime Phase 5

[Open the data viewer](index.html) · [Read the decision](../../studio-runtime-phase5.md) · [Study design](methods.md)

From this directory run `python -I -B -S validate.py`. Python 3.10 or newer is enough. The offline check verifies the generated project fixtures, pins, measured requests and outcomes, return counts, scoring arithmetic, source cases, transport checks and embedded dashboard data without contacting a service.

| Files | Meaning |
|---|---|
| [Project generator](projects.py), [matrix](matrix.json), [live](live.json) | Two invented projects with independent expected file states, six real Studio runs, cryptographic build fingerprints, native usage, timing and checked effect summaries. |
| [Controlled](controlled.json), [scope](scope.json) | Search regression cases, retained earlier results and direct plus wrapped tool decisions. Each summary labels its source. |
| [Queries](public-queries.json), [old](old.json), [new](new.json), [shipped](shipped.json) | Public question set, installed results, first candidate and final replay. The development label “shipped” refers to the search module, independent of the experimental inference worker. |
| [Questions](questions.json), [source list](sources.json), [answer key](key.json), [guide](answer_guide.md), [reading](reading.json) | Known-source questions with predeclared exact evidence checks. Keep the key out of model input. Original pages are linked in the guide. |
| [Transport](transport.json) | Baseline and candidate loopback experiments with simulated workers. The timing repetitions are engineering checks using the same scenarios. |

This is a reduced evidence package. It verifies the internal consistency of the published records. The private application sources, model binaries, logs, user messages, authorization values and original fetched bodies are excluded. These projects are development material and must stay outside any independent release assessment. No trained model or preference data is implied.

[Final verification](final.json) covers the two real cancellations, the separate second client and the Qwen source-audit comparison. The quoted receipt answers are from purpose-built public-document exercises. They do not contain personal material. The final offline reader replay uses the same primary page body as the live check.
