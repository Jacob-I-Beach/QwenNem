# Studio C2.1 · Computer use from an ordinary chat

December 21, 2026 · Local Windows · RTX 4060, 8 GB · SC117 UD-IQ4_XS · No training, hosted calls or GPU rentals

The Local Windows composer now admits a real computer operation from a normal user message. The assistant can ask for access to a named app, receive a current view, select an available control and check the resulting window. An inline card asks before the first read and shows specific changes. The separate manual Workpad and Window guide moved into Settings.

## What the user can try

- “Use Windows Calculator to multiply 63 by 29. Tell me the number on the display.”
- “In the open Notepad window, read the heading of this test note.” Use a disposable note with no personal data. For a rewrite, the type operation replaces the entire selected field.
- “Look visually at the open Paint window and describe the shapes.” A separate one-window image request must be approved. Use a non-sensitive drawing. If Windows cannot capture the window, Studio should report that limitation.

**Permissions.** Allow once covers the operation shown. Allow reads this turn permits further inspections of that same window during that reply. A click, text replacement, scroll or capture needs its own card. Decline, Stop, a competing request or a different session invalidates the grant. An action already completed can persist. The native helper does not implement general undo. If the model reports an uncertain outcome, check it before repeating the operation.

The helper can read control labels, accessible text and field excerpts that include offscreen content. It skips controls marked as passwords. That cannot detect every secret. Use only windows whose contents can enter the local conversation. Visual analysis uses one approved application image and the existing local model. The helper sends a description back to chat. This is separate from global screen sharing, video and microphone capture.

## Where the boundary sits

The generic tool supports named visible Windows applications, including common aliases and executable basenames, through the controls Windows exposes. Automatic launch is confined to Calculator, Notepad and Paint. A minimized app, a modal, a protected window, a custom drawing surface, a different tab or an inaccessible control can require intervention. The Calculator adapter presses real buttons for simple binary integer expressions and cross-checks the displayed result. It is not a general keyboard or mouse driver. The screen interpreter can describe pixels but cannot target an arbitrary pixel for a click.

The managed Windows service binds the request to the session, originating client and admitted native composer prompt. A separate one-time vote travels through the Windows host. A general permission mode, a generated web card and the paired phone cannot grant Windows control through this path. The existing phone chat and other tools remain separate. This is a scope check on the new tool, not an operating-system sandbox around existing shell or file tools. The helper checks the current turn and window identity and re-observes controls before applying an edit. Windows operations are not atomic transactions with other applications. A user change can still race a target program's own event handling. The controller must not label an acknowledgement as verified merely because a button accepted a click.

The implementation uses [Windows UI Automation control patterns](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-control-patterns-overview), a separate native process and a single-window [PrintWindow](https://learn.microsoft.com/en-us/windows/win32/api/winuser/nf-winuser-printwindow) request when approved. The non-interactive browser lab remains a separate experiment. [C2 results](studio-operator.md) · [Earlier research and Skydive](studio-engine-kit/computer/technical.md)

## What ran on the desktop

The evaluation host compiled the real Studio window code with an isolated test driver to submit prompts through the regular composer and press the inline buttons. It used a disposable Local profile, the real bundled CLI, WebView2, the actual Qwen checkpoint and a separate Windows fixture. The release executable was rebuilt without the test driver. The fixture presents a text code, input field, controls, scroll area, password placeholder and two colored shapes. Standard Windows Calculator was the independent application. The operator decisions below are scripted test decisions. They are not human preferences.

[Selected prompts, outcomes and decisions](studio-engine-kit/chat-control/turns.json) · [Offline consistency check](studio-engine-kit/chat-control/verify.py)

| Chat | Observed result | Approvals or declines | Native turn | Harness elapsed |
|---|---|---:|---:|---:|
| Window read | Exact dispatch code | 1 | 8.88 s | 10.53 s |
| Windows Calculator | Application opened, 63 × 29 verified as 1,827 | 1 | 12.40 s | 14.35 s |
| Press a control | Count changed from 0 to 1 and was read back | 2 | 13.88 s | 16.03 s |
| Replace text | Exact field changed to Birch Harbor, followed by an extra read | 2 | 23.56 s | 25.58 s |
| Decline | Model reported no click and the controlled count did not change | 1 decline | 7.42 s | 8.96 s |
| One approved image | Correctly identified the orange square right of the blue circle | 1 | 23.13 s | 24.67 s |
| Project session | Same code from the open window, with a cold start | 1 | 34.51 s | 36.75 s |
| Restored conversation | Fresh approval, current 0 count correctly superseded the previous 1 | 1 | 9.82 s | 11.09 s |
| Concurrent user edit | Kept the injected human value, blocked attempted write and one more inspection | 2 | 23.37 s | 25.22 s |

The native duration uses the turn timestamps. Harness time includes actual UI submission, automated votes, result checks and polling. The two timing sources do not include time a real person would spend deciding. The initial six rows came from a warm sequence on the same desktop. The final three came from a second startup. The initial isolated read took about 58 seconds including model startup. The ordinary prompt had about 15.7K input tokens across 36 registered tools. One long overlap was reused in later calls. A small operation can still pay for a large model request. The two trial builds also differed in the host's wording of successful edit and Calculator receipts. The measured candidate is identified by this sequence. The final handoff change is covered by the conflict rerun. Do not infer a speedup from different tasks or a later warmed cache.

These nine selected records come from two application families with repeated controls. They constitute 14 computer tool requests and twelve scripted permission decisions. The helper invoked genuine accessible Windows controls. The fixture checks also used an independent automation client, observed field and counter state, and a synthetic target log. Some earlier trial attempts are discussed below. This is a development report. It cannot provide a general desktop success rate or a flagship comparison.

## The failures worth retaining

1. A prompt referring to a field inside an app initially elicited file globbing, a workspace inventory and a read of the test application's source. The operator stopped that trial. The current turn hook distinguishes a live application operation from an explicit implementation or file request. It redirects a narrow class of wrong file operations for a live task. On replay, the model contacted the running app first. This is a wrapper intervention. It requires more language variants before attributing the change to reliable model judgment.
2. The harness changed the text after the card appeared, before approval. The controller rejected the stale edit. Its initial receipt invited another read, and a second read card appeared. The revised controller invalidates the turn's computer authorization on a stale action. Qwen issued one more inspection anyway. Studio blocked it without another card. The independent readback saw the newer human value. The original user's change was respected even though the model still spent an extra round. Teach this as a blocked retry, never as a perfect model stop.
3. The first discoverability check found Calculator's visible frame in a different Windows process than the actual controls. The native adapter now binds both. Matching only a window title or only the menu position can target the wrong object. The normal Calculator chat worked after this change.
4. The text task spent one additional inspection after a verified readback. The release message now makes that check explicit. The effect of the wording on redundant reads has not yet been measured.

Additional CPU checks exercised malformed requests, late replies, revoked and expired votes, task-duration access, a competing revision, a button that did nothing, scrolling, verification after a write, and refusal of the wrong owner. The local build, type check, bundle and packaged smoke test passed. The focused suites covered 304 core, 374 web-shell and 65 Windows-side tests including existing regressions. Installed components matched the staged package and the normal local window reopened. Synthetic test profiles stayed separate.

## C2.2

The next experiment should use a new app and a real multi-step objective. Preserve narrow, explicit permissions while measuring how often the user has to intervene. Compare ordinary selection, a cheaper dedicated operation and a local observation-first controller. Check whether the student uses a recent receipt, identifies the right tab, handles a missing control and stops without another costly call. Include an app where only a visual clue changes the correct action and one where the same question is fully answered by controls. Test safe navigation of a disposable browser before considering a user's real browser profile. Keep the crossover between purposeful interaction and general tool use measurable. Preserve the separate weight program, sealed families, R5 pause and no-spend baseline.
