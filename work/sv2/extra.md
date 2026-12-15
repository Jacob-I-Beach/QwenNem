## When the app makes the handoff decision

I tested a second policy on six of the already exposed count prompts, with and without checking, in 12 new native sessions. The app triggered the existing Extra High synthesis request whenever the fast agent was about to conclude and the observed evidence contained a complete count record. Both calls were charged to the same 90-second clock. The synthesis request received the original request and observed evidence. It did not receive the earlier draft, a reference answer or a grade.

| Same six prompts | Primary fast runs | App-triggered answer step |
|---|---:|---:|
| Without checker | 3/6 in 64.9 s | 6/6 in 228.2 s |
| With checker | 5/6 in 121.0 s | 5/6 in 255.8 s |
| Both groups | 8/12 in 186.0 s | 11/12 in 484.1 s |

On the follow-up's own first drafts, six of twelve opening claims were right. Five wrong openings were followed by correct complete answers after the handoff. One timed out. The checked and unchecked groups took different paths before the checker could act. In fact **none of the follow-up answers needed an automatic revision**. The 5/6 versus 6/6 difference cannot be attributed to checker overhead. All twelve early requests matched the corresponding primary conditions after normalizing disposable paths. Follow-up design *(separate artifact)* · Actual follow-up answers *(separate artifact)* · Grades *(separate artifact)*

**A cheaper policy to test.** For these typed records, inspect all proposed count-and-fit claims in a draft. Substitute each one into the original constraints. When exactly one survives and the source is complete, display a short explanation built from those same verified quantities. When no unique candidate survives, keep the full answer step. This does not assume that any particular first line is true.

An offline replay could certify eight of the twelve early drafts, including two where the first line was wrong but a later candidate was right. Reusing the actual continuation on the other four yields the same 11/12 decisions in an estimated **306.6 seconds instead of 484.1**, about **37% less**. This calculation subtracts only the avoided final-request interval and includes the CPU check. It assumes equal cache and orchestration costs. The idea was developed on these cases. No 306.6-second live run occurred. Per-case conditional replay *(separate artifact)*

## Research decision

1. **Try selective escalation on fresh work.** Compare the current baseline, fast checked path and selective path in the actual app. Include new repositories or files, scheduling, multi-document arithmetic and structured decisions that cannot use the current grammar. Keep a plain response path for simple requests. Validate the rule for when to escalate separately from the quality of the final answer.
2. **Separate an early hypothesis from a recommendation.** Test earlier internal calculation and verification followed by a single visible answer. Continue to show real progress and questions. Grade the first visible conclusion, consistency with later statements and whether an earlier answer would have caused a wrong action. Test prose and output shape separately.
3. **Make questions and missing evidence cheap to recognize.** Pair an unwritten choice with a previously recorded preference that can actually be recovered. Pair a second read that obtains a missing row with a redundant read that cannot change the result. Measure control state, rejected tool calls and auxiliary latency without removing scope checks.
4. **Collect real preferences.** The offline review *(separate artifact)* contains five pairs of successful replies. Compare wording before timing. No votes have been entered. Record whether earlier results were seen. The eight teaching candidates *(separate artifact)* are labeled separately as observed behaviors or authored corrections. They have not been fitted, used as human votes, or promoted to the daily profile.

The speed and contrast probes used the same local weights. Q6, hardware changes and paid training remain independent research decisions. This trial cannot support a broad comparison with GPT-5 or Opus 4. See the master roadmap *(separate artifact)* and hardware plan *(separate artifact)*.
