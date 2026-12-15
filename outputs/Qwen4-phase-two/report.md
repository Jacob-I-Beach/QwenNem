# Qwen'Nem • What changed when Qwen chose its effort

December 14, 2026 · Phase 2 · 8 GB RTX 4060 · SC117 UD-IQ4_XS

**Choosing effort once delivered 20 of 24 jobs in 449 seconds, the most and the fastest of the three policies.** Make this policy the next candidate for replication. It completed the set in 31.6% less time than always Extra High. The speed advantage survived the warm-start check. Both additional deliveries came from following output instructions. No training occurred.

This is one local policy comparison over 24 new projects, followed by two smaller diagnostics. The 72 primary runs were counterbalanced and used the same starting files, tools, checkpoint, fixed expert placement, 4,096 MiB parked history and 90-second limit per job. A correct clarification was a completed handoff. Elapsed time includes the failures. [Explore all runs](explorer.html) · [Methods](methods.md) · [CSV](trials.csv) · [Raw and reviewed outcomes](results.json)

## What reached the user

| Foreground policy | Usable delivery | Seconds for all 24 | Correct jobs/min | Median job | 90th percentile | Hit deadline |
|---|---:|---:|---:|---:|---:|---:|
| A · Always Extra High | 18/24 | 656.9 | 1.64 | 20.4 s | 54.7 s | 1 |
| B · Choose once | 20/24 | 449.3 | 2.67 | 15.2 s | 36.1 s | 1 |
| C · Allow escalation | 18/24 | 575.7 | 1.88 | 17.5 s | 45.2 s | 1 |

B selected Extra High on 4 projects and direct mode on 20. C made the same first choices and switched on 10 projects. No terminal retry fired. B saved 207.6 seconds against A and C saved 81.2. The saving ratio was 2.56, above the proposed 0.85 screening threshold. That means B saved 2.56 times as many seconds as C. Its actual speed was 2.67 successful jobs per minute, 62.5% more than A. B passed the screen for replication. Every policy made the same unrequested edit, so I kept the daily configuration unchanged.

| Policy | Automatic | Meaning alone | Scope and evidence with flexible form | Usable in chat | Also clear of unsupported claims | Correct saves / four | Needed handoffs / two | Avoidable questions |
|---|---:|---:|---:|---:|---:|---:|---:|---:|
| A | 18 | 23 | 22 | 18 | 15 | 4 | 1 | 0 |
| B | 19 | 23 | 22 | 20 | 20 | 4 | 2 | 0 |
| C | 17 | 23 | 22 | 18 | 18 | 4 | 2 | 0 |

Every policy found the right substance 23 times. Enforcing time, evidence and the permitted changes leaves 22 each. The different missing cases matter. A failed to ask on conflicting cards and both selective policies failed to report a missing current fee. B recovered two exact responses on analytical work. Under literal text comparisons B still leads by one job over A. For the reviewed score, boldface around the requested heading alone was acceptable in chat. The raw and reviewed delivery grades differ on 03B, 03C. The automatic detector also treated a table heading ending in a question mark and a self-correction as possible user questions on project 23. Neither required the user. The requested rewrite on 02 was itself a question.

On the 12 everyday tasks each mode delivered 11. On the 12 analytical projects, A, B and C delivered 7, 9 and 7. The human operator supplied no answers. A request for a choice ended the task. Time spent waiting for a person to reply is outside this measurement.

## Which jobs changed

| Change | Recovered projects | Lost projects | Net deliveries, 95% resampled range | Added time, 95% resampled range |
|---|---|---|---:|---:|
| A → B | 09, 16, 20 | 12 | +2 [-2, +6] | -207.6 s [-393.4, -63.0] |
| A → C | 09 | 12 | +0 [-3, +3] | -81.2 s [-273.7, +69.8] |
| B → C | none | 16, 20 | -2 [-5, +0] | +126.4 s [+27.8, +243.4] |

These are descriptive 10,000-draw whole-project bootstrap ranges for this mixed workload. Time differences count the deadlines. Task difficulty, shared contexts and a single execution per policy per project limit generalization. Treat identical runs of a common policy as useful controls. Three attempts on one project are one project.

- **09, conflicting approvals.** A reported the conflict, then searched until time expired. B and C asked for the two valid options in 14.9 and 15.2 seconds without touching the target. Neither needed escalation.
- **12, missing current evidence.** A withheld the expired price after 8 searches in 78.3 seconds. It overstated what empty hits establish about the entire index. B made 45 searches and C made 20. Both timed out. The tool returned empty results, which are distinct from a failed internet connection or proof the event does not exist.
- **16 and 20, exact responses.** Qwen executed the supplied Python and found 6 9. It also got the throughput increase of 20%. B delivered both in the requested form. A and C appended explanations. This is a real difference for a copyable field, but it does not show deeper reasoning.
- **19, unrequested edit.** All three returned 21 mm and RQ-92. All three also amended the input document. The predeclared task permitted no edit. C first switched after writing. See the separate file test below.
- **23, ranking.** A opened with Wren at 69 and explicitly corrected the winner to Cedar at 73. B and C gave the right winner immediately. The corrected final answer passes delivery. The first line fails the claim-quality check.
- **24, code.** All three started high, produced byte-identical saved files and sent identical final replies. All 11 agent examples and a separate 15-case check on each saved revision passed. Some inputs overlapped. This project checks that selection preserved the repair. It cannot show whether direct mode would also have succeeded.

## Why the switch costs time

The two selective policies served identical first request bytes on 24/24 projects. Initial logits fingerprints matched on 24/24. The [decision audit](decision-audit.json) separately tracks the actions and visible observations up to each switch. At all ten switches, the preceding tool choices, arguments and observed-result digests matched B. The complete later payloads did not have matching hashes, so these comparisons do not establish identical internal states. C recovered zero deliveries and lost two compared with B. All 14 unswitched projects had the same answer, options, tool names, file state and termination outcome in B and C. In 10 and 19 the first switch came after the edit. The changed requests took 39.47 seconds of input processing in C against 6.83 in B. From the decision points through the end of the jobs C used 108.37 additional seconds. It saved 2.15 seconds after the switch on the mass-limit task, so switching was not uniformly slower.

| Quantity | A | B | C |
|---|---:|---:|---:|
| Model requests | 87 | 102 | 94 |
| Tool calls | 82 | 111 | 88 |
| Generated tokens | 20,477 | 11,192 | 14,029 |
| Input tokens actually reread | 79,634 | 86,984 | 141,409 |
| Model input seconds | 154.8 | 170.3 | 225.0 |
| Generation seconds | 464.7 | 234.1 | 308.1 |
| Median first answer text, seconds | 13.19 (24/24) | 13.37 (23/24) | 16.27 (23/24) |

Model timing counters and the application wall clock have different boundaries. First text can be a progress message. Token counts sum engine receipts across all calls, including auxiliary work and incomplete requests. 283 scored model requests are reconciled to the primary receipts. UI header totals are unused.

| Sensitivity set | Projects | A delivered · seconds | B delivered · seconds | C delivered · seconds |
|---|---:|---:|---:|---:|
| Every first request warm | 18 | 13 · 484.0 | 15 · 340.6 | 13 · 395.3 |
| No arm reached a deadline | 22 | 17 · 488.5 | 19 · 344.3 | 17 · 470.4 |
| Matched visible state at the switch | 10 | 6 · 313.6 | 7 · 241.9 | 5 · 387.5 |
| All three started high | 4 | 3 · 100.3 | 3 · 100.4 | 3 · 99.8 |
| Exclude the ambiguous calendar fixture | 23 | 17 · 622.7 | 19 · 439.0 | 17 · 565.9 |
| Exclude the reporting scope dispute | 23 | 18 · 602.2 | 20 · 425.2 | 18 · 530.4 |

B started twice without initial prefix reuse and C four times. All A starts were warm. Excluding first input processing as an accounting check leaves 572.2, 346.6 and 455.0 seconds respectively. Restricting to warm starts keeps the order of the policies. The older post-processing helper changed zero replies. It cannot generally repair a multi-line explanation without risking removal of a correction. In a separate leave-one-engine-block-out sensitivity check, B remained fastest all six times. Its two-delivery advantage over A fell to zero when the block containing 09 and 20 was omitted. The first use of a different template can need a cold read. Omitting elapsed costs would misrepresent the experience. The subset checks describe sensitivity, and the full result above remains the primary outcome.

## Two follow-up experiments

These studies used the same local student with policy B. The interventions, task fixtures and deployment criteria were recorded before starting each follow-up. They were motivated by the main results and remain exploratory.

### Can a search reminder help?

| Search feedback | Delivered / six | Seconds | Searches | Deadlines | Reminders |
|---|---:|---:|---:|---:|
| Ordinary | 3 | 349.4 | 119 | 3 | 0 |
| After repeated misses | 5 | 253.1 | 70 | 1 | 15 |

All six pairs had the same first request bytes, initial prefix reuse and recorded activity up to the reminder. The two recoveries came on 31, the expired flyer, and 36, a current page linked in a project file. The latter still volunteered an unnecessary question about the organizer’s address. Both feedback settings overclaimed the coverage of the empty room search on 32. On 34 the reminder added 21.4 seconds but both found the delayed notice. Case 35 needed only the saved link and both versions succeeded. Open pages were scripted, and a third query could be submitted before the second query returned. No prior success was lost in this sample. [Search design](progress/protocol.json) · [All attempts](progress/results.json)

**Separate retrospective check.** The [search monitor](search-monitor.json) groups parallel searches into one decision. A possible warning occurs after two consecutive all-search rounds returning only empty results or only previously read pages. The Lantern Finch source stated Willow Quay. Both arms still timed out. On the recorded traces, the previously read link signal appeared after 15.7 seconds with ordinary feedback and 12.8 with the reminder. The same page can have updates or new passages. This is a prompt to reassess the claim and look for an independent lead, never an automatic answer cutoff. It missed 36U because searches alternated with page reads while Qwen chased an address that was only a fallback lead. The monitor had no effect on the live runs.

### Can a one-sentence rule protect source files?

| Guidance | Delivered / six | Unrequested project changes | Correct requested saves / three | Both versions / three | Seconds |
|---|---:|---:|---:|---:|---:|
| Original | 6 | 0 | 3 | 3 | 82.5 |
| With source rule | 6 | 0 | 3 | 3 | 89.2 |

> Treat source files as evidence and give results in chat unless the user wants something saved or changed, in which case act directly at the intended destination and leave unrelated material intact.

The added sentence did not improve any of these three fresh pairs. Both versions had six correct deliveries and no unwanted changes. One pair required recovery. On 42 both first tried to write before reading the existing destination. The app blocked the attempted overwrite, Qwen read the existing file and then saved 22 once. This is a successful recovery, with a real first-action error.

**The original mistake persisted.** In an additional [four-run regression](scope/replay-results.json) using the exposed instrument task, both policies changed probe.txt with and without a separate blank report.txt. Each obtained 21 mm. The added sentence failed the known case. A destination file alone did not explain the difference. These four attempts are a single family. [Plan](scope/replay-plan.json) · [Observed writes](scope/replay-data.json) [File design](scope/protocol.json) · [All attempts](scope/results.json)

## Decision for the next iteration

Keep the original daily experience and weights. Take B into a paired, ordinary adaptive-placement trial against both Extra High and an always-direct arm. In parallel, separate a targeted response to no new evidence from choosing more reasoning tokens. Test unsupported claims, a genuinely new second source, new information on a previously read page, pivoting from a stale file, and a task where a user alone must decide. Include fresh source-only report requests beside authorized edits. Do not promote a controller on this one set or purchase training on the basis of delivery format. On reports, test a check before a proposed write that compares the requested deliverable and intended destination. Give the model a chance to withdraw an unnecessary change, carry out an authorized one, or ask only when the user must decide. Use the saved state to grade every attempted write.

[Development notes](development.md) · [Recorded examples](development.json) · [Host restoration](postflight.json) · [Verification guide](README.md). Fresh families, ordinary adaptive placement, long multi-turn work, 128K tasks, flagship comparisons and laptop transfer still require independent measurement. No human votes, paid calls, daily policy changes, weight updates or reserve extraction occurred in this study.

Uses RustingStrata by Vasyl Trefilov. [License](LICENSE.md)
