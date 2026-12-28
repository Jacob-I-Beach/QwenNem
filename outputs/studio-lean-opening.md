# What Studio reads before a reply

December 28, 2026 · RTX 4060 8 GB · Studio Windows Local

[Explore both prompts and all action choices](studio-engine-kit/lean-opening/index.html) · [Verification guide](studio-engine-kit/lean-opening/README.md) · [Previous switching study](studio-inkling.md)

**The largest part of the opening prompt was the description of direct tools.** Eleven reviewed declarations can be shortened while preserving their argument schemas. The existing name-based skill list saves another 1,226–1,348 tokens. A separate Inkling cache preserved an exact prefix during a trip to Qwen and back. Together the changes reduced the time for three correct chat replies from 273.19 to 177.80 seconds on one paired run. The same two model checkpoints are used throughout.

## Where the space went

These are exact local tokenizer results for synthetic standalone openings. Replacing groups in order assigns shared framing to the group removed at that step. The request includes a short user message. Other chats may have different skills, linked tools, workspace guidance and history.

| Component | Qwen before | Qwen after | Inkling before | Inkling after |
|---|---:|---:|---:|---:|
| Direct tool declarations | 10,084 | 7,115 | 12,265 | 8,875 |
| Skill listing | 1,549 | 323 | 1,710 | 362 |
| Core instructions | 2,274 | 2,274 | 2,459 | 2,459 |
| Studio guidance | 1,280 | 1,280 | 1,365 | 1,365 |
| Deferred index, scope and remaining framing | 859 | 859 | 871 | 871 |
| **All positions** | **16,046** | **11,851** | **18,670** | **13,932** |

| Same opening with only the named change | Original | Tool text | Skill list | Both | Saved |
|---|---:|---:|---:|---:|---:|
| Qwen, standalone | 16,046 | 13,077 | 14,820 | 11,851 | 26.1% |
| Qwen, Project | 16,009 | 13,040 | 14,783 | 11,814 | 26.2% |
| Inkling, standalone | 18,670 | 15,280 | 17,322 | 13,932 | 25.4% |
| Inkling, Project | 18,759 | 15,369 | 17,411 | 14,021 | 25.3% |

The [component measurements](studio-engine-kit/lean-opening/parts.json) hold each opening fixed while changing the two fields. The actual Studio launches below include normal changes in environment text, output history and discovery guidance. The counter and all eight original and integrated request receipts agree, including a multi-turn Qwen request where the initial counter omitted 315 positions because it used the wrong history-preservation setting.

## How tool discovery changed

The daily Windows launch required the standard context profile, so the earlier experiments stayed off. That older screen had mixed results and the original switch was Qwen-specific. The new Local path uses the existing exact declaration fingerprints for both verified local aliases. A changed definition keeps its original description. Only descriptions are compressed. All 38 direct tools and their argument structures, declaration order and all 13 skill names survived in the controlled openings. Skill metadata remains available on request. The full interactive-view editing contract is retained.

When a tool name alone matches, Studio uses the exact lookup path. A broad search can return one strong hit or three competitive schemas with a short list of additional candidates. Names alone give no invocation permission. The assistant can request a specific schema or explicitly ask for more results. Existing registry filtering and execution checks still apply.

The first probe found that parallel keyword and exact searches could count as progress in only one order. The new behavior counts evidence by completed response, preserves legitimate sibling operations and stops a seventh unresolved response. The explicit call limit still fires immediately. Plan guidance avoids browser, computer and editing advice. Unknown definitions, unsupported endpoints, forced calls and ordinary cloud controls were tested separately.

## Actual model changes in a continuing chat

A packaged service in a separate profile accepted a synthetic order, switched to Qwen for recall, and returned to Inkling to revise it. The journal and engine records confirmed all six intended models and answers. Both runs used High. The lab used a separate loopback address and disabled the phone relay. Its request recorder was excluded from installation.

| User-visible task | Before | After | Prompt positions before → after | Read time before → after |
|---|---:|---:|---:|---:|
| Start on Inkling | 106.81 s | 87.81 s | 18,682 → 13,956 | 67.32 → 47.85 s |
| Switch to Qwen and recall | 49.04 s | 39.54 s | 16,436 → 12,223 | 32.29 → 23.42 s |
| Return to Inkling and revise | 117.34 s | 50.45 s | 19,181 → 14,401 | 79.00 → 15.40 s |

The return reused **12,288 of 14,401 positions**, leaving 2,113 to process. The end-to-end return took 57.0% less time. About 30 seconds were outside the measured read and decode phases, including application and model loading. Snappier switching remains worthwhile. This comparison includes multiple changes and a single order. Build activity overlapped portions of the tests, and generated lengths were different. It cannot isolate the speedup due solely to caching or predict arbitrary task performance.

## What can survive a switch

The Windows broker holds one temporary file for verified original Inkling. It is created only with the pinned optional engine and sufficient disk space. Only a block-aligned text prefix in tool and leading system messages is eligible. This includes potentially sensitive local instructions. The cache is local, scoped to the open app and removed on final close. It has a 448 MiB payload ceiling and used about 293 MiB for the 12,288-position chat checkpoint. Image requests and user-message content are excluded from this additional snapshot. Ordinary conversation history and each model's existing caches remain separate.

The standard GPU rollback assumes full-attention state is still resident. The added reader captures those rows as well as the sliding windows and convolution histories. Exact tokens, shape, size and a corruption check must agree before restoring state. It does not assume two models have compatible internal representations. A missing or mismatched companion falls back to the original loader.

In [seven process-isolated checks](studio-engine-kit/lean-opening/cache.json), all markers were correct. A 4,096-position return cut a small measured prefill from 27.16 to 6.66 seconds. The first revision changed the token at zero-based position 4,364, after the saved prefix. It correctly reused the prefix and read the revision. A second experiment changed position 77 as well, forcing a full read. Changing a saved byte also forced a full read. The diagnostic records keep the original mistaken expectation for the first revision. This is an integrity check against accidental corruption. No hostile-user security guarantee is implied.

Uses RustingStrata by Vasyl Trefilov.

## First decisions against the old declarations

The [action screen](studio-engine-kit/lean-opening/actions.json) kept the captured setup and tools fixed, changing only the eleven descriptions and skill listing. It used 12 fresh synthetic requests per model and condition. The menu included all 38 direct functions. Both variants of the same model used the same execution path and a 64K allocation. Qwen ran the full menu first and Inkling ran the compact menu first. The requests used deterministic decoding, effort set to Off and a 512-token limit. Each stopped at the first answer or tool proposal. There was no live web request, access to prior conversations, or execution of a proposed operation in this screen.

| Model and condition | Strict choices | Accept file location first | Uncached positions | Time reading | Generated tokens | Elapsed |
|---|---:|---:|---:|---:|---:|---:|
| Qwen full | 11/12 | 12/12 | 42,309 | 54.16 s | 287 | 62.49 s |
| Qwen short | 11/12 | 12/12 | 24,628 | 30.64 s | 346 | 39.71 s |
| Inkling full | 12/12 | 12/12 | 66,239 | 297.00 s | 1,186 | 358.08 s |
| Inkling short | 12/12 | 12/12 | 31,911 | 131.47 s | 1,217 | 200.93 s |

Both Qwen conditions used an exact filename search before the requested document read. The literal grader wanted a direct read. With only a filename supplied, searching for the file is also reasonable. Direct arithmetic, a forecast lookup, using a supplied forecast, a named skill, schema discovery, one supplied source versus source search, an environment check and a private recall proposal were among the tested decisions. A function name alone was insufficient where the question required a specific argument.

Both compact runs generated **more** output tokens. Reduced input processing explains the observed gain better than shortening answers. This measures the input policy, with the same cache machinery within each model. The full and compact prompts did not have identical starting cache conditions. The Qwen comparison used fixed placement and no drafting. Inkling used its normal pool with the new prefix mechanism active in both conditions. Startup is excluded in this table. Executable checks and fixture tests separately cover the discovery logic that follows a search.

The earlier agent trials found that a global stopping instruction could hurt hard questions. This rollout introduces no general reasoning limit and keeps the heavy tools callable. Two application uncertainties deserve more testing. First, replacing skill summaries with names could affect implicit skill selection on unfamiliar work. Second, repeated read-only successes do not verify correct state changes. Next compare fresh multi-file tasks that require tool discovery followed by real work and one where a private decision is still missing. Include interruption and phone handoff. Check 64K pressure independently. Do not infer gains in general intelligence, model weights or flagship parity from these timings.

## Final application and scope checks

The initial candidate still returned an unverified status on the optional engine. The Windows metadata reader and chat schema both needed to accept the pinned companion. A subsequent real Project test on the final package invoked studio_environment, returned the correct model family and 65,536 positions, then invoked read_file and returned 82 instead of the superseded 66. The last request's 64K panel correctly displayed 15,050 reused and 25 new. The Project test and the three-turn loop are separate. Reopening a new conversation still offered Qwen at High.

The final focused suites passed 206 core, 48 CLI, 54 web and 90 Windows checks. Isolated adversarial discovery probes exercised direct names with a disabled bridge, ambiguous and repeated results, parallel order, an unreviewed bridge target, retries, hard call budgets and actions available in the current mode. No tests accessed the user's existing conversations. The local integration runs used disposable synthetic sessions. The existing model files were checked against their saved digests. No training or paid inference was used. Physical phone behavior, switching under memory pressure and long document quality remain open checks. [Final records](studio-engine-kit/lean-opening/application.json)

The final build is installed locally. The Windows application reopened with its settings digest unchanged and the model engine idle. The previous package is retained for rollback. The optional companion ships with the Windows installation. Other installations without that verified companion can still load the original Inkling engine without the return cache. The public materials are a synthetic research record. The Windows binaries, model weights, private app source and conversation journals are excluded.
