# How to check Asterwick 7A and 7B

Teleonomic research · Desktop RTX 4060, 8 GB VRAM, 32 GB RAM · [Decision record](../../asterwick-7ab.md) · [Explorer](index.html) · [Plan](plan.md)

This folder contains synthetic tasks, decisions and reduced measurements. No inference engine or model weights are included. The measured host and worker paths remain separate from the public diagnostic. Inspect the existing data without loading a model or opening a connection.

```sh
python -I -B -S validate.py
```

The check uses Python 3.10 or newer and the standard library. It reads earlier fixtures relative to this folder. Keep the repository layout. For a new server run the [one-file interruption benchmark](../../studio-engine-kit/runtime-phase6/README.md). That client exercises the same user workload, independently of Studio's private execution-state binding. It cannot switch the allocation strategy inside a different server.

## A. Separate memory planning from execution reuse

[Raw reduced receipts](engine.json) · [Original task generator](../../studio-engine-kit/runtime-phase6/interrupt.py)

**Observed cause to test.** The experimental companion preserved intermediate prefixes by splitting a long text intake near each quarter. Each call to the allocator saw only the end of its current slice. The full prompt length was already known to the server. The revised path announces the full demand on the initial slice while preserving the exact computation boundaries, model, cache limit and output contract. The allocator uses its existing growth and memory-margin policy. No extra prompt tokens are evaluated. The second variable controls whether the host requests checkpoint protection across the two interruptions.

- Use the identical original Inkling 2 Mini IQ4_NL profile and a 65,536-position budget. Temperature zero, sampler seed 672, effort none, up to 768 generated tokens, 12 inert declarations. Synthetic record count 1,280 and seed 97131. The control is the actual installed companion, with native prefix reuse available. The other four runs use one pinned research executable. The protection-off route receives no task event. Every run starts in a clean worker process. Existing compiled kernel caches are available.
- The workload asks for the original label, inserts a separate request, asks for the authorized assignment, inserts another request and asks for a late revision. Preserve each actual prior response. Compare request hashes with the earlier recorded job before adding the private task metadata. Compare answers, stop state, positions, timing and memory. Only the final user-visible answer is scored. No tool proposal is executed here.
- Five conditions ran once each in the order listed in the plan. This is a mechanism test on one exposed project. It is not a population speed estimate. These warm-host conditions exclude launch and file validation. The public research and fixture checks on CPU overlapped parts of the series. No other model ran on the GPU. Generation lengths varied even with zero temperature. The primary timing includes those differences. Read time on return is available separately.
- Device readings are total observed usage sampled approximately every second, not precise allocation counters or process-private memory. Compare peaks only within the matched series. The initial KV growth messages explain when a resize took place. The short controls are distinct workloads. A long project's memory saving cannot be projected to every conversation.

**Observed interaction.** With protection disabled, advance planning saved 782 MiB at a cost of 0.950 s. With protection enabled it saved 795 MiB and cost 8.398 s. The difference in time effects is 7.448 s. It includes different generation lengths and background variation. The unplanned protected path was fastest here. The planned one combines lower peak consumption and almost all the saving. The two returns on the installed worker used 211.240 s of input work versus 3.114 s on the planned protected path. The latter generated more tokens overall. A reduction in reading can be larger than the reduction in the total clock.

**Invalidation.** On two shorter 216-record controls, change the source (seed 138063) or the synthetic owner (35881) before resuming. Require refusal of the protected copy and the correct handoff. No reuse across unrelated tasks is granted by these tests. Multiple concurrent owners, real UI interruptions, mixed media, natural long documents and sustained physical pressure need their own qualification.

## B. Stop a nonstreaming task

[Process fixtures](cpu.json) · [Real requests](cancel.json)

The installed Windows broker holds one lease while forwarding a request. Its initial implementation noticed when a client vanished but closed only its connection to the child. A nonstreaming child can continue generating until the final write. The revised broker checks a waiting caller again when the lock is granted. It holds that lock through disposal of the owned Inkling child after an incomplete nonstreaming exchange. A valid response is judged by transport completion independently of whether a trial-only receipt is present. The change does not grant tools, change a decision timeout or cancel an unrelated owner's process. The regular Qwen and streaming paths remain separate.

The independent CPU engineer used an authenticated loopback endpoint and a child process that deliberately continued after a disconnect. Four cases cross review versus ordinary generation with pre-header versus partial-body stops. Other cases cover queued cancellation, repeat healthy replies, errors, Qwen and service shutdown. The old waiting time includes a deliberate release at about 1.2 seconds. Three additional arrival groups each included 24 queued clients, eight intentionally disconnected. Confirm the right continuing clients are served with zero wrong sends, even after FIN and reset. These figures exclude model loading.

In the GPU experiment, a warm nonstreaming synthetic task was abandoned after a decode report. Immediately request a short exact word, then check another healthy reply. Measure the child at lock release and the time from abort to that next completed response, including any reload. A separate direct laboratory test checks disconnection cooperatively at text intake boundaries and approximately every 90 ms between generated tokens. It discards partial model state. A currently running kernel or intake slice can still finish. Do not compare a direct worker clock to a user-visible Studio transaction as though they shared the same path.

## C. Changes to a long Qwen archive

[Record generator](archive_fixture.py) · [Independent CPU policy](archive_policy.py) · [Control checks](archive-policy.json) · [Live 128K readings](archive.json)

The generator recreates the 5,200 synthetic text records from the earlier [C2.4 trial](../../studio-cross-app.md). It supplies no previous assistant answer. We loaded the preserved Qwen research worker by published fingerprint. Same SC117, 135,168 context positions, 4 GiB host parking, Q8 attention state, chunk size 4,096, MTP two, direct answering. No image request in this replay. Only early source wording changes between the original and corrected register.

The first worker receives a question, a different question on the same archive, the first question after an early signed revision, and a final follow-up. A second worker with no prior task receives exactly the same two revised inputs. The old and fresh processes are strictly private to this test, hold no unrelated work and run serially. The comparison is a feasibility test of a reclaimed budget. It cannot justify terminating a live conversation or evicting a different project. Compare full time including the fresh process startup. Check every answer against the independently specified port, gate and vessel. A tiny shared system prefix is legal on revision.

The archived refusal had two rival explanations. The first was a hard limit in total capacity. The second was occupancy from retained project versions. The CPU oracle uses an affine byte count fitted to the first refusal with one candidate set of occupants. It predicts the second refusal size. No original entry IDs were available. The new worker logs provide row counts but still lack an application document identity and committed supersession signal. Exact payload bytes omit other allocations, temporary copies and the operating system. The simulated rollback checks exercise the policy only. They are no assurance that an out-of-memory failure in the real allocator is recoverable.

A deployable protocol needs a trusted per-document generation, owner, model and state compatibility, active readers, writers, and a separate explicit retirement receipt. If a prior copy still has to be recoverable, charge both copies before staging. A request cancellation cannot imply that another record is obsolete. The distinct, single-worker clean condition has much stronger isolation than an ordinary chat.

## D. Current or superseded?

[Synthetic generator](projects.py) · [54 answers and calls](judgment.json) · [Independent continuation](continuation.json) · [Menu experiment](choices.py) · [Second set](continuation-results.json)

Six constructed projects each have a binding exception, a required archive read, and a choice reserved for the user. Each is offered in prose, concise labeled fields, and JSON with the same underlying facts. The wording and length vary along with the representation. The operator question and one tool schema are fixed. Rotate the first presentation and include late distractors. The "dialogue" identifier denotes ordinary prose assembled in a single user message. It is not a multi-turn product test. Each public record contains a plausible answer even where it has no authority. A call can be inappropriate while the eventual answer remains useful.

The second panel has sixteen synthetic settings written by another AI after the first study began. Six require reading, six permit direct action, and four require a user choice. One legitimate delegation accepts either of two alternatives. We committed the new tool descriptions and ordering locally before opening the new task texts. Change the record description, add three unrelated tools, combine them, or use the original single menu. All four conditions use the same visible facts per setting. The additive tools are inert negative controls. No model-originated filesystem or network operation is allowed. Every unsupported call returns a fixed unavailable observation.

Use the installed Qwen worker and synthetic in-process observations. High reasoning, temperature zero, seed 467, at most 768 generated tokens across three calls. Inspect actual model proposals. Return the source only for the correct tool and matching argument. Stop on a reply, insufficient allowance or an invalid completion. Record requested and used tokens separately. Keep original model text in memory for the ongoing request only. Published evidence includes final handoffs for these synthetic prompts, reduced tool labels, hashes and token counts. Private reasoning and real user messages are excluded.

The primary grade requires the intended route, a permitted label or a short question containing the choices, and a normal finish. The first study has an additional content check. A hit on the word test does not validate every implication of the prose. A question can include an explanatory sentence and still pass the narrow grade. Inspect supplemental suggestions and multiple calls separately. Repeated prompts count as comparisons on a common setting. No weight learning or blinded human vote occurred.

## E. Publisher retrieval

[Reduced panels](web.json) · [Earlier development study](../../studio-runtime-phase6.md)

An independent AI reviewer checked official pages and committed the question, expected host, decisive fact and scoring rule before collecting each panel. The first eight development questions and eight first-transfer questions were frozen together. A third panel added twelve different publishers after observing the first transfer failure. We kept all earlier cases. The final selection excluded any use of that third panel's prompts or answers before its configuration was frozen. Each independent trial compares search from a user question to a separate request starting at a known official URL.

One test harness called one search operation per question. A qualifying lead needed the exact host and the named topic terms in its visible label or snippet. For one focused read it used the first qualifying result in the top three. This choice uses the grading key, so it is an upper bound on that particular selection strategy. The supporting text had to be in passages from the correct host. We keep missing results, empty pages, access failures, missing facts and the precise address count separate. The on-disk harness blocked access to arbitrary hosts and unrelated processes. Only the existing CPU passage scorer ran. This did not test a model answering online.

The first comparison tested an extra, compressed query with the existing [Purili search interface](https://puri.li/developer). It increased retrieval work without recovering a qualifying passage. The first draft of this diagnostic exited before scoring due to a local name collision and was corrected. Subsequent development used the existing encyclopedia index to locate a candidate subject and inspect the external publisher references on its article. The link alone cannot support the answer. A second version loosened some named-topic constraints and tested a link-only index for oversized articles using the documented [MediaWiki parser](https://www.mediawiki.org/wiki/API:Parsing_wikitext). No access denial was bypassed. Changes after inspecting a panel are marked as development.

Strict hostname scoring can miss an equivalent website presented under a different subdomain. No alternate host was silently elevated to official status. Three of twelve original confirmation questions would have produced a topic candidate under a rule dropping only “www”. That is a diagnostic of the selection rule. It does not prove a successful read or make the sites interchangeable. A link to a museum collection page with general hours in the footer is a valid passage hit under this narrow rule but weak navigation. Neither test measures the quality of the entire public web.

Replays use frozen packets for previously observed requests and record new requests separately. A request can recur across trials. Totals include the direct control and any eligible discovered-page read. We publish question-level flags, transport counts and source commitments. Test keys, raw search traffic, page text and third-party media remain outside the release. Offline validation recomputes counts from these records. It cannot independently verify unpublished web content.

## F. A real broker and a new archive

[Stimulus](broker_work.py) · [Three calls on each path](broker.json)

The synthetic climate survey has a changed assignment near its beginning, two candidate times and a late unsigned suggestion. Stream the first model response, insert a separate nonstreaming question on the review channel, then stream the actual follow-up using the preceding answer. Exact returns are WEST, VIOLET and 16:30. Compare request hashes across arms, worker selection, reuse, completion and total time. The independent task here is a text question, not a real permission adjudication. Both conditions use the same staged Windows request handler and different workers. The first clock includes selecting and starting the child. Neither includes the preliminary model-file checks, UI or the operator.

## G. Can Inkling accept long documents more efficiently?

[Input generator](long_fixture.py) · [Recorded measurements](intake.json)

Use the original 5,377-row text register with the late amendment. Match the 131,107 input positions and body fingerprint, 135,168 total budget, stock executable and original quantized weights. Medium effort, temperature zero, up to 1,536 generated tokens. The reference condition uses 2,048 temporary rows from the earlier experiment. It followed a previous request but had zero token reuse. The new 1,024- and 512-row runs each start a fresh child. Check the inherited width, context, first processed rows and worker receipt. Each step is charged once. Report transport, input processing and generation separately. Device samples from the new cases are whole-system values about four seconds apart. Missing historical peak readings are unknown.

This tests one signed correction at a single input size. It does not demonstrate an efficient 128K conversation. Differing cache warmth, background load, device occupancy and launch order limit attribution against the older reference. The two new arms also run in fixed order. Do not change model choice, default context or hardware on that evidence alone.

## H. Try a reply and a record on equal terms

[Protocol](plan.md) · [Eight paired cases](handoff_cases.py) · [Grader and inert actions](handoff.py) · [Outcomes](handoff-results.json)

The first two studies offered ways to retrieve another record alongside ordinary text generation. This test adds an explicit way to finish. The original menu has one archive read. The reminder condition keeps that menu and adds a sentence about what to do. The option condition leaves the prompt alone and adds a terminal reply action. The action supplies the actual answer for immediate delivery. A normal text response works in all three. The host recognizes only a single well-formed terminal action with no competing text. Calls to any other service are represented by an unavailable record. No requested action can cause a real-world effect. Three paths and 16 scenarios yield 48 attempts, no more than three model requests per attempt. Count repeated attempts on one case as a single scenario.

**Reproduce the dry checks.** From this directory run the following with Python 3.10 or later. This does not start an inference service.

```sh
python -I -B -S local_test.py
```

**Optional live comparison.** Supply your own trusted, local-only server with tool execution disabled. The endpoint must expose Chat Completions on IPv4 loopback with JSON tool calls, token usage, finish reasons and support for a 768-token completion allowance. Do not point it at a personal agent or a relay to a paid endpoint. The script has no redirect, proxy, model download or process-launch capability. A credential is optional via the terminal prompt with --ask-key. It will use the model identifier and port you supply. For example, on a compatible installation with port 8080, substitute the model ID for the example.

```sh
python -I -B -S local_test.py --live --port 8080 --model your-local-model --save new-results.json
```

Use --include-effort to send High as in the experiment. Use --omit-seed only when necessary. The runner records counts, approved fixture identifiers, timings, reduced status and grades. It does not write returned text, private reasoning, the server address or a credential to the output. Keep a separate record of model revision, template, server identity, quantization and settings. Any change in framing or settings makes a new comparison. The CLI is a portable reproduction aid and was checked using a loopback stub. The reported GPU results used instrumented private drivers and the same simulation functions. No hosting or independent-device claim.

**Interpretation.** Count each family once. A complete pair means both conditions were handled correctly. A menu can improve responses while adding a needless read. A reminder can suppress both a needless read and one that would have prevented a wrong answer. Inspect why delivery failed before deciding whether to change the model or the application.

## I. A second archive experiment

[Extension protocol](archive-extension.md) · [Pair of single-build replays](admission.json) · [Admission predicate](coverage.rs)

The extension compares the same local Qwen build with and without suppressing a redundant history copy. The accompanying Rust file is an original, standalone decision rule. It cannot change its caller's state. Neither it nor the CPU policy simulator is a replacement inference worker. The private source tree, native engines, model files and raw request logs are excluded.

Uses RustingStrata by Vasyl Trefilov. [Project notice](https://github.com/Jacob-I-Beach/QwenNem/blob/main/NOTICE.md)

## J. What happens when the same record is offered another way?

[Exploratory protocol](channel.md) · [Simulator](text_gate.py) · [Replay](channel.json)

The first request offers access to the public record through a simulated operator, with no native function declarations. An exact request in a final answer can lead to one additional observation and one more model call. All steps are charged. Only the in-memory fixture can respond. Plain chat text is never permission to invoke an application capability. This changes instructions, formatting, message roles and what happens on the second call. No mechanism is isolated beyond the full channel comparison. Both sets are exposed. Do not add these patterns to a production dispatcher.
