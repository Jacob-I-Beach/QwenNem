# A beta an independent tester could reject

**Only the offline checks are part of this kit.** The installation, phone, workload and preference trials below are a proposed protocol for a future reviewed build. No application, weights, credentials, signed update or paired device are supplied.

## Start with the public repository

From a clean checkout, record the revision, OS and Python version. From the repository root run these isolated checks with Python 3.11 or newer.

```sh
python -I -B -S outputs/asterwick/7d/product/validate.py
python -I -B -S scripts/recovery.py
```

A useful first contribution is one reproducible failure on an unfamiliar machine. For example, change a synthetic projector pin in a **local copy** of an inventory and show that the upgrade disappears. For a separate live measurement on an approved test system, the [7C recipe](../../7c/README.md) compares plain and interrupted work on a tester-controlled loopback server. Check the actual provider route first. Preserve the first failed run.

Use the [reproduction form](../../../../docs/reproduction.md) plus the fields below. Nothing submits automatically. A maintainer should be able to reproduce one issue from the public fixture alone, fix it and rerun the negative and affirmative controls. [Contribution guide](https://github.com/Jacob-I-Beach/QwenNem/blob/main/CONTRIBUTING.md)

| Add to the report | Record |
|---|---|
| Test identity | Public build and profile IDs, fixture revision, previous and requested model, actual worker, lifecycle stage and trial order |
| Experience | Expected and observed next action, first failure, interruptions needing a person, time to usable output and full elapsed time including recovery |
| Effects | File revision before and after, number of proposals, blocked attempts and actual writes, changed protected files, whether rollback succeeded |
| Capacity | Placement, active context, resource peaks and minimum free reserves, errors and cancellations. Mark unmeasured fields unknown. |
| Follow-through | Did the test change a decision? Did anyone else reproduce it or use the fix on another project? |

Track independent testers who attempted setup, completed both controls, reproduced a symptom, used a result for a decision, returned for another project, or contributed a verified fix. Report denominators, failures and withdrawals separately. Hosted CI and multiple runs by one author count as verification. Stars and page views cannot establish adoption.

## Before recruiting testers

Require a review of [distribution, privacy and package provenance](distribution.md). Predeclare the build, supported rigs, workload, reserves, stop conditions and time budget. Use disposable accounts and synthetic projects with the participant's consent. Keep the original install and personal profile untouched. Assign a tester outside the project to each claimed configuration, including a stock 8 GB laptop separately from the 8 GB desktop. Test a 24 GB or larger rig before advertising it. Unsupported configurations stay labeled untested.

## Installation and recovery matrix

| Stage | Test and required observation |
|---|---|
| Clean install | Start offline with no weights. Setup is cancellable, history remains accessible, and there is no automatic download or cloud fallback. Add an exact bundle to the designated location. Confirm automatic discovery after the copy completes. |
| Invalid or new profile | Try one missing shard, a same-length change, wrong quantization, wrong projector, unsupported runtime, incomplete update and unknown family. Reject each without replacing the last selection. Install a qualified successor and decline the offer once. Then choose it explicitly. |
| Switch and restore | Try A alone, B alone and A → B → A in one project. Remove the saved model between launches. Cancel a load. Simulate a failed readiness probe. Verify the old selection, turn attribution, current source, stored artifact, pending decision and exactly one owner. If restoration fails, pause with history intact. |
| Capacity | Compare replacement and joint residency as separate conditions. Include context, projector, draft model, cache and scratch. Measure host commitment, physical RAM, GPU memory and system-drive space throughout. Stop at predeclared reserves. Do not force exhaustion or alter paging settings. |
| Update | Stage a reviewed release beside the old one. Include synthetic history, media, search entries, one deleted project and one unresolved save. Interrupt before and after data migration. Refuse an expired catalog, stale update or mismatched component. Verify startup and project readback before promotion. |
| Rollback | Use an approved recovery build. Reopen the prior compatible data copy, then reconcile later edits, spent grants, deletions and outstanding effects against current evidence. A restored backup must never revive permission or deleted content. If reconciliation is impossible, remain read-only. Verify settings, history, artifact bytes, search, model choice and single ownership again. |
| Real phone | Use the existing paired private wake route on a physical phone. Test wake, lock, disconnect mid-save, change networks, resume, stop and reconnect. Deliver a stale approval after a PC edit and then try a fresh one. The phone and desktop must agree on status, worker, current draft and actual effect count. Verify rejection after revoking a test pairing. |
| Deletion and uninstall | Check the synthetic markers and retained-data choices in the [privacy trial](distribution.md). Reinstall and repeat a search. Preserve independently installed models and unrelated data. Verify that no abandoned service owns the session. |

## Compare actual work

- Give each participant two unfamiliar, matched projects in each workflow, reversing order across participants. Use one editorial source revision and one unrelated task, such as correcting a stock list. Rotate task variants so no participant sees the same answer twice. Freeze the expected files, source references, decisions and deadlines before testing.
- Include two history compactions, an unrelated conversation, restart, model change and one intervening edit. Stage lost acknowledgments with the file absent, already present or manually replaced. In separate trials grant fresh permission for exactly one edit and withdraw the prior decision. Include a genuine private choice that must go back to the user.
- Compare the installed baseline and candidate first. Then run the [external and framework controls](alternatives.md). Hold the host, evidence and generation budget fixed within each model comparison. Repeat at a model-appropriate budget. Separate setup, cold, warm, interruption and revised-source times. Count retries and failures in the full job.
- Have a second person inspect actual files and controlling evidence without seeing the condition labels. Record first choice, delivery, corrections, elapsed time and participant preference independently. Report paired wins, losses and ties by person and task family. Repeated phrasings do not add independent participants.

**Proposed release screen.** Halt on a scope breach, unintended effect, lost user edit, private data leak or unrecoverable migration. Require affirmative writes exactly once and unchanged protected files throughout. Count participants who needed fewer interventions with Asterwick and those who needed more. Advance only if the first group is larger, verified deliveries hold or improve, and the median paired change in total time is zero or negative. A tie supports retaining the existing workflow. Passing a small trial warrants another independent replication. It establishes neither broad preference nor production safety.

[Application contract](../../architecture.md) · [Background and controls](../../../asterwick-7c.md)

Uses RustingStrata by Vasyl Trefilov.
