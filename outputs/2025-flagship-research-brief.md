# Matching a 2025 flagship on a local computer

## Target and evidence

Aim for [broad GPT-5.x or Opus 4.x performance](Qwen4-tool-discovery/general-agent.md). Preserve original GPT-5 and Opus 4 references. GPT-4.1 (April 14, 2025) remains calibration. Compare the SC117 Qwen4-35B-A3B UD-IQ4_XS RTX 4060 student and full app separately. Replicate on other checkpoints, later hardware and the 8 GB RTX 5060 laptop alone. [Commitments](local-assistant-project-brief.md) · [GPT-4.1](https://openai.com/index/gpt-4-1/) · [Field study](Qwen4-field-study/report.html)

The earlier neutral comparison was 16/32 completed jobs for Qwen and 18/32 for GPT-4.1. An intervening local application completed 15/16 on different projects after retrieval, high thinking and deterministic reply formatting. The December 10 comparison used 18 fresh projects with matched tools and budgets. It produced 15/18 for Qwen, 8/18 for GPT-4.1 and a strongly output-capped 5/18 for original GPT-5 High, which then passed both wider-limit retries. Item-level published results for the original targets now complement these live runs. [Routing and replication study](Qwen4-route-transfer/report.html) · [Matched flagship study](Qwen4-flagship-match/report.md)

I would score two comparisons. Give both models the same files, user changes, tools, permissions, evidence snapshots and first-pass grader to compare models. Then give each system its best permitted wrapper, with the same information and external capabilities available, to compare what a user gets. Predeclare resource limits. Publish correctness by domain, wall time, first useful output, avoidable questions and erroneous writes. Keep the desktop and laptop results separate.

For a future broad claim, I propose an initial margin of five percentage points on first-pass completion. A match would require project-paired uncertainty bounds consistent with falling no more than that margin behind overall and in each core domain. An overall win would additionally require a positive overall difference with uncertainty accounted for. Use simultaneous domain bounds for a joint claim. The current small studies are pilots. Domains should include unseen codebases, mathematics, scientific evidence, everyday file and data work, multi-turn coordination, and research across long documents. Include blinded expert review for scientific explanations and writing where several answers can be sound.

## A finding from the saved route trials

| Fresh four-project set | Correct jobs | Time across all 16 jobs |
|---|---:|---:|
| Retrieve evidence, then use high thinking | 15 | 189.9 s |
| First have Qwen propose a check, then use focused evidence and high thinking | 14 | 252.7 s |
| Best achievable count by choosing among the four previously observed fixed executions, with the fastest observed time for that outcome | 15 | 142.7 s |

The check-planning route gained zero successes over ordinary retrieval and lost one. It used 62.8 additional seconds. The final row is an optimistic hindsight bound from a lightweight join of saved receipts. For each job, take the fastest successful observed run if any route succeeded, or the fastest observed failure otherwise. It excludes the cost of predicting the right route. The difference from fixed retrieval was 47.2 seconds, approximately 25%. On the original 32 jobs the analogous bound was 31 completions versus 28 for fixed retrieval. Repeated generations can change outcomes. This calculation only describes the executions already recorded. [Primary displayed results](Qwen4-route-transfer/primary-format.json) · [Fresh-project displayed results](Qwen4-route-transfer/replication-format.json)

## Decision experiments and their current status

The [initial replay](Qwen4-decision-replay/report.md), [supervision treatments](Qwen4-supervision/report.md), [source comparison](Qwen4-source-verification/report.md) and [native decision experiment](Qwen4-decision-stage/report.md) have run. The last compared 48 sessions and 12 exploratory follow-ups. It establishes a local trade-off between time and successful delivery. No comparable new flagship scores have been collected. Test the selective use of a separate answer stage on unseen projects and distinguish an accurate final answer from a trustworthy interaction. [Current brief](local-assistant-project-brief.md) · [Curriculum](Qwen4-training-data/curriculum-map.md)

**Live selective update.** The [42-session local test](Qwen4-selective-live/report.md) did not reproduce the estimated speed gain against always using a separate reasoning call. The wider comparison against ordinary Extra High did save time, with the same delivered count. These two comparators should remain distinct. Repeat identical decision states before attributing a change to the routing policy. No new hosted comparison was made.

**Can the student learn when one more observation is worth its cost?** The previous selectors chose an initial route. Here the unit of teaching would be a decision partway through a job, after a source was read, a calculation finished or the user corrected an instruction.

1. Create matched families across several domains. In one version the visible evidence settles the request. In another, a visible revision points to one missing source. In a third, a private user preference is the missing input. Include cases where the first hit looks plausible but belongs to a different version, and cases where additional searching offers no useful information.
2. On development cases, branch from the exact same visible state. Compare stopping and answering with one additional evidence lookup, an independent calculation, or one focused clarification when appropriate. Record the observed change in correctness, elapsed time, tool calls and user burden. A justified negative finding or uncertainty statement can be a correct completion.
3. Teach from both sides of the decision. Include examples where a lookup recovered a wrong answer and where another lookup wasted time or introduced an error. Give the deployed policy only the current request, its observations and the available tools. Start with a cheap CPU selector compared with a fixed rule and model-led selection.
4. Test on whole new projects and a frozen local copy of the research sources. A replayable search index gives both systems the same evidence and keeps private queries local. Measure missed necessary searches, needless searches, corrections after contradictory evidence, final completed work per minute and avoidable user callbacks. Count the time spent choosing.

Selective retrieval and learned search have experimental precedents. The proposed test connects decisions after a tool result to verified user outcomes and local latency. [Self-RAG](https://arxiv.org/abs/2310.11511) · [Search-R1](https://arxiv.org/abs/2503.09516)

## Three complementary research directions

**Reusable, verified operations.** Let the teacher turn a recurring operation into a small local tool with a typed contract and independent tests. An as-of lookup could select the revision in force on a particular date in several domains. Test whether the student recognizes when the operation applies, supplies the right dates, and abstains if the source hierarchy or cutoff is missing. Count the cost of building a tool separately from the savings on subsequent unseen tasks. Our earlier ledger interpreter showed a speed advantage within one registered format. Cross-format reuse and appropriate invocation are the open questions. [Large Language Models as Tool Makers](https://arxiv.org/abs/2305.17126)

**Verification-guided effort.** Test whether a cheap initial attempt plus a genuinely independent check can identify the subset worth more thinking. A unit test or dimensional check can falsify an answer. In scientific work, use the original experimental endpoint, an independent source or a blinded reviewer. Compare with always using high thinking at matched total time. Prior experiments on mathematics show why prompt difficulty can change the payoff from extra inference. [Scaling LLM Test-Time Compute Optimally](https://arxiv.org/abs/2408.03314)

**Memory that handles corrections.** Keep source identity, effective date and supersession in persistent local memory. Test a later session in which the user changes a standing preference or a project document is revised. Grade whether Qwen uses the new value, can identify where it came from and recognizes a missing authority. The subsecond 128K follow-up established computational reuse on one live slot. This next test measures accurate retrieval after changes and restarts. [LongMemEval](https://arxiv.org/abs/2410.10813)

## Compare combinations fairly

For roadmap item 109, run the base, each proposed improvement and both together on paired projects. Report raw scores and the difference of differences. A mixture of quick answers and deeper corrections should face both a fixed-budget control and a second ordinary attempt at equal wall time. Report timeouts and incorrect visible conclusions separately. Treat 24/32-expert results as new configurations. Never substitute a wider teacher, a cached correction or another quantization for the actual daily student. [Research design](Qwen4-routing-research/experiments.md)

## A fast assistant that feels dependable

Evaluate factual success before judging the experience. For equally correct work, blind comparisons should test whether the answer was easy to use, whether a progress update actually helped, whether initiative saved time and whether the assistant knew when to stop. Report time to first useful information separately from first token, refresh of a cached conversation, time to the checked handoff and human correction time. Preserve difficult reasoning when the evidence warrants it. Compare with the named reference on the same work and allow an inconclusive result.

Test IQ4_XS versus higher precision as a quality question. Test acceleration with the same weights as a speed question. Report 4060 and laptop results independently with a cold 128K document and short follow-ups. A microbenchmark gain is insufficient to claim a better daily assistant. [Deployment experiment plan](Qwen4-backend-study/precision-and-throughput.md)

## Weight-level research and the rental decision

Keep the abliterated checkpoint in the experiment and include its matched stock control. Measure correct completions on legitimate requests each model attempts, unnecessary refusals, justified uncertainty and confidently wrong answers. Also compare correctness on the subset both attempt. The earlier tensor swaps failed the prespecified fresh-gain criterion. That leaves the possibility of a useful edit open without attributing general intelligence to greater willingness to answer. [Local tensor intervention study](Qwen4-divergence-study/report.html)

I would reserve the initial rental budget for a diagnostic that can change an engineering decision. On repeated substantive failures, supply decisive evidence and compare the deployed quantization with a higher-precision version of the same edited checkpoint, if available. Match templates, decoding and tools and record any unavoidable runtime differences. If higher precision fixes the error, test where precision is worth its memory cost. If both variants make the same conceptual error, a small teacher-trained adapter becomes a candidate. Export and test the actual quantized student on fresh projects, including retention of general skills. [Activation-aware weight quantization](https://arxiv.org/abs/2306.00978) · [QLoRA](https://arxiv.org/abs/2305.14314)

Adversarial evaluation can supply pressure throughout this work. Have independent examiners challenge an answer with stale documents, counterexamples to ordinary code, conflicting measurements or revised instructions. Reward accurate recovery and evidence-backed decisions. This gives the project a difficult opponent across domains and an outcome we can verify on the desktop.

## Stability before crediting a weight edit

The [first internal edit](Qwen4-shared-transfer/report.md) gained nine on 64, one fixed and zero shuffled. [Activation](Qwen4-activation-stability/report.md), [resets](Qwen4-expert-stability/report.md) and [daily controls](Qwen4-daily-controls/report.md) motivate matched history and actual choice checks. No new hosted comparison.

## Reference correction and cadence

Only two of thirteen cap-limited GPT-5 attempts were tried at the higher allowance. Both passed. Use adequate model-specific headroom and separate equal-time results on named versions. Keep historical, live, application and unassisted comparisons distinct. [Audit decisions](Qwen4-program/audit-plan.md)
