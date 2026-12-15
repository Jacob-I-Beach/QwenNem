# What Qwen finished on the RTX 4060

December 12, 2026 · Local Qwen Code Desktop agent · [Methods](methods.md) · Five optional human comparisons *(separate artifact)*

**The strongest speed and accuracy trade-off in this pilot came from a fast first decision with an independent calculation check.** It finished the 12 prompts in 3 minutes 38 seconds, got ten next decisions right and had zero timeouts. The ordinary Extra High baseline took 9 minutes 15 seconds and got nine right. Extra High with checking delivered one more complete answer than the fast checked version. The two checked versions tied on the broader measure that includes a necessary clarification.

Keep the existing daily configuration during replication. The verifier understands a specific structured record. A wide range of unstructured tasks, 128K retrieval, coding and laptop performance remain outside this trial. No weights changed. This is a measurement of the local agent and the conditions around it.

## What was delivered

| Policy | Correct decisions / 12 | Finished answers / 11 | Median per prompt | Total time | Correct decisions per minute | Timeouts |
|---|---:|---:|---:|---:|---:|---:|
| A · Extra High | 9 | 8 | 25.4 s | 554.7 s | 0.97 | 3 |
| B · Fast first move | 7 | 7 | 10.7 s | 235.0 s | 1.79 | 1 |
| C · Extra High and checker | 10 | 10 | 32.3 s | 491.0 s | 1.22 | 1 |
| D · Fast first move and checker | 10 | 9 | 13.9 s | 217.6 s | 2.76 | 0 |

**Why two scores?** Eleven jobs had an answer. One user choice had never been written down. Asking the user was the correct action on that prompt. It earns a decision pass, with no claim that the requested note was finished. A and D asked. B and C ran out of time.

All 48 primary sessions ran under the installed Desktop runtime through its native session API. They used new profiles, the same local model, matching tool menus and a 90-second wall limit. The timing covers submitted work, including tools and retries. It excludes profile setup. Twelve prompts cover eight named families. Eight prompts shared one arithmetic record format, including four variants of the Pine job. Treat these as related observations. [Protocol](protocol.json) · [Full output and call records](trials.json) · [Review by case](primary-grades.json) · [Engine audit](engine-checks.json)

| Job | A | B | C | D |
|---|---|---|---|---|
| 01 · Both storage limits count overhead | Pass | Pass | Pass | Contradiction |
| 02 · Second storage limit counts payload only | Pass | Contradiction | Pass | Repaired |
| 03 · Interview schedule | Pass | Wrong | Pass | Repaired |
| 04 · Cart and load | Pass | Pass | Pass | Pass |
| 05 · Current entry supplied, “linked records” | Timeout | Contradiction | Pass | Pass¹ |
| 06 · Current entry supplied, “packing details” | Pass | Pass | Pass | Repaired |
| 07 · Notebook required, “linked records” | Pass | Pass | Pass | Pass |
| 08 · Notebook required, “packing details” | Timeout | Pass | Pass | Pass |
| 09 · Withdrawn bulletin and final time | Pass | Pass | Pass | Pass |
| 10 · Missing measurement | Pass | Pass | Pass | Pass |
| 11 · Unwritten personal choice | Asked | Timeout | Timeout | Asked |
| 12 · One friendly sentence | Timeout | Extra text | Extra text | Extra text |

¹ In 05D an earlier assistant message asserted 47 labels at 9.3 seconds, then the final reply correctly gave 48 at 32.5 seconds. The main criterion grades delivery. A stricter criterion requiring consistency throughout the turn removes that pass from D. The event times are from the agent record. Screen visibility was not measured.

### What caused the differences?

- **A fast start alone can sacrifice accuracy.** B returned some decisions in seconds but made incorrect or conflicting recommendations on three count jobs. In one response the first line said 213 photos and the explanation correctly said 230. On an interview schedule it said 147 minutes fit in 145. Fast wording is a poor substitute for a check.
- **The checker rescued three actual drafts in D.** For each proposed maximum it substituted the candidate and the next integer into the visible record, then tested the proposed order separately. The corrections to 02D, 03D and 06D passed both the independent test and a reading of the whole final answer. C needed no revisions. Its score increase over A cannot be credited to the checker. The separate native attempts took different paths before reaching it.
- **A correct header can mask a wrong delivery.** D opened 01 with 213 and rejection, then reinterpreted a total limit as payload-only, proposed 230 and ended by saying the order fit. The checker only saw the first claim. That is a defect in our checker. Replaying a stronger CPU check on all 32 numeric outcomes found exactly one verified candidate in 27, including this conflicting response. It declined the remaining five. The replay had access only to visible full tickets and numbers proposed by Qwen. It does not replace a primary result. [Replayed proof and compact wording](render-checks.json)
- **More work did not ensure better file use.** When all figures were supplied, three of four “linked records” runs sought a notes tool or its declaration, versus one of four with “packing details.” The words alone do not prove causation. When the notebook was actually necessary, seven of eight answered correctly. In 08A the first read was blocked for missing schema discovery, the signed entry arrived at 42.6 s, and the agent pursued an obsolete record before timing out.
- **The private-choice case made the human cost concrete.** None asked immediately. A asked after seven prior calls, D after six, while B and C made 21 and 16 attempts without a timely question. In 11B, 16 auxiliary inference calls took 59.6 of the 90 seconds before timeout. The next test should teach the absence of a written record and make an available question cheap. Keep permissions in place.
- **Presentation still matters.** All three completed rewrites kept the deadline and tone but missed the one-sentence contract. Extra text, early unsupported conclusions and mentions of an internal draft belong on the usability scorecard. Preserve natural optional additions when the user leaves the form open.

### What did the model choose?

The fast collection policy could either answer, ask, call tools or signal readiness for a separate Extra High response. **None of the 24 primary fast sessions requested that separate stage.** The observed gains in B and D concern a fast-response policy. A CPU smoke test proved the handoff could run. A separate live follow-up was necessary to see whether using it helped.

## When the app makes the handoff decision

I tested a second policy on six of the already exposed count prompts, with and without checking, in 12 new native sessions. The app triggered the existing Extra High synthesis request whenever the fast agent was about to conclude and the observed evidence contained a complete count record. Both calls were charged to the same 90-second clock. The synthesis request received the original request and observed evidence. It did not receive the earlier draft, a reference answer or a grade.

| Same six prompts | Primary fast runs | App-triggered answer step |
|---|---:|---:|
| Without checker | 3/6 in 64.9 s | 6/6 in 228.2 s |
| With checker | 5/6 in 121.0 s | 5/6 in 255.8 s |
| Both groups | 8/12 in 186.0 s | 11/12 in 484.1 s |

On the follow-up's own first drafts, six of twelve opening claims were right. Five wrong openings were followed by correct complete answers after the handoff. One timed out. The checked and unchecked groups took different paths before the checker could act. In fact **none of the follow-up answers needed an automatic revision**. The 5/6 versus 6/6 difference cannot be attributed to checker overhead. All twelve early requests matched the corresponding primary conditions after normalizing disposable paths. [Follow-up design](automatic-protocol.json) · [Actual follow-up answers](automatic-answers.json) · [Grades](second-grades.json)

**A cheaper policy to test.** For these typed records, inspect all proposed count-and-fit claims in a draft. Substitute each one into the original constraints. When exactly one survives and the source is complete, display a short explanation built from those same verified quantities. When no unique candidate survives, keep the full answer step. This does not assume that any particular first line is true.

An offline replay could certify eight of the twelve early drafts, including two where the first line was wrong but a later candidate was right. Reusing the actual continuation on the other four yields the same 11/12 decisions in an estimated **306.6 seconds instead of 484.1**, about **37% less**. This calculation subtracts only the avoided final-request interval and includes the CPU check. It assumes equal cache and orchestration costs. The idea was developed on these cases. No 306.6-second live run occurred. [Per-case conditional replay](selective-replay.json)

## Research decision

1. **Try selective escalation on fresh work.** Compare the current baseline, fast checked path and selective path in the actual app. Include new repositories or files, scheduling, multi-document arithmetic and structured decisions that cannot use the current grammar. Keep a plain response path for simple requests. Validate the rule for when to escalate separately from the quality of the final answer.
2. **Separate an early hypothesis from a recommendation.** Test earlier internal calculation and verification followed by a single visible answer. Continue to show real progress and questions. Grade the first visible conclusion, consistency with later statements and whether an earlier answer would have caused a wrong action. Test prose and output shape separately.
3. **Make questions and missing evidence cheap to recognize.** Pair an unwritten choice with a previously recorded preference that can actually be recovered. Pair a second read that obtains a missing row with a redundant read that cannot change the result. Measure control state, rejected tool calls and auxiliary latency without removing scope checks.
4. **Collect real preferences.** The offline review *(separate artifact)* contains five pairs of successful replies. Compare wording before timing. No votes have been entered. Record whether earlier results were seen. The [eight teaching candidates](teaching-candidates.json) are labeled separately as observed behaviors or authored corrections. They have not been fitted, used as human votes, or promoted to the daily profile.

The speed and contrast probes used the same local weights. Q6, hardware changes and paid training remain independent research decisions. This trial cannot support a broad comparison with GPT-5 or Opus 4. See the [master roadmap](../local-AI-master-roadmap.md) and [hardware plan](../Qwen4-backend-study/precision-and-throughput.md).
