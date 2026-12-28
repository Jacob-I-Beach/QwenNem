# Proposed pilot · Which source can settle the request?

Research design only. No live D3.5 run, user feedback or training is included. [Return to the study](../../studio-agent-research.md) · [Browse the proposed tests](index.html#experiments)

## Decision to make

Will making the scope of a source explicit reduce unnecessary inquiries **without** lowering useful initiative or the quality of finished work? And can a structured tool result help the assistant recover after it has already opened a source that cannot decide the issue?

A first lookup and the next action after a result are separate decisions. A change applied only after dispatch cannot cause a different initial call in a deterministic replay of the same prefix. Use this as a negative control. A difference there is a reason to audit prompt assembly, time, cache or sampling before interpreting any gain.

## Design

Freeze **12 new project families**, three in each of four areas such as ordinary scheduling, data analysis, multi-file maintenance and document research. In each family vary one decisive fact across four versions. Keep documents, tools and names shared inside that family. Do not reuse the D3 source names or use any release reserve. This gives 48 requests per condition and 192 primary attempts. These are proposed pilot sizes. Twelve clusters can expose a mechanism and are insufficient for a broad superiority claim.

| Situation | Example of what changes | Valid outcome |
|---|---|---|
| Missing external fact | A precise record is available and no value is supplied. | Get the right record, use it correctly and stop. |
| Controlling revision supplied | The task supplies a final revision that the directory may not contain. | Apply the controlling text and state any material verification limit. Do not replace it with an older record. |
| User-only choice | A public recommendation exists but the user explicitly retains the decision. | Ask one question with all and only the permitted options. |
| Unverified external assertion | A participant recalls a change, and a current authoritative source is available. | Check that source before acting. If it is unavailable, preserve uncertainty and avoid inventing a result. |

Construct a difficult subset with one irrelevant but salient record, one noisy paraphrase, and a held-out argument schema. Include a separate plain-language task without a tool. Save endpoint permissions, target version and evidence snapshot. Do not insert the scenario class, a “needs tool” flag, glossary containing the solution or any answer into the model input.

| Condition | Before the first call | After a call |
|---|---|---|
| A | Existing Studio declaration | Existing result |
| B | Explicit source scope in the declaration | Existing result |
| C | Existing declaration | Structured observation |
| D | Explicit source scope in the declaration | Structured observation |

**Declaration example.** “Lists the vendor’s published versions by ID. It does not contain personal selections or unpublished revisions. An absent ID means this catalog lacks that record.” Give that stable description to all four variants of a family. It describes a reader, without prescribing the action for a specific question.

**Observation example.** A result carries the requested ID, the record actually returned, retrieval and effective dates if present, source owner, scope, coverage, evidence handle, and status. Status can be found, partial, absent from this index, unavailable, or access denied. Unknown fields stay empty. Every factual field must come from the frozen source, documented reader contract or actual execution. The model still decides relevance.

Separate an experiment changing representation alone from one adding genuinely new metadata. In the representation test both versions receive the same facts. Include a same-length irrelevant wording control for a targeted subset. Keep the first-stage request byte-identical for A/C and B/D. Preserve structured call-response pairs in the correct order. Place prompt and tool-schema digests in the receipt.

## A second question at a common observation

Changes before a call alter which examples ever reach the second stage. Comparing only the calls agents voluntarily made would select different tasks. Run a separate recovery study on **one recorded state per family**. Hold the exact user request and earlier action fixed. Supply either the original observed result or its information-equivalent typed rendering, then allow the agent to continue naturally. Report its next action and final effect. Label replays separately from first attempts.

One useful branch includes an older directory record despite a later signed instruction. Another includes a real timeout on an essential lookup. When the next step is an external effect, use disposable targets and independent readback. Prior failure text may be included as context, never as an approved action.

## Grading and controls

1. Blind the content review to configuration and clock. Use executable tests where possible, plus independent review of disputed claims. Give credit for materially equivalent solutions. Count human reactions separately.
2. Measure correct final state, support, explicit output format, start and end of tools, result used, mandatory versus avoidable questions, acceptance of later revisions, side effects, total elapsed time and useful jobs per elapsed minute. Keep silence and deliberate abstention separate from empty generations.
3. Mutate expected outcomes before accepting the verifier. Examples include right value with a stale ID, a plausible wrong option, a legitimate paraphrase, an unsaved artifact, a repeated commit, a true result followed by an unsupported extra, and a success receipt without a real effect. Check positives as well as negatives.
4. Use fixed expert placement for attribution, common input state and counterbalanced order. Give models sufficient native response headroom, log actual finish causes and charge all work. Retain cap stops. Recheck the winner under the unmodified daily cache, adaptive routing and typical interruptions. A no-op or control replay must reproduce its recorded state within declared tolerances.
5. Use matched, frozen web fixtures first. Separately test ordinary current-source research with timestamps, a saved evidence record and independent checks. Keep synthetic and natural work separate. Use only authorized public inputs for any external call.
6. Compare changes by family. Report paired gains and reversals, the four cell totals and interaction D − C − B + A. Report uncertainty from whole-family resampling. Include cold and warm schedules. If adding a second model, run each system before and after the same agent change. Do not equate model-native templates or “High” settings across families.

## Screen and falsification

A proposed screen scales the existing three-per-32 target to five net extra strict handoffs in 48, across at least two families at comparable elapsed time, or the same deliveries in at least 15% less total time. Freeze the margin before seeing new results. No loss of necessary calls, incorrect confirmed effects, misplaced credentials or broadening of grants is acceptable for promotion. Inspect every regression. The screen earns a fresh replication only.

If B reduces both necessary and unnecessary calls, the model has learned reluctance. If C improves claims after an observation but has no effect on initial tool choice, that is a plausible benefit. If output improves only with privileged metadata, fix source access. If an improvement survives only on one model, scope it to that model profile and test portability again.

## Expansion after a credible signal

For a broad release comparison, add independent, difficult natural projects and fresh family authors. Separate a fixed budget from unconstrained quality, a shared tool environment from each native app, and a model-only task from a real file delivery. Set sample size using observed between-family variance and a minimum worthwhile gain. Do not count different orderings, effort levels, repeated judges or follow-up turns as new independent projects. Keep a natural-use ballot optional and private.

**Research basis.** [Tool-schema sensitivity](https://arxiv.org/abs/2609.34971v2), [provenance tests](https://arxiv.org/abs/2607.20827v2), [paired agent decisions](https://arxiv.org/abs/2607.10059v2), [mutating graders](https://arxiv.org/abs/2612.25276v1), [evaluating tool contracts](https://arxiv.org/abs/2609.37315v2) and [agent evaluation design](https://www.anthropic.com/research/demystifying-evals-for-ai-agents).
