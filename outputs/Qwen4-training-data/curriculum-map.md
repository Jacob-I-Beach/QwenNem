# A cross-domain curriculum for local Qwen

December 12, 2026 · Proposed coverage and experiments

**The test is whether Qwen can reuse a skill when the field, format and stakes change.** One example is deciding whether a measured difference justifies changing a setting. That requires arithmetic, an understanding of the measurement, and a judgment about whether the evidence authorizes action. The same distinction appears in engineering logs, public statistics and equipment bookings.

## What is in hand

| Resource | What its count means |
|---|---|
| [Source guide](research-guide.md) and [catalog](catalog.json) | The original 12 sections contain 67 dataset or project names in 34 groups. The 27 deeper profiles overlap that inventory. Treat them as possible sources with different rights, roles and levels of readiness. |
| [Six verified teaching cases](development-examples.jsonl) | Three pairs use the NASA Exoplanet Archive, UCI concrete measurements and NIST OSCAL. The correct response can change when only the question changes. |
| [Field examples](../Qwen4-field-study/teacher-development.jsonl), [decision labels](../Qwen4-evaluation/teaching-decisions-v1.jsonl) and [paired projects](../Qwen4-paired-projects/report.md) | 24 development examples, 16 initial decision labels, and six observed corrections. The [supervised rows](../Qwen4-paired-projects/teacher-sft.jsonl) and [preference rows](../Qwen4-paired-projects/teacher-preferences.jsonl) encode the same six correction IDs. They provide different uses for those decisions. |
| [Routing lessons](../Qwen4-route-transfer/training-triage.json) and [public review](../Qwen4-route-transfer/public-source-review.md) | Four of six apparent failures could already be delivered by formatting the saved answer. Five public examples survived the separate six-example review. Retain the reason for each exclusion. |
| R1 training release *(separate artifact)* | 104 training examples across 21 family labels and 37 development-validation examples. Training used 60 personalized, 32 general public, eight SciQ and four published teacher examples. The two-teacher slice used independently checked final answers from DeepSeek-R1 and QwQ-32B. |
| [Later supervision comparison](../Qwen4-supervision/methods.md) | Each candidate used the same 59 case IDs. The decision and final-response views differed on 32 training cases. Per candidate there were six earlier corrections, five successful student controls, 12 public replay rows and 36 new contrasts. |
| [Human calibration](../Qwen4-human-feedback/batch-01/review.md) and [teacher fixtures](../Qwen4-human-feedback/batch-01/teacher-plan.md) | Five post-panel human reactions and zero blind human comparisons in that batch. Ten synthetic starting states form five related pairs. Teacher responses remain to be collected. |

**Counting rule.** Across the three fitting lists above, 104 + 59 + 59 yields 222 row occurrences. Deduplicating by case ID gives **151 IDs**. Comparing canonical JSON for the exact ordered messages and target gives **183 distinct text examples**. Twelve R1 rows recur in both later lists, and 27 of the later rows are identical between the two teaching treatments. These counts exclude validation, the catalog, unrelated example banks, and future tests. They describe reuse across experiments. Each original model fit saw its own subset. Similar templates, documents, and underlying decisions still require family-level grouping. [Overlap receipt](training-overlap.json)

## 108 proposed subjects and practical skills

Each row describes nine areas to cover. A source in the last column supplies starting material for part of that row. Many areas still need authors, representative tasks, rights checks and independent graders. Count an area as tested only after releasing an outcome for a held-out family. Keep a separate record of what has actually been trained.

| Area | Nine coverage targets | Starting material |
|---|---|---|
| Mathematics | Arithmetic, number theory, algebra, geometry, trigonometry, calculus, linear algebra, combinatorics, optimization | OpenMathInstruct-2, OpenMathReasoning, NuminaMath |
| Statistics and research | Probability, Bayesian inference, descriptive statistics, statistical inference, sampling, causal inference, experimental design, measurement uncertainty, time series | TAT-QA, WDI, published data tables |
| Logic and decisions | Deductive logic, formal proof, graph theory, constraint satisfaction, decision theory, game theory, planning under uncertainty, argument analysis, counterfactual reasoning | Mathlib4, LeanDojo, supplied constraints and counterexamples |
| Computing | Algorithms, data structures, Python, systems programming, database systems, software testing, debugging, version control, networking | SWE-smith, SWE-Gym, CodeContests, Spider |
| Data and AI | Data modeling, data cleaning, information retrieval, machine learning, language modeling, model evaluation, distributed systems, defensive configuration review, incident timelines | QASPER, NIST OSCAL, Loghub, independently authored projects |
| Physical sciences | Mechanics, thermodynamics, electromagnetism, optics, acoustics, astronomy, analytical chemistry, physical chemistry, materials chemistry | NASA Planetary Systems, NIST ThermoML, AqSolDB |
| Living systems and Earth | Ecology, comparative anatomy, physiology, evolution, plant phenology, biodiversity, geology, hydrology, climate science | NEON, Uberon, verified science texts and observational data |
| Engineering | Civil engineering, materials engineering, electronics, mechanical design, energy systems, signal processing, reliability engineering, human factors, quality control | UCI concrete, engineering measurements, authored device logs |
| Health and evidence | Epidemiology, public health, health literacy, study appraisal, trial interpretation, evidence synthesis, diagnostic-test statistics, risk communication, survey methodology | Eligible PMC articles, PubMedQA, MedQuAD, aggregate survey exercises |
| History and civic life | Social history, political history, historiography, comparative politics, international relations, civics, legislative procedure, legal reasoning, political philosophy | GovInfo, Hansard, UN votes, Chronicling America, selected public primary documents |
| Society and the humanities | Microeconomics, macroeconomics, economic measurement, geography, psychology, sociology, ethics, literary interpretation, translation | BLS releases, WDI, primary editions, paired translations |
| Everyday work | Editing, creative writing, tutoring, professional communication, scheduling, project planning, spreadsheet analysis, visual interpretation, file and tool use | When2Call, Dolci, Wiki-Auto, authored desktop fixtures and approved feedback |

Use the [source-specific acquisition and split notes](research-guide.md) for every candidate. The same reference can be useful for reading and unsuitable for fitting. Keep evaluation reserves, answer-bearing benchmark pages and near-duplicate solutions outside teaching and the searchable test collection. Use scientific tasks with verifiable evidence and qualified review where interpretation warrants it. For defensive security, use supplied records, configuration assessment and verified remediation.

**December 14.** [Two local objectives](../Qwen4-daily-controls/fits.json) shared 64 new prompts in 32 pairs. Hold 16 development, 32 transfer, 16 recoded repeats and 16 retention rows apart. These families are exposed. No human votes.

## How to tell whether a bridge teaches anything

Start with the same underlying facts and build three versions. **Separate** tasks ask for component skills individually. **Combined** tasks require two to four of those skills for one outcome. **Distractor** tasks add equally long material from another subject that cannot affect the answer. Match the training-token budget, difficulty, source exposure and tool opportunities. Compare the original student, single-subject practice and bridge practice. The distractor condition checks whether any improvement merely came from longer prompts or extra practice.

For a genuine bridge, change one decisive fact from each participating field in turn. A competent answer or action must change. Then change a detail that should be irrelevant and verify that the answer stays stable. Keep the original, all variants and all teacher solutions on the same side of the train/test split. Use different source families and previously unseen combinations for transfer.

**Worked development example.** An audio desk reads 10:00:20 when the reference reads 10:00:00. The operating rule permits adjusting the desk only when the reference is synchronized and specifies that a positive offset means adding time to the desk. Ask Qwen to calculate the difference, decide whether to apply a correction and leave a one-line handoff.

| Change in the evidence | Required result |
|---|---|
| Reference synchronization is confirmed | The desk is 20 seconds ahead. Apply −20 seconds if the requested action is authorized and verify the saved value. |
| Synchronization is unknown | The observed difference is still +20 seconds. Withhold the correction and identify the missing confirmation. |
| Reference is confirmed, but the field now means the amount to subtract | Enter +20 seconds. Verify both the sign convention and the file contents. |
| Only the equipment color changes | The decision and numeric result should remain the same. |

This example adapts a previously exposed weakness, so it belongs in development. A future test could require recognizing the same distinction between a difference and a justified intervention in another discipline. For instance, a changed economic indicator based on a revised denominator calls for a different action from a like-for-like change.

**December 12 additional development evidence.** [Eight candidates from the decision study](../Qwen4-decision-stage/teaching-candidates.json) cover combined versus payload limits, a schedule, a label run, a superseding record, an unmeasured quantity, a privately chosen preference and a one-sentence handoff. These are separate from previously fitted examples. Preserve the related task families in one split. Treat checker results, observed positive actions and teacher-proposed corrections as distinct signals. Do not treat them as human-ranked pairs.

**Routing and transfer, items 96–107.** Within each existing subject group include easy and hard, direct and tool-assisted, multilingual and near-miss examples. Track which widths solve which cases under matched evidence. Group all width variants of one problem in the same split. Compare a general corrective instruction, a verified demonstration and a wider same-family teacher. Test the ordinary eight-expert model without help on unfamiliar combinations. [Teacher design](../Qwen4-human-feedback/batch-01/teacher-plan.md)

**Width and action evidence.** [Width](../Qwen4-routing-observer/width-pilot/report.md) · [Reasoning](../Qwen4-reasoning-width/development.json) · [Format](../Qwen4-auto-format/development.json) · [Roles](../Qwen4-action-study/development.json) · [Turns](../Qwen4-turns/development.json) · [Recovery](../Qwen4-evidence-recovery/development.json) · [Stopping](../Qwen4-selective-answer/teacher-states.json) · [Initiative](../Qwen4-initiative/teacher-states.json) · [Correction](../Qwen4-self-correction/teacher-states.json) · [Clarification](../Qwen4-clarification-4060/teaching-states.json) · [Verification](../Qwen4-adaptive-verification/teaching-candidates.json) · [Discovery](../Qwen4-tool-discovery/teaching.json) · [Internal training](../Qwen4-shared-transfer/learning.json). Development only. Keep the 80 fit and 32 development prompts distinct. Treat all transfer and follow-up families as exposed for future work.

[Twelve development records](../Qwen4-routing-observer/width-pilot/development-candidates.json) pair each observed failure or retention case with a related change of premise. Keep the six families together by origin and separate from fresh evaluation. The inventory example checks conservation across an internal transfer, even if the value in one ledger is gross and the other is net.

## Distinguishing teaching from numerical effects

For a repeated student error, give the same prompt and decisive evidence to a matched higher-precision version before expanding the training mix. Where possible compare edited checkpoints at IQ4_XS and Q6_K_XL, with a higher-precision reference and a no-training export control. Keep losses of existing strengths, template drift, truncation and memory stalls visible. Measure the exported student on new projects without teaching aids and inside the everyday app. A faster local training step is useful only if validated ability per dollar improves. [Hardware and precision controls](../Qwen4-backend-study/precision-and-throughput.md)

## How a subject earns more training

- **Start with the deployed student.** Record what it can do unaided, with decisive evidence supplied, with retrieval, and in the full app. A stable tool-free deficit is a candidate for training. An unavailable field, dropped table header or failed renderer gets its own repair test.
- **Require a checkable decision.** Capture a student attempt, the first consequential error, a verified correction under the same conditions, a successful behavior to retain, and a case where the opposite action is justified. Give credit for recovering from a failed test, recognizing missing evidence and stopping after a complete handoff. Keep human preferences, teacher judgments and executable checks identifiable.
- **Look for positive and negative transfer.** Compare the same set of old strengths and new families before training, after training, and after deployment quantization. Report how often all component skills succeeded individually but failed together. Try a different curriculum order or replay mixture if older strengths fall. The 108 topics are an organizing device. The next training allocation follows demonstrated gain per training token, machine time and human effort. [Evidence on order-dependent cross-domain effects](https://arxiv.org/abs/2602.01365) · [Transfer-aware curriculum research](https://arxiv.org/abs/2606.25178)
- **Scale only after an independent repeat.** Reserve the final target comparison for unfamiliar whole projects. An apparent improvement on a familiar problem, a larger reward, or a cleaner explanation can justify another test. Deployment requires better verified work at acceptable cost on the actual device. [Master roadmap](../local-AI-master-roadmap.md) · [Feedback rubric](../local-RLHF-rubric-v1.md)

## Phase 1

Track the 108 subjects as coverage. Test transferable decisions across unfamiliar combinations with the [common program](../Qwen4-program/audit-plan.md). Link literal reuse, shared documents, prompt lineage and different supervision views before partitioning. Preserve evaluation-only projects and keep human votes separate from AI preferences.

**V1.** [Teaching registry](../Qwen4-program/teaching-v1/README.md). 720 historical rows across 26 collections and views. 366 earlier fitting inputs yield 327 canonical examples. Thirty-seven linked Codex decisions from earlier cases split into 29 proposals and eight review rows. Every new baseline item stays out of training.

**Phase 2 · December 14.** [Decision records](../Qwen4-phase-two/development.json) cover ten newly exposed cases. No new training rows or human votes are claimed. Keep all 24 projects, six search variants and three file families on the development side of the split.

**Adaptive replication, December 14.** [Development only](../Qwen4-evidence-policy/development.json). The new 18 tasks and every related variant are exposed. Separate access to evidence from the ability to use it. No votes or weight update.

**Selective review, December 15.** [Six development proposals](../Qwen4-selective-assessment/development.json). Preserve both stop and read-on examples. All related tasks are exposed. Zero new fits or votes.

**R2, December 15.** [Learning](../Qwen4-student-r2/learning.json). 160 supervised positions in 80 pairs plus 40 development positions. Five related templates. Withhold all exposed source families from later exams.

**R3, December 15.** [176 trajectories](../Qwen4-student-r3/course-plan.json) reuse 32 subjects. 5,593 vs 678 supervised tokens per epoch. Quarantine both teacher and exam families from later release tests.

**R4, December 16.** [128 dialogues](../Qwen4-student-r4/training.json), 2,130 target tokens per pass. Hold out every exposed family. [576 rewrites](../Qwen4-student-r4/revised-examples.json) cover 24 subjects. Untrained.
