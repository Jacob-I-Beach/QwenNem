# Asterwick · Keeping your place in a conversation

Teleonomic · January 2, 2027 · Phase 7D interface work

A long answer can be correct and still make its reader work too hard. Suppose a reader is halfway through a report and wants to check the third section against the conclusion. They may remember the subject of the section without remembering its exact wording. They should be able to visit it, read the relevant passage and get back to the sentence they left without submitting another question.

The development client now builds an index from headings already on screen. It uses a margin when the reply contains ordinary prose and the available space is wide enough. At narrower widths or with tables and figures it uses a folding list. It keeps the starting position within this answer and exposes Back after a jump. The transcript still owns session history. Latest in the standard chat header resumes the current end of the conversation. The original header action is preserved for the general shell.

[7D task and evidence study](asterwick-7d.md) · [Roadmap](local-AI-master-roadmap.md) · [Planned live checks](asterwick/7d/next.md)

## What belongs to the client

| Situation | Local response | Evidence or limit |
|---|---|---|
| Opening a conversation | The illustrated sky and lamp light use the local clock. A short pen stroke and a swift mark the first submitted prompt. | The pending first prompt supplies the trigger. A restored conversation without this event does not qualify. No location or weather lookup. |
| Editing a long request | Expand the same desktop editor and count words or the selection. Touch uses the existing expanded editor. Very large pastes use lines. | Four lines or 320 text units reveal the desktop controls. The large-paste threshold is 8,000 text units. These are interface settings. |
| Waiting | The work row distinguishes a pending operation, active operation, answer streaming and a settled or interrupted turn. | It uses the application event stream. A finished call cannot prove a fact or a file save. No percentage complete is inferred. |
| Studying an answer | English interactive replies with at least 850 text units and three eligible headings can get the index. | Only top-level rendered headings are used. Code, figure internals and hidden headings stay out. Follow pauses for a chosen destination. |
| Searching a long conversation | When the timeline has no room, the ordinary Asterwick header can expose the existing search or outline. | Eligibility thresholds are unchanged. The answer index works inside one reply independently of the conversation search threshold. |
| Choosing an appearance | Illustration, theme and reduced motion have separate controls. A system request for reduced motion takes priority. | The Windows preference belongs in the native settings record because browser storage is tied to the current origin. Phone browser preferences are independent. |

## Failure cases worth keeping

**Where to place a button.** A larger jump button overlaid ordinary response text in the desktop replay. Moving it to the standard chat header kept the paragraph available. Very narrow windows use just the arrow. Screen readers still get a label.

**When to record the reader’s place.** In a WebKit automation run, selecting a menu item scrolled the transcript by 341 CSS pixels before the item received the pointer event. Recording the origin on selection returned to that displaced location. Recording it when the index opens preserves the intended place through this intervening scroll. The same failure is now a component test. This describes the browser test sequence. It does not establish how often this happens on a physical phone.

**How to describe progress.** A detached agent and an active reply can coexist. Counting every active call as foreground work made the status less useful. A queued operation must also remain distinct from an operation in progress. The outcome still needs evidence at the application boundary.

**When to draw.** The first-send decoration has no input target and occupies no layout height. Answer text and expanded activity take priority over a decorative flourish. The relevant checks are whether the user can type immediately, see the result and reach a pending decision. A decorative transition cannot acknowledge an operation.

## Reproduction design

This is a report from the private client. The public repository contains the protocol. It does not contain the desktop application, browser captures or any personal conversations.

1. Use a synthetic provider and prohibit outbound network access. Start an empty conversation, click the research draft, verify no submission, replace it with a ten-line fictional field note, expand and collapse the editor, then submit one short prompt.
2. Send distinct pending, running, completion and interruption events. Supply a reply about a fictional walk with a short introduction, four sections and a subsection. Repeat with a table, a long unbroken heading and an unrelated widget. Record activity state, accessible labels and any actual side effects.
3. Record the list position before expanding the index. Move to a distant section. Test a real pointer or keyboard action and a pre-selection scroll. Use Back and compare the position in the same answer. Then select Latest and measure the remaining gap. Use a stopped reply, a short answer and a different chat as controls.
4. Repeat in both color themes, with fewer animations and on a narrow viewport. Check that changing the preference, an approval arriving or opening the next conversation cannot silently submit text. Recheck after a native relaunch and on an independently paired phone before a release.

## Evidence and open work

The web client built in isolation. The TypeScript check and 234 focused tests across 18 files passed. One existing cross-page test emitted React update warnings. A separate Windows build compiled, and extracted preference methods read a legacy file and saved both motion choices in a disposable directory. The native application was never launched.

On synthetic sessions the 1,360- and 390-pixel Edge views showed one opening flourish per first prompt. A separate answer-navigation replay restored the original position and reached the latest content with zero remaining gap on both sizes and a 393-pixel WebKit view after the correction. Reduced-motion checks at 320, 412, 768 and 1,640 pixels included unbroken heading text and a table. No horizontal transcript overflow appeared at the sampled states. The 320-pixel case initially split a section number over two lines. The revised number keeps its own space. The browser tests used isolated clients, a simulated event source and local assets. They do not reproduce native phone keyboards, mobile Safari on physical hardware, a real approval or actual computation.

The fixtures supply every answer. They measure presentation, navigation and application decisions. They provide no new evidence about model reasoning, generation speed, user preference or independent adoption. Neither installed worker changed. No new model execution, training, paid requests or daily installation occurred.

The next comparison should test reading and editing with different source documents and unprompted users. Keep the task question and output fixed. Measure whether people found the intended passage, returned to the right place, retained the draft and noticed interruptions. Record errors and time separately. Keep the [Phase 7D live work](asterwick/7d/next.md) on worker identity, actual permissions, model handoffs and source corrections separate.
