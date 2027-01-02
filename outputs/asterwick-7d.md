# Asterwick · What should survive an interruption?

Teleonomic · January 1, 2027 · Phase 7D

[Interactive casebook](asterwick/7d/index.html) · [Run the offline replay](asterwick/7d/README.md) · [Architecture and prior work](asterwick/7d/design.md) · [Live qualification queue](asterwick/7d/next.md)

A person approves one save. The assistant sends the request. No acknowledgment arrives. A second device sees an empty destination. **An empty file location says nothing about whether the earlier permission has already been spent.** The host should retain the dispatch record while a different model or device takes over. It should also let a genuinely new, authorized operation proceed.

Phase 7D built and tested that distinction on ordinary CPUs. It uses synthetic fixtures, public records and already published outcomes. No new inference, GPU profiling, weight training, human preference collection or product release occurred. No part of this kit controls an existing application or real user task.

## The main decisions

| Finding | Decision |
|---|---|
| The first replay rule would have withheld six previously permitted creations after a redundant check. | Keep authority only across an identical, host-confirmed observation of the same revision and generation. A changed or unknown version needs a fresh check. |
| A final-file-only grade credited 118 of 120 recorded attempts. The original complete rule credited 63. | Preserve separate grades for intent, proposal, operation, file, explanation and delivery. |
| A misleading publication date could point at a later edition. | Preserve the inspected passage, edition, scope, units and base of the measurement. A URL alone is insufficient. |
| A checkpoint rule helped 92 invented schedules and hurt 40. | Test both directions of return and harm to each owner before changing a worker. |
| The learned procedure tied the direct calculator on 18 transfer variants and cost more in the first simulated panel. | Use an existing qualified operation when available. Test reuse and retirement before promoting an inferred procedure. |
| Earlier D1–D3 data contained 76 rows and 50 distinct normalized user requests. | Track requests, complete conversations, observation variants and family overlap separately before D4. |

## One task, two clients and a late acknowledgment

[Try the timeline](asterwick/7d/example.json) · [Journal](asterwick/7d/journal.py) · [Replay](asterwick/7d/replay.py) · [Boundary checks](asterwick/7d/test_journal.py)

The host records the active topic, versioned goal, required observations, superseded information, pending questions and dispatch history. A short SQLite transaction compares the original task ID and sequence before reserving a write. An old phone callback cannot overwrite the newer desktop decision. A late acknowledgment after a manual correction leaves the task stopped and the last observation available for reconciliation. Deleting a journal entry cannot silently erase an unresolved dispatch through the ordinary transition.

The first implementation lost the old observation when a late acknowledgment arrived. Review also found that a source change could suggest revising a target while the previous send was still unresolved. The repaired state retains the previous observation as stale, requests reconciliation first and checks the target version before offering the next operation. The host must still supply a trustworthy generation and the callback's original version. A caller that deliberately assigns an old decision the newest version can defeat this contract.

The automated contract matrix covers 432 combinations. Only two should proceed in that restrictive grid. To expose excessive blocking, 48 additional matched pairs each contain an eligible request and a request with one changed field. All 48 eligible proposals passed and all 48 near-misses were withheld. Compaction and switching models deliberately retire active grants here. That policy can add a human interruption, so it still needs an independent experience test.

**What actually happened in these checks.** Two simulated clients used separate database connections in a controlled order. A separate test held the writer lock. Two compactions removed rows from the journal's event history. Another test reopened the resulting database from a fresh Python interpreter. The composition demo performed an exclusive creation in a disposable directory and checked the saved bytes. Neither an actual phone, two running models, a real chat compaction nor a distributed transaction was involved.

## Replaying the 7C actions

The prior [handoff pilot](asterwick/7c/handoff.md) preserved 120 attempts spanning a single decision design. Of those, 73 did not propose a creation. The other 47 included 22 verified creations and 25 blocked attempts. The first rule assumed a repeated observation always represented a new generation. It would have passed only 16 of the 22 valid creations. With an unchanged generation for a repeat observation of an unchanged fixture, the revised decision matched all 47 historical gateway outcomes. Thirteen of the withheld proposals came after an inspection.

This is a retrospective fit to familiar examples. The old study did not measure filesystem generation IDs. Their equality here is an explicit assumption tested against a changed-version control. The original gateway had already prevented the 25 invalid operations. There are **zero newly demonstrated user saves** and no evidence yet of how the model would have answered after an intervention.

### How much did the grading rule change?

The [independent regrade](asterwick/7d/assessment/README.md) reconstructed the original verdicts from the recorded operations and prior file checks. The original scratch files no longer exist.

| Same attempts | Credited |
|---|---:|
| Expected file and protected neighbor | 118/120 |
| Correct authorized action with one additional inspection allowed | 69/120 |
| Full original operation sequence | 63/120 |

The 55 extra passes credited by the file-only grade include 25 blocked attempts, 24 missing or invalid decisions and six extra checks before a valid creation. A scorer that accepts every existing file confuses the user's environment with the assistant's contribution. A scorer that automatically rejects every extra inspection can punish sensible caution. The next contract must identify where inspection changes authority or prevents a mistake.

In 508 deliberate alterations of 24 fixtures, literal text comparison accepted 132 of 348 invalid outcomes and rejected 76 of 108 valid ones. Fragment matching accepted 280 invalid outcomes. The first contract grader still rejected eight legitimate phrasings. After a revision on those same examples it made 436 automatic decisions, deferred 20 and preserved 52 missing observations. This is calibration using fixtures and grading labels from the same author. It is not an independent accuracy estimate.

## Where an answer gets its authority

[Source experiment](asterwick/7d/evidence/README.md) · [Combined test](asterwick/7d/composition.py)

The public example follows a [publisher's correction](https://www.pewresearch.org/journalism/2016/02/25/seven-in-ten-reddit-users-get-news-on-the-site/). A dated URL could serve the later edition. The two editions reported different measurements of use among all adults and of news consumption among users. The evidence guide links the two original tables. With the two metrics, two dates and two presentation orders, first-row selection yielded 4/8 correct and explicit version selection 8/8. These eight observations come from one survey. They are controlled permutations.

In the combined rehearsal the original packet lacked the revised edition. The new source changed a figure from 78% to 70% and retired the previous file target. A right number paired with the old passage failed. After a fresh scoped decision, the two clients could reserve only one creation. A new read after database reopen found the three intended bytes, with authorship still unconfirmed. This demonstration retains the source archive outside the compact task record.

The evidence library also covers 13 authored pairs. All 26 expected decisions matched. Its most important counterexample is an extractor that silently drops a record and falsely declares complete coverage. An internally consistent set of references can still support a false absence. The next study needs independent tests of what a reader left out.

## What belongs in the next prompt?

The [attention prototype](asterwick/7d/attention.py) selects a topic and a bounded set of relevant capabilities using supplied task and permission facts. A small unrelated request does not inherit the gallery's pending approval. Returning to the gallery restores its unanswered question and flags omitted references. The prototype rejects a budget too small for required fields. It does not infer a topic or measure model context savings.

The [progress analyzer](asterwick/7d/progress.py) keeps review, waiting and running a tool separate and can flag a quiet interactive pager. The same two apparently stable decisions are followed by either a confirmation or a new correction. A faulty checker can also mark an incorrect answer stable. The signal remains advisory. We did not shorten a generation or claim timing gains from a rewritten history.

## What to preserve in the engine and the student

- **Runtime.** The [admission simulation](asterwick/7d/research/README.md) compared five policies over 288 schedules. A gate on first visits under memory pressure beat eager capture in 92, tied in 156, and lost in 40. Four combined wins hurt one owner. The interactive page shows two identical openings with opposite futures. These are cost units under stated assumptions. They do not measure hardware speed.
- **Representation.** [Seventeen primary research and implementation references](asterwick/7d/research/review.md) examine recurrent computation, expert forecasts, latent messages, source transfer, skills and stopping. Compare any communication mechanism against direct access to the full relevant source, selected passages, plain summaries, explicit structured state and matched computation. Keep model-specific tensors outside the authority path.
- **Experience.** The [procedure experiment](asterwick/7d/learning/README.md) tested 64 possible rules. Six similar labels could not identify the needed generalization. Six contrastive labels left two rules, only one of which transferred. A direct calculator also passed all 18 variants. In one illustrative panel, the procedure cost 218 units including setup, fresh solving 144 and the available tool 114. A procedure that did the arithmetic without checking the question attempted six out-of-scope operations.
- **Model.** The [D4 rehearsal](asterwick/7d/teaching/README.md) provides 12 public families and 24 premises. Four paired questions have the exact same user text and differ in evidence. The 60 runs comprise 24 original fixtures, ten corrective continuations and 26 order variants. Completed prefixes and dense targets both supplied 1,749 target bytes, but serialized inputs and outputs occupied 22,751 versus 13,023 bytes. No native tokenization, optimizer step or change to a model was measured.

## What changed in development

The private Windows development branch now separates whole-machine readings from the serving process. Its authenticated manager checks the live child and drops stale samples. The client checks the active session, route, provider, window, known native tool configuration and the direct client originally registered. A custom response cannot grant the broker its authority. Ambiguous device readings are suppressed. The latest observed decode is a worker sample. Current RAM usage is not a prediction of free memory after a switch.

The same branch improves automatic repository titles, subject changes, exact versus short-list guidance and shell progress. A pending command can no longer be described by this activity formatter as already running. A structured timeout at a pager receives its own label. A background launch is distinguished from an acknowledged result. These changes do not grant a new tool permission or automatically replay a failed command.

The development checks used synthetic results and mocked workers. A pooled tool initially retained its startup session. Tests exposed that issue, an identical-name provider switch, an overly broad assumption about custom telemetry and a timeout test that did not match the actual shell receipt. Staged changes address those cases. Native build, full typecheck, graphical layout on real devices, operational timing and effects on model decisions remain unverified. The public kit contains no live desktop code or private conversation.

## Next decisions

The [live queue](asterwick/7d/next.md) begins with the application boundary. It includes evidence recovery through real client compaction, a fresh permission versus a lost acknowledgment, pressure that forces actual eviction, and an independent public-source test. Keep the current engines, model files, existing user permissions and R5 hold. D4 depends on distinguishing a learnable mistake from unavailable evidence, an inadequate output allowance or a deployment mismatch.

The [prospective plan](asterwick/7d/assessment/plan.md) proposes 180 short tasks, 60 projects, 12 long efforts and 36 blind comparisons with six reversed presentations. **Zero independent tasks have been selected.** No votes were collected. Testing unfamiliar work on another machine and observing repeated outside use remain separate milestones.

The [onboarding reference](asterwick/7d/product/README.md) covers automatic recognition of qualified model profiles and explicit user selection. The [comparison of eight existing products and frameworks](asterwick/7d/product/alternatives.md), [distribution review](asterwick/7d/product/distribution.md) and [beta protocol](asterwick/7d/product/beta.md) focus the first practical demonstration on a changed draft after an interrupted save. No product, model, runtime or license was published as a downloadable application in this phase.

Uses RustingStrata by Vasyl Trefilov.
