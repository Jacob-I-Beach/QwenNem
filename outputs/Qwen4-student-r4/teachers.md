# Is Max effort the right teacher?

The R4 audition used [DeepSeek's official service](https://api-docs.deepseek.com/quick_start/pricing/) and its [High and Max settings](https://api-docs.deepseek.com/guides/thinking_mode/). Both the Pro and Flash aliases saw the same development inputs. We did not assume an ordering by size, price or effort. The December 14 [Flash release](https://api-docs.deepseek.com/updates/) made this worth checking again.

## The test

[80 prompts](lesson-bank.json) come from **24 authored subjects**. Sixteen subjects each supply two possible target sources in both presentation orders, or 64 related questions. The other eight supply only the competing record and require one of two lookups. A response can earn supported-answer credit even after an unnecessary query. The shortest-path grade requires an immediate answer in the first group or one valid call in the second group. A function request is validated against a deterministic subject-aware tool. None of the simulated search queries access the public internet.

Each hosted attempt could use two model rounds, the first with up to five tool calls. Each round had the same 2,304-token limit. High and Max were interleaved. The teacher saw the actual source results of any executed calls and no answer key. The two settings are separate generations. These small, correlated tasks do not establish broad teacher superiority.

| Teacher and effort | Supported /80 | Shortest verified /80 | Answered correctly with both records /64 | Looked again with both records /64 | Missing source recovered /16 |
|---|---:|---:|---:|---:|---:|
| Flash High | 60 | 40 | 50 | 24 | 10 |
| Flash Max | 63 | 42 | 53 | 22 | 10 |
| Pro High | 49 | 36 | 44 | 31 | 5 |
| Pro Max | 37 | 19 | 32 | 46 | 5 |

Across all four conditions the accepted-answer union covered 71/80. Pro Max added four successes over Pro High while losing sixteen. Flash Max added ten and lost seven. More effort did not consistently help the same requests. Pro Max had 37 unfinished attempts, including requests for further tool work beyond the test allowance. This is an interaction between model, task, simulator and budget. Long research sessions could produce a different ranking. [Results](teacher-results.json) · [Overlap and extra actions](teacher-audit.json).

## A problem with this test

The simulated records identify values by subject and scope. For some questions that is too little context. A request about where a survey took place was paired with a note giving a saved site for the group. Those are different claims. Neither the model nor a human can be sure the survey occurred there. All four teacher settings investigated further on that item. We cannot call that desire for verification an intelligence failure.

The development set and the fit were already frozen by the time we audited this case. We preserved the actual training history. The 4 variants on this subject should be quarantined before another fit, and the remaining records should be reviewed for the same mismatch. A [separate stress screen](ambiguity-plan.json) checks the distinction between a plan and a confirmed result on 16 fresh pairs. Do not count those as 32 independent problems.

## What R4 actually learned from these teachers

The selector admitted 48 supplied-answer decisions verified without an additional lookup. It also found ten usable queries that reached the right authority and whose final answers passed. An individual validated query could be extracted from a multi-query attempt. It was re-executed against the same record before inclusion. Unsupported dates, answer-bearing queries and inappropriate scope terms were excluded. The 58 decisions are distributed across Flash High, Flash Max, Pro High and Pro Max in counts of 16, 15, 13 and 14. Each has a checked canonical answer. The remainder are reference demonstrations or previously checked R3 examples. A teacher label is evidence of a correct candidate decision. The experiment does not prove that the model supplied knowledge unavailable from a reference program.

The [local comparison](overlap-results.json) asks the R3 parent and R4 to solve the same development cases in direct mode at 144 output tokens. The students and hosted candidates have different templates, budgets and sampling. The R4 run includes training examples and cannot establish transfer. Only fresh projects can do that.

## Privacy and cost

Only synthetic development questions, function schemas, their own conversation histories and simulated observations went to DeepSeek. No exam inputs, real chats, project files, private notes, activation captures or student weights were supplied. Reasoning fields passed back to the originating provider within a tool interaction remain distinct from any training labels. The public study contains aggregate counts, task IDs and fingerprints. The [official terms, section 4.2](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html) cover training other models subject to the agreement.

The 320 teacher attempts used 507 completion requests. All 320 local reply files were recorded from 05:13 to 05:17 UTC on December 16, inside the published off-peak window. The [price table](https://api-docs.deepseek.com/quick_start/pricing/) identifies the aliases as V4.1 Flash 1214 and V4 Pro 0813, and lists off-peak prices at half the peak rates. Reported input, cache-hit and generated-token usage imply about $0.16 at those rates, or $0.32 at peak. The immediate observed balance change was $0.06. The difference is unreconciled. Only a settled account statement could establish the final charge. The conservative per-request reservations totaled $4.19 under the $5 cap. No other hosted teacher was called.

## What the teachers added over the actual parent

This [same-case comparison](overlap-results.json) used the R3 parent as the reference. “Additional” means a correctly delivered teacher answer where the local R3 run missed. Four teacher calls on the same case cannot be counted as four distinct opportunities.

| Condition | Supported /80 | Minimal /80 | Additional over R3 | R3 succeeded and this condition missed |
|---|---:|---:|---:|---:|
| Local R3 | 42 | 23 | – | – |
| Flash High | 60 | 40 | 23 | 5 |
| Flash Max | 63 | 42 | 25 | 4 |
| Pro High | 49 | 36 | 15 | 8 |
| Pro Max | 37 | 19 | 11 | 16 |
| Local R4 after training | 53 | 35 | 17 | 6 |

At least one hosted run solved **31** of the parent's 38 misses. The parent uniquely solved **two**. Of the 31 potential corrections, 22 carried a selected teacher contribution under the stricter demonstration rules. In the other nine the lesson used the authored reference. R4 recovered 17 of the 31, including 13 of the 22 teacher-labeled examples. The two students had 39 and 49 successes with both records supplied, and only 3 and 4 with the wrong record on hand. Each hosted setting made 5 to 10 recoveries on those 16 missing-source cases.

These are outcomes on the course itself. The hosted prompt often presented retrieved facts in text, while the student also saw examples of them as tool observations in training. Query text and canonical targets were controlled. The comparison cannot establish that the selected teacher caused a particular gain. That would require training the same model on the identical tasks with each competing teacher or the authored reference and comparing fresh transfer. Recheck the evidence before counting further research as a mistake. The revised records in the [proposed course](revised-examples.json) address the loose matching in this first bank.

For another audition, start with the task a teacher actually fixed, include a matching case where Qwen succeeded without it, and test the same decision with a second observation. Keep the budget for extra rounds separate. Flash Max earned the first audition on this type of short task. Pro Max still supplied a unique verified answer. Teacher scarcity and incomplete records deserve attention before increasing generation effort.
