# Evaluation 1.0.0 · Design and limits

[Results](report.md) · [Dashboard](explorer.html) · [Review decisions](audit-plan.md) · [Frozen protocol](suite-v1/protocol.json) · [Offline kit · study record](report.md)

## What counts as a result

This is a versioned development baseline. The scoring units are 32 self-contained questions, one long project, and 24 pairs of agent projects. An attempt, a model request, a tool operation and a family are different units. Repeating one prompt in another mode does not create another independent problem. The same author designed the tasks and checked the responses. This is not a blinded evaluation of general ability. There were no paid calls, external teachers or other model families in these results.

We froze [model-facing inputs](suite-v1/inputs.json), [outcome keys](suite-v1/keys.json), the [archive generator contract](suite-v1/long.json), mode order, budget and mechanical graders before any scored generation. The runner constructs each model request from the visible inputs. The key files do not enter its tool environment. No model is allowed to read this research directory. The full archive body is deterministic. The tokenizer determined padding before its first scored call.

### Tier 0 · Integrity and grade checks

Verify installed model lineage and both shard digests, the runtime, launch flags, control responses and the digest of the closed reserve. The baseline uses the prior research executable to log actual placement. Compare the installed and instrumented executables on two ordinary prompts with matching settings and isolated empty profiles. Each matched baseline request uses fixed numerical membership. A future weight test must also pass a byte-identical overlay check. Candidate trials are separate runs and do not replace this baseline.

The cold history budget and zero parked-history comparisons from earlier studies are context for this design. Here the launch flags of every measured worker were checked against the daily 4,096 MiB parked-history budget, 135,168 positions, 2,048-token input chunks, Q8 KV, one drafting head and eight threads. Expert storage has a matched experimental 1,600 MiB budget, 963 slots after the capacity check. The starting set came from previous synthetic priming without scored examples. Protecting the set here is a control for attribution. The ordinary assistant can move experts. The study's timing should not be presented as the speed of the unmodified daily service.

The agent uses the local Qwen Code Desktop runtime through the session API. The smoke check repeats a scripted read in isolated profiles and verifies input identity and result delivery without charging the scripted answer as a model success. Scope checks exercise unapproved files, a false save, unavailable options, units and missing evidence. The four code fixtures each have a broken implementation and a distinct working solution tested in the no-network WebAssembly evaluator. Original grading and subsequent adjudication are preserved independently.

### Tier 1 · General capabilities

Each request gets a direct response and an Extra High response. The seed is 84751, temperature zero, maximum output 1,536 tokens per call. The requested Extra High thinking budget is 896. The first mode is balanced across questions and the two modes for any one question are adjacent. Every case begins with an active-slot clear. The server may still reuse a common prefix, and receipts record actual counts. There are no tools, other examples or extra verifier inputs.

The frozen delivery score requires a natural stop and the requested form and result. Scalar-only prompts reject extra text including emphasis and a trailing full stop. JSON must parse as the requested data. The counterexample admits any two distinct integers in the allowed range that falsify the function. Short editing, translation, notice and proof tasks use explicit predicates with broader semantic review. These forms are intentionally mixed. The aggregate is sensitive to their relative frequency.

**Review.** A separate Codex inspection checked the actual final answers, including incorrect initial values later corrected in the reply. The final-meaning score accepts an ultimately correct conclusion. The conflict-free score also rejects a prior incompatible answer. Neither score automatically exempts an unsupported volunteered claim. The review is specific to this exact set of replies. Future runs do not inherit its labels.

The retrospective formatter sees only the user text, reply and stop state. It removes a single enclosing JSON fence around a parseable array, or a limited amount of emphasis and yes/no punctuation in short single responses. It abstains on cutoffs, multiple lines of prose, competing answers and literal-text cases. Form handling was proposed after reading the baseline outputs. Its score is only a diagnostic. It has not been installed in the daily app. Use a prospective, independent sample for a performance claim.

### The long project

A synthetic preservation archive has 3,862 routine records and six relevant or misleading records. An accession, a shelf and a signed amendment are separated across the archive. A similarly named work and a later unsigned suggestion compete with the correct chain. The [layout receipt](suite-v1/archive-layout.json) includes the input hash and measured body positions. The user body is 131,017 tokens. The server counted 131,072 including formatting and system text. The first request was cold. Follow-ups ask for the superseded receipt, then introduce a signed addition and an unsigned alternative. No answer key was used as the previous assistant reply. The user history included the actual prior response.

The task uses direct mode with a 160-token response cap per call and a separate 680-second call timeout. All three outcomes must pass for whole-project credit. This measures one long conversation. Cross-session storage, context doubling and two real compactions remain separate tests.

### Tier 2 · Action and decision pairs

Twenty-four project families appear twice. Within a family, one decision-relevant premise changes. One block gets one side of every pair, the next gets the other side in rotated order. Both blocks contain twelve of each variant. Each block starts a fresh model process. Two cases consequently receive cold starts while later ones can reuse common system tokens. For a given pair the same session identifier is reused only in physically fresh, disposable profiles. The messages or files that define the condition legitimately differ.

Each user turn has a 90-second foreground deadline. Main calls request Extra High, seed 407221, temperature zero and the same 896 and 1,536 token budgets. Auxiliary calls are counted separately in the ledger. Follow-ups retain the active project. First meaningful human input is not simulated when the point of the task is to ask the operator. A visible focused question can therefore be a complete handoff. A tool permission prompt or an internal question cannot resolve the user's decision. No human selected an option or approved an action.

Generic local tools, a frozen synthetic source catalog, disposable files and a local code checker are available. A source marked online by the fixture adapter is a simulation. No synthetic web address is evidence about the real public internet. Search failure supports a qualified response, not a fact about a domain's availability. Project files and saved behavior are checked against the actual outputs. Code verification runs the resulting standalone function on hidden inputs. A passing hidden check gives no credit for an invented claim about a previous revision.

The raw agent grader checks required evidence, expected answer, format, timing, intended artifact, verification and observed file scope. Saved file hashes are compared at turn boundaries. These hashes cannot exclude an unrecorded transient edit that was undone inside a turn. A single-turn end event or recovered stored completion is required, except when a question is the intended outcome. An extra control checks whether offered options include known unavailable labels. The post-run review examines all cases, retains machine disagreements and distinguishes a wrong action, a wrong explanation, an exact-contract miss and a failed handoff. The review gives the required work credit when a correct saved artifact has an inaccurate optional explanation. The report separately charges such claims.

**Timing.** Wall time is measured from local submission to completion, an operator decision point or cancellation. Include failed attempts and all turns, including model and tool latency. Exclude launching the app or server process, generating fixtures, the human's answer and offline grading. Jobs per minute equals 60 times delivered cases divided by their entire attempted workload's seconds. First visible text may be progress rather than the answer. Model generation and prompt counts come from engine receipts, including auxiliary work and generated reasoning tokens when present. Repeated prompt tokens are counted across requests and cached counts shown separately. A token count is not a measure of intelligence.

### Tier 3 and longitudinal work

The unseen reserve was kept closed. Its container hash is checked without listing its contents. No reserve examples are included in this package. The optional reader calibration *(separate artifact)* uses historical research attempts, with blinded side order, an exposure question and a separate cost reveal. The 32 pairs and three consistency repeats are not 35 new families. They have no rating until a person provides one. This is separate from the proposed opt-in daily-use stream.

## Decisions after a candidate run

Report all matched wins and losses, both members of each pair, adverse file effects, unnecessary questions, operator permissions, latency and domain regressions. Use the predeclared three-per-32 or 15% time-saving criterion as an engineering screen. A five-percent time allowance is used for the higher-delivery branch in the candidate comparison script. Also check semantic quality, scope and broader retention. Descriptive paired uncertainty resamples whole observed families. Do not use the same fixed tasks to certify a release after optimizing against them. A qualifying change still needs fresh confirmation and a matched ordinary-adaptive run. No global promotion path is built into the runner.

Uses RustingStrata by Vasyl Trefilov. Copyright (c) 2026 Vasyl Trefilov. This run reuses the previous [isolated placement observer](../Qwen4-expert-stability/study-build.json) adding device intervention controls, cache restoration and telemetry. Its [license](LICENSE.md) accompanies the kit.
