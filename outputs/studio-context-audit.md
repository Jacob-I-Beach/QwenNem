# Studio opening context on 8 GB

December 19, 2026 · Windows · RTX 4060 · local 35B model · High reasoning

**Keep the existing default.** The compact trial removed 4,394 input tokens while retaining 35 direct tools. It reduced median time to a first response or proposed action in the replay. It also produced an invalid interactive view and had a slower verified file edit in the live comparison. The experiment changed the application. The weights, reasoning setting and context limit stayed fixed.

## What filled the request

A new project chat asking for a multiplication result used 14,832 input tokens. The engine’s reported prompt length agreed with the local token counter. The question itself used 16. A parallel capture outside a project used 14,258 and lacked the direct generated-view tool. That difference includes workspace and registry state.

The breakdown is a series of removals from the captured synthetic request. Boundary tokens and shared framing are attributed to the group removed at each step.

| Input group | Tokens |
|---|---:|
| File and terminal declarations | 2,859 |
| Local service declarations | 2,185 |
| Question and waiting tools | 1,360 |
| Plan and goal tools | 1,046 |
| Visuals and artifacts | 940 |
| Skill and tool discovery | 930 |
| Base system instructions | 2,235 |
| Studio guide, route and language | 902 |
| Skill listing | 1,549 |
| Discovery reminders | 503 |
| Environment, permissions and scope | 285 |
| Request and remaining framing | 38 |

**Cache boundary.** The original reused 12,470 tokens in its warm replays. Shortening tool text reduces the cached prefix. Listing skills by name reduces material that the engine rereads even with that prefix present. The median amount of new input fell from 2,340 to 1,114 tokens under the final combined treatment. Median warm prefill fell from 5.20 to 2.90 seconds. These observations concern fresh chat openings on this engine. Continuing one chat can reuse a different amount.

## Matched first decisions

Each row reuses 24 synthetic scenarios. The score checks the main answer or the first proposed action. Examples include a deadline, a revised count, a conditional calculation, an explicit pause, a private choice, a recorded preference, source selection, file operations and two different visual requests. Extra explanation and completion of tool work are separate outcomes. The trial used the existing High request format with output limits of 1,024 tokens or 1,536 for the two visuals. No item reached its limit.

| Variant | Reference input | Direct tools | Main checks | Median first response | Total |
|---|---:|---:|---:|---:|---:|
| Original | 14,832 | 35 | 22/24 | 8.11 s | 234.23 s |
| Skill names alone | 13,606 | 35 | 22/24 | 5.70 s | 175.68 s |
| Early short tool descriptions | 11,649 | 35 | 22/24 | 6.81 s | 215.96 s |
| Early combined | 10,423 | 35 | 21/24 | 5.14 s | 153.60 s |
| Skill names and selective deferral | 12,018 | 22 | 20/24 | 5.48 s | 286.21 s |
| Final combined | 10,438 | 35 | 21/24 | 5.46 s | 172.98 s |

All of the first 24 cases kept their original reminders across treatments. The early deferral capture had a different temporary path. Tool names remained discoverable. Two deferred attempts took 69.0 and 65.7 seconds during and immediately after a separate application startup. The cause of the slowdown is unconfirmed. Both remain in the totals. The original and final combined blocks started with their respective prefixes cached. Other blocks began cold. Runs were grouped by variant with two orders, without a fully randomized, repeated crossover. Cache state, sampling, generation length, device placement and competing work can all change results.

**Eight second-round questions** gave 7/8 for original, 6/8 for skill names, 8/8 for early combined and 7/8 for final combined. The two other arms were not tested on this set. These are development checks across 32 distinct questions, not 176 independent tasks. Some wording was chosen to probe earlier failures. A broader quality-preservation claim needs fresh families, repeat runs and real project completion.

## Conflicts found

- The general prompt requests an update before the first tool. The original skill declaration says to invoke a skill before replying. The compact version makes a relevant skill the first tool after any required progress update.
- A simple chart request ending in “no file” lost the inline rendering hint. Every trial keeps the original reminder in the 24-case replay. A separate Local fix now recognizes a negated output request while preserving explicit table-only, file-input and custom-visual instructions. The eight second-round questions and live projects used this repair.
- The distinction between skill lookup, deferred tool lookup and direct invocation matters. One replay searched for a widget name as if it were a tool. Another tried to use a deferred notebook tool without first retrieving its schema. A private choice led to unnecessary searches on several variants. The requests were proposals only.
- The final combined version called the intended interactive-view tool with ordinary browser JavaScript. All 93 proposals passed the declared argument shapes, but the bundled view checker rejected that card because its interpreter has no browser document object. This was counted as a failed first action. Asking for the relevant skill was credited as a valid first step, with final delivery still untested.
- The original and some short variants weakened exclusive deadlines on different phrasings. Correctly explaining the distinction after proposing the wrong sentence did not earn credit.

## Live Studio check

Two synthetic projects ran in separate temporary profiles with bounded file permissions. The inputs were synthetic. No external accounts were accessed. Timings below include the application and model after sending, excluding launch.

| Version | Reconcile files | Edit and verify | Chart | Identify selected view | Total |
|---|---:|---:|---:|---:|---:|
| Original | 29.6 s | 17.4 s | 10.1 s | 2.0 s | 59.1 s |
| Skill names alone | 22.1 s | 14.5 s | 6.7 s | 2.5 s | 45.8 s |
| Final combined | 28.4 s | 27.3 s | 7.3 s | 2.0 s | 65.0 s |

Every version used the signed acceptance M31, calculated 62 − (16 − 3) = 49, updated only the intended fields, read back the file, plotted the correct three counts and identified a switch to Table. Only combined kept the first answer to one line. Original and names-only described 42 versus 35 as increases of 42% and 46%. The correct increase is 20%. Combined accurately compared 42 to 21. Combined also made an extra verification call and speculated about a failed text check. An independent fixture reproduced the effect of CRLF versus LF. A new diagnostic reports a newline-normalized match separately while retaining exact substring and byte checks. The specific live mismatch remains unconfirmed.

The original and names-only runs began with 12,470 cached tokens each. The combined project began with zero cached tokens. With one run per version these timings cannot establish a winner.

**Next decision.** Compare a compact skill index with short capability cues against names alone. Retain explicit view API constraints and distinguish private choices from stored facts. Test numerical claims in the final text separately from the structured data, including tasks where the correct move is to avoid a percentage. Repeat with matched cache conditions and grade finished projects before changing defaults. [Studio context](studio-status.md) · [Research program](local-AI-master-roadmap.md)
