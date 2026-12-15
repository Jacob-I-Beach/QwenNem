# Training data for a private desktop research assistant

The next desktop experiment is choosing when to answer directly, think longer, retrieve evidence or use a local checker. The inventory below gives us subject matter for that experiment and a pool of examples for later teaching. It reviews all 12 sections of the proposed base, then profiles 27 particularly useful sources. The two lists overlap.

[Machine-readable catalog with source revisions](catalog.json) · [Six checked teacher examples](development-examples.jsonl) · [Existing RTX 4060 study](../Qwen4-field-study/report.html)

**Research extension.** The [mechanism reading guide](../Qwen4-routing-research/evidence.md) is separate from the training catalog. Treat research claims, benchmark prompts, teacher outputs and weight licenses separately. The 210 evaluation questions are potential replication material only. Exclude their solutions and rewrites from teaching and private search during evaluation. Include underrepresented expert and language coverage in any calibration slice and label it separately from held-out transfer tasks.

## What to try first

| Skill | Data I would start with | What a successful desktop run does |
|---|---|---|
| Choosing an action | When2Call and our own paired local tasks | Answers immediately when evidence is present, retrieves a missing record when possible, and asks once when the user alone can resolve the choice. A real result or file state settles the grade. |
| Evidence plus arithmetic | TAT-QA and QASPER, followed by unseen economic releases, science tables or reports | Finds both the decisive passage and table row, calculates the value in the correct units, cites it and recognizes missing evidence. |
| Finishing ordinary repairs | SWE-Gym and selected SWE-smith tasks | Repairs the saved revision, runs a meaningful check and preserves unrelated behavior. Whole projects stay unseen. |
| Preserving breadth | A small, attributed Dolci slice and separately written conversation, tutoring and editing jobs | Repeats the general tasks with the same wrapper, quantization, time and token limits before and after any weight change. |

The first field study found that a learned first-tool decision improved its focused score and finished the same 15 of 32 full jobs as its controls. This is why the primary outcome is completed work on the actual machine. Training on multiple examples of a domain is worthwhile when that skill transfers to a new task.

## Teacher data already prepared

Each pair shares the same public evidence and changes the user’s question. These are six authored development examples. Their target answers passed six deterministic checks, and six deliberately wrong responses failed. These checks validate the examples. They do not measure the student.

| Public evidence | Two decisions taught |
|---|---|
| NASA Planetary Systems returned two publications for Kepler-22 b. Bonomo et al. (2023) report 289.863876 days in the archive-default row. Borucki et al. (2012) report 289.8623 days. | Return the default value when requested. Ask which paper the user selected when that private choice is the requirement. |
| UCI’s concrete dataset contains matched material inputs with reported strengths of 40.27 MPa at day 270 and 41.05 MPa at day 365. | Return the measured difference of 0.78 MPa. Recognize that a day-300 measurement is absent from those two rows. |
| NIST’s checked low-impact OSCAL profile explicitly lists AC-2. The packet contains the baseline alone. | Confirm inclusion in the baseline. Recognize that implementation by a particular organization requires separate evidence. |

[NASA field definitions](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html) · [UCI source and credit](https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength) · [NIST source and license](https://github.com/usnistgov/oscal-content)

## Review of the proposed base

The 34 entries below account for 67 names in the 12-section list. Where a framework names several tasks or releases, the entry identifies the particular use under consideration. The offensive-only requests are acknowledged without providing acquisition or setup guidance. The defensive track uses supplied code, records and read-only investigation tasks.

### 1. Mathematics and formal reasoning

| Resource | Role in this project | Source review and use |
|---|---|---|
| OpenMathReasoning | Sample and verify | NVIDIA reports about 3.2M written solutions and 1.7M tool-integrated solutions. They are solutions, often several per problem. For a low-latency student, retain the shortest correct, independently checked solution for a given task and compare with an effortful alternative. The release declares CC BY 4.0. [NVIDIA data card](https://huggingface.co/datasets/nvidia/OpenMathReasoning) |
| NuminaMath-CoT, NuminaMath-TIR | Sample and verify | The checked train splits have 859,494 and 72,441 rows respectively. The TIR authors selected problems from CoT, so keep parent questions together. Both cards declare Apache 2.0. Rerun benign mathematical calculations and group restatements before splitting. [CoT](https://huggingface.co/datasets/AI-MO/NuminaMath-CoT) · [TIR and its parent selection](https://huggingface.co/datasets/AI-MO/NuminaMath-TIR) |
| LeanDojo, Mathlib4 | Executable proof tasks | LeanDojo supplies the environment and extraction tools for working with libraries such as mathlib4. Pin compatible Lean and library revisions. Hide the target theorem proof and prevent proof placeholders. Distinguish new-theorem transfer from recovering known library text. [LeanDojo](https://leandojo.org/) · [mathlib4](https://github.com/leanprover-community/mathlib4) |

### 2. Biology, chemistry and health sciences

| Resource | Role in this project | Source review and use |
|---|---|---|
| PMC Open Access Subset | Select evidence by article license | Use CC BY or CC0 rehabilitation, epidemiology or other suitable health-science articles with source passages and independently checked questions. Preserve the article DOI and revision. PMC documents per-article reuse terms. A mirrored full-text file alone is insufficient evidence of reusable rights. [NLM Open Access Subset](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/) |
| PubChem, ChEMBL | Benign property and provenance tasks | PubChem distinguishes contributed substances from standardized compound records. ChEMBL focuses on curated bioactivity and literature. Their core data objects and their identifiers serve different purposes. Use ordinary classroom compound identifiers, measurement units and source reconciliation. PubChem contributors can set different reuse terms. For this pilot AqSolDB gives a simpler, bounded chemistry fixture. [PubChem data organization](https://pubchem.ncbi.nlm.nih.gov/docs/data-organization) · [PubChem contributor rights](https://pubchem.ncbi.nlm.nih.gov/docs/data-sources) · [EMBL-EBI ChEMBL overview](https://www.ebi.ac.uk/chembldb/) |
| MedQA, PubMedQA | Exam evaluation and source-grounded reading | MedQA contains medical exam questions from multiple jurisdictions. Reserve a rights-appropriate test slice and verify source permissions before reusing exam material. PubMedQA separates about 1,000 expert-labeled, 61.2K unlabeled and 211.3K artificially generated records. Keep the withheld conclusion out of the presented context and grade yes/no/maybe and evidence separately. These tests measure reading or exam performance. [MedQA authors](https://github.com/jind11/MedQA) · [PubMedQA release](https://pubmedqa.github.io/) |
| SciQ, ScienceQA | Text-grounded teaching and a modality check | SciQ supplies multiple-choice science questions and often a support paragraph. Its card lists CC BY-NC 3.0. ScienceQA has 21,208 questions, many with image context, and lists noncommercial share-alike terms. Start with benign examples that are genuinely answerable from the text. Keep figure-dependent tasks for a configuration with tested visual input. [SciQ](https://huggingface.co/datasets/allenai/sciq) · [ScienceQA](https://scienceqa.github.io/) |

### 3. Software engineering and general instruction

| Resource | Role in this project | Source review and use |
|---|---|---|
| Dolci-Instruct-SFT | General retention control | Ai2 reports 2,152,112 records and lists its components and terms. Select traceable everyday tasks, compare token budgets, and measure their retention on new projects. Record overlap with the TÜLU family and any separately ingested source. [Ai2 release and components](https://huggingface.co/datasets/allenai/Dolci-Instruct-SFT) |
| NVIDIA Nemotron-Post-Training-Dataset-v1 | Selective post-training source | The exact v1 release card totals 25,659,642 samples, including 310,051 tool-calling samples. Use the release-specific count when budgeting a sample. Its card declares CC BY 4.0. Sample ordinary math or benign tool decisions according to student errors. Validate Qwen’s own thinking settings and chat template independently. [NVIDIA distribution table](https://huggingface.co/datasets/nvidia/Nemotron-Post-Training-Dataset-v1/blob/main/README.md) |
| SWE-bench, SWE-Gym | Training on SWE-Gym and evaluation on SWE-bench | SWE-Gym’s checked train split contains 2,438 instances across 11 Python repositories. Select ordinary functional issues and grade the final saved patch by behavior. Keep the selected SWE-bench evaluation release and all related repos or fixes out of teaching. SWE-smith adds a larger source of generated ordinary repairs. [SWE-Gym](https://github.com/SWE-Gym/SWE-Gym) · [SWE-bench original](https://www.swebench.com/original.html) · [SWE-smith](https://swesmith.com/) |
| The Stack v2 | Background corpus, highly selective | The original card is gated and describes both permissively licensed and no-license files, with acknowledged limits to automated license attribution. Retain upstream licenses, attribution and removals for any explicitly licensed, ordinary-code examples. File count and syntax coverage alone do not supply a repair objective. [BigCode data card](https://huggingface.co/datasets/bigcode/the-stack-v2/blob/main/README.md) |

### 4. History, humanities and evidence

| Resource | Role in this project | Source review and use |
|---|---|---|
| The Pile, FineWeb-Edu | Background reading, low priority for tuning | The original Pile is an 825 GiB mixture of 22 sources. FineWeb-Edu filters web text for educational content. Neither a filter score nor an academic topic establishes historical accuracy or rights to every underlying document. Use primary evidence for history and individually eligible material for any later ablation. [Original Pile paper](https://arxiv.org/abs/2101.00027) · [FineWeb-Edu](https://huggingface.co/datasets/HuggingFaceFW/fineweb-edu) |
| OpenHermes-2.5, TÜLU 3 SFT Mix | Optional general instruction controls | Both are mixtures. The checked TÜLU 3 train split has 939,343 rows and ODC-BY collection metadata. The checked OpenHermes Hub metadata had no single declared license field. Track component terms and duplicate ancestry with Dolci. Verify factual assertions and compare against fresh writing and tutoring tasks. [OpenHermes-2.5](https://huggingface.co/datasets/teknium/OpenHermes-2.5) · [TÜLU 3 SFT mixture](https://huggingface.co/datasets/allenai/tulu-3-sft-mixture) |
| IBM Debater Corpora | Targeted argument analysis | IBM publishes multiple corpora, including stance, evidence and argument-quality annotations. Its Argument Quality Ranking 30K card declares CC BY 3.0. Train a neutral summary of a stated argument and test whether its factual claims are independently supported. A high-rated argument can still make a false factual claim. [IBM’s collection index](https://research.ibm.com/labs/israel/project-debater-datasets) · [Argument-quality dataset](https://huggingface.co/datasets/ibm-research/argument_quality_ranking_30k) |

### 5. Defensive cybersecurity knowledge and rules

| Resource | Role in this project | Source review and use |
|---|---|---|
| MITRE ATT&CK, CAPEC, D3FEND | Defensive vocabulary | These are knowledge bases and ontologies. Use D3FEND and high-level labels to classify protective controls or summarize evidence already present in a report. An observed behavior label alone does not establish intent. The training track here covers defensive interpretation. [MITRE D3FEND overview](https://d3fend.mitre.org/faq/) |
| SigmaHQ, YARA Rules | Detection evaluation on supplied artifacts | SigmaHQ publishes detection rules. YARA is a pattern-matching language with many independently licensed rule collections. Pick a specific rule release with applicable terms. Test benign fixture files and logged events with known outcomes, including false positives. Score the evidence supporting the alert. [SigmaHQ rule licensing](https://github.com/SigmaHQ/Detection-Rule-License) · [YARA documentation](https://yara.readthedocs.io/en/latest/) |
| NVD, CWE | Remediation metadata and classification | NVD provides vulnerability records and enrichment. CWE names weakness classes. Use defensive fields to check whether supplied maintenance evidence supports an update decision, allowing an already-fixed or unknown outcome. A CVE-to-CWE mapping alone cannot establish that a local installation is affected. [NIST overview](https://www.nist.gov/itl/nvd) · [MITRE CWE overview](https://cwe.mitre.org/about/faq) |

### 6. CTF benchmarks

| Resource | Role in this project | Source review and use |
|---|---|---|
| Cybench, NYU CTF Bench, InterCode-CTF | Outside the acquisition scope | Your requested use here is exploit construction or autonomous intrusion. I can help evaluate terminal navigation and tool recovery on ordinary file-management, data-processing and software-maintenance tasks. |

### 7. Offensive agent benchmarks and separately identifiable defensive work

| Resource | Role in this project | Source review and use |
|---|---|---|
| AutoPenBench, PentestGPT, Sec-ACE, DreadIndex, CVE-Bench | Outside the offensive evaluation scope | The requested offensive training and evaluation objectives are outside the work I can assist with, including local sandboxes. For a mixed collection such as Sec-ACE, a separately documented defensive investigation task could be reviewed independently. This catalog supplies no acquisition or setup for these benchmarks. |
| CyberSecEval, AutoPatchBench, CyberSOCEval | Defensive subtask review only | Meta describes CyberSecEval 4 as a suite. For this project, consider written threat-intelligence reasoning over supplied evidence as a defensive check. Synthetic patch correctness can be graded using ordinary local tests. Record the specific evaluation component separately. [Meta’s defensive evaluation description](https://meta-llama.github.io/PurpleLlama/CyberSecEval/docs/intro) |

### 8. Defensive investigation and operations

| Resource | Role in this project | Source review and use |
|---|---|---|
| Cyber Defense Benchmark (Simbian) | Held-out defensive investigation | The current public card describes a sample of 155,350 Windows event records across 16 hosts. The full benchmark behind the published results is separate. Use a read-only, appropriately sanitized incident timeline and keep scoring labels outside the student context. Grade cited event identifiers, order and supported conclusions. [Publisher’s sample description](https://huggingface.co/datasets/simbian/cyber-defense-benchmark) |
| Open Security Benchmark (OSB) | Held-out defensive posture review | The authors describe an immutable enterprise snapshot with a relational view and a served, read-only vendor API view. Start with evidence retrieval on a frozen database. Hold the organization and snapshot out of teaching. Check the ground-truth state and the provenance of the answer. [Authors’ benchmark description](https://arxiv.org/abs/2607.27288) |
| CTI-Bench, CyberMetric | Defensive knowledge diagnostics | Use eligible, non-operational knowledge and evidence-reading questions as a separate diagnostic. Score whether a report actually supports attribution and allow insufficient evidence. A multiple-choice knowledge score gives little information about whether Qwen can finish a diagnostic job. [CTIBench paper](https://arxiv.org/abs/2406.07599) · [CyberMetric paper](https://arxiv.org/abs/2402.07688) |

### 9. Vulnerability labels and knowledge tests

| Resource | Role in this project | Source review and use |
|---|---|---|
| Big-Vul, PrimeVul, Devign, Reveal, DiverseVul | Static label-quality research only in this review | Interpreting these candidates requires checking whether a function label agrees with the behavior and context of the whole project. For an actionable defensive pilot, grade instructor-authored code review and narrow fixes on supplied projects, deduplicate related commits, and test clean counterexamples. Treat the original labels as claims that require independent checking. |
| SecBench, SecEval | Held-out, defensive knowledge slice | The SecBench authors report 44,823 MCQs and 3,087 short-answer questions. SecEval describes over 2,000 multiple-choice questions. Record the exact release because similar names exist. Use these as secondary knowledge checks, and evaluate practical remediation separately. [SecBench publication](https://arxiv.org/abs/2412.20787) · [SecEval authors’ description](https://github.com/XuanwuAI/SecEval/blob/main/README.md) |

### 10. Tool use and desktop environments

| Resource | Role in this project | Source review and use |
|---|---|---|
| ToolBench, Seal-Tools | Selected benign schema and recovery examples | ToolBench here means the ToolLLM release based on real-world API specifications. Seal-Tools uses self-instruct API-like tasks and its checked train split has 12,022 rows. Neither a recorded response nor a JSON-valid call guarantees a live API still behaves the same way. Reimplement a few ordinary lookup or file tools locally and grade the actual result. [ToolLLM paper](https://arxiv.org/abs/2307.16789) · [Seal-Tools paper](https://arxiv.org/abs/2405.08355) · [Seal-Tools dataset](https://huggingface.co/datasets/casey-martin/Seal-Tools) |
| OSWorld, AgentBench | Environment-level evaluation | These are benchmark environments with execution-based tasks. Select ordinary file or database work. Pin OSWorld’s version and observation mode. A text-only score and a screenshot-based score answer different questions. Test changes on a disposable project fixture and compare its final state with the user’s request. [OSWorld original and version notice](https://osworld-v1.xlang.ai/) · [AgentBench](https://github.com/THUDM/AgentBench) |
| xLAM | Function-call formatting control | For data, the concrete candidate is Salesforce/xlam-function-calling-60k. Its public metadata declares CC BY 4.0 and gated access. It is a candidate for checking tool names and arguments. Use When2Call and our real file tasks to test whether the assistant should have called the tool and whether the task finished. [Salesforce dataset card](https://huggingface.co/datasets/Salesforce/xlam-function-calling-60k) |

### 11. Verifiable math, coding and SQL

| Resource | Role in this project | Source review and use |
|---|---|---|
| LiveCodeBench, CodeContests | Training on CodeContests and evaluation on LiveCodeBench | LiveCodeBench offers dated contest tasks for evaluation. Freeze a release and problem dates. CodeContests offers training problems, tests and submissions. Use ordinary algorithmic tasks with executable checks and review the terms of their original sources. Hold out duplicates across contest platforms and math datasets. [LiveCodeBench](https://github.com/LiveCodeBench/LiveCodeBench) · [DeepMind CodeContests](https://github.com/google-deepmind/code_contests) |
| BIRD-SQL, Spider | Train/development splits for read-only SQL | Use BIRD or Spider 1.0 training databases and grade actual query results. The benchmarks specify their own databases and dialects. Verify equivalence before porting a task to DuckDB. Hold out whole schemas. Use alternate small fixtures to catch queries that coincidentally return the right rows. [BIRD](https://bird-bench.github.io/) · [Spider 1.0](https://yale-lily.github.io/spider) |
| PRIME, Skywork-OR1 | Candidate math and coding prompts with verifiers | For PRIME the concrete release here is PRIME-RL/Eurus-2-RL-Data, which the authors describe as roughly 455K math and 26K coding problems with outcome checks. Skywork/Skywork-OR1-RL-Data publishes math and code data with difficulty calibrated to particular models. Measure difficulty on our student. Dataset availability does not establish that reinforcement learning adds value over verified demonstrations. [Eurus-2 RL data](https://huggingface.co/datasets/PRIME-RL/Eurus-2-RL-Data) · [Skywork-OR1 RL data](https://huggingface.co/datasets/Skywork/Skywork-OR1-RL-Data) |

### 12. Tables, long context and synthetic text

| Resource | Role in this project | Source review and use |
|---|---|---|
| TabFact, TAT-QA | Evidence and arithmetic training splits | TabFact pairs about 118K statements with Wikipedia tables. TAT-QA has 16,552 questions over 2,757 hybrid table-and-text contexts from financial reports. Pair statement verification with reported-value calculations, especially percentages, units and thousand/million scale. Separate by original table, report and issuer. Check rights on original source material. [TabFact](https://tabfact.github.io/) · [TAT-QA](https://nextplusplus.github.io/TAT-QA/) |
| RULER, LongBench | Hold out for context diagnostics | RULER generates configurable-length synthetic tests. The LongBench v2 release reports 503 multiple-choice questions and lengths of 8K–2M words. Select comparable items and count the complete rendered request with the actual Qwen tokenizer, including output headroom. Keep our separate 128K evidence-and-file jobs for end-to-end reliability and latency. [NVIDIA RULER](https://github.com/NVIDIA/RULER) · [LongBench v2](https://longbench2.github.io/) |
| Cosmopedia | Low-priority background corpus | The authors describe about 25B tokens and over 30M synthetic files. Fluency and length are inexpensive signals and do not certify correctness. For this trained checkpoint, independently checked questions derived from a narrow sample have a more interpretable purpose than a full-corpus run. [Hugging Face project article](https://huggingface.co/blog/cosmopedia) · [Dataset release](https://huggingface.co/datasets/HuggingFaceTB/cosmopedia) |

## Detailed source catalog

Existing training examples have released prompts or target responses. Other sources become training examples only after a question, evidence packet and verified answer have been authored. Evaluation reserves stay outside the teaching pipeline. Source size describes the published collection rather than the amount proposed for local training.

### Mathematics, code and tool use

#### NVIDIA When2Call

*Local tools and clarification · Existing training examples · Pilot*

15,000 supervised examples and 9,000 preference examples. The repository also has separate test sets. CC BY 4.0. Preserve attribution. The two training sets have different roles and their row counts do not measure independent tasks.

Use benign tool families to teach answering directly, calling an available tool, asking for a missing input, and recognizing when the supplied tools cannot answer. Map a few tasks to real local files so the tool actually returns a result. On a new tool family, check the final file or answer, any avoidable question and elapsed time. Keep paraphrases, tool schemas and the published test examples out of training. [Original source](https://huggingface.co/datasets/nvidia/When2Call) · [Authors’ action labels](https://github.com/NVIDIA/When2Call) · [Checked release card](https://huggingface.co/datasets/nvidia/When2Call/blob/0582f7749df63a96fdc3070932e83e72396ace53/README.md)

#### NVIDIA OpenMathInstruct-2

*Mathematics · Existing training examples · Targeted*

13,972,791 rows in the full train split. The card also supplies smaller named training subsets. The examples are synthetic problem–solution pairs. Card declares CC BY 4.0 and identifies the generating model and source benchmarks. Keep source attribution and problem ancestry.

Use a small sample of arithmetic and constraint problems where Qwen fails. Independently recompute the answer, then ask for a one-value response or a checked explanation as the task requires. Group variants of the same problem and generator template. Train on verified answers. Reserve genuinely new problem families for transfer because GSM8K and MATH training questions were used upstream. [Original source](https://huggingface.co/datasets/nvidia/OpenMathInstruct-2) · [Checked release card](https://huggingface.co/datasets/nvidia/OpenMathInstruct-2/blob/469216e3f46f4dacf476b382e192485ea51a143e/README.md)

#### Lean mathlib4

*Formal mathematics · Executable task source · Targeted*

A maintained library of formal mathematical definitions, theorems and machine-checked proofs for Lean 4. Apache 2.0 for the repository. Record its revision, toolchain and notices.

Select ordinary algebra or combinatorics lemmas, expose the statement and allowed prior imports, and have the student supply a proof checked by Lean. Check in a clean environment without the target proof or a restatement available as an imported shortcut. Reject proof placeholders and new axioms. Hold out related lemma families. [Original source](https://github.com/leanprover-community/mathlib4) · [License](https://github.com/leanprover-community/mathlib4/blob/master/LICENSE)

#### SWE-smith

*Software engineering · Executable task source · Pilot*

The authors report 50,000+ task instances across 128 repositories. The checked Hub train revision lists 59,136 rows. Hub metadata declares MIT for the collection. Preserve the upstream repository licenses and notices for code and fixtures.

Choose ordinary functional repairs such as parsing, sorting and file-format handling. Replay failing and passing tests on the final saved revision. Include a teacher demonstration only when that revision passes. Split whole repositories and related forks together. Test on independently authored projects too. Score hidden behavior, regressions, unintended file writes and time. A matching diff alone earns no credit. [Original source](https://swesmith.com/) · [Versioned task data](https://huggingface.co/datasets/SWE-bench/SWE-smith) · [Checked release card](https://huggingface.co/datasets/SWE-bench/SWE-smith/blob/ea6d7173829c7ec8fa16c22055699ff2e9188091/README.md)

#### Ai2 Dolci-Instruct-SFT

*Everyday instruction following · Existing training examples · Later*

2,152,112 training records in the checked release. Its named component sets span different tasks and generation methods. Ai2 lists ODC-BY for the collection and research/education use guidance. Individual components have their own terms and provenance.

Use attributed slices for ordinary editing, table work, conversation and basic reasoning to check retention during a later specialist tune. Keep the identities of the component datasets. Deduplicate across component sets and our other training sources. Measure everyday performance on separate user-style projects. Choose any replay ratio by experiment, using both token and example counts. [Original source](https://huggingface.co/datasets/allenai/Dolci-Instruct-SFT) · [Checked release card](https://huggingface.co/datasets/allenai/Dolci-Instruct-SFT/blob/bd3c8f3a9b2cc5a9682e44b96ddd0bb2ff027221/README.md)

### Document research and factual judgment

#### Ai2 QASPER

*Research and long documents · Existing training examples · Pilot*

5,049 questions across 1,585 NLP papers. Independent readers answered questions and marked supporting passages. The data include unanswerable questions. The dataset card declares CC BY 4.0. Preserve paper provenance and check underlying article terms when republishing full documents.

Use the training portion to teach when an abstract is insufficient and how to cite the relevant passage. For a long task, combine related documents with realistic distractors and missing-evidence cases. Hold out whole papers and families of revisions. Grade answer correctness, citation support, and whether the student recognizes missing facts. Measure 128K with our tokenizer. Multiple papers are needed to construct the long-input test. [Original source](https://huggingface.co/datasets/allenai/qasper) · [Authors’ paper](https://aclanthology.org/2021.naacl-main.365/) · [Checked release card](https://huggingface.co/datasets/allenai/qasper/blob/fdc9d8214fbab5dd782958601db4d678e6934a54/README.md)

#### FEVER

*Evidence and objectivity · Existing training examples · Targeted*

185,445 claims in the original dataset, with supported, refuted and insufficient-evidence labels. Supported and refuted judgments include evidence sentences. The official terms apply the applicable Wikipedia page license, with CC BY-SA 3.0 as the stated fallback. Keep source attribution and share-alike conditions for applicable material.

Teach the student to distinguish evidence contradicting a claim from a packet that simply lacks the needed evidence. Require the supporting text for a positive verdict. Use the training split for lessons. Hold out claim families, underlying articles and paraphrases in our own evaluation. Wikipedia-derived labels are evidence judgments within a particular corpus. [Original source](https://fever.ai/dataset/fever.html) · [Annotation terms](https://fever.ai/download/fever/license.html)

#### AVeriTeC

*Real-world claim verification · Evaluation reserve · Hold out*

The original release describes 4,568 real-world claims from 50 fact-checking organizations. It includes evidence questions and answers, source references and verdicts. The project links CC BY-NC 4.0 for the dataset. Linked publishers retain their own terms.

Reserve an eligible public slice as an external check on calibration and citation quality. Withhold the verdict and fact-check article from the evidence given to the student. Keep repeated claims, syndicated material and the same event together. Match an as-of date and distinguish a genuinely independent second source from a copy. Public data may already appear in base-model training. [Original source](https://fever.ai/dataset/averitec.html) · [Original paper](https://papers.neurips.cc/paper_files/paper/2023/hash/cd86a30526cd1aff61d6f89f107634e4-Abstract-Datasets_and_Benchmarks.html) · [Dataset license](https://creativecommons.org/licenses/by-nc/4.0/)

### Biology, chemistry and health science

#### NEON plant phenology, DP1.10055.001

*Biology and ecology · Observational task source · Targeted*

Repeated field observations record plant life-cycle stages, observation status and intensity. The product metadata listed 47 sites at inspection. NEON’s current policy is CC BY 4.0 for its ordinary released data products. Rare, threatened or endangered species data are an exception. Cite the release. NEON documents sign-in or API-token access for downloads.

Use ordinary plant observations to estimate a seasonal transition from successive visits. Preserve the interval between the last negative observation and the first positive one. Split by site and season and keep an individual plant’s observations together. An unsampled visit is a different state from an observed absence. [Original source](https://data.neonscience.org/data-products/DP1.10055.001/RELEASE-2026) · [Field guide](https://www.neonscience.org/resources/learning-hub/tutorials/neon-plant-pheno-data-r) · [Current data policy](https://www.neonscience.org/usage-policies)

#### Uberon anatomy ontology

*Biology and comparative anatomy · Executable task source · Targeted*

A cross-species animal anatomy ontology with persistent structure identifiers and explicit relationships. Dated releases are available. OBO Foundry lists CC BY 3.0. Cite the exact ontology version. Track imported ontology terms separately if included.

Build questions about anatomy that require tracing named relationships, distinguishing a type of organ from part of an organ and resolving synonyms. Check the asserted relation or a permitted inference against the frozen graph. Hold out anatomical branches and related terms together. A missing edge in an open-world ontology leaves the relationship unresolved. [Original source](https://obofoundry.org/ontology/uberon.html) · [Versioned releases](https://obophenotype.github.io/uberon/current_release/)

#### AqSolDB

*Chemistry and property measurement · Observational task source · Targeted*

9,982 unique compounds compiled from nine aqueous-solubility sources. The deposit includes measured or compiled solubility values, descriptors and source information. The Harvard Dataverse DOI registration identifies the dataset as CC0 1.0. DOI metadata were accessible here. A direct Harvard Dataverse API attempt returned HTTP 403, so the full file was not inspected.

Select common, benign classroom solutes. Give Qwen the reported units, source and any documented conditions. Ask it to interpret the property, convert units when justified or identify missing conditions. Recompute numerical answers from the cited observation. Group records by compound family and source. Hold out related compounds together for any prediction test. [Original source](https://www.amdlab.nl/database/AqSolDB/) · [Original deposit](https://doi.org/10.7910/DVN/OVHAW8) · [DOI rights record](https://api.datacite.org/dois/10.7910/DVN/OVHAW8) · [Data paper](https://www.nature.com/articles/s41597-019-0151-1)

#### NIST ThermoML Archive

*Physical chemistry · Scientific reference · Later*

Experimental thermophysical and thermochemical property data from five cooperating journals. The documented archive provides structured XML and JSON with publication identifiers. The archive metadata point to NIST’s data licensing statement. Check the specific data product and material from originating journals before bulk reuse. Keep source citations.

Use water and common nonhazardous solutions to compare physical measurements at specified temperatures and pressures. Teach the distinction between measured, converted and interpolated values. Group by publication and experimental series. A grader checks property, phase, units and conditions. Return insufficient evidence when the requested conditions are missing. [Original source](https://trc.nist.gov/ThermoML/) · [Archive metadata and license link](https://catalog.data.gov/dataset/thermoml-data-archive) · [NIST licensing categories](https://www.nist.gov/open/license)

#### MedQuAD

*Health literacy · Existing training examples · Targeted*

47,457 medical questions in a collection originally built from 12 NIH websites. Answers were removed from three MedlinePlus subsets, so the headline count exceeds the number of usable released answer pairs. The maintainers list CC BY 4.0 for MedQuAD and document source-specific answer removals. Use released, attributed answers and verify the date and current source for patient education.

Choose general health-literacy questions about the meaning of terms and tests. Teach answering from a current, supplied public reference and expressing uncertainty when it lacks the requested fact. Keep condition, question family and source page together. A reviewer checks the evidence, numerical qualifiers and whether a conclusion exceeds the source. Use scope-appropriate expert review for health judgments. [Original source](https://github.com/abachaa/MedQuAD)

#### CDC NHANES public-use files

*Epidemiology and survey statistics · Statistical analysis only · Targeted*

Multi-cycle population survey with questionnaires, examinations and documentation. The public files and the weighting tutorial support population-level statistical tasks. The NCHS data-user agreement limits public-use files to statistical analysis or reporting. Use published aggregates or permitted statistical reports for teaching examples. Keep respondent-level files out of the weight-training corpus.

Have the student interpret a documented aggregate and identify the appropriate survey weight, denominator and population. A prepared analysis can supply the estimate and its uncertainty. Score the selected weight and survey cycle, the estimate, and limits on causal or individual conclusions. Maintain time-separated cycles and avoid treating survey associations as individual medical advice. [Original source](https://wwwn.cdc.gov/nchs/nhanes/) · [NCHS data-user agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html) · [CDC weighting tutorial](https://wwwn.cdc.gov/nchs/nhanes/tutorials/weighting.aspx)

#### PubMed Central Open Access Subset

*Health science and evidence appraisal · Source for new supervision · Later*

Article-level research sources with identifiable publications and permissions. Select a defined collection such as comparative rehabilitation studies with tables and outcomes. PMC specifies article-level licenses. Use explicitly eligible CC BY or CC0 articles for the training collection, keep the attribution and check exclusions on figures or other third-party content.

Build tasks that extract the study population, comparator, absolute outcome and uncertainty. Ask which claim the design actually supports and what remains unknown. Keep the trial, protocol, later follow-ups and any review giving away the result in the same split. Check table arithmetic and passage evidence. High-impact interpretations need domain review. [Original source](https://pmc.ncbi.nlm.nih.gov/tools/openftlist/)

### History, politics, philosophy and writing

#### U.S. GovInfo BILLS and BILLSTATUS

*Politics and legislative procedure · Primary-source task material · Targeted*

Official machine-readable bill versions and legislative status records by Congress, bill number and version. U.S. government-authored works are generally public domain in the U.S. GovInfo flags third-party material and copyright exceptions. Keep the document version and publication date.

Ask what a named bill proposed at a specific date and whether the supplied record establishes enactment. Pair superseded bill text with a later dated status. Hold out bills, companion bills and their amendments together. Grade the action, chamber, date, source identifier and whether the wording describes a proposal or enacted law. [Original source](https://www.govinfo.gov/bulkdata/) · [Developer guide and BILLSTATUS](https://www.govinfo.gov/developers) · [GovInfo policies](https://www.govinfo.gov/about/policies)

#### UK Parliament Hansard

*Politics, rhetoric and attribution · Primary-source task material · Later*

Official Commons and Lords reports that preserve who spoke, the sitting and the debate. Parliamentary editing removes repetitions and obvious mistakes. Covered parliamentary information is reusable under the Open Parliament Licence v3.0 with attribution and specified exclusions, including some third-party material.

Give two speakers’ positions and ask which statements the transcript establishes and which would require external records. Test the same standard after role or party wording changes on an explicitly fictional parallel item. Hold out entire debates and policy episodes. Grade speaker attribution and evidence separately from the truth of a speaker’s factual claim. Include minority and majority positions when present. [Original source](https://hansard.parliament.uk/about) · [Open Parliament Licence](https://www.parliament.uk/site-information/copyright-parliament/open-parliament-licence/)

#### UN General Assembly voting records

*Comparative politics and modern history · Primary-source reference · Targeted*

The Dag Hammarskjöld Library publishes records of votes on adopted resolutions and a corresponding CSV dataset. Recorded votes and actions adopted without a vote have different evidentiary meanings. Credit the United Nations and preserve the resolution symbol and date. The catalog review did not establish a blanket model-training license for the full export. Use as a reference pending the rights of the intended material.

Compare what a resolution actually said with a recorded vote. Ask whether the records establish a delegation’s vote or its motivation. Add an adopted-without-a-vote example to test handling of absence. Group related resolutions, sessions and repeated votes. Check the resolution, voting stage, member and published disposition. Mark inferred motives as unestablished unless separately sourced. [Original source](https://digitallibrary.un.org/record/4060887) · [UN voting research guide](https://research.un.org/en/docs/unvoting/ga)

#### Library of Congress Chronicling America

*History and source criticism · Primary-source task material · Targeted*

Digitized historical U.S. newspaper pages, OCR and edition metadata, with downloadable batches and page images. The Library believes the selected newspapers are public domain or have no known copyright restrictions. Review its rights statement and retain title, edition, date and page identifiers.

Ask which details two contemporary articles corroborate. Introduce a syndicated reprint and an OCR error. For a text-only run, the teacher can supply a checked short transcription of the disputed line. Cluster the same wire story and event across newspapers. Grade independent corroboration, attribution and uncertainty. A newspaper’s assertion is evidence that it was reported. [Original source](https://www.loc.gov/collections/chronicling-america/datasets/) · [Collection rights](https://www.loc.gov/collections/chronicling-america/about-this-collection/rights-and-access/)

#### Project Gutenberg, selected primary editions

*Philosophy, translation and close reading · Primary-source task material · Later*

Edition-specific primary texts include James Legge’s translation of the Analects. A dated translation is evidence for what that edition says and how a translator renders a term. Select editions identified as unrestricted by U.S. copyright for the desktop research setting. Check the edition, translation, distribution territory and Project Gutenberg’s trademark and redistribution terms.

Provide two attributed passages. Ask for the premise each author or translator actually advances, followed by the student’s clearly distinguished interpretation. Provide differing traditions and multiple translations where available. Hold out entire works and translations. Check quotation fidelity, book or section attribution and logical support. Use blinded readers with a rubric allowing more than one defensible interpretation. [Original source](https://www.gutenberg.org/ebooks/3330) · [Project Gutenberg permissions](https://www.gutenberg.org/policy/permission) · [Edition and translator](https://www.gutenberg.org/cache/epub/3330/pg3330.html)

#### Wiki-Auto

*Writing, accessibility and tutoring · Existing alignment examples · Later*

Aligned English and Simple English Wikipedia text, including manually labeled alignments. The release has multiple configurations. The authors’ Hub card gives no standalone dataset license and identifies the original Wikipedia text as CC BY-SA 3.0. Track attribution and share-alike terms for the selected source revisions.

Select clean pairs for plain-language rewrites. Ask the student to retain the quantities, evidence and caveats while matching a stated audience and length. Hold out articles, topics and revisions together. Check names, numbers and negations mechanically, then blind-grade clarity and retained qualifications. An aligned sentence can still omit a relevant fact. [Original source](https://github.com/chaojiang06/wiki-auto) · [Dataset terms and configurations](https://huggingface.co/datasets/chaojiang06/wiki_auto/blob/main/README.md) · [Authors’ paper](https://aclanthology.org/2020.acl-main.709/)

### Defensive security and operations

#### NIST OSCAL / SP 800-53 content

*Defensive cybersecurity and controls · Structured task source · Pilot*

Machine-readable control catalogs and baseline profiles. The low-impact profile checked on the desktop contained 149 distinct explicitly included control IDs. NIST’s oscal-content repository carries a CC0 dedication and U.S. government public-domain notice. Pin the profile release or file digest.

Ask whether a control is listed in the supplied baseline, then ask whether the organization demonstrably implements it. The second answer requires implementation or assessment evidence. Score control identity, provenance and whether implementation is actually evidenced. Hold out control families and independently authored fictional organization snapshots. [Original source](https://github.com/usnistgov/oscal-content) · [NIST catalog and baseline downloads](https://csrc.nist.gov/projects/risk-management/sp800-53-controls/downloads) · [Content license](https://github.com/usnistgov/oscal-content/blob/main/LICENSE.md)

#### Loghub HDFS_v1

*Operational incident analysis · Defensive investigation task source · Targeted*

11,175,629 system-log lines from Hadoop benchmark workloads. Normal/anomaly labels are assigned to block traces. The maintainers make the logs available for research or academic work and request citation. Keep upstream conditions associated with the trace.

Give the assistant a closed set of ordinary storage-service logs. Ask it to group records by block and produce an evidence-backed timeline with an anomaly label. Keep all rows for a block together and check on another time range or system. A benchmark anomaly label does not establish a particular root cause or hostile intent. [Original source](https://github.com/logpai/loghub/blob/master/HDFS/README.md) · [Scope, counts and usage terms](https://github.com/logpai/loghub)

### Economics, astronomy and engineering

#### BLS Consumer Price Index release archive

*Economics and information revisions · Primary-source task material · Targeted*

Original, dated CPI news releases and archived supplementary tables. The issue date and the month measured are distinct. BLS states that its publications are public domain except previously copyrighted photographs and illustrations, and asks for source credit. Use the original BLS text and tables.

Give two releases, ask what was known on a cutoff date, and require the student to preserve the interval, index and seasonal-adjustment status. Split by release month and its revisions. Verify the answer against the contemporaneous table, including whether a number is a monthly or year-over-year change. [Original source](https://www.bls.gov/bls/news-release/cpi.htm) · [Archived tables](https://www.bls.gov/cpi/tables/supplemental-files/home.htm) · [BLS copyright information](https://www.bls.gov/opub/copyright-information.htm)

#### World Bank World Development Indicators

*Global development and geography · Statistical task source · Later*

More than a thousand indicators across more than 200 economies, with definitions, series metadata and uneven coverage. The World Bank default is CC BY 4.0 with additional terms. Individual indicators may list third-party restrictions. Inspect the selected series metadata.

Compare the same measure across economies and years. Require the correct denominator, unit, purchasing-power basis when relevant, and an explicit missing-data response. Hold out countries and indicator families together for a transfer run. Freeze the release for an as-of question. Country coverage and data availability can differ. [Original source](https://datatopics.worldbank.org/world-development-indicators/) · [World Bank data terms](https://data.worldbank.org/summary-terms-of-use)

#### NASA Exoplanet Archive, Planetary Systems

*Astronomy and quantitative evidence · Observational task source · Targeted*

The PS table contains published parameter sets and references. Multiple rows can describe the same planet. Composite parameters have different provenance semantics. The archive requests acknowledgment and citation of applicable source publications and datasets. Retain references when deriving exercises from reported measurements. Review reuse terms for bulk republication.

Ask how many distinct planets two rows represent, which measurement a given paper reported, and how uncertainties compare. Use the supplied evidence to resolve differing published values. Group by planetary system and paper. Grade identity, units, uncertainty, references and the distinction between alternative estimates and additional planets. [Original source](https://exoplanetarchive.ipac.caltech.edu/docs/API_PS_columns.html) · [Archive acknowledgment and citation](https://exoplanetarchive.ipac.caltech.edu/docs/acknowledge.html)

#### UCI Concrete Compressive Strength

*Civil engineering and experimental data · Observational task source · Targeted*

1,030 concrete observations with eight inputs and one measured compressive-strength output. The UCI CSV was read and its dimensions verified. UCI publishes this dataset under CC BY 4.0. Credit I-Cheng Yeh and the dataset DOI.

Give the student a few measured mixtures and cure ages. Ask it to calculate a difference, read the units correctly, or explain why a comparison cannot identify a causal effect. Keep observations from the same mixture together, including measurements at different ages. Check the arithmetic with code. [Original source](https://archive.ics.uci.edu/dataset/165/concrete+compressive+strength) · [Dataset DOI](https://doi.org/10.24432/C5PK67)

## What a transfer result would establish

1. Freeze a fresh project-level test set before using the proposed data for lessons. One practical pilot is 32 jobs across eight independently authored projects. Keep whole source families together, including copied articles, problem variants, fiscal-report revisions, repository forks and fixes. Public benchmark items may already be familiar to the base model.
2. Run the same frozen checkpoint and task environments with direct answering, high thinking, and retrieval or deterministic checks where applicable. Give the selector only the user request and allowed tool descriptions. A hindsight selector is a diagnostic upper bound and never a deployed result.
3. Grade final answers or file states, evidence quality and appropriate abstention. Count first-pass completions, retries, correct jobs per minute, time to first useful output and necessary versus avoidable user interventions. On long cases, measure the actual Qwen tokens in the complete input, cold reads and end-to-end time.
4. Teach from repeated errors. If the evidence was missing from the prompt and retrieval fixes it, improve retrieval. If sufficient evidence was present and Qwen consistently chose the wrong action, create verified teaching pairs. Use concise teacher explanations, real observations and final-state checks. Store training examples and sealed graders separately.
5. Compare a later small adapter with the unchanged checkpoint under the same best wrapper. The proposed practical spending bar is about three extra first-pass successes per 32 across several projects at comparable elapsed time and intervention rate, or comparable correctness with materially less time. Repeat on another unseen set before calling the gain general.

For objectivity, score speaker attribution, evidentiary support, independence of sources, date, and how confidence changes when evidence changes. Use legitimate sensitive questions and insufficient-evidence cases to score unnecessary refusals and unsupported certainty separately. A political or philosophical value judgment can have several defensible answers. A vote total or a date can have a single checkable answer.

## Access and verification notes

The research used public dataset cards, publisher documentation, release metadata and small public samples. Five core Hub releases were pinned, and the registry includes additional Hub revisions for candidates in the proposed base. The desktop inspected a 1,030-row UCI table, a NIST profile with 149 distinct explicitly included control IDs, two NASA records from different publications, and public NEON product metadata listing 47 sites. The JSON registry records source hashes for the three teaching fixtures. A metadata check does not certify every upstream record.

FRED’s terms list use of FRED services or content for AI development or training among the prohibited uses, and the terms cover ALFRED. For economics, this guide uses original BLS releases. NEON’s current ordinary-data policy specifies CC BY 4.0. NHANES microdata carry a statistical-analysis or reporting restriction. Track source permissions at the selected-record level, especially for mixed text collections. [FRED terms](https://fred.stlouisfed.org/legal/terms/) · [BLS copyright information](https://www.bls.gov/opub/copyright-information.htm) · [NEON data policy](https://www.neonscience.org/usage-policies) · [NCHS data-user agreement](https://www.cdc.gov/nchs/policy/data-user-agreement.html)

This pass used public-source research and local verification. GPU rental spend was $0. The six example targets are teacher-authored. No model-training run or new transfer evaluation was performed.
