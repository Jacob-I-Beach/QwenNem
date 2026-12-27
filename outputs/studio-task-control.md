# C2.3 · Fewer interruptions and a verified handoff

December 26, 2026 · Local Windows · SC117 · RTX 4060 · High · Auto at 128K

[Interactive replay](studio-engine-kit/task-control/index.html) · [Recorded turns](studio-engine-kit/task-control/turns.json) · [Verification](studio-engine-kit/task-control/README.md) · [C2.2](studio-browser-view.md)

**The clearest result was fewer approvals at equal observed correctness.** The same four warm browser tasks required nine decisions with the C2.2 control and six on each of two C2.3 runs. The later run finished faster, while the first was slightly slower. Both interrupted tasks preserved a manually typed note, paused before the button press and completed the remaining action exactly once on resumption.

## Matched comparison

The four tasks were a section lookup, choosing a route and displaying its departure, changing direction in the same browser, and checking whether an option existed without changing it. Both applications used the same local checkpoint, hardware and effort. The first short text rewrite started each run and served as a warm-up. The separate interruption and second-tab cases are outside this comparison.

| Warm task, seconds through the UI | C2.2 | C2.3 | C2.3 repeat |
|---|---:|---:|---:|
| Bridge notice | 19.72 | 19.16 | 21.75 |
| Select Hill and display the result | 21.97 | 17.81 | 17.50 |
| Change to Orchard and check the new result | 17.93 | 20.09 | 12.90 |
| Check the unavailable Harbor option | 9.76 | 13.12 | 8.29 |
| **Total time** | **69.38** | **70.18** | **60.44** |
| Internal turn duration | 62.70 | 62.77 | 53.66 |
| Answers correct | 4/4 | 4/4 | 4/4 |
| Permission decisions | 9 | 6 | 6 |
| Requested tool calls | 9 | 8 | 9 |
| Foreground output tokens | 1,198 | 1,407 | 985 |

The model identified the Thursday 16:52 reopening despite the earlier ticket cutoff. It reported 12:37 on platform 8 for Hill, then 17:46 on platform 9 for Orchard. It found no Harbor option and left the form unchanged. A separate read of the test page recorded the selected option, displayed result and actual events. The previous departure remained visible between selection and button press. A correct option alone would have been insufficient.

The host observed 15,995 and 16,009 input positions on the first rewrite in the two builds. The second C2.3 run also had 16,009. None used tools. These are full prompt sizes for one short task. They do not establish a fixed schema cost.

## The new permission boundary

Open and switch offer optional text reading, find and scrolling for the current document through this reply. The one-time button remains available. The scoped approval does not cover images, form edits, subsequent navigation or another conversation. A different document, an intervention or a new request invalidates the previous authority. The same page can still have dynamic content. Treat a fresh read and a cached observation as different kinds of evidence.

A model may propose a dropdown selection and an exact eligible button from the same observed controls. The card shows both. The host verifies the selection, checks the live session again and needs a short-lived, one-use continuation from the worker to press the approved button. Both steps count against the budget. The sequence can stop partway through. There is no blanket permission to click, fill fields or complete transactions. A site can act on the first step alone.

The same worker can survive a recoverable interruption. A compact in-memory checkpoint lasts up to 20 minutes in the host and never grants access. The browser itself can expire after ten minutes of inactivity. Status can report a recent step after the tab is gone. A worker being available does not prove what is still on screen. Fresh controls require an approved read. Restarting the application ends these in-memory records.

## Interruption and recovery

The test driver supplied trusted keyboard input to an unrelated notes field after Museum had been selected. Both trials showed Museum selected while the previous Orchard result remained visible. The host withheld the button press and recorded a partial outcome. The model then requested status without page access. When the operator asked it to resume, it checked the selection and pressed the button once. The displayed result became Museum at 16:23 on platform 2. The note remained intact. On both runs a second tab provided the platform 11 notice for Hill. Returning to the first tab recovered the Museum result with the note preserved. A declined new tab ended each run with a visible status and no subsequent model request.

One repeat answer inferred that the tab was still on that page from a status-only receipt. The fixture happened to be unchanged. The receipt certified the previous action and the availability of the worker. It did not certify the current page. Preserve this overstatement as a judgment failure. The next useful contrast is a user changing the page before asking for status, then requesting a current answer.

## What changed during testing

When the model was asked to change the route, the first candidate attempted an expired control before refreshing. The broker rejected it without an effect. The same pattern appeared during the later interruption test. The revised broker recognizes a reference from the previous view of this tab and offers an approved read only. It discards the requested edit, including the second step. The next proposal must use fresh controls and receive its own approval.

The repeat used a direct read on the Orchard change, so the faster time there cannot be attributed to the intervention. On the Museum case the expired reference did occur. The first requested selection became a read only. The new selection then ran after review. The student requested two operations instead of three on this turn. The offline replay distinguishes the requested operations from actual browser events. The repeated guide lookup used an extra scroll and text read under the same authorization, another place where tool judgment can improve.

## Evidence and limitations

The study contains 27 development turns and 71 model requests. All three used native Studio chat in isolated profiles on one desktop. The test driver scripted human approvals, chose turn-scoped reading where available and injected keyboard input on the controlled page. Edge ran with a synthetic transport. The control and first candidate were separate profiles. The repeat reused the candidate profile after restarting and used new chats. Server receipts for each foreground request were matched to the transcript's token counts. A fixed native stop message is credited to the host. No blind human ratings, personal pages, phone test, remote inference or weight updates were involved.

These four matched tasks cover two fixture pages, in a fixed sequence. Neither the timings nor the successful handoffs establish broad model improvement. The guards catch tested keyboard, pointer, wheel and document changes. They cannot make a browser action atomic with a human intervention. Uncertain effects require a fresh check. Rich websites, authentication, arbitrary Windows applications, long idle states, compaction, and intervention after dispatch need separate trials.
