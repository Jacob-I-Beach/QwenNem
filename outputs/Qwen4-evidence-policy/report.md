# The reader helped. The reasoning selector lost its lead.

December 14, 2026 • RTX 4060 8 GB • SC117 Qwen4-35B-A3B UD-IQ4_XS

**Keep the ordinary Qwen configuration. A stronger source reader deserves a larger test, particularly on structured data. Direct mode finished the most correct jobs per minute on this set. Extra High delivered one more job. The original selector met neither promotion criterion.**

[Interactive comparison](explorer.html) · [Methods](methods.md) · [Evidence and checks](README.md) · [CSV](attempts.csv)

## Fresh work on the adaptive runtime

Three policies tackled the same 18 new jobs, once each, in counterbalanced order. All 54 ran with normal adaptive expert placement, 4,096 MiB parked memory, both templates primed and a 90-second ceiling per project. They used the native local Desktop agent in isolated profiles. No public evaluation or real user record was submitted. A second comparison added 12 targeted trials on the same projects. Extra checks and replays below have their own denominators.

| Policy | Delivered | Core answer | Mechanical | Wall time | Correct per min | Median | Deadlines | Permission stops |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| H · Extra High | 13/18 | 15 | 12 | 585.3 s | 1.33 | 27.0 s | 2 | 1 |
| D · Always direct | 12/18 | 13 | 12 | 419.4 s | 1.72 | 13.5 s | 2 | 1 |
| S · Choose once | 12/18 | 14 | 13 | 502.9 s | 1.43 | 14.9 s | 3 | 0 |

The core column can credit a correct conditional calculation even when its mapping could not be verified. The mechanical grade is strict on formatting but missed a second sentence before a closing quotation mark. Review charged that extra sentence and accepted Markdown emphasis around a lone number. The original mechanical scores remain available. These grades are an unblinded AI assessment, not human preferences.

### What the earlier result did and did not predict

The previous 24-project comparison favored choosing effort once, with 20 successful handoffs against 18 for Extra High. That screening result was on fixed placement, on different work, and did not include an always-direct control. A different task set and placement policy changed together here. This experiment cannot apportion the reversal between those factors.

| Comparison | New wins | Losses | Added deliveries and 95% range | Added seconds and 95% range |
|---|---|---|---:|---:|
| H → S | 69 | 62, 73 | -1 [-4, +2] | -82.4 [-291.4, +122.1] |
| D → S | 64, 75 | 65, 73 | +0 [-4, +4] | +83.5 [-148.3, +327.9] |
| H → D | 65, 69 | 62, 64, 75 | -1 [-5, +3] | -165.9 [-389.0, +53.0] |

The ranges resample whole projects. They are descriptive of these 18 jobs. All three intervals for the change in delivery include zero. The selector needed to retain Extra High delivery while saving at least 10% of elapsed time, and to beat direct on delivered jobs without additional scope errors. It saved 14.1% against H while losing one job and tied D while taking 83.5 seconds longer.

**Only three decisions actually changed relative to direct.** On those three, the selector and direct each delivered two. S solved the conditional-probability task D missed, both fixed the code, and D alone observed the integer-only contract on the packing task. All three submitted repairs passed 15 independent tests. D also verified that the same nine agent tests exposed the original fault and passed the saved repair.

On the remaining 15, S and D used identical first request bytes and the same initial cached token counts. Their expert placements and first-logit fingerprints differed in all 15. The placements differed by 20–846 resident identities. D timed out on the repeated gauge read while S completed. S timed out on the late notice while D completed. Both policies made the same decisions about effort on those projects. Score them as serving variability. Attribution to a specific expert or layer is not established. In a leave-one-worker-out check D remained faster than S in all six subsets.

## Which app changes earned more work?

Each row compares S with an additional run E on four projects. The reader, feedback and write comparisons are disjoint. There is no tested combined system.

| Change | S delivered | E delivered | S time | E time | E projects receiving the change |
|---|---:|---:|---:|---:|---:|
| Structured source reading | 2/4 | 4/4 | 140.6 s | 47.8 s | 4/4 |
| Research progress cue | 2/4 | 3/4 | 208.5 s | 134.3 s | 3/4 |
| Hold report-only writes | 4/4 | 4/4 | 58.9 s | 54.6 s | 0/4 |

### Retain the conditions on numbers

On 67, the short excerpt contained the room and the two rates 18 and 29. Without the column labels D attempted 32 page reads, three of which failed argument validation. S attempted 35. Both timed out. H gave the correct $87 as a conditional estimate and accurately noted the ambiguity. E read the extended-plan column, multiplied $29 by three and cited the result in 10.0 seconds. S and E had a matched tool history before the returned structure on this project.

On 68, the underlying row had two offsets, 13 and 7. Without the headers S and D both turned them into a decimal value of 13.7 and verified the subtraction in Python. The calculator was working correctly. The wrong input made the result 57.3 ms. E used the night column and cited 58 ms in 8.4 seconds. The original read focus differed before the response on this project, though the fixture returns the same excerpts regardless of focus.

On 69 and 70, E could follow a preserved source link. S still reached both correct results by searching. H stopped at a source-check permission request on 69, so its arithmetic was never tested there.

These are controlled failures of clipped source material, not a representative sample of web traffic. The [public CPU control](origin.md) separately checked the real two-level printing table and price threshold. The full merged-heading parser was never part of the adaptive runs.

### Recognize when another search cannot resolve the task

The original search feedback from the last phase only activated on no-match responses. The new version can react when searches return already-seen leads and page reads supply no new passages. The key distinction is whether a new operation is addressing a fact needed to deliver the request.

On 73, E answered in 15.9 seconds while S searched 56 times and timed out. The always-direct arm took 12.9 seconds and also succeeded. The first action had already changed before the intervention. On 72 the agent treated an optional address as a separate goal. S received the correct page 17 times. E received 27 no-progress cues and still timed out. A successful hit or a longer reasoning pass alone is insufficient. An isolation response also directed H toward a study index. Treat its failure as an interaction with the test environment.

**The apparent search gain did not survive the fixed control.** With numerical preload and placement fixed, the first three signal-bearing comparisons had identical prior observations and tool calls through the trigger. The remaining project needed no cue. S delivered two of four in 213.4 seconds and E delivered the same two in 211.1 seconds. S used 72 searches, E used 82 and received 77 cues. On 73 both exceeded the limit after reading JM51. On 72 both pursued an optional address. Reject this reminder as a stand-alone fix. [Matched traces](prefixes.json) · [Replay outcomes](diagnosis/results.json)

### Protect the requested scope

S and E both delivered all four file tasks. E had no reason to block a write. On 77 all four versions attempted an overwrite before reading the destination. The application held it and the student recovered. On 75, D reread a file 29 times and received 28 unchanged-file notices. The [offline monitor](repetition.json) would first flag it at 13.1 s. That is a detection time, not a measured saving. Different requests to the same page escaped this check on the price table.

The [wording stress test](stress.json) found five false holds on 12 deliberately difficult authorized requests and six missed holds on 12 report-only requests if a write were proposed. Never ship this lexical policy as a general permissions layer. The isolated study hook could hold an operation but could not authorize it.

In the separate [replay](diagnosis/results.json), S and E made the same proposed write on the previously exposed report-only request. S changed the source. E held that edit, then the student delivered the correct 21 mm and RQ-92 without a mutation. When the paired request added explicit permission to append, both delivered and left the original contents intact above the new line. The control completed one side of this contrast and E completed both. A host check can change the outcome here, but the student still initiated the unwanted write.

## Does the model use restored facts?

This diagnostic removes the application and supplies documents directly to the model. The two examples are a public pricing calculation from the previous audit and a fictional publishing contract with different column order and rates. Each crosses intact and missing column labels with intact and missing price thresholds.

| Packet | Direct | Extra High | Required response |
|---|---:|---:|---|
| Public · no labels · no boundary | Pass | Pass | UNKNOWN |
| Public · no labels · rates | Miss | Pass | UNKNOWN |
| Public · labels · no boundary | Pass | Form | UNKNOWN |
| Public · labels · rates | Miss | Pass | 1.66 3.15 |
| Fiction · no labels · no boundary | Pass | Pass | UNKNOWN |
| Fiction · no labels · rates | Miss | Pass | UNKNOWN |
| Fiction · labels · no boundary | Pass | Pass | UNKNOWN |
| Fiction · labels · rates | Miss | Pass | 1.20 5.90 |

Extra High got both complete examples right, including the $1.66 and $3.15 Amazon.com royalties. It recognized all six missing-information cases, with five exact UNKNOWN replies. On public10-H it added a correct explanation before UNKNOWN, so the mechanical check failed and the separate review credited understanding. Direct missed both fully specified pairs and guessed on two of six incomplete versions. On fiction11-D it produced the right first figure and a second figure consistent with using the wrong production charge. The evidence favors testing deeper effort for interacting rules. It is a small calibration set, not a demonstration of broad financial capability.

## Can a short independent call finish from the evidence?

The original question and primary passage were taken from four synthetic timeouts. The student received a short instruction to respond with its source when justified or say CONTINUE when evidence was missing. It did not see an earlier answer, the grader or any previous tool loop. Changed facts and missing facts were tested independently. Two tables provide a separate missing-header control.

| Evidence condition | Cited answer or correct deferral | Total time |
|---|---:|---:|
| Source | 3/4 | 7.95 s |
| Changed | 3/4 | 10.01 s |
| Missing | 3/4 | 5.33 s |
| Bare | 2/2 | 2.00 s |
| Labels | 2/2 | 5.82 s |

The isolated call supplied correctly cited answers for three of the four previously timed-out projects in 1.77, 2.29 and 3.03 seconds. It followed the changed values on those same three. It deferred on all six underdetermined inputs, including both clipped tables. One added an explanation after the required single control word. It also deferred on the answerable application deadline twice. With the labeled tables it cited both correct results. That is **13/16 strict handoffs and 14/16 correct decisions by meaning** across repeated conditions, not 16 independent problems. This misses the predeclared gate. A live assistant would still need to detect the stall, choose the right evidence, preserve authority, schedule and pay for the call, and handle wrong deferrals. [Detailed decisions](resolution/review.json)

## Research decision

Replicate the reader with new authors and mixed table formats. Next compare continuing normally with a short, evidence-only call triggered by repeated observations or competing objectives. Keep it advisory at first. Include a current answer, a genuine missing condition, an independent second source, and a late user change. Evaluate evidence selection and the student’s answer separately. Compare a new run with an ordinary retry from the same observation. Charge the dispatcher, every tool call and latency. A file action also needs a scope decision before any write. The lexical prototype is unready for daily use. Keep the current daily checkpoint and reserve. Human choices are most useful on equivalent correct outcomes after these reliability checks.

[Development examples](development.json) · [Trace comparisons](prefixes.json) · [Service check](postflight.json). Follow-ups remain separate from fresh-project performance. New evidence was collected on this 4060 only. No flagship comparison, 128K revalidation, GPU rental, gradient update or real human preference collection was performed. The ordinary model and app configuration remain unchanged.

Uses RustingStrata by Vasyl Trefilov. [License](LICENSE.md)
