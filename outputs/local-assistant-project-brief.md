# Local Qwen research · current findings and open questions

Updated December 21, 2026. [Master roadmap and all 125 items](local-AI-master-roadmap.md)

**[One Studio](studio-chat-context.md), December 21.** The main local profile now serves optimized 1.8.6 with one conversation library, Tailscale handoff, media and memory. Select Auto, 32K, 64K, 128K or 256K in the composer. Five consecutive turns survived four size changes. Auto expanded on an attachment and read 116,721 positions. The follow-up reused 116,893 of 116,910. A separate short restart restored a checkpoint but reused zero. Next check session reconstruction, interactive state changes and Phase C. Continue the independent weight program.

**[Reading workspaces](studio-reading.md), Dec 21.** Everyday remains on 1.8.0. Opt into Reading 128K or Archive 256K through Studio settings. Private 1.8.6 idle saves passed restart, interruption and foreground checks. Quieter 128K dispatch 205.88 → 161.12 seconds, High concert 397.34 → 180.57. Archive read 262,144, then recovered 262,476 after restart. All three 128K setups missed a buried compound question. Both conditions found 24/24 other lookups. Automatic quote injection stays off. Resume Phase C on state updates, tool use and checked outcomes while preserving the independent weight track. [Interactive results](studio-engine-kit/live/index.html)

**[Studio checkpoint trial and interactive results](studio-checkpoints.md), Dec 20.** The daily application now retains interactive views outside folded work and combines related quotes. The Study build is separate. Its 1.8.6 idle writer passed five CPU tests. Chat and UI checks used an isolated replay and a stand-in. No new GPU run. Next verify real prefix reuse after restart, foreground latency and live compact updates. Preserve daily 1.8.0 until the comparison passes.

**[4060 inference comparison](studio-engines.md), Dec 20.** Same SC117, no switch. First 128K text at 199 s on the daily engine, 159 s on the Unsloth beta backend and 142–162 s with RustingStrata 1.8.6. A 39-token update stalled on a multi-GiB disk snapshot. Both 256K profiles passed one dispatch case, taking 477 and 395 s to first text. Keep 128K as the daily baseline. [Interactive evidence](studio-engine-kit/index.html).

**[Studio research](studio-research.md), Dec 20.** B3 deployed. Same High student, eight repeated projects. Main answers 7/8 → 8/8, literal checks 3/8 → 7/8, 161 → 137 seconds. Intermediate run took 228 seconds. Four of six public documents readable. Denial recovery, source independence, scope and transfer remain open.

**[Studio continuity](studio-continuity.md), Dec 20.** Fresh start. Preserve Studio chats. Do not import older profiles. Tested a standing preference, a temporary override, two real manual compactions on each of two projects and the revised activity view. Physical phone media, natural long sessions, source checking and device continuity remain open. No new weight fit.

**[Studio media](studio-media.md), Dec 20.** Both local generators, the picker, same-model variations, PNGs and sampled visual input passed in Studio. Three fixed seeds reproduced exactly. The local model recognized a still, ordered three scenes and identified an attached generation. No audio. Followed by the Studio continuity pilot. No weight update.

**[Native handoff](studio-native-handoff.md), Dec 20.** Native Studio now owns the model and the previous three environments were retired from active use. Paired iPhone confirmed chat loading. App and wake helper used 330–338 MiB after a local request. [Phase C computer use](studio-computer-use.md) precedes Phase D training. The Phase B media check followed this handoff.

**[Windows host](studio-windows.md), Dec 19.** Installed native Studio with separate packaged runtimes. On-demand startup used 313 vs 639 MiB in isolated welcome-screen samples. Preserve legacy data and device clients. These checks followed on December 20.

**[Studio](studio-status.md), Dec 19.** Local development moved to Qwen Studio. Separate profiles. Legacy extras stay on Desktop. No weight changes. [Input audit](studio-context-audit.md) · 14,832 to 10,438 tokens. Original 29/32 vs final combined 28/32 on first decisions. All profiles saved the correct two fields. Chart commentary and view execution still need checking. Keep regular launch. Test matched cache states.

**Dec 16.** [Web](Qwen4-web-research/report.md) 1 to 9/12 targets in CPU check. General search weak. Four-way runs complete, grading pending. Keep this older setup separate.

**Sampling.** [Results](Qwen4-sampling/report.md) · [Audit](Qwen4-sampling/review-audit.md). Greedy 10/12, thinking sampler 29/36 across three seeds. Per set 468 vs 605 seconds. Main 90 s, deadline retests at 150. Keep daily SC117 unchanged. Optional foreground preview. R5 on hold.

**Integrated.** [Comparison](Qwen4-integrated/report.md). Original/R4/integrated 24/24/19 of 32 in 1082/988/1053 s. Six integrated deadlines. Test the pending-write interlock and saved-function checker separately.

**R4.** [Report](Qwen4-student-r4/report.md) · [Teachers](Qwen4-student-r4/teachers.md). R3/two/four blocks 48/54/55 of 64 in both orders, retrieval 56/55/57. R4 correct tool first vs second in menu 61 vs 52. Two read-only retries recovered incomplete handoffs.

**R3.** [Report](Qwen4-student-r3/report.md). Original/complete/answer-only 47/53/25 of 64. Both orders 54/52/52. Four teachers supplied 51 queries.

**R2.** [Trial](Qwen4-student-r2/report.md). Residual approximation. Strict 27→26/36, recovered 27 each. First tool 40→47/64.

**Selective review.** [Study](Qwen4-selective-assessment/report.md). N/E/C/S 13/16/16/16 of 16. Two loops dominated. Adaptive 7/6/8/7 of 8.

**Live review.** [Study](Qwen4-live-assessment/report.md). Normal/history/short 8/11/11 of 12 in 269/281/233 s. One timeout dominated.

**Adaptive, December 14.** [Results](Qwen4-evidence-policy/report.md). High/direct/choose 13/12/12 of 18 in 585/419/503 s. Reader 2→4/4. Keep daily unchanged.

**Phase 2 · December 14.** [Policies](Qwen4-phase-two/report.md) · [Inspect](Qwen4-phase-two/explorer.html). High, choose-once and escalation 18/20/18 of 24 in 657/449/576 s. Literal 18/19/17. All 22 relaxed. Ten switches gained zero, lost two exact. All changed a source on a report request. Search reminder 3→5/6. Scope 6/6 both, four old-task replays over-edited. Keep daily unchanged.

**Phase 1 baseline.** 32 questions. Direct and Extra High 31/32 correct meanings and 12/11 exact. Three contradictory direct openings. Cold 131,072 join and warm follow-ups correct at 190.04/1.00/1.14 s. Desktop 37/48 mechanical, 40 reviewed, 38 supported, 18/24 pairs. Four saved repairs passed. No inferred votes.

**Program.** [Audit](Qwen4-program/audit-plan.md) · [V1](Qwen4-program/report.md). Preserve SC117 and reserve.

**Goal.** A private general agent matching identified GPT‑5.x or Opus 4.x releases across unfamiliar domains and exceeding them where shown. Preserve original GPT‑5, Opus 4 and GPT‑4.1 references. Find portable methods for other local models and future hardware. Develop on RTX 4060 8 GB, independently validate HP OMEN RTX 5060 8 GB with 32 GB RAM alone. Require 128K synthesis, citations and correct actions. Count first-pass delivery, correct jobs/min, latency, interventions and side effects. [Scope](Qwen4-tool-discovery/general-agent.md)

**December 12 source study.** Six trays passed. Four comparisons and two repeats timed out. Structured reads recovered 10/10 fields vs 0. Reserved space and overclaims persisted. [Report](Qwen4-source-verification/report.md) · [Candidates](Qwen4-source-verification/development-candidates.json)

**December 12 decisions.** [48 trials + 12 diagnostics](Qwen4-decision-stage/report.md). Decisions 9/7/10/10 of 12. No voluntary handoff. Forced retry 8→11 of 12 at 2.6× cost. [Pairs](Qwen4-decision-stage/human-review.html) · [Candidates](Qwen4-decision-stage/teaching-candidates.json)

**December 12.** [Selective](Qwen4-selective-live/report.md). Ordinary/fast/selective 9/9/10 decisions of 12 in 463/178/291 s. Extra decision was a question. S and H tied 5/6 at 190/171 s, one early certificate. Guard passed 162 generated cases plus scripted replay. [GPU](Qwen4-selective-live/gpu-timing.md)

**Routing.** [Research](Qwen4-routing-research/report.md) · [Observer](Qwen4-routing-observer/report.md) preserved 160 replies. [Pilot](Qwen4-routing-observer/width-pilot/report.md). Nine nearly tied eight in 79% of layers. [Transfer](Qwen4-reasoning-width/report.md). Eight 11/16 in 176 s, twelve 10 in 235 s. Full retry 13 each. Keep eight. Recheck sampling.

**Selection.** [Replay](Qwen4-reasoning-width/explorer.html) 14/16. [Desktop](Qwen4-auto-format/report.md) ordinary/CPU/supplied labels 11/11/14 of 18 excluding two guesses. Early constraints blocked tools. Late format 7/10 both. Menu 17/18 types vs 3 exact with prerequisite. Reordering traded type accuracy. Metadata effect unresolved.

**Native role study.** [Report](Qwen4-action-study/report.md) · [Data](Qwen4-action-study/explorer.html). All three routes reached 17/18 after review. Extra tool text disrupted JSON. Classifier 7/10. Prior guide via -GuideOnly.

**Multi-turn, December 12.** [Results](Qwen4-turns/report.md) · [Inspector](Qwen4-turns/explorer.html). In 37 synthetic native sessions, ordinary and coached Qwen both briefly applied superseded edits in 3/3 deliberately late changes. Checking the pending queue prevented all three. Direct integration passed five fresh jobs. The same optional Role Trial profile now uses the demonstrations and a queue check for scoped actions. The ordinary profile and weights remain unchanged. A timeout recovered on repeat.

**Evidence and recovery.** [47 Desktop sessions](Qwen4-evidence-recovery/report.md) · [Explorer](Qwen4-evidence-recovery/explorer.html). Both lessons scored 12/17. Six lost receipts produced no duplicates, two unresolved turns timed out. All nine undo trials passed. Role Trial adds live-first public tools with dated fallback. Only a small public index exists. Keep daily weights and prior lesson.

**December 13.** [Selective answers](Qwen4-selective-answer/report.md) · [Inspector](Qwen4-selective-answer/explorer.html). Both routes delivered 9/9 with identical first evidence. All three required extra reads slowed down. The extra raw pass preceded intervention. Both produced faulty extras. Use the [tested observer](Qwen4-selective-answer/recovery9.py) for lost events in single-turn experiments.

**Initiative.** [Report](Qwen4-initiative/report.md) · Six pairs *(separate artifact)*. C/T scored 8/12 and 10/12. Keep C. Role Trial adds saved-function checks and narrow mixed-request creation. Three subsequent files passed without completed turns.

**Self-correction.** [Study](Qwen4-self-correction/report.md) · [Inspector](Qwen4-self-correction/explorer.html). Compact 4/9, detailed 6/9. All six open decisions edited too early. Isolated reading recognized all six ambiguities by meaning. Advisory ASK was ignored. Keep the hold experimental. Daily stack unchanged.

**Clarification and GPU.** [Sessions](Qwen4-clarification-4060/report.md) · [Trace](Qwen4-clarification-4060/backend.md). Reminder + opinion 4/4. Hold rescued 2/2. [Switch](Qwen4-phase-memory/report.md) saved 27–28 s but missed a sum. [Partial refill](Qwen4-adaptive-verification/report.md) saved switch time only. Keep 2,048. Direct tools delivered 15/16 then 3/8 on new prompts.

**Discovery.** [Results](Qwen4-tool-discovery/report.md) · [Inspect](Qwen4-tool-discovery/explorer.html). Staged scored 12/16 vs flat 9/16, then 8 vs 12 on transfer in direct mode. Extra High staged got 16/16 core, 13 deliveries after review. Path and calculation repairs are experimental. Keep daily unchanged and reserve sealed.

## What guides the work

The research question is whether the student can learn when another observation, calculation or critique will change the outcome. Skills and MCP tools expose actions. The model must learn to select, interpret and stop using them. Compare raw answers, supplied evidence, offline retrieval and the full app on matched tasks. The original 35B architecture is the control. Equivalence to any particular 300B model would require its own matched evaluation.

- **Daily baseline.** SC117 abliterated Qwen4-35B-A3B UD-IQ4_XS, 29.84 GiB across two language-weight shards, native CPU/GPU offload, Q8 cache and 135,168 configured positions. Preserve the edited model as the control. Judge candid answers, appropriate uncertainty, factual accuracy and unnecessary refusals independently. Keep the native eight routed experts plus one shared expert for ordinary development. The 912-tensor atlas found 78 changed arrays versus matched stock. A same-lineage swap missed its transfer threshold. Smaller students, routing, precision, caching, multi-token prediction and from-scratch mechanisms remain research branches. [Backend study](Qwen4-backend-study/report.html) · [Interventions](Qwen4-divergence-study/report.html)
- **What the assistant should do.** Infer harmless typos, preserve exact technical identifiers, act on clear evidence, ask once when the user alone can decide, verify real effects and stop at a usable handoff. Preserve useful optional additions such as the formal rewrite the user liked. In the 500-second research turn, generation took 355 seconds, foreground tools occupied 4.63 seconds, and the first search started after 143 seconds. Measure elapsed time and evidence quality together. The 35-tool staged profile is experimental. [Tool trials](Qwen4-tool-catalog/live-results.md)
- **Teaching.** The [108-target curriculum](Qwen4-training-data/curriculum-map.md) joins the 67-name inventory, 27 source profiles and actual teaching sets. Test two-to-four-subject tasks against component practice and matched distractors. Hold out entire source families and combinations. Try Qwen first, then qualify Codex-authored corrections and candidates from DeepSeek, Kimi, Qwen and, where useful, Llama. Compare whole jobs and forks at identical observations. Verify claims, code, files and recoveries. Keep teacher outputs, human preferences and executable rewards distinguishable. Ten earlier audition states remain separate. [Teacher plan](Qwen4-human-feedback/batch-01/teacher-plan.md)
- **Weights.** [R1](Qwen4-weight-transfer/Student-R1.md) improved likelihood but delivery fell 6 to 5 of 8. [Supervision](Qwen4-supervision/report.md) gave 5/5/4 of 8, unchanged/final/decision. Six old replays closed separately. [Shared experts](Qwen4-shared-transfer/report.md) · [Explorer](Qwen4-shared-transfer/explorer.html). Four new fits in blocks 35–39. Selected edit gained 9 of 64, then 1 fixed and 0 shuffled. Do not promote. Block 24 separated paired changes better than it classified single prompts. Keep the fresh reserve closed. Confirm checkpoint and no-training export equivalence before broader LoRA/QLoRA. Compare supervision, preferences and verifiable rewards with and without the app.
- **Inference.** A global stopping prompt hurt hard answers. A selective wider retry after an output-limit stop, with time left and no side effects or questions, would have raised 15/18 to 17/18 on saved attempts at similar throughput. Validate prospectively. Compare a longer attempt, independently checked candidates and sequential critique on one model at equal time. Count correct answers spoiled too. GPT‑5 High hit the cap in 13/18 live comparisons. Small public math slices overlap. Frontier parity remains open. [Comparison](Qwen4-flagship-match/report.md) · [Four-way study](Qwen4-four-way/report.html)
- **Evidence and memory.** Both full 128K project actions passed in about 236 seconds each. Designer-selected evidence took 20–22 seconds. Test a private versioned index that preserves headers, units, dates and corrections. Measure retrieval, native reading and cache reuse separately. Test one meaningful project through two real compactions. A fictional role once entered personal memory. Four later isolated chats distinguished a temporary instruction from an explicit lasting preference. Test actual use, a one-time override, return to default and implicit role-play. One background extractor ran 295 seconds without a recorded write. Measure foreground priority and memory completion together. [Memory test](Qwen4-memory-study/report.md) · Earlier context experiments *(separate artifact)*
- **Interface and visual work.** Keep Qwen Code Desktop, private iPhone browser access, visible follow-ups, scoped tools, attachments and inline local image cards. Reuse confirmed model choices, test busy-device recovery and verify subject fidelity separately on Z-Image Photo and WAI Illustrious. Five post-panel reviews changed the nine-chat record to seven complete, one partial and one failed. The first batch supplied zero blind human pairs. [Human rubric](local-RLHF-rubric-v1.md) · [Media](Qwen4-local/Desktop-media.md) · [Phone](Qwen4-local/Phone-and-lifecycle.md)

**Hardware.** [4060 plan](Qwen4-backend-study/precision-and-throughput.md#desktop-priority-and-gpu-unlock). Keep mixed IQ4_XS (29.84 GiB, 81 Q6 arrays on shard one). Q6_K_XL is 48.63 GiB. No Q6 minimum established. No system change. Stock 5060 laptop later, independent of Blackwell support or parity.

**December 14.** [Activations](Qwen4-activation-stability/report.md) · [Stability](Qwen4-expert-stability/report.md) · [Explorer](Qwen4-expert-stability/explorer.html). Block 24 ordered 7/12 per type. Project resets repeated 12/12 texts vs 4/12. Earlier Desktop 7/8 and 8/8 compared two bundled changes. Both misdescribed a correct code fix.

**December 14.** [Daily controls and weights](Qwen4-daily-controls/report.md) · [Inspect](Qwen4-daily-controls/explorer.html). At 4,096 MiB parking, four projects twice each yielded 6/8, 8/8, 8/8, 6/8 with valid choices for default, preload, reset and both. Two block 39 fits used 64 new prompts. Combined Q8 edit fell 26 to 23 of 32 fixed, tied 25 adaptive. No promotion. Test decision quality before another fit.

**Data and training.** [Three earlier fits](Qwen4-training-data/training-overlap.json) reused 222 rows across 151 IDs and 183 distinct text examples. Four additional local fits all used the same [80 training prompts](Qwen4-shared-transfer/learning.json) plus 32 separate dev rows for selection. No human preference fit. Preserve domain controls. Qualify teachers by verified corrections, use genuine blind preference pairs and require differing verified results for GRPO. Partial lineage validated. Full export open.

**Research discipline.** the user delegates method choices. Preserve ordinary work and keep private records local. Use synthetic or explicitly approved materials for hosted comparisons. Obtain approval for inspecting personal media. Announce GPU use and release. Reserve roughly $100 in initial GPU rental for a decision-changing experiment. Retain earlier strengths, verify on untouched projects and preserve rollback. Test a discovery by predicting the result of a fresh intervention against a competing explanation. [Comparison criteria](2025-flagship-research-brief.md)
