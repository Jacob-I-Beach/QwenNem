# Studio C1 · Updating existing work

December 21, 2026 · Native Windows Studio · RTX 4060 8 GB · SC117 UD-IQ4_XS · Local only

[Earlier interaction trial](studio-reading.md#other-quality-checks) · [Decision records](studio-engine-kit/actions/positions.json) · [Regrade the positions](studio-engine-kit/actions/verify.py) · [Reusable components for computer use](studio-computer-use.md) · [Roadmap](local-AI-master-roadmap.md)

**The local assistant can make a small change to a generated view and can play on a persistent board.** The intervention changes the tool contract, instructions, interface and inference path. The weights are unchanged. No rental or hosted model was used. These are exposed development cases.

## Acting on state

| User intent | Operation | Check |
|---|---|---|
| Ask a hypothetical question about a calculator | Answer from the supplied values | No edit call and the same on-screen values |
| Apply a change | Name the current card and send control values or unique text edits | Active branch, accepted transformation, initialization check and displayed result |
| Play one turn | Ask the local model for a legal action identifier | Validate the position and turn, compare the current saved state, apply once and read back |
| Discuss an existing game | Attach the position with Ask about it | The resulting context tag is visible. The next user message determines the question. |

For small interactive-view revisions the bundled tool accepts an HTML field such as `@set {"crew":13}` with CSS and JavaScript set to `@reuse`. A literal `@edit` supports changes to one part of a custom program. Studio resolves the parent on the active conversation branch, including compressed results that predate the change. Attached control values are bound to the card and document on the active user turn. Ambiguous anchors, unavailable parents, unrelated saved application state and input resets during initialization are grounds to reject an edit. An editable view keeps a revision chain. It can need a new card if it stores private runtime state outside the controls.

A new ordinary chess or tic-tac-toe request can use a compact declaration in the same interactive-view tool. Studio supplies the board, rules and durable move history. The chess rules come from chess.js 1.4.0. Qwen chooses the moves. A separate, local, tool-free request contains the relevant position, side and permissible moves. The server constrains generation to one offered identifier. UI checks guard turn ownership and recheck the saved revision before writing, then read it back. No chat message, complete page or additional strategy commentary is needed for each move. The user initiates each model turn, can stop a pending decision, undo a turn, restart with confirmation or attach a position for discussion.

## What happened on the desktop

The packaged service and Web Shell ran in a temporary installation. The pre-change reference is the earlier recorded 135.3-second game update. The prior and revised full test environments were not identical.

- **Calculator, initial test.** The earlier input was an 11-person crew over three days. After reopening, Qwen chose a one-field edit for five days and the visible result was 55 person-days. The ordinary agent turn took about 49 seconds including a cold read and a separate helper call.
- **Question versus action.** A second calculator showed 11 people for six days. A hypothetical about adding two people yielded 78 with no view edit. The UI still showed 66. The operator changed only the days to four. Qwen was then asked to change the crew to 13 while keeping the new days. It issued one control edit, reusing the layout, CSS and script. The card and response agreed on 52 and the value survived reloading. Completion times observed by the test harness were 46.58 and 19.54 seconds. The initial calculator was seeded through a stand-in, with live Qwen answering both evaluation turns.
- **Chess.** Asked in ordinary language to play as the user's opponent, Qwen used the compact declaration. Initial cold creation still took about a minute. The first unrestricted move protocol accepted a plain legal move but rejected a later move emphasized with Markdown. A separate grid reply started an explanation and ran out of output space. Both rejected attempts left the position unchanged.
- **Restricted decisions.** The next protocol constrained output to a JSON string selected from the legal identifiers. After restoring the board, three consecutive chess replies were legal. From immediately after the UI click to observing the committed change, the first took 13.617 seconds, including engine loading. The two warm responses took 1.480 and 1.425 seconds. Inputs were 413, 428 and 428 tokens and outputs were five, five and six tokens. The saved game survived a page reload. At 393 pixels wide the same position was visible. A separate score sheet uses desktop space.
- **Three in a row.** Starting from the earlier mid-game layout, the operator played X in the lower right. The new native card used Qwen to choose O in the middle right, producing the middle-row win. The observed cold change took 8.225 seconds, with 148 input and three output tokens. This is a different execution path from the custom script.

- **Original custom program.** Replayed the original generated nine-cell board in a new test conversation, restarted the service and clicked the lower-right cell. Continue delivered the captured position. Qwen sent `@set {"pos":"XX.OOO..X"}` plus two reuse fields. The visible position, winning O and winner label passed. It took 81.97 seconds including cold start, with 2,141 generated tokens in the main action request compared with the earlier 6,666. Engine conditions, history and prompts differ. The local action-only path on a supported board remains much faster.

## Twelve decision probes

The harness generated legal 3×3 positions with one optimal reply, chose four per category using a fixed seed and froze them before running the model. It exercised the local decision endpoint without committing any moves. Each option carried the same immediate tactical label the UI supplies. An independent exhaustive search graded eventual win, draw or loss. The answer key was never given to Qwen.

| Category | Legal | Optimal |
|---|---:|---:|
| Immediate win | 4/4 | 4/4 |
| Prevent an immediate loss | 4/4 | 4/4 |
| All first moves look safe | 4/4 | 2/4 |

The first call took 11.436 seconds with a cold engine. Median time for the next eleven was 0.843 seconds. These endpoint times exclude board commits. The immediate categories test use of supplied tactical evidence. In the deeper cases Qwen twice chose the center instead of the lower left. One choice turned a potential draw into a forced loss, the other gave up a forced win. Keep both as negative development examples and retain a position where center is correct. Family overlap and the tiny sample preclude broad claims.

Run `python -I -B -S outputs/studio-engine-kit/actions/verify.py` from the research checkout to regrade the recorded choices offline.

## Limits

The desktop suite covers short, synthetic work. It does not establish general reasoning improvement, strong chess strategy, automatic migration of arbitrary old boards, or physical iPhone operation. Controls the original app never exposed, an edit made after a snapshot, or incompatible stored script state may require an explicit recovery. A saved position does not establish what a person actually saw. Keep follow-up tests on cross-device conflicts, changed input schemas, compactions and unfamiliar projects.

Uses RustingStrata by Vasyl Trefilov.
