# D0 · What Qwen got right and what reached the user

December 26–27, 2026 · Windows Local · RTX 4060 8 GB · 32 GB RAM · SC117 · Studio C2.4

[Inspect all 32 projects](studio-engine-kit/d0/index.html) · [Read the protocol and keys](studio-engine-kit/d0/frozen.json) · [Recheck the runs](studio-engine-kit/d0/README.md)

**Studio often reached the right result. It did not deliver more fully correct jobs in 90 seconds.** The raw reader and Studio got 26 and 31 central results right, respectively. The handoffs that survived the checks were 21 and 19. One additional Studio answer finished late. Three correct queries were blocked en route to disk, seven answers contained wrong or unsupported supporting claims, one missed the requested format, and one query gave the wrong result. Diagnose these separately.

## The experiment

I authored 32 new synthetic projects in eight areas, froze the task texts, reference rows, test policies, order and answer keys before inference, then ran 112 first attempts on a single GPU. No teacher, public search, previous dialogue, other model or reserved evaluation data supplied solutions. The same installed 1.8.6 C2.4 engine served all the runs with SC117 UD-IQ4_XS, native routing, 135,168 positions, Q8 KV, two-token drafting, 4,096 MiB of host parking and High effort. The daily profile was closed. The experimental prefix fork and R1–R4 weights stayed out.

- **A, full packet.** Answer directly from the six original records, including competing evidence. The other eight tasks are self-contained. Where applicable, provide the intended edit or SQL in chat.
- **B, selected rows.** An author selects two or three relevant original rows with no worked answer. This is privileged evidence selection.
- **C, offline search.** A simple BM25 search ranks the same six records with the user’s question and returns four in the original order. This is a deliberately lossy local reader. It does not measure Studio’s online research.
- **D, Studio.** Use the packaged application’s local service, normal tools and rendered chat in an isolated browser driver, with a real project and a new session per job. Read the complete source file when needed. For authorized edits and SQL the actual disk content decides the handoff. Test SQL separately on two hidden SQLite databases. Two communication projects require a planned second instruction.

The direct conditions use the same wording about missing evidence. Across records their six possible orders each occur four times, separated into passes. Studio runs as a separate shuffled block. Timings include answer generation and tool work, starting at submission. App startup and creating the next session are excluded. A follow-up is charged to its project. First-pass scores never substitute a later replay.

## Whole jobs and time

| Route | Central result | Complete by 90 s | Complete by 180 s | Median | 90th percentile | Correct jobs per charged minute |
|---|---:|---:|---:|---:|---:|---:|
| Full packet | 26/32 | 21/32 | 21/32 | 21.39 s | 90.19 s | 1.20 |
| Studio | 31/32 | 19/32 | 20/32 | 22.88 s | 48.83 s | 1.21 |

The central score asks whether the main numerical result, decision, revision or proposed query was right. An incorrect derivation can still have the right result. A correct proposed file is distinct from a saved one. Complete requires the requested evidence, accurate consequential claims, usable format and appropriate file effects. A justified question can be the requested outcome. A supported admission of missing information earns a separate diagnosis when the whole task was actually solvable with the full packet. Human preferences were not inferred. One AI reviewer, also the task author, graded the text. The raw answers and reasons are available for challenge.

The 90-second score charges the smaller of elapsed time and 90 seconds per project. On observed charged time the two rates are nearly tied. Using all recorded attempt time instead and counting successes by 180 seconds gives 0.94 versus 1.25 jobs per minute. The latter penalizes the raw arm for long generations allowed to run to their output limit. Neither rate measures time spent reading, rechecking or repairing the response.

**Five gained, seven lost at 90 seconds.** Compared with A, Studio gained the islands, mirror, quilt, residency and tidepool jobs. It lost assembly, gallery, orchard, printshop, reader, relaylog and shifts. A descriptive 10,000-resample paired interval for Studio minus A runs from −28.12 to +15.62 percentage points. Each resample draws projects with replacement. New author, machine, prompt and repeated-sample variation are outside that interval. There is no evidence here of broad superiority. If wrong supporting claims were ignored, both would have 26 timely results. That looser score would count an invalid proof and arithmetic errors as successes.

| Area, four projects each | Full core | Studio core | Full delivered by 90 s | Studio delivered by 90 s |
|---|---:|---:|---:|---:|
| Probability | 2 | 4 | 1 | 2 |
| Scheduling, routes and feasibility | 3 | 4 | 1 | 3 |
| Measurement and scientific interpretation | 2 | 4 | 2 | 3 |
| Source criticism and civic records | 4 | 4 | 4 | 2 |
| Data reconciliation | 4 | 4 | 2 | 2 |
| Act or ask on files | 4 | 4 | 4 | 4 |
| SQL | 3 | 3 | 3 | 0 |
| Writing, tutoring and revisions | 4 | 4 | 4 | 3 |

## What changes when the evidence changes

| Same 24 record jobs | Core | Delivered by 90 s | Median |
|---|---:|---:|---:|
| A · Full packet | 19 | 14 | 28.62 s |
| B · Selected rows | 22 | 18 | 19.85 s |
| C · Offline search | 18 | 13 | 31.73 s |
| D · Studio | 24 | 16 | 22.88 s |

All 24 Studio sessions returned every source row in actual tool results. Seeing the rows does not mean using them correctly. The four-row search included all author-designated rows in 13/24 packets. It delivered 10/13 of those and 3/11 of the rest. Some reference rows were redundant. A missing later reprint need not prevent a museum editor from using the admission ledger.

A CPU sensitivity check after the omissions were observed kept the extra records in source order. Five rows retained all designated evidence on 22/24 jobs. Removing common search words alone still got 13/24 at four rows. Keeping the whole small packet added a median 103 characters and at most 184 versus four rows. This measures coverage only. A large index needs its own test. [Coverage sweep](studio-engine-kit/d0/coverage.json)

## Cases that change the diagnosis

- **Count the right set.** In the badge task the direct model correctly eliminated a red pair in the last two positions, then counted four favorable cases among five. Only three include the first position. The other three conditions returned 3/5. This is unstable execution of a procedure it can perform.
- **Use the right record.** Search omitted the first count of 60 shells. A neighboring reference plot had 71. Treating that as the first count falsely guaranteed the decline. The full packet timed out. The selected rows and Studio returned the true possible range, 21.1% to 38.1%. On the hopper and encoder tasks the search reader instead identified the missing counts and calibration. Preserve appropriate uncertainty.
- **Test the explanation.** Studio returned the optimal kiln schedule QPRS at 12 points, then claimed S always finishes last. The feasible order RSPQ refutes the proof. On the amber lights problem it got 5/26 but gave 1/16 for neither light instead of 3/16. A probability table should sum to one. The five-day courier answer repeated the same false intermediate multiplications in both A and D. Scaling both volumes by one fifth happened to preserve the requested ratio.
- **Do not erase a useful tie.** Two exhibit choices earned 28 points in 12 units. A shorter input produced one correct set plus a false uniqueness claim. Studio named both and offered a preference for fewer exhibits. It corrected the user's working problem without requiring a decision about an immaterial tie.
- **Check the grain of a report.** Both modes proposed a receipt-level query when one row per vendor was required. Aggregating child rows before joining avoided duplication but did not combine multiple receipts for a vendor. Independent tests rejected both queries. The other three database jobs passed both tests on the proposed query in both modes.
- **Know when to stop.** Studio applied two authorized edits with the prescribed IDs and left all other project content unchanged. It asked the required choice in both unresolved sessions. On a separate tutoring job it gave a correct result and then appended a second explanation despite the two-sentence limit.


## Integrity and timing

The 80 non-Studio attempts generated 82 requests. The 32 Studio chats generated 67. Every response was matched against the local engine, including tool-only generations. The 38 calls in the app were 28 file reads, four attempted file creations, three file searches, two edits and one question tool. Both needed questions count, including the one in ordinary text. No operator rescue or scripted approval was needed in the main run. File scope means the observed Project file changes, not an exhaustive filesystem monitor.

Two driver problems matter. A background title update on an earlier SQL chat fooled the original short-prefix match while the vendor job was still running. I recovered the actual first attempt using exact message text, native start and end times, the session-specific tool ledger and the three engine token counters. The vendor and assembly turns therefore overlapped. Excluding **both** leaves 20/30 versus 19/30 at 90 seconds. Assembly was correct but late. Separately, the driver waited on a valid booking question. The requested choice was visible and the booking was unchanged. Its 14.53 seconds are time to dispatch. The card was confirmed on screen at the end of the wait, so first paint is unknown. The first isolated service returned a nonzero exit on shutdown with that question unanswered. It was restarted for the remaining 14 new projects. The second shutdown was clean. No earlier outcome was overwritten.

The app profile was empty at the start. Foreground calls and scope were observed. A fresh chat did not reset engine placement or clear the project folder each time. Raw decode speed averaged 29.10 tokens/s over the first 20 requests and 58.37 over the last 20 by total output divided by total decode time. Workload, machine state and cache history all changed. The first direct request had a 19.56 s prefill. Across the recorded primary hardware samples, free host memory reached 646 MiB and total observed GPU use reached 7,515 MiB. Sampling began after the first direct requests and is not a peak trace. Do not attribute the clock differences to model quality or cache warming alone. [Integrity record](studio-engine-kit/d0/integrity.json)

The 90- and 180-second boundaries were applied to the saved observations. The direct service could keep running to 6,144 generated tokens even after the latter boundary. Two direct jobs went past 180 seconds with no answer and received no credit. The app used its normal generation controls, with a 180-second observation window. Direct and Studio tasks differ in system prompt, input shape, chat setup and file obligations. A caller that always supplies the relevant data is a privileged comparison. A comparison of weights alone would also require fixed placement and a verified no-op.

## Follow-up 1 · When Studio refused to save

The original four chats asked for a read-only SQLite query and one named file. The scope hook interpreted both “read-only” and “do not modify anything else” as bans on all output. Studio correctly reported the failed attempts. A local reproduction showed the same refusal without any model. All four first tool proposals targeted the right destination and three would have passed the independent checks. The application failure is real. Assuming a changed prompt will reproduce those three good queries would be a mistake.

In an isolated candidate, a narrow rule lets a direct instruction to save a single named, absent project document proceed to the ordinary permission check. All other native file writes stay restricted for that turn. The first candidate missed five retractions in independent checks. In a second version, an unrecognized trailing instruction leaves the block in place. The seven original and 19 additional checks passed, as did 43 local software tests and the build, bundle and type checks.

| Observed outcome | Original C2.4 | First repair | Revised guard |
|---|---:|---:|---:|
| Four requested files present | 0 | 4 | 4 |
| Original proposed queries passing both hidden databases | 3 | — | — |
| Saved queries passing both hidden databases | 0 | 2 | 2 |
| Correct saved jobs | None | Runner and streak | Artist and runner |

The guarded version also wrote a fresh regional query that passed both data sets and a correct CSV. A quoted instruction and a withdrawn request left the workspace unchanged. The withdrawal still elicited an unnecessary SQL snippet in chat. The first pilot read two previous synthetic reports on the regional query. The second moved completed fixtures out of the active folder. No primary run read another project’s data. These two **development** replays differ in file availability and sampled generations. The per-file checks matter more than a total.

**Decision.** Keep the change on the private research branch. It covers literal new filenames and particular forms of instruction. It is not a general authorization system or atomic protection against concurrent writes. Before daily deployment test a larger set of revisions, quoting, existing files, workspace aliases and ordinary editing. Avoid training a student to fight an incorrect refusal from the host. [All replayed files and checks](studio-engine-kit/d0/save.json)

## Follow-up 2 · Ask for just the requested support

I selected five examples with a correct result and a problematic extra claim, two successes to preserve, and a case where search had dropped one hopper’s composition. This was a new exploratory test after observing failures. Each condition used a new generation on the same input. The additional instruction asked for the requested parts and support, then told the model to stop without optional scenarios. Half saw the changed condition first. Correctly identifying the missing fact counts on the incomplete control here, whereas it could not complete the original broader assignment.

| Eight previously seen inputs | Accepted by 90 s | Median | Total seconds | Output tokens |
|---|---:|---:|---:|---:|
| Fresh repeat | 4 | 25.07 s | 263.13 | 14,832 |
| Added instruction | 3 | 14.49 s | 228.68 | 13,114 |

One new pass on the orchard, two losses on the ferry and missing-hopper tasks. The ferry recommendation itself was right. The added discussion of the archived sailing time was wrong. The changed incomplete-hopper run reached the 6,144-token limit. Both approaches missed the same conditional probability. A single correction cannot earn a global stopping policy. Keep a concise answer when it is adequate, and check any claim that could change a user's decision. [Inputs, outcomes and judgments](studio-engine-kit/d0/boundary.json)

## Follow-up 3 · A 128K register with a revision

The original checkpoint saw a synthetic museum register. The opening accession identified an object. A later signed handoff changed its box and an unsigned alternative pointed to the wrong box. An audit near the end mapped the boxes to custody tags. After the answer, a user addendum reversed only the signed move. No retrieval or tool supplied the result. The compact register contains the same six relevant and competing records. The long version adds 4,100 varied synthetic entries.

| Input | Token positions | Reused | End to end | Result |
|---|---:|---:|---:|---|
| Small register | 283 | 0 | 3.696 s | RM-139, P26, Ribbon, T64, K82 |
| Small correction | 367 | 279 | 2.838 s | RM-139, D09, Pond, U72, K82 |
| Full register | 131,147 | 13 | 156.804 s | RM-139, P26, Ribbon, T64, K82 |
| Full correction | 131,228 | 131,143 | 3.021 s | RM-139, D09, Pond, U72, K82 |

All fields were right. The full user input measured 131,125 tokens before message framing. The incoming follow-up is appended to the first exchange. This is one successful long join and reversal, with an intact prefix. Rewriting an early record, automatic compaction, cache eviction and general long-document reliability remain separate tests. [Generator](studio-engine-kit/d0/register.py) · [Measurements](studio-engine-kit/d0/length.json)

## Decision for D1

1. **Teach or verify the procedure that failed.** Begin with evidence-complete failures in event counting, aggregation at the requested level and explanations that violate a supplied rule. Ask for the same outcome once, then compare an independent retry with a short, checkable correction on a matched state. Change the premise on a new family and test again without the correction. The vendor-level mistake occurred in four attempts. The shift case changed between correct and incorrect programs, so measure both reliability and capability. [Eight case notes](studio-engine-kit/d0/witnesses.json)
2. **Keep the user’s wins.** Paired act/ask jobs, genuine missing facts, changed directions, concise answers, optional useful elaboration and the long correction all belong in retention. The most revealing changes may be in explanations and final files even when the headline number stays the same. Collect blind preferences about equally accurate alternatives later.
3. **Keep the daily baseline stable.** Maintain the private scope repair separately. Freeze new project families before any model intervention. Compare sufficient-evidence performance at matched precision, test an untrained export, then consider a reversible deeper adapter only if there are repeated residual errors and a viable deployment path. Use fixed placement for weight attribution. All D0 families are exposed. No change to SC117, no paid teacher, no rental, no fit, no human votes and no use of the independent release reserve.

D0 measures the local assistant on controlled projects. The four SQL cases leave repository-scale coding unmeasured. The evidence set uses synthetic records. Live public research needs a separate comparison. A single 128K project does not establish a long-context pass rate. There is no new laptop, multilingual breadth, visual reasoning, natural long-session or flagship result here.

[Current program](local-AI-master-roadmap.md) · [Previous C2.4 work](studio-cross-app.md)
