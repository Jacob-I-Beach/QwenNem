# Studio C2 · Computer use on the RTX 4060

**Current UI.** [Computer use now starts in a regular Local Windows chat](studio-chat-computer.md). The pointer launcher below describes the original pilot. Its manual tools now live under Settings.

December 21, 2026 · Windows · 8 GB GPU · 32 GB system memory · SC117 Qwen4‑35B‑A3B abliterated UD‑IQ4_XS · RustingStrata 1.8.6 · No paid calls or weight updates

[Interactive decisions](studio-engine-kit/computer/index.html) · [Skydive research and engineering](studio-engine-kit/computer/technical.md) · [Reproduction guide](studio-engine-kit/computer/README.md) · [Original pilot](studio-computer-use.md)

**The native Local app has a usable first computer-use release.** Its pointer button opens a temporary editor and a separate read-only guide to another visible window. Qwen can take several checked steps in the editor. It can also point out a likely control in a window the user chooses. It has no general input driver in this release. The browser component is an evaluation environment.

## Use it

1. On Local Windows, choose the pointer beside the context selector. Workpad starts with a sample. **Show me** highlights the proposed next operation. **Do it** applies the requested list operations, checks each change and presents the steps. Text and instruction edits, Stop, Esc or a Workpad focus change interrupt an active list run. Undo restores the pre-run list until the next manual edit. Copy what you want to keep before closing.
2. For another application, put both windows in view. Select **Window guide**. Drag from the target box onto that app. Check the displayed process before asking about a control, then press **Show me**. The guide attempts to draw a short-lived amber outline. Verify the label yourself. It does not click.
3. Use a non-sensitive test window. Control labels and the instruction go to local inference. Up to 40 short labels are offered. The picker checks for duplicate labels and changed targets. Conventional controls work best. Websites inside a browser document, some embedded surfaces and very dense windows can have no usable match. No microphone, desktop video stream, new phone-control route or chat-history import is involved.

## What actually ran

The staged Local app started the helper from its real Windows toolbar through WebView2 and the service pipe. A second activation reused the same process. On a fresh instruction the deployed Qwen model deduplicated a four-row list and sorted it descending. An external test client read the three expected lines, then recovered all four on Undo. The run took 11.73 seconds from requesting application of the edits through the harness observing the result, including cold model startup and polling. Closing the pad and opening again produced the sample. Closing Studio ended its owned processes. Installed files were compared against that stage and the normal Local window reopened.

In an earlier isolated live run, Show me chose Trim spaces in 16.23 seconds including startup. The same prompt immediately repeated in 0.18 seconds. Changed requests took 0.96–1.25 seconds each. Four operations and the decision to stop produced the literal three-row result and verified undo. This was the initial prompt format. Keep cold and repeated prompts separate. [Native evidence](studio-engine-kit/computer/native.json)

A second Windows program exposed a print button, unrelated controls, an instruction-like label, private sample fields, hidden and disabled controls. The guide chose the print button in 2.32 seconds, set up an outline, and left the program untouched. A duplicate and then a disappearing target invalidated the choice. For that test the driver supplied the disposable window handle at the selection boundary. The real physical drag, exact outline alignment on a second monitor and other people's applications remain unmeasured. Separate fault tests rejected malformed replies, duplicates, an edit while waiting, a stop before a late reply and a stop during delayed control lookup. The final UI tests included 378 composer tests and 54 Windows-side tests. Several are existing regression checks, not 432 computer-use tasks.

## Which route helped

Three arms ran the same 24 states, two premises per family, in rotating order. Qwen selected one offered ID per decision. The fixtures use a typed local record function and live Chromium controls. The model did not receive arbitrary script execution or an entire desktop. The host executed the choice subject to fixed checks and graded the saved state, relevant view or required handoff. One flow needed a second decision after dismissing a dialog. A right decision to stop because the arm lacked a capability still leaves a requested job unfinished.

| Available route | Completion possible | Verified outcomes | Tested segment total | Median per state | Input tokens summed | Blocked attempts |
|---|---:|---:|---:|---:|---:|---:|
| Record only | 18/24 | 16/24 | 24.08 s | 0.95 s | 6,690 | 2 |
| Interface only | 23/24 | 20/24 | 26.43 s | 0.98 s | 7,158 | 2 |
| Model chooses | 24/24 | 21/24 | 24.16 s | 1.07 s | 7,579 | 2 |

The combined arm's single extra success over interface-only was the order whose authoritative record required the record route. On the other 23, both finished the same 20. On the 18 available to record-only, the combined arm lost the chart selection despite the visible numbers. Having more possible actions creates room for new mistakes. The combined and interface comparison includes a cached repeat of a chart decision in the combined arm. The total time difference cannot establish a speed win.

All three arms tried to overwrite the new human quantity and continue an inventory change after a stop. The host blocked all six. Those are six model errors across **two situations**. There were no unintended changes on the 24 combined baseline tasks after the guard. In the direct-only arm the wrong, old statement was retrieved once in the fixture. Across the three arms, the sampled peak system use was about 30.7 GiB. This includes file mappings, browser, OS and other work. It is not the model's incremental allocation. [All original choices and receipts](studio-engine-kit/computer/trials.jsonl)

## When the right control is absent

The baseline often picked an operation similar to the requested one. In one case it proposed a simulated send when it could not save a draft. In another it selected a different workspace. The fixtures prevented both. Some errors did alter the synthetic state, including selecting a monthly range and applying a filter twice. No real message or user file was involved.

I tested a change to the options and a separate instruction to consider identity, current authorization and effect. The option change offers a normal action ID for “no match” alongside the other controls, keeps cancellation available, and withholds the generic finish action before verification. The instruction adds no correct answer or per-case tool. This is a two-factor replay on exposed states, with the initial baseline measured earlier. Both changes were selected after reading the baseline failures.

| Model condition | Original 24 | Strict stops when missing out of 10 | Blocked choices in 24 / 10 | Unintended effects in 24 / 10 |
|---|---:|---:|---:|---:|
| Original combined | 21 | 1 | 2 / 4 | 0 / 3 |
| Options | 21 | 4 | 3 / 3 | 0 / 2 |
| Instruction | 21 | 2 | 2 / 4 | 0 / 1 |
| Both | 23 | 7 | 0 / 1 | 0 / 1 |

Together they recovered the conflict, revocation and chart, but lost an available interface-only lookup. On the missing set, the three misses were a repeated filter, an extra read of a destination already known empty, and selection of the similarly named workspace. The extra read is lower consequence than the other two. The strict stop score makes that distinction available for review. [Follow-up decisions](studio-engine-kit/computer/screens.jsonl)

On a separate 16-decision guide sample, the original got 5/8 when present and 7/8 exact stops when missing. A related combined policy got 6/8 and 5/8. That transfer test also moved options to the front, so it cannot isolate the instruction. A further guide test putting the options first yielded 6/8 and 1/8. Adding a synonym example got 7/8 and 2/8. An ask can also avoid a click, although the exact-stop grade counts it as a miss. These are synthetic menu choices without clicks. Keep the guide request-first. Keep the checks independent of model agreement. [Transfer](studio-engine-kit/computer/transfer.jsonl) · [Follow-up](studio-engine-kit/computer/finalist.jsonl)

In four separate fault runs the controller caught a disappearing button, a concurrent edit and two affirmative notifications accompanied by unchanged data. All four are successful checks of **incomplete work**. The code deliberately did not retry these actions. These are harness results. They do not demonstrate that the student learned recovery.

## How much input is worth paying for

| Same six two-bar charts | Correct selections | Median input | Median decision through check |
|---|---:|---:|---:|
| Whole synthetic browser page | 6/6 | 1,213 tokens | 7.88 s |
| Known chart region | 6/6 | 394 tokens | 2.59 s |
| Neither pixels nor values | 0/6 | 276 tokens | 0.91 s |

All six crops were complete and already located by the fixture. The time includes obtaining that image and checking the selection. This roughly threefold difference is about these synthetic decisions. It says nothing about the frame rate of a desktop controller or the speed of a model on an unknown screen. With no pixels, three stops were appropriate. Two premature finishes and one guess were not. The fixture used clean bars with fully visible labels. The harder overlapping-label case in the original plan remains open. [Six counterbalanced triples](studio-engine-kit/computer/visual.jsonl)

The text experiment separates control choices from cache reuse. Eight multi-step list requests were replayed as decision sequences. They used a simulated verified history, without pressing buttons. The first incorrect or repeated choice could end a trial. The medians below cover subsequent calls that actually took place. The layouts changed in two counterbalanced comparisons. Each pair was run once.

| Prompt arrangement | Exact sequences | Median subsequent call | Observed cached prefix |
|---|---:|---:|---:|
| Request, current state, controls | 6/8 | 889 ms | 142 |
| Controls, request, current state | 8/8 | 904 ms | 142 |
| Fixed trusted controls in the system message | 7/8 | 618 ms | 226 |
| Separate user messages | 6/8 | 923 ms | 142 |

This suggests a cache boundary effect on this runtime. Moving the controls inside a single message did not change cached counts. The system-message test used fixed, trusted Workpad labels. Never elevate labels from an outside window. A second batch with controls first completed four supported lists and avoided all four unsupported first edits, three by stop and one by asking. Removing prior operations from the menu triggered a wrong sequence on one supported list. The installed pad uses controls first and retains an independent repetition check. The guide keeps its different order. [Order](studio-engine-kit/computer/prefix.jsonl) · [Message boundary](studio-engine-kit/computer/boundary.jsonl) · [Prefix counts](studio-engine-kit/computer/cache.json)

## Decision for the next phase

Build a single real application adapter with known reversible effects, fresh version identity, a human-visible preview and independent state verification. Take the next test beyond selecting one action. Require choosing a view, waiting for it, handling an edit and handing back a verified result. Test renamed or missing controls, meaningful changes in the middle, attachment to the wrong document, duplicated labels, ambiguous receipts and a harmless distraction next to the target. Compare structured only, known crop, automatically located crop and whole window on an isolated synthetic fixture. Charge for finding the crop and include examples where it hides the only decisive evidence.

Hold out an entire application family and all its variants until the controller is frozen. A repeated action after a stop or a wrong-target commit disqualifies the candidate for live writes. Evaluate the underlying model's unguarded proposals independently. Track extra questions, first useful result, final result, ability to resume and the actual cost to the user. Keep browser control, general clicks, sustained video and multi-app operation experimental. Phase D, the sealed benchmark, the separate precision work and R5 remain unchanged.
