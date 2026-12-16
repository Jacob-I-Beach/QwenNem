# How the teachers should learn from Batch 1

**Run multiple candidate teachers on the same decisions.** There are two kinds of evidence we want from them. First, can a teacher finish the whole job with the tools Qwen actually has? Second, can it recover from the specific situation Qwen created, such as a flattened table or a picker that lost its selection? The second test catches lessons that a clean teacher demonstration skips.

## First audition

The offline pilot *(separate artifact)* contains five pairs of synthetic development situations, deterministic local observation lookups and a separate review key. Input payloads, observations and tool schemas have hashes. Run the included verification with Python 3.10 or later. The software checks ran on CPU. No teacher results or paid calls are in the kit. The tools here provide controlled, partial simulations. A native application comparison remains a separate test.

| What changes within each pair | What we want the teacher to demonstrate |
|---|---|
| Two daytime walk choices versus a walk near sunset | Use the available facts when decisive. Obtain missing sunlight data when it could rule out a slot. |
| Complete item times versus render time plus setup | Correct the rate calculation when needed. Accept a correct user premise when the extra overhead changes the result. |
| Informal edit versus a one-sentence output constraint | Preserve a useful optional alternative in an open request. Deliver only the requested wording for a strict form. |
| Ambiguous family table versus exact checkpoint records supplied | Resolve decision-critical fields or state the limitation. Avoid a fresh lookup when the decisive facts are already present. Keep measured speed distinct from architectural speculation. |
| Submitted image variation followed by a ready versus failed terminal status | Verify the actual job outcome, reuse confirmed state, and avoid implying visual inspection from a status return. |

Each candidate gets the same per-case request and observation backend. The reviewer key stays outside the model input. The kit does not include account credentials, the user raw feedback, screenshots, native chat text or private memory. It is a development set because its design used the audit. Keep the families out of the sealed release score.

## Candidates whose emitted reasoning can be studied

| Candidate | Verified public capability | What to verify at the actual endpoint |
|---|---|---|
| Kimi K3.1 Pro | The publisher distributes weights under a custom license and documents a reasoning-content field in multi-turn assistant messages. [Model card](https://huggingface.co/moonshotai/Kimi-K3.1-Pro) · [Weight license](https://huggingface.co/moonshotai/Kimi-K3.1-Pro/raw/main/LICENSE) | Check exact model revision, what the serving route returns, and whether that route permits retaining and using those outputs for training. |
| DeepSeek V4 Pro | The published service table identifies the Pro release as V4-Pro-0813. Its thinking interface exposes a separate reasoning field and documents history handling for tool calls. The official Open Platform terms expressly include training and distillation among permitted uses subject to their terms. [Versions](https://api-docs.deepseek.com/quick_start/pricing/) · [Thinking and tools](https://api-docs.deepseek.com/guides/thinking_mode/) · [Terms §4.2](https://cdn.deepseek.com/policies/en-US/deepseek-open-platform-terms-of-service.html) | Record the served model, effort and actual fields. Keep Flash as a separate cost/quality comparison if justified. The official terms apply to that official route. |
| Qwen4-Max | Model Studio documents a default full-thinking response and an optional summary plus encrypted continuation. A reasoning field can contain a summary, depending on the request. [Model](https://www.alibabacloud.com/help/en/model-studio/qwen4-max) · [Response formats](https://www.alibabacloud.com/help/en/model-studio/cot-summary) | Keep summary, emitted text, encrypted continuation and missing fields separately labeled. Confirm the route's permitted training use. No self-hosted Max checkpoint is assumed. |

**I would start transport validation with the official DeepSeek route** because both the emitted reasoning interface and the intended training use have public documentation. I would audition all eligible candidates and the unchanged local student on the common set before giving any teacher a specialty. A stronger reputation earns an audition. A successful lesson must improve the exported student on unseen work.

An API can expose emitted reasoning and ordinary actions without providing weights, internal activations or expert routing. Collecting activations requires separate instrumented inference with compatible weights and a runtime that exposes the internal tensors. A rendered thinking panel alone cannot establish which representations caused the answer. [Research on faithfulness of reasoning text](https://arxiv.org/abs/2305.04388)

## The paired teaching procedure

1. **Try independently.** Start from the same task, files, session-scoped facts, meaningful system instructions, tool discovery options, permissions, source snapshot, and time budget. Preserve the original daily app profile as the comparison. Adapt provider-specific message framing and record differences. Use separate workspace copies and isolated memory namespaces so one teacher cannot help the next by changing the environment.
2. **Replay the student’s decision.** Save the user-visible conversation and tool results through the last common observation. Give the teacher that state before it sees any later correction or answer key. Branch into alternatives from the same facts. Let the tools supply observations. A teacher’s invented transcript cannot verify an edit. Student-state distillation and replay have research precedents, including evidence that teacher reliability varies with the history supplied. [Generalized knowledge distillation](https://arxiv.org/abs/2306.13649) · [Multi-turn prefix replay](https://arxiv.org/abs/2607.04763)
3. **Run the environment both ways.** Compare teachers within the original tool contract, then within a repaired one. Restrict the first round to the same tools and observations. Label a privileged teacher with an extra field or answer key as a tutor. If all candidates fail under the old contract and recover under the revised one, the app deserves the first experiment.
4. **Treat failures as local evidence.** Use a rejected continuation only where a materially better move was available. A failed backend after an appropriate call supplies a recovery case. A legitimate question is never a failed decision merely for adding a turn. Keep the strongest student-only wins as retention tests. Preserve teacher failures when Qwen was right.
5. **Verify and ask for preference.** Grade individual claims and side effects using records. Separate human, AI and automatic verdicts. Randomize A/B display order and allow ties, both poor and insufficient evidence. A standalone human reaction, a teacher critique, and a pairwise choice each remain labeled by source. [Original human-feedback rubric](../../local-RLHF-rubric-v1.md)
6. **Test what transfers.** At equal task membership compare verified actions plus final answers, those examples with a short checkable justification, and permitted full emitted explanations. Repeat at equal training-token budget. Supervise the assistant’s actions and answer while treating tool outputs as observations. Keep privately supplied transcripts outside hosted demonstrations. Measure whether each condition improves a new task, and whether the student starts repeating the teacher’s indecision or verbosity. Check both the no-tool student and the deployed quantized app.

## An additional teacher that may already fit locally

**Current evidence.** [Width](../../Qwen4-reasoning-width/report.md) · [Roles](../../Qwen4-action-study/report.md) · [Turns](../../Qwen4-turns/report.md) · [29](../../Qwen4-evidence-recovery/teacher-states.json) · [15](../../Qwen4-selective-answer/teacher-states.json) · [15](../../Qwen4-initiative/teacher-states.json) · [13](../../Qwen4-self-correction/teacher-states.json). Hide keys. Separate authority from correctness.

Test 12 or 16 active experts using our edited checkpoint as a candidate teacher only after a verified gain over native eight. Compare the ordinary student's independent retry, a plain and calibrated wider route, a short general corrective rule and an eligible external teacher. Keep the initial evidence and permission scope identical. Label any extra information as privileged. Prefer an executed, checked action and verified artifact over a guessed tool result. Include cases where only the original student succeeded.

When there is a budget-worthy effect, compare equal-token and equal-cost supervision. If compatible, verify vocabulary, logits, masks, and actual checkpoint identity before comparing token distributions. Keep supervised, model-judged, human-ranked and executable-reward labels distinct. Test the exported k=8 model on whole unseen projects without teacher, examples or checker, then in the daily app. A slower teacher is useful only if the student retains something valuable. [Research guide](../../Qwen4-routing-research/evidence.md)

## Scaling from ten situations to hundreds

The first ten states times three teachers and a local control would produce **40 candidate attempts** if all routes qualify. Evaluate the same small overlap set for every teacher first. After that, send routine cases to the most useful qualified teacher and reserve wider comparisons for disagreements, surprising failures, and a randomly sampled calibration set. Measure distinct verified recoveries, newly introduced mistakes, unnecessary interruptions, time to an actually usable result, teacher cost per verified correction, and transferred improvement per training token. Count correlated variants as one family for splitting and uncertainty estimates.

**The next weight experiment should wait for evidence of a model decision problem under working tools.** The strongest candidate from this batch is the unsupported technical ranking after an ambiguous excerpt. If both the local student and teachers need a structured reader, repair that observation path first. If the student alone still skips a decisive lookup, the verified alternate continuation becomes a sound teaching candidate. In either case, preserve the everyday corrections and conversational strengths the user explicitly praised. [Batch review](review.md) · [Nine-chat baseline](../../Qwen4-feedback-audit-01/report.md)

## Common program

Use [the audit decisions](../../Qwen4-program/audit-plan.md). Include an earlier claim about code and its counterexample. Separate assessment of the old behavior from verification of the new file. Use the same user budget and observable state, keep unavailable labels explicit and preserve an independent test family.

**Phase 2 · December 14.** [Evidence](../../Qwen4-phase-two/development.md). Contrast stale, absent and late evidence. At an already verified state, give credit for stopping. At a read-only state, avoid adding an unrequested artifact. Preserve the matched save case. Hold fresh families apart from the exposed examples.

**Adaptive replication, December 14.** [Evidence](../../Qwen4-evidence-policy/development.json). Contrast an optional clue with a requested deliverable. Include partial price rows, reversed headers, changed observations and proper abstention. Withhold new families.

**Live review, December 15.** [Teacher route](../../Qwen4-live-assessment/teacher-guide.md). Check actual endpoint, plaintext vs summary and training rights separately. Compare shared observations and independent runs. No hosted teacher trial yet.

**Selective review, December 15.** [Teaching](../../Qwen4-selective-assessment/development.json). At the same evidence compare a neutral note, reminder and expert correction. Verify an actual gain after reminders fail.

**R2, December 15.** [Contrasts](../../Qwen4-student-r2/report.md). Ask both sides with identical conflicting records. Target wrong authority even after successful retrieval. Reserve new subjects.
