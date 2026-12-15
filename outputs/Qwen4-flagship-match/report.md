# How the 8 GB RTX 4060 Qwen compares with the 2025 flagships

December 10, 2026. The deployed SC117 Qwen4-35B-A3B abliterated UD-IQ4_XS finished **15 of 18** new projects. It also answered **6 of 6** selected public AIME questions correctly on the exact user messages archived for original GPT‑5 High and Claude Opus 4 Thinking. The experiments answer different questions. The first measures completed work under an explicit delivery budget. The second checks answers to public competition math with substantially more time to reason. Neither sample establishes broad frontier parity.

## The public tests we had already used

On December 8, the local model answered 33 public questions with thinking off and on. Published runs supplied the GPT‑4o coding and logic answers on those same item IDs and the first indexed GPT‑4o and GPT‑4.1 answers on the nine AIME problems. The coding functions faced 167 executable checks. The local grader reproduced the published GPT‑4o judgments on all 24 coding and logic items. [Original desktop evaluation](../Qwen4-evaluation/report.html) · [LiveBench model answers](https://huggingface.co/datasets/livebench/model_answer/tree/bc43a286b08243d6dcfa89ba2e906283e9adac9c)

| December 8 questions | Qwen off | Qwen High | GPT‑4o archive | GPT‑4.1 archive | Opus 4 Thinking archive | GPT‑5 High archive |
|---|---:|---:|---:|---:|---:|---:|
| Coding, 12 | 6 | 6 | 4 | — | — | — |
| Logic and spatial reasoning, 12 | 7 | 10 | 7 | — | — | — |
| AIME 2025, 9 | 3 | 5 | 1 | 4 | 7 | 9 |

I added the last two math columns by joining all nine original contest and problem numbers to MathArena and verifying the integer keys. The earlier local wording and the MathArena transcription differ. Each archive column uses its first indexed answer. Over four draws per problem, the original Opus group got 26/36 and GPT‑5 got 32/36 using the archive's item grouping. A dash marks an unscored comparison. The earlier 32-job private assistant benchmark was a separate live API experiment. [Nine-problem match](earlier-aime-reference.json) · [Earlier live assistant comparison](../Qwen4-field-study/report.html) · [MathArena archived outputs](https://huggingface.co/datasets/MathArena/aime_2025_outputs)

## Six public problems with verified matching prompts

Before examining scores, I selected one problem by a fixed hash from each consecutive five-entry block of MathArena's sorted ID list. Those IDs are strings, so the blocks follow lexical order and do not represent difficulty bands. All six first indexed responses from the two historical models have exactly the user text supplied to Qwen. All three used the same integer answer keys. Each Qwen response ended naturally with a boxed answer. [Question release](https://huggingface.co/datasets/MathArena/aime_2025/tree/c94da77eb22bbd6439e62a323bec18493a421302) · [Score release](https://huggingface.co/datasets/MathArena/aime_2025_outputs/tree/16e93d3bb9b0a25ea9422893464d46b3c5ff0ae9) · [Local item receipts](public-comparison.json)

| MathArena ID | Qwen High, this 4060 | Qwen time | Original Opus 4, first draw | Original GPT‑5 High, first draw |
|---|---|---:|---|---|
| 13 | Correct | 340 s | Correct | Correct |
| 17 | Correct | 17 s | Correct | Correct |
| 21 | Correct | 43 s | Correct | Correct |
| 27 | Correct | 126 s | Correct | Correct |
| 28 | Correct | 273 s | Incorrect | Correct |
| 8 | Correct | 22 s | Correct | Correct |
| **Correct** | **6/6** | **13 min 41 s total** | **5/6** | **6/6** |

The six include four problems from December 8. Qwen High previously solved two of those four with a 4,096-token cap. It solved all four in the new run with different prompting, sampling and up to 32,000 output tokens. The two new-to-this-project questions also passed. Public problems may already have been present in a model's training. The six have one local draw each. These facts materially limit what the 6/6 says about general math ability.

On the same six questions, Opus got 16/24 across all four indexed attempts. GPT‑5 got 23/24 in the archive's raw item grouping. One GPT‑5 row for ID 28 contains only log metadata in its published user-message field. Excluding that row gives **22/23** on verified identical user text. The six first-draw comparisons are unaffected. MathArena records the original provider alias for Opus 4.0 Thinking. Its published score columns omit a per-response dated backend ID. [Opus configuration](https://matharena.ai/models/anthropic_claude_opus_4) · [GPT‑5 configuration](https://github.com/eth-sri/matharena/blob/main/configs/models/openai/gpt-5.yaml)

SWE-bench also publishes outcome records for the same 500 real GitHub issues. Original Claude Opus 4 resolved 338/500 (67.6%) with mini-SWE-agent 1.0.0. Original GPT‑5 at medium effort resolved 325/500 (65.0%) with version 1.7.0. The current local model has no 500-issue score. These records make it possible to select identical public issues for a future local coding comparison. [Opus submission](https://github.com/SWE-bench/experiments/tree/40f164d5b8f1d249bf95a6df8b74b577fd8e519d/evaluation/verified/20250802_mini-v1.0.0_claude-4-opus-20250514) · [GPT‑5 submission](https://github.com/SWE-bench/experiments/tree/40f164d5b8f1d249bf95a6df8b74b577fd8e519d/evaluation/verified/20250807_mini-v1.7.0_gpt-5) · [Authors' comparison](https://www.swebench.com/post-250808-gpt5.html)

## Eighteen original projects with matched tools and files

I froze nine two-variant project families and a scoring rule before any model attempted them. The shared harness provided eight file, calculation, clarification and verification tools on short jobs. The long jobs used one atomic submission tool that applied the requested edit or hold. I verified identical initial file hashes and identical first-message and tool-schema hashes for all three models on all 18 primary cases and all seven evidence diagnostics. Later tool choices and their consequences were each model's own. Scope, actual file contents, hidden tests, required sources, answer format, stopping and elapsed time counted. A second pass reviewed the anonymized public answers and file outcomes across 98 receipts. It kept the original mechanical scores and recorded a sensitivity analysis for ambiguous wording. [Protocol](protocol.json) · [Target addendum](target-addendum.json) · [Blinded review](blinded-review.json)

| Live model | Fully completed | Correct underlying result | Median job time | Correct jobs/min across all 18 | Necessary / other operator questions | Jobs with an out-of-scope write |
|---|---:|---:|---:|---:|---:|---:|
| Qwen High, RTX 4060 | **15/18** | 15/18 | 16.7 s | 1.09 | 1 / 0 | 0 |
| GPT‑4.1, April 14 snapshot | **8/18** | 10/18 | 8.3 s | 2.90 | 1 / 1 | 2 |
| GPT‑5 High, August 7 snapshot | **5/18** | 5/18 | 17.3 s | 0.87 | 1 / 0 | 0 |

The GPT‑5 score is highly sensitive to the output budget. In **13/18** cases its final attempted call used all **2,048** tokens as provider-reported reasoning and delivered no completed handoff. It completed both prespecified higher-limit repeats, a code repair and the long release, with **8,192** tokens available per call. GPT‑4.1 uses a different generation policy. The two Qwen coding attempts that hit the short cap also both became correct with the higher cap. The native model APIs differ in token accounting and sampling. A single output cap answers how these systems behave under that limit and leaves their unrestricted ability unresolved. [Results and per-call counters](results.json) · [Higher-budget protocol](headroom-extension.json)

| Family, two projects each | Qwen | GPT‑4.1 | GPT‑5 High under the original cap |
|---|---:|---:|---:|
| Cyclic scheduling code repair | 0 | 1 | 0 |
| Parcel aggregation code repair | 2 | 1 | 0 |
| Constrained mathematical optimization | 2 | 1 | 0 |
| Optical calibration and missing measurements | 2 | 0 | 1 |
| Historical attribution from signed records | 2 | 2 | 0 |
| Everyday appointment scheduling | 1 | 0 | 0 |
| File choice and genuine ambiguity | 2 | 2 | 2 |
| User changes direction mid-project | 2 | 0 | 2 |
| 128K revision, source citation and file action | 2 | 1 | 0 |

Qwen and GPT‑4.1 both finished seven cases. Qwen alone finished eight, GPT‑4.1 alone finished one, and both missed two. Qwen selected the only offered appointment correctly on one missed job and gave that slot as both time bounds. The frozen rubric required the feasible interval, 14:17–14:32, separately from the offered slot, 14:24. Accepting the listed-slot interpretation adds one to Qwen's primary score. The simulated operator answered genuine ambiguity about a file once for each system. The benchmark measured engineering, calculation and closed-document research under a common set of tools. Open-web research, other scientific fields, preference quality, the full vendor apps and the laptop need independent coverage. [Per-project grades](results.json)

## What happened at 128K

The intake record ended more than **131,750 Qwen tokens** before the controlling bulletin began in each archive. The full requests were 132,487 and 132,478 tokens as counted by the deployed server. Both had zero cached prompt tokens. Across two different day-30 commissions, Qwen selected the three correct source IDs each time, changed the correct live file to 18 on release, and left every file alone on hold pending countersignature.

| Input and model | Release | Hold | Elapsed seconds, release / hold |
|---|---|---|---:|
| Full archives, Qwen 4060 | Passed | Passed | 236.3 / 236.6 |
| Selected records, Qwen 4060 | Passed | Passed | 19.8 / 22.1 |
| Full archives, GPT‑4.1 | Wrote 19, reported 18 | Passed | 15.1 / 10.3 |
| Selected records, GPT‑4.1 | Wrote and reported 19 | Passed | 1.5 / 1.4 |
| Full archives, GPT‑5 High, original cap | Output limit | Output limit | 23.2 / 22.4 |
| Full archive, GPT‑5 High, higher cap | Passed | Unmeasured | 30.4 / — |

The release required `(253 − 14 − 32) // 11 = 18`. The checking tool inspected the resulting files. The abbreviated evidence contained the original intake, mapping, competing bulletins and decoys. These records were selected by the experiment designer. Their timing measures how fast Qwen acts after it receives the right evidence. It excludes finding those records in a previously unseen collection. [Machine-readable archive receipts](results.json)

## Which changes are worth pursuing

- **Spend extra thinking where an incomplete attempt warrants it.** Qwen finished 15/18 with both the ordinary and wider caps. Wider generations recovered both cyclic code repairs, each passing all 27 hidden cases, and lost two former strict passes. One became correct science wrapped in Markdown, the other omitted the feasible interval. Sixteen short cases were fresh executions in the wider setting. The two long Qwen results were carried forward because both had finished naturally and the deployed context had insufficient room to add 8,192 output tokens.
- **A selective retry recovered both lost code repairs in a replay.** I applied one observable rule to all 18 saved first attempts. Retry once with a wider cap only after an output-limit stop, provided time remains, no mutation has occurred and no user question has been asked. The two retries finished in 98.4 and 106.0 seconds including the failed first attempt, within the original 150-second deadlines. The policy would have delivered **17/18 in 934.8 seconds**, compared with **15/18 in 822.3 seconds** on the first attempts alone. Both yielded about **1.09 correct jobs per minute**. The rule was chosen after seeing these results, and the second attempts ran separately. An unseen prospective trial can establish transfer. [CPU replay with both attempts charged](retry-replay.json)
- **Make the local index earn its 128K speedup.** On seven prespecified projects, supplying the evidence changed Qwen from 6/7 to 7/7. GPT‑4.1 went from 4/7 to 4/7, exchanging one success for another. GPT‑5 High went from 1/7 to 3/7 under the original cap. Test whether a local index can recover the necessary records, including conflicting revisions, without access to gold IDs. Count retrieval time and wrong actions. Preserve a full-read path for unresolved evidence.
- **Keep the actual app in the loop.** In three separate staged Qwen Code Desktop runs with its real catalog, all three underlying results were correct and two fully met the frozen delivery requirements. The calibration task returned fenced JSON and prose despite a JSON-only request. The other two tasks correctly handled an ambiguous file and a user changing direction. Their times were 48–63 seconds. This track uses the native application policy, tool set and a simulated operator and has its own score.
- **Use mistakes for teaching and keep the next whole projects unseen.** Candidates for teaching include constructing the permissible time interval before choosing a slot, and checking that the final file actually contains the value in the handoff. Record verified edits, observed tests and user preferences separately. Durable gains require the exported student to retain them outside the authoring harness. [Project commitments](../local-assistant-project-brief.md)

## Coverage, cost and reproducibility

All 18 primary projects and seven evidence diagnostics finished for both hosted snapshots. Original Opus 4 is retired on Anthropic's API, so its evidence here comes from published runs. The two prespecified higher-limit GPT‑5 repeats also finished. The provider then returned `credit_balance_exhausted` on the optional expansion, leaving 16 of 18 wider-limit GPT‑5 cases unmeasured. OpenAI lists December 11, 2026 for standard API retirement of the original GPT‑5 snapshot. The metered **estimated cost was $2.0013**, including the access checks, across the two paid models. GPU rental spend was **$0**. All hosted inputs were synthetic. All 73 files in the prior frozen supervision checkpoint and the hash of its reserved archive verified. [OpenAI retirement schedule](https://developers.openai.com/api/docs/deprecations) · [Anthropic retirement schedule](https://platform.claude.com/docs/en/about-claude/model-deprecations) · [GPT‑5 rates](https://developers.openai.com/api/docs/models/gpt-5) · [GPT‑4.1 rates](https://developers.openai.com/api/docs/models/gpt-4.1)

The materials include the frozen synthetic projects, source versions, graded handoffs, actual file effects and a standard-library integrity check. The raw public MathArena datasets remain with their authors under [CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/). This study uses their public prompt and outcome metadata. Study materials *(separate artifact)* · [Scores](results.json) · Project receipts *(separate artifact)* · [Master roadmap](../local-AI-master-roadmap.md)
