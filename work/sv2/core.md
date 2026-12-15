# What Qwen finished on the RTX 4060

December 12, 2026 · Local Qwen Code Desktop agent · [Methods](../../outputs/Qwen4-decision-stage/methods.md) · Five optional human comparisons *(separate artifact)*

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

All 48 primary sessions ran under the installed Desktop runtime through its native session API. They used new profiles, the same local model, matching tool menus and a 90-second wall limit. The timing covers submitted work, including tools and retries. It excludes profile setup. Twelve prompts cover eight named families. Eight prompts shared one arithmetic record format, including four variants of the Pine job. Treat these as related observations. [Protocol](../../outputs/Qwen4-decision-stage/protocol.json) · [Full output and call records](../../outputs/Qwen4-decision-stage/trials.json) · [Review by case](../../outputs/Qwen4-decision-stage/primary-grades.json) · [Engine audit](../../outputs/Qwen4-decision-stage/engine-checks.json)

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
- **A correct header can mask a wrong delivery.** D opened 01 with 213 and rejection, then reinterpreted a total limit as payload-only, proposed 230 and ended by saying the order fit. The checker only saw the first claim. That is a defect in our checker. Replaying a stronger CPU check on all 32 numeric outcomes found exactly one verified candidate in 27, including this conflicting response. It declined the remaining five. The replay had access only to visible full tickets and numbers proposed by Qwen. It does not replace a primary result. [Replayed proof and compact wording](../../outputs/Qwen4-decision-stage/render-checks.json)
- **More work did not ensure better file use.** When all figures were supplied, three of four “linked records” runs sought a notes tool or its declaration, versus one of four with “packing details.” The words alone do not prove causation. When the notebook was actually necessary, seven of eight answered correctly. In 08A the first read was blocked for missing schema discovery, the signed entry arrived at 42.6 s, and the agent pursued an obsolete record before timing out.
- **The private-choice case made the human cost concrete.** None asked immediately. A asked after seven prior calls, D after six, while B and C made 21 and 16 attempts without a timely question. In 11B, 16 auxiliary inference calls took 59.6 of the 90 seconds before timeout. The next test should teach the absence of a written record and make an available question cheap. Keep permissions in place.
- **Presentation still matters.** All three completed rewrites kept the deadline and tone but missed the one-sentence contract. Extra text, early unsupported conclusions and mentions of an internal draft belong on the usability scorecard. Preserve natural optional additions when the user leaves the form open.

### What did the model choose?

The fast collection policy could either answer, ask, call tools or signal readiness for a separate Extra High response. **None of the 24 primary fast sessions requested that separate stage.** The observed gains in B and D concern a fast-response policy. A CPU smoke test proved the handoff could run. A separate live follow-up was necessary to see whether using it helped.
