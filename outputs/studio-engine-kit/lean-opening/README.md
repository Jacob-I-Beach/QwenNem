# Studio opening and model returns

[Interactive viewer](index.html) · [Study and limitations](../../studio-lean-opening.md)

Use the first two switches to separate the cost of tool descriptions from the skill list. Select a different model to see tokenization change. The action table has two interpretations for the ambiguous filename request. This page uses embedded data, with no inference, network request, API token or installed app needed.

## Offline checks

In this directory run `python -I -B -S -X utf8 validate.py`. Only Python 3.10 or newer and its standard library are needed. The check recomputes totals and deltas, compares the dashboard data to the records, checks the release outcomes, and tests expected cache hits and invalidations.

| File | Interpretation |
|---|---|
| [parts.json](parts.json) | Exact local token counts for both models, standalone and project, with each field change and both together. Counts are differences under sequential group removal. The controlled requests and live chats have slightly different lengths. |
| [actions.json](actions.json) | 12 synthetic requests per model and condition. The first-action grader checked a required argument or a short reply locally. Raw arguments and model output are omitted to keep machine paths and internal reasoning private. The offline replay uses the recorded decisions. It cannot independently recover omitted arguments. |
| [turns.json](turns.json) | Six paired end-to-end replies from Studio, plus an extra failed identity lookup on the development build. Each engine request has total input, reused positions, generated count, prefill and decode milliseconds and the separate counter result. The overall clock includes application and switch overhead. |
| [cache.json](cache.json) | Seven isolated worker launches, with two input changes and one damaged file. The original prediction for the suffix revision is retained. Actual token positions determine whether that prediction was appropriate. |
| [application.json](application.json) | Final local smoke check, tested engine identifiers and counts. Additional receipts are separate from the primary results. |

The 12 paired first decisions come from an isolated function-call screen, with neither a live web search nor real file effects. Ordinary chat integration and final project checks used a packaged Windows service and a local browser driver on synthetic conversations. The installed Windows app, weights, prompt traces, private session journals and compiled executables remain local. This study does not measure flagship parity, safety across arbitrary applications or long-context retention.

Uses RustingStrata by Vasyl Trefilov.
