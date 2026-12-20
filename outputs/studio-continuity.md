# Studio Local • Memory and continuity

December 20, 2026 · Phase B2 · RTX 4060 8 GB, 32 GB RAM

The user selected a fresh start. Earlier clients, chat archives and personal memories stay outside Studio. Existing Studio conversations remain in place. This update changes the application and its prompts. The language weights, 135,168-position context setting and hardware are unchanged.

## Separating three kinds of evidence

- **Personal and project preferences** come from explicit interactive instructions, with dates and source ownership. They can be reviewed, paused, resumed and removed under Settings → Studio. Workspace-specific preferences stay bound to their original project. Without an active workspace, a project-only request stays local to the chat. No retrospective extraction ran. Inferred notes from the earlier automatic extractor are excluded from the new recall paths. Disabling the background extractor removes that inference cost. Its effect on total daily usage has not been benchmarked.
- **Earlier conversation search** uses a Studio-only index of visible messages and local notes. A saved statement is evidence of what was said. It may have been wrong or superseded. Search now indexes long messages in overlapping sections and can retrieve a matching excerpt near the end. Later user corrections receive extra weight. Handles include a workspace identity. A single-result query must select the matching turn. A missed query should return no match. Explicit chat search remains separate from the preference switch.
- **Compaction** keeps a short chronological record of selected earlier user statements beside the model summary. The current instruction controls. A previous action, a summary or a saved preference cannot authorize a new action. The extra record has a small character budget. Omitted constraints and ambiguous revisions are still possible. In particular, do not depend on it for arbitrary secrets, source documents, exact long code or complete history.

This is an initial English-language policy. It can miss indirect preferences and fail to recognize semantically equivalent revisions. Review and removal matter. Neither the authority of a recalled claim nor the quality of a future answer follows from successful storage.

## Live checks

The local student saw a new dispatch-list preference in a temporary profile. Subsequent requests used separate chats, with no color provided in either recall question.

| Step | Visible result | Elapsed |
|---|---|---:|
| Save a standing dispatch-list header color | Confirmed violet | 48.9 s |
| New conversation, ask for the usual header | Violet | 13.0 s |
| New conversation, specify amber this time only | Amber | 48.5 s |
| New conversation, return to the default | Violet | 8.5 s |

One durable preference survived, with zero managed-memory Markdown writes. This first run tested behavior. The storage implementation then moved to a transaction across local processes. A separate packaged test admitted eight concurrent saves and retained all eight. Pausing suppressed a later read. Removing one through Settings left seven. The original run does not establish that every preference formulation works.

The second exercise used two fictional projects, each with two manual compression commands in a real Studio conversation. Each stage contained 100 distracting inventory records. The late revision changed the dock. An early packing restriction and an unresolved approval still mattered at the end. Both projects produced the right three-part handoff. The first run also exposed a defect even though the answer passed. The summary quoted a bookkeeping instruction containing an unclosed analysis tag. Filtering it could discard the rest of the summary, including the separate excerpts. The revised path filters first and adds the excerpts afterward. It also avoids asking the summarizer to quote that control syntax.

| Project | First compression | Second compression | Handoff |
|---|---:|---:|---|
| Ivory, original path | 70.11 s | 33.05 s | L62, amber crate sealed, approval unresolved |
| Rowan, revised path | 32.67 s | 22.78 s | F81, copper crate sealed, approval unresolved |

The independent excerpts were present at both checkpoints in the second project. Both traces used the actual compression machinery. The second trace had different history and cache conditions. No controlled speedup is established. These were short, manually triggered experiments. Natural 128K pressure, multiple restarts, a late scoped file change and continuity across devices remain untested as a combined project. All cases are development material.

## The user-facing build

The local client now has a dark native caption, illustrated margins, a Settings page for appearance and saved preferences, and one expandable work history. Search, reading, Python and system checks use plain-language headings. Expanding a row reveals the evidence and further technical details. Incidental telemetry and Python logs stay in the work history. A user-requested system report may appear with the answer. A mock four-action conversation exercised four expandable actions and five long source links. Both desktop and phone-sized views fit within the page.

The model can request a side-by-side comparison using the existing data-table protocol. The client adapts to the answer width and retains a table view and CSV access. Short predictive drafts use nearby visible conversation context, skip weak or repeated suggestions and do not add model calls. Visual checks used newly generated fixtures. The installed Windows app, local model and existing paired entry point were rechecked. Physical phone use remains an independent acceptance check.

## Next

Continue [Studio media](studio-media.md) and device continuity tests without importing legacy data. Before the [computer-use study](studio-computer-use.md), test how a long research session distinguishes actual source support, unsupported extensions and measured versus inferred performance. Check time to the first useful result and evidence retention after a natural interruption. Keep the independent evaluation reserve closed. [Master roadmap](local-AI-master-roadmap.md)
