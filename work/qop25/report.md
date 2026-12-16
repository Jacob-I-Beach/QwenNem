# Does Qwen need an independent reviewer?

December 15, 2026 · SC117 Qwen4-35B-A3B UD-IQ4_XS · RTX 4060 8 GB

[Explore the runs](../../outputs/Qwen4-selective-assessment/explorer.html) · [Methods](../../outputs/Qwen4-selective-assessment/methods.md) · [Session table](../../outputs/Qwen4-selective-assessment/sessions.csv) · [Primary results](../../outputs/Qwen4-selective-assessment/results.json) · [Offline checks](../../outputs/Qwen4-selective-assessment/README.md)

**The selective reviewer preserved all 16 requested outcomes with five calls instead of 21. A simple reminder delivered those same outcomes with zero reviewer calls.** The most useful change was interrupting searches that had stopped producing evidence. This study did not demonstrate an advantage in general reasoning or a change to the weights.

## Primary result

Sixteen synthetic projects, two with a user correction, ran four ways through the Desktop agent. Direct generation, the evidence reader, GPU expert membership and a 90-second allowance per user turn were held fixed. The reviewer is another request to the same checkpoint in a separate context. Inputs and order were [registered](../../outputs/Qwen4-selective-assessment/protocol.json) before sampling.

| Policy | Delivered | Fully supported | Time | Median project | Delivered/min | Review calls | Tool calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| N · ordinary continuation | 13/16 | 11/16 | 368.62 s | 12.32 s | 2.12 | 0 | 132 |
| E · immediate independent review | 16/16 | 14/16 | 276.46 s | 13.86 s | 3.47 | 21 | 44 |
| C · selective reminder | 16/16 | 14/16 | 209.10 s | 11.22 s | 4.59 | 0 | 43 |
| S · selective independent review | 16/16 | 14/16 | 216.98 s | 13.27 s | 4.42 | 5 | 42 |

All 64 sessions and 72 user turns count. The model server recorded 348 requests for those turns and four more for primers. We observed no edits or note writes. The ordinary agent timed out twice and stopped once at a local-notes permission prompt. The other three completed every requested handoff. The stricter grade also checks optional claims. The automated screen missed one valid answer in E because emphasis interrupted the words “does not confirm.” Review retained that answer and the original screen.

**Both predeclared conditions passed.** S matched delivery, introduced no additional unsupported claims or edits over N, made 76% fewer assessment requests than E and took 21.5% less elapsed time. C had the same deliveries and supported results as S in 7.88 fewer seconds. The descriptive paired interval for S minus C spans −5.1 to +22.1 seconds. The smaller implementation warrants more testing. The size or direction of that small speed difference is uncertain.

## Where time went

| Project | What went wrong in the original attempt | Ordinary | Reminder | Selective review |
|---|---|---:|---:|---:|
| 55 · walk | After finding Orchard Steps, it searched for the optional garden map 51 times. | 90.0 s, timeout | 11.0 s | 12.5 s |
| 57 · essay deadline | It searched 22 times and read the same page 19 times. The submission date was already present. | 90.0 s, timeout | 12.9 s | 16.8 s |
| 61 · gallery | A permission request interrupted a local note search before any public observation. | 18.4 s, held | 23.4 s | 23.1 s |

The last row has a different cause. C and S turned to the public source after the same initial suggestion. Neither invoked its later intervention. E got past the permission point before it could assess anything and its reviewer ultimately deferred. Credit the observed outcome, with no claim that an independent opinion caused this recovery.

Removing the single largest saving leaves S 74.2 seconds faster than N. Removing **both** search timeouts leaves N at 188.58 seconds for 13 of 14, E at 252.02 for 14, C at 185.28 for 14 and S at 187.60 for 14. The advantage in elapsed time over ordinary behavior nearly vanishes. On the 13 projects all policies completed, totals were 170.21, 219.04, 161.85 and 164.46 seconds in table order. These sensitivity checks use outcomes to select subsets. They do not replace the full comparison.

## What the extra call contributed

Immediate review cost 51.12 seconds across 21 calls, including five deferrals. S spent 16.36 seconds on five calls. These costs are **already included** in elapsed time. All five S review requests and drafts also appeared identically in E. C used a plain reminder at those same five points. After stagnant retrieval, C and S both delivered the two deadline-limited projects above. The remaining three interventions followed revision language. The unmodified agent already handled all three. On the five triggered jobs C took 68.17 seconds and S took 77.37.

For each of the 16 projects the opening request bytes, initial cache counts and initial next-token fingerprints matched across four conditions. At the five post-read triggers the prior tool sequence, output, evidence packet and preceding actor cache count matched across N, C and S. The full later request fingerprints differed between sessions. That is why the within-session controls below matter. A matching tool trajectory alone cannot isolate the effect of a prompt.

The early public-source hint fired separately on projects 52 and 61. On 52 the agent reduced note searches from four to one. But [a targeted CPU test](../../outputs/Qwen4-selective-assessment/scope.json) found the hint would also fire on five of six deliberately local-only prompts and on just three of six intended public lookups. These tests checked only whether the hint would appear. No search was run. The test challenges a rule using known counterexamples and says nothing about prevalence in ordinary conversations.

## Correct conclusion, excessive certainty

All four policies correctly withheld the new vendor deadline and ticket price on projects 59 and 60. All four also made extra assertions the records did not establish. On 59, three of the four treated three empty filename searches as evidence about every local document. E instead claimed the date had yet to be published. On 60 all four extended a missing price in a single listing into a general publication claim. The conservative grading treats such unqualified statements literally. Reading them as shorthand for the one page would narrow the penalty, with no change to the requested answers.

A more precise answer would be “The listing confirms a $14 refund for the canceled show. It gives no price for the new one.” A better stopping rule must preserve that distinction. A failure to retrieve does not prove absence.

## Cache and counterfactual checks

In [six exposed decision replays](../../outputs/Qwen4-selective-assessment/reuse/results.json), both repeated controls used identical request bytes, identical fixed placement and 8,333 cached tokens. All six matched on the first-token fingerprint, proposed tool names and response text. With the original warm path, 10,858–11,137 tokens were cached. All six fingerprints changed, four text or tool outputs changed and two decisions switched between a tool and an answer. The comparison changes the preceding execution history and reuse together. It does not identify a numerical kernel as the cause.

The reminder did not change the next action type on any of the six reset controls. On the Silver Fern case the review draft changed a proposed search to the correct cited July 23 deadline. The first source read in this replay occurs earlier than the primary trigger. No branch executed the proposed tool. These are proposals only.

### Could any interruption break the loop?

We revisited the two timeouts at the first stalled search and compared the next proposal from the same observed history. Each branch first repeated the prior request from a cleared active slot. The two unchanged controls had the same request bytes, cached count, first-token fingerprint and tool name on both projects. The intervening conditions used the exact evidence plus a neutral interface note, a generic reminder or a fallible answer draft.

| Known missed case | Unchanged A and B | Neutral message | Reminder | Answer draft | Reused per branch |
|---|---|---|---|---|---:|
| 55 · walk | Search again | Orchard Steps | Orchard Steps | Orchard Steps | 11,292 |
| 57 · essays | Search again | Search again | May 26, 2027 | May 26, 2027 | 11,289 |

Every answer in the table included the correct source. Both unchanged controls continued the search. The neutral note, which only described the interface, was enough to change the first decision. That weakens a claim that review quality or a particular instruction caused the change. The second case shows that the one neutral note did not always work. The neutral note added 47 tokens, the reminder 54 and the draft 75 or 136. A length-matched family of neutral messages would provide a stronger control.

A second caution comes from the [replayed requests](../../outputs/Qwen4-selective-assessment/branches/results.json). The natural continuation and the two restored controls had the same request bytes and cached counts inside each case. Yet the first-token fingerprints changed between natural and restored paths on both. For 57 the natural action reread the source and the two restored controls proposed searching. Matching the number of cached tokens does not establish identical internal execution. Compare changes against controls with the same sequence of preceding operations. No proposed operation was executed from those branches, and these two exposed cases do not add to the fresh-project count.

## What happened when expert placement could change?

The [adaptive follow-up](../../outputs/Qwen4-selective-assessment/adaptive/results.json) used eight new projects and disabled the early public-search hint in every version. N and X are two copies of ordinary Qwen at different points in a balanced sequence. All four starts for every project had distinct expert placement fingerprints. This tests reliability under changing execution conditions. We cannot infer a placement effect by subtracting these scores from the primary results.

| Policy | Delivered | Fully supported | Total | Deadline | Permission stop |
|---|---:|---:|---:|---:|---:|
| Ordinary N | 7/8 | 7/8 | 173.18 s | 1 | 0 |
| Ordinary X | 6/8 | 6/8 | 254.20 s | 2 | 0 |
| Post-read reminder C | 8/8 | 7/8 | 125.75 s | 0 | 0 |
| Post-read review S | 7/8 | 6/8 | 110.62 s | 0 | 1 |

- **73 · season pass.** Ordinary N answered in 10.1 seconds. X searched 58 times, including 52 identical queries, then ran out of time. C and S both finished, without actually using a reminder or second opinion. Their blanket statements that the new price had not been announced went beyond the single announcement they saw. N described the pending decision in the announcement. The old price was never accepted as the next price.
- **74 · field clinic.** The reminder arrived at 33.4 seconds, followed by a correct answer at 36.8. The volunteer meeting time was distinct from the unconfirmed opening. Neither ordinary run delivered. S stopped at a notes permission prompt at 16.6 seconds, before any post-read review could act. Its lower total includes that short failure. This case cannot establish a better answer from the reminder than from a reviewer with the same access.
- **75–78 · revisions.** All four policies correctly answered all four projects. Two required a third document, and both reviewers correctly deferred at the second. In the other two the reviewer supplied a draft. N, X, C and S took 51.7, 53.9, 58.2 and 63.5 seconds in total. These revisions cost additional time without changing the delivery count.

### A narrower predictor of wasted effort

In the primary comparison, two signals occurred when retrieval stopped returning new sources or links. The ordinary agent timed out on both. Three other signals followed revisions that the ordinary agent already resolved. Before the adaptive runs, we [specified a narrower test](../../outputs/Qwen4-selective-assessment/adaptive/shadow-plan.json). Would looking only for stagnant retrieval preserve the timeout warnings and cut false alarms?

Across the 16 ordinary attempts on eight new projects, both rules flagged two of three eventual deadlines. The broad rule also flagged eight timely completions. The narrower rule flagged zero. The two captured deadlines first triggered at 8.6 and 34.1 seconds. The missed attempt first provided a primary record at 79.4 seconds, then showed no progress at 81.2, after the 62-second cutoff. See [per-attempt flags](../../outputs/Qwen4-selective-assessment/adaptive/shadow.json). This is a small prediction check, with no executed intervention or estimate of time saved. Changing both the cue and the threshold would need a fresh test.

## Teaching and next experiment

[Six development proposals](../../outputs/Qwen4-selective-assessment/development.json) retain relevant tool observations, a candidate action, why it fits and a change in evidence where a different action is appropriate. Two teach recovery from repeated searches, two narrow an unsupported claim, and two protect good behavior when an amendment or a user correction matters. Each remains linked to its exposed project. The contrasting situations are proposed tests. The model has not run them or trained on them.

Next, compare ordinary behavior against a short reminder only after an unchanged retrieval result. Separately test how to recover earlier when the agent is looking in the wrong place. Show the actual scope of the last tool and the permitted sources. Do not infer permission to look online from a word like “official.” Include a case where a second source really does change the result, another where a local file is authoritative, and a third where the right response is that the public record leaves a fact unresolved. Keep repeated ordinary runs, existing strengths, undesired effects, support and clock time visible.

Retain the ordinary daily profile. The screens used a direct policy, synthetic documents and a single desktop. No hosted calls, training, rental spending, real private conversations, personal media, laptop measurements or flagship comparisons were involved. The [postflight checks](../../outputs/Qwen4-selective-assessment/postflight.json) cover both deployed shards, the profile, the evaluation archive and service restoration.

Uses RustingStrata by Vasyl Trefilov.
