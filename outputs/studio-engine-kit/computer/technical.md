# How to make a local assistant useful at a computer

December 21, 2026  ·  C2 research notebook  ·  [Experiment and limitations](../../studio-operator.md)  ·  [Original design](../../studio-computer-use.md)

## What Skydive actually changes

A slow screenshot agent may wait for a decision, issue one action, request another image, transfer it and only then notice a changed screen. The screen can change again while that cycle is in progress. The significant product change is the overlap. OpenAI describes live desktop video reaching the model even while it is acting, direct audio input when speaking, work on both the inference and client paths, and on-screen annotations. It gives the user control of the mouse and keyboard. [OpenAI’s product and engineering description](https://openai.com/index/meet-skydive/) and [usage guide](https://learn.chatgpt.com/docs/features/skydive)

Three quantities belong on separate clocks.

| Clock | What starts and ends the interval | What the reference supports |
|---|---|---|
| Reaction | New information appears to a corresponding click | OpenAI reports 17× at Default and 26× at Fastest, relative to GPT-6.1 Terra Fast in the earlier interface. |
| Task | An OSWorld 2.1 task starts to its completion | Roughly 11 minutes to 2 at similar accuracy in OpenAI's account. The task ratio is about 5.5. |
| User experience | A person gives an instruction to a useful visible result, including cold start, review, interruption, correction and recovery | Needs its own measurement on the actual device and workflow. A speed tier and the displayed speed of a cursor affect different things. |

[Reported measurements](https://openai.com/index/meet-skydive/) · [Desktop operation and settings](https://help.openai.com/en/articles/20001745-using-skydive-on-mac-and-windows). We did not run that product, benchmark its Windows build, compare accuracy against it or inspect a proprietary binary. The publication does not establish a frame rate, private model topology, internal tools, token budget, specific training recipe or whether any of its engineering changes could produce those ratios here. The hosted product's data handling terms also do not establish an offline implementation.

The public [deployment addendum](https://deploymentsafety.openai.com/gpt-6-1-terra/skydive) describes fast synchronous checks with escalation to a more expensive reasoning stage. The transferable idea is to put a cheap check on the critical path before an action can be committed. The policies, models and guarantees of a hosted system do not transfer. Here the inexpensive checks are local program facts. Examples include whether a button belongs to the same view, an edit has overtaken a decision or a callback belongs to a closed run.

The [OpenAI API computer-use guide](https://developers.openai.com/api/docs/guides/tools-computer-use) distinguishes open-ended operation from choosing among known options. It recommends bounding execution and checking the actual result. This gives us a useful vocabulary for designing the control loop. It is a separate publication and supplies no evidence of how Skydive implements that loop. [Production workflow testing](https://openai.com/index/advancing-computer-use-with-ironclad/) motivates testing entire tasks and their exceptions.

## Which research transfers to this machine

| Reference | Design inference | A test which could disprove it |
|---|---|---|
| [Hybrid Computer Use](https://arxiv.org/abs/2610.41432) and [Microsoft implementation](https://github.com/microsoft/Hybrid-Computer-Use) | Combine typed application operations with accessible UI controls and pixels only where the meaning requires them. Short names can stand for versioned objects. | On apps with excellent data tools, a larger mixed menu could cause additional wrong choices. Compare the same tasks under all three menus. |
| [OSWorld-Human](https://arxiv.org/abs/2506.16042) | Treat planning and reflection calls as part of the latency budget. Count decision time separately from the actual event. | If the app's own delays dominate, reducing prompt length should have negligible effect on completed work. |
| [ScreenSpot-Pro](https://arxiv.org/abs/2504.07981) | Small marks on a dense screen merit a clear crop with a sensible margin. | A crop that hides units, a warning or a column header could induce a confident wrong result. The new chart test measures the favorable case of a known complete crop. |
| [Agent S2](https://arxiv.org/abs/2504.00906) | Separate the high-level goal from narrow actions and their evidence. A specialist can be an ordinary program. | A composed task may require global information the specialist lacks. Retest on document changes and a conditional approval spanning multiple apps. |
| [OSWorld](https://osworld-v2.xlang.ai/) | Preserve independent state-based grades and real execution. | Passing a short local decision under a frozen state predicts little about a long unfamiliar workflow unless replicated. |

## How the Windows path works

The original fork has driver sources and optional skills. The installed native Studio bundle did not have that general driver connected. The Local Windows app now owns one optional helper via the existing service. The trusted top-level host can request opening it. The launch event carries no prompt, app handle, filename, coordinates or executable. A user chooses the mode and request inside the native window. A second activation reuses it. The host uses a Windows job object, takes requests on a private pipe and binds them to the current helper. No extra model, permanent background capture process or public endpoint is required. The existing authenticated loopback manager borrows the active reading size while holding its engine lock. Normal chat still chooses its own size.

This is a boundary for this feature. It does not sandbox all of Studio, revoke its existing file and shell capabilities or imply that a whole PC is isolated. The [WebView2 security guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/security) informed the narrow bridge. Do not route form values, URLs or actions directly from a generated page into an operating-system primitive.

**Workpad.** The editable text remains in the pad. Qwen sees the instruction, line count, operation names and verified prior operations. It cannot reason about individual lines it has never seen. This is suitable for list transformations such as trimming, sorting and numbering. It cannot clean a CSV by semantic content or rewrite prose. There is no programmatic file export or clipboard monitoring. Copy a result before closing. Sorting is ordinal and case-insensitive. Duplicate removal compares exact strings in order. A multi-step run is reversible as a unit until a manual edit replaces the working version. A verified control effect does not establish that Qwen chose the user's intended operation.

The client looks up a named automation element in its own window on a worker thread. The specific invocation is tied to a one-use control generation. Stop, typing, loss of focus and a later request invalidate the old selection. The application compares the editor before applying a change, uses an accessibility invoke, then reads the editor value back and compares it with the expected string. That catches a missing click or concurrent edit. The transform and its expected output share an implementation, so the end-to-end test separately compares the final text to a literal expected list. The UI waits for an actual result and gives up on uncertainty. It never sends a second speculative write after a timeout. [Control patterns](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-control-patterns-overview) · [Threading](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-threading-issues)

**Window guide.** The user drags a target to one visible window, sees the application and process, then explicitly chooses Show me. The window handle, process identity and start time, position and local title comparison help bind the selection. Eligible controls must be exposed, enabled and visible. Input fields, documents, password controls and other processes are skipped. Up to 40 short labels can reach the local model. The title stays out of its prompt. A label can itself be sensitive. Choose a non-sensitive window. The native helper does not save these interactions to chat or personal memory. Treat instructions and labels as local inference data subject to normal engine caching. The guide does not read screens continuously.

The candidate menu is read back on the chosen target before an outline can appear. The runtime identity, label, geometry and uniqueness of the chosen control must match. An amber, non-activating outline is click-through and time limited. It rechecks the target while visible. A desktop accessibility tree can omit content or include misleading labels. Dense applications, embedded web documents, custom canvases, other-process controls or an overlapping window can defeat this approach. The guide has no path to invoke controls in another program. A document title change or layout shift may require a fresh selection. Use [UI Automation events](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/ui-automation-events-overview) as invalidations and [bounded cached observations](https://learn.microsoft.com/en-us/dotnet/framework/ui-automation/use-caching-in-ui-automation) where appropriate. Never treat an event alone as proof of a successful operation.

**Browser lab.** Chromium runs with fresh contexts and intercepted navigation to an entirely synthetic page. The automation client binds by role, exact name and current visibility, checks the revision and verifies results separately. The controller cannot visit a user URL, real account or send a message. No browser adapter is connected to a user's browser in this release. [Playwright locators](https://playwright.dev/docs/locators) and [actionability](https://playwright.dev/docs/actionability) document the primitives. The script assumes its own test app. A general adapter would also need a bound browser profile, tab, frame, origin, account, document identity and checks against changes during dispatch.

## A common interface for the rest of Studio

The pilot already shares the loopback service, context manager, native ownership and constrained-choice pattern with other Studio work. The browser exercises and helper both used the same local decision function. The following is the next design. It distinguishes reusable components from new integrations still to build.

| Component | Current evidence | Other places to reuse it | Required check |
|---|---|---|---|
| Observation with a specific revision | List generation and external window snapshot | Interactive tables, chart parameters, attachments, research extracts and memory | An old request cannot take effect against a new view even if the visible title is unchanged. |
| Intent, scope and current control list | Explicit mode, one UIA identity, current ID menu | Skill discovery and local search, generated app controls, image variations | A missing operation must never imply permission to use a more consequential substitute. |
| Short model decision | One ID, local greedy generation, schema and finish checks | Board moves, tool routing, evidence selection and table-cell operations | A legal ID can still be wrong. Include no-match and alternate-target tests. |
| Commit permission | Revalidate after waiting, before a native action, and at the actual Workpad edit | File writes, scheduled tasks, saving memories, edited messages and repeated media actions | A later request takes precedence, including between sending an action and receiving its callback. |
| Effect verification | Actual editor text, downloaded files, local storage, DOM, post-action event counts | Evidence claims, modified source files and tests, image job completion | Distinguish acknowledgement, execution, verified effect and fulfillment of the user's request. |
| Handoff and recovery | Undo, Stop, expired requests, visible step list | Restoring activity panels after compaction, phone continuation and background jobs | Restore only a known prior version. Discard all authority to act after an interruption until refreshed. |
| Selective vision | Synthetic known-crop comparison | Spreadsheet headers, PDF plots, video keyframes, generated diagrams and visible artifacts | Preserve units, date, population, axes and surrounding warnings. A crop is acceptable only if the missing surroundings could not change the decision. |

### Proposed action record

A model decision should refer to a host-owned observation. Any proof of user approval stays in the host. A compact, synthetic example follows.

~~~json
{
  "request": "Set the range to weekly in the Indigo report",
  "target": {"adapter":"fixture","document":"Indigo","revision":17},
  "seen": {"range":"daily","dialog":null,"permitted":["control_3","ask","stop"]},
  "proposal":"control_3",
  "commit":{"revision":17,"pending_user_change":false,"count":1},
  "receipt":{"kind":"unknown"},
  "check":{"source":"reopened selector","value":"weekly","revision":18},
  "outcome":"verified",
  "human_rating":null
}
~~~

For a lost receipt, let a cheap state read resolve whether a write is owed. If the actual state is inaccessible, return control instead of repeating a consequential operation. If a person changes one field, invalidate affected proposals. Preserve unrelated verified facts alongside the new revision. Keep navigation, inspection, editing, publishing and external communication as distinct capabilities. A trusted host has to check the entire operation, including the actual target and parameters, after any asynchronous wait. An ID by itself is insufficient.

### How to approach responsiveness on 8 GB

1. **During deliberation**, listen for relevant changes at the host. Keep a version per task and per target. A conflicting edit invalidates that action immediately. A clock tick elsewhere should not cancel a useful calculation. Test both changes in the same window.
2. **During observation**, use cheap semantic data for what it represents faithfully. Preserve source provenance, disabled controls, ambiguous matches and occlusion. If pixels matter, request explicit permission for the target and inspect only the smallest complete region. A future [user-selected Windows capture path](https://learn.microsoft.com/en-us/windows/apps/develop/media-authoring-processing/screen-capture) is a separate design and permission decision. This release captures no user screen.
3. **During reasoning**, measure deadlines separately for a simple next control and an unfamiliar plan. Keep the richer model path for disputed constraints and multi-step planning. A local one-ID call has no authority to decide its own approval or verification. Prior [tool discovery](../../studio-availability.md) and [board controls](../../studio-actions.md) show why this distinction matters.
4. **When the user changes direction**, cancel the waiting call, revoke its invocation generation and discard any late reply. If an effect is already visible, show exactly what took effect. Do not imply that a timeout rolled back the work. A tested inverse can be offered on the still-matching version.
5. **After the action**, sample only what can confirm the result, with a deadline, then stop. A cheap change notification can trigger readback. A notification alone cannot prove the correct result. Reuse the same rule in the browser, workspace editor and image queue. Never infer what an image depicts merely from a terminal job status.

### Two falsifiable next experiments

**Freshness under interference.** At a fixed point during a local request introduce either a competing change to the selected field or a harmless clock update. Compare a static snapshot, invalidation on every event and invalidation only when the relevant identity or value changes. Hold actions, timing and labels fixed. Require zero wrong commits on all tested conflicting edits and measure extra cancellations and time-to-resume on distractions. Repeat with a different app, zoom level and display scaling.

**Evidence sufficiency.** In one group the decisive evidence is completely inside a narrow chart. In another it lies in a header or warning just outside. Compare semantic, narrow, expanded and full views, charging for locating the target, re-observing and returning a result. Measure whether the student asks for a wider view only when warranted. A large saving with complete crops coupled with confident wrong answers on incomplete crops would argue for deterministic context expansion before relying on the student.
