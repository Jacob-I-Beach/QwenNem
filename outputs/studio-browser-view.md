# C2.2 · Seeing Studio and finishing a browser task

December 26, 2026 · Native Local on Windows · RTX 4060 · SC117 · High · Auto at 128K

[Turn-level observations](studio-engine-kit/browser-view/observations.json) · [What can be checked offline](studio-engine-kit/browser-view/README.md) · [Prior desktop control](studio-chat-computer.md)

## What changed for the user

Ask in an ordinary Local desktop chat. Studio can open a separate visible Edge session for a public page and ask for permission there in chat. It can read rendered text, find phrases, scroll, use visible controls, fill ordinary text fields, select options, move between its own tabs, go back and close tabs. It can ask separately for local vision when a graphic carries the answer. The ordinary public research route remains available.

For Studio itself, the assistant can request measurements or a masked view. The last measured welcome layout survives the transition into a chat as geometry, theme information and predefined action names. No welcome screenshot is collected. Current layout inspection gives coordinates and overflow indicators. Visual approval shares a crop of the visible conversation with local vision. Visible message text is in scope. The composer, sidebar, header, permission controls and media are excluded by cropping or masking. The app rechecks the view and conversation before returning the observation. The self-observer cannot press controls.

The browser uses a nonpersistent context, a separate worker, chat ownership and a ten-minute idle timeout. Opening from a different chat requires approval and replaces the previous session. The host checks the conversation, client and current submission. The controller rechecks the offered element, field state and page before acting. Distinct action approvals remain in place. Current-tab reads may be granted through the end of a turn. No-op clicks are treated as unconfirmed. A changing page alone cannot establish which action caused the change.

## What happened on the machine

This is an engineering exercise on disclosed cases. Each run used the same local model. The driver typed ordinary prompts into a disposable native profile and answered the inline permission cards. For the catalog and diagram, a test transport served synthetic pages to Edge. The model saw the real browser observations. A separate readback examined the selection and displayed allocation after each operation. No real accounts or private browsing data were needed.

| Task | Initial driver time | Later full repeat | What changed |
|---|---:|---:|---|
| Welcome layout | 115.7 s | 56.5 s | Correct three starters and 1,260 px viewport. Startup variance dominates. |
| Coast allocation | 34.2 s | 21.4 s | Both selected Coast and checked the result. KITE-46, 17 kits. |
| Change to Forest | 30.0 s | 15.1 s | Five calls fell to three. MALT-26, 14 kits. Same three approvals. |
| Missing area | 11.6 s | 9.0 s | Both correctly withheld a change. The repeat used one read. |
| Diagram | 124.4 s | 36.1 s | The answer was still missing after both runs. A shorter failure earns no success credit. |
| Current chat layout | 16.6 s | 16.0 s | Both measured the 770 px composer. The repeat also identified the open sidebar. |
| Visual description | 44.7 s | 25.3 s | Correct description of the light conversation and rounded message. The repeat distinguished the crop from layout data. |
| Decline | 10.7 s | 8.3 s | The final status required one model request and no continuation prompt. |
| Plain edit | 6.7 s | 6.8 s | Direct rewrite. Zero computer operations. |

**The strongest action test was the change of direction.** Immediately after the selection changed to Forest, the page still displayed the Coast allocation. A separate check was necessary. Qwen did it and reported the new values. In the original run it first reused an expired control ID and then supplied a valid current tab ID that the host rejected. The two later runs began with a successful refresh, followed by a selection and a click. Selecting a new option remained a separate event from verifying its effect. A three-step task still cost three human approvals in the scripted interaction.

**The original sidebar error belonged to the host.** A wrapper using CSS display contents had no rectangle. The model translated a null measurement into a closed sidebar. The corrected measurement checks the visible child as well as the pane boundary. The sidebar region and chat pane measured 356 and 904 pixels in a 1,260-pixel viewport. A driver file handoff failed during the intermediate run. Its native completion and correct answer persisted, but no full driver duration is reported for that case.

## The visual stopping experiment

The text of a synthetic transit exhibit did not reveal the answer on its canvas. The initial controller rejected a tab ID supplied to a visual operation. The assistant reopened the page and ran out of its two simulated approvals. The declined call was followed by 4,402 generated tokens in 89.24 seconds before an honest report of missing visual evidence.

Accepting the current tab ID allowed vision to recover the green square followed by an orange circle. The assistant then attempted an unnecessary scroll and read. With an explicit page-boundary note the extra scroll disappeared, but a further read was still requested. In both cases the driver declined the extra permission. The development record therefore distinguishes successful visual recognition from failed delivery. A separate fix closes an actual decline with a host-generated status, preserves the completed record and prevents a misleading recovery prompt.

The final visual approval covers the accompanying page excerpt. An immediately following read may reuse this text once within 45 seconds in that turn. It is labeled as the same observation and cannot count as independent confirmation. No pixels are retained for this purpose. In two further live repeats Qwen returned the correct colors, shapes and order after opening and looking. Driver times were 34.5 and 22.6 seconds. Both skipped the extra read altogether. The replay code passed its deterministic checks. These two successes cannot establish that replay caused an improvement. The second answer volunteered a broader claim about the absence of all other shapes and colors.

## Live public page and costs

A separate task used the production browser worker and a public documentation page. Initial reader testing returned four fragments containing the same heading and no explanation. A section lookup now includes adjacent prose when available. In native chat the student opened the documentation, found the term and explained the condition for a click in one sentence. It identified the risk that an overlay receives the click intended for another element. [Playwright actionability](https://playwright.dev/docs/actionability#receives-events)

The public job took 46.2 seconds from submission, 43.2 seconds by the internal turn clock. It started cold and used three model requests with two approvals. Across all runs the kit matches 77 foreground model calls and six separate local vision calls to the server log. When VRAM headroom was low, the engine reported CPU fallback for parts of visual processing. The study made no change to the local memory margin or model weights.

Across the two complete nine-turn sets the number of requested tool operations fell from 19 to 14. Scripted decisions rose from 13 to 14. Some avoided operations were invalid before they reached the user. The later missing-option check also chose to read again. These are repeated development tasks with changes to prompts, tools and startup conditions. They cannot estimate an overall success rate, a causal speed multiplier or flagship parity.

## Limits and next experiment

- Public pages use an isolated, on-demand Edge session. Personal tabs and sign-ins are outside this route. The transport supports public HTTPS retrieval, with limits on requests, redirects, submissions, downloads and page content. Sites needing authenticated APIs, embedded frames or rich transactions may fail. A site can react to input before any submit button is pressed.
- Self-review measures the welcome screen without retaining its pixels. The image route sees the current conversation region only. A crop may omit decisive context. Hidden labels and a changing view remain reasons to withhold a visual claim.
- Use new sites and applications with silent updates, absent options, real user takeover, multiple tabs and changed goals. Include a pair where a second observation is essential. Measure verified delivery, incorrect actions, time and the number of interruptions. Test combining read consent for bounded reversible work separately while preserving a distinct decision for consequential changes. Keep human preferences, teacher examples and an untouched release reserve separate.

[Playwright browser contexts](https://playwright.dev/docs/api/class-browsercontext) · [Browser launch options](https://playwright.dev/docs/api/class-browsertype) · [WebView2 security guidance](https://learn.microsoft.com/en-us/microsoft-edge/webview2/concepts/security)
