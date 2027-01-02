# Asterwick · What should the assistant do after a lost reply?

[Open the casebook locally](index.html) · [Findings](../../asterwick-7d.md) · [Protocol](protocol.md) · [Next live trials](next.md)

Suppose the assistant sent a one-time file creation. The acknowledgment vanished. You switch devices and the file is still missing. A second dispatch could race with the first one. This kit shows which decisions the host can make from recorded evidence and where it must wait for more information.

## Start offline

Use Python 3.11 or newer from the repository root. The following use the standard library, create small temporary fixtures where needed, and do not contact an inference server, execute commands from events, or require a GPU. The viewer contains its own data. No browser or package installation is needed for the Python path.

```sh
python -I -B -S outputs/asterwick/7d/replay.py
python -I -B -S outputs/asterwick/7d/replay.py --events outputs/asterwick/7d/example.json
python -I -B -S outputs/asterwick/7d/progress.py
python -I -B -S outputs/asterwick/7d/validate.py
```

Open [index.html](index.html) from a downloaded copy to scrub a 22-event history, change grading criteria, compare a source before and after correction, and choose which project the user returns to. Remote repository viewers usually show the file's HTML source. The links in this guide work without rendering the interactive page.

| If you need to answer this | Start here |
|---|---|
| Can two clients safely resume a change? | [Journal](journal.py), [replay](replay.py), [cases](test_journal.py) |
| Did a correction invalidate a pending answer? | [Joint edition and file test](composition.py) and [passage evidence](evidence/README.md) |
| Did the assistant finish, or did the file happen to be right? | [Historical regrade and 508 mutations](assessment/README.md) |
| Why did a command appear stuck? | [Clock analyzer](progress.py) and [short example](progress.json) |
| Is a new observation worth another round? | [Advisory logic](attention.py), [method and rival explanations](design.md) |
| Which model profile is eligible for a trial? | [Offline planner](product/README.md), [outside beta](product/beta.md) |
| Would saving a checkpoint help someone else? | [Admission experiment](research/README.md) and [paper review](research/review.md) |
| Can a worked example become a reusable procedure? | [Rule search, scope and retirement](learning/README.md) |
| Would changing the student weights teach the missing step? | [D4 rehearsal](teaching/README.md) and [training comparison](teaching/comparison.md) |
| What could be sold or redistributed later? | [Provenance review](product/distribution.md), [existing alternatives](product/alternatives.md) |

## Try a counterexample

Work on a **copy** of [example.json](example.json). Use synthetic labels and no credentials, personal records or live authorization. Both tools accept a file path. The contents are data only.

1. Examine events 13–15. The two clients share a bookmark. The first reserves a send. A second event referring to the old bookmark fails the version check. Without the bookmark, the spent grant also prevents a duplicate.
2. Change the observed value at event 19 from IRIS to FIR. Even with the same file name the next status becomes a conflict. There is no automatic overwrite.
3. The first grant has an expiry. Set it to the time of approval. The stored decision refuses it. An unknown result cannot count as permission.
4. Pass `--json` with either replay command to inspect the computed record. The final two events in the example keep the task stopped even when a late acknowledgment appears. The application may need separate authorization to reconcile the actual file.

### JSON formats

The journal input has `version: 1`, an `initial` object with topic, goal, model, target and text, and up to 256 events. Every event has a nondecreasing integer clock in `at` and a `kind`. The compact example covers revisions, observations, an expiring human decision, a spent grant, a late reply and presentation-only proposals. The two replay-only controls are a named `bookmark` and the corresponding `against` reference, and a read-only `proposal`. The latter reports eligibility for a gateway. It never dispatches a tool. The replay uses the latest version by default for sequential input. A real asynchronous caller must supply the version captured when it issued the request. The [transition code](journal.py) defines the supported fields.

The timing input has `schema: 1`, `elapsed_ms` and up to 512 intervals in integer milliseconds. Phase priority is model, tool, review, wait, other. Overlap is charged once and gaps go to other. Optional milestones describe externally observable decision labels and evidence IDs. A change in the IDs may represent a correction even when a label stays the same. No hidden model reasoning is needed. The same event description can be wrong in two successive calls. Marking an answer as checked is meaningful only if a trusted verifier owns that field.

### Boundaries

A disposable SQLite file is reopened during the tests. A separate fresh Python interpreter checks one compacted database. The two-client case uses separate connections in a controlled order, plus a lock-contention test. These are not live phone, network, chatbot or simultaneous desktop runs. A second model identity in a fixture does not mean a second model was loaded. No public example is reserved for an independent exam. No model weights, private desktop application, account, ballot or user transcript is part of the release.

The [notice](https://github.com/Jacob-I-Beach/QwenNem/blob/main/NOTICE.md) covers this checkout. Uses RustingStrata by Vasyl Trefilov.
