# C1.1 · Consistent Studio capabilities and tool discovery

December 21, 2026 · Local Windows Studio · RTX 4060 8 GB · SC117 UD-IQ4_XS · High

[Recorded comparisons](studio-engine-kit/availability/counts.json) · [Offline checker](studio-engine-kit/availability/verify.py) · [Interactive actions](studio-actions.md) · [Computer use](studio-computer-use.md)

## What failed

An ordinary standalone chess request produced a text board. The assistant had the correct game declaration but the session had no registered interactive provider. Repeated tool discovery then consumed most of the wait. Previous successful board trials had used a project chat.

The baseline was reproduced with the installed bundle and a stand-in model. The first standalone request contained 34 direct operations while the project contained 35. Their only difference was the bundled interactive view. Standalone chats are created before their private folder is bound. An early runtime exclusion continued to suppress the provider after the folder was ready.

The current implementation allows the bundled provider through the private Studio Conversations runtime for eligible local chats. It keeps the provisional activation boundary. Existing folder binding triggers discovery and the existing session-backed state service persists moves. An explicit setting, trust restriction or unsupported client still takes precedence. A chat has no implicit entitlement to another project's files.

## Evidence

In a disposable installation the two chat types matched on all 35 directly declared operation schemas, 29 additional discoverable names and the initial skill catalog. The same tests with the feature deliberately off exposed 34 direct operations and omitted its instructions. A shared tool name alone cannot identify the built-in provider.

| RTX 4060 replay | Outcome | View calls | Discovery calls | Recorded turn duration |
|---|---|---:|---:|---:|
| Standalone | Interactive chess as White | 1 | 0 | 56.764 s |
| Projects | Interactive chess as White | 1 | 0 | 38.766 s |
| Standalone, view deliberately disabled | Text board with the user to move | 0 | 0 | 26.223 s |

The same short request was used in fresh test profiles. Each enabled run generated 194 recorded assistant tokens. The disabled run generated 273. Durations include the initial cold assistant work. File caching and order differed. Each row is a single example, so the table cannot establish a speed ranking of chat types.

Both interactive boards accepted e4. Qwen responded e5 in 2.623 and 2.348 seconds as measured from after the click through the visible saved update. Both reloaded correctly. A separate full service restart restored the standalone position and the next turn produced Nf3 Nc6 in 8.889 seconds including loading. The first restart attempt found the previous process still leaving and did not start a second engine. It was repeated after complete shutdown. Reopening the previously disabled chat with the setting restored and asking again produced one direct board call.

## Tool use and stopping

Studio uses the actual local request's direct declarations for its capability guidance. Direct functions use their exact names. The registry still controls access. Discovery can resolve the historical short board name to the bundled provider without treating a conflicting manual provider as that feature. A failed lookup is distinct from an unsuccessful web search.

The local request policy pauses tool discovery after two batches without new schemas, three broad discovery rounds without a new successful exact lookup, or repeated missing-target refusals. It preserves ordinary operations. Four distinct exact lookups remained available in the controlled replay. A new user instruction or actual work allows discovery again. A separate host guard stops a persistent run before a seventh consecutive unresolved lookup. The guard restored discovery on the next message. A simulated noncompliant provider hit this interrupt. The actual disabled-model replay needed no such intervention. The rule does not change the user's global per-turn limit. It is a development choice to review on longer research tasks, especially when several broad searches would have been legitimate.

## Limits and next steps

These results cover session startup, tool eligibility, the local interactive board, and a small set of discovery paths. They do not exercise all 64 operations end to end. The mobile-size screenshot was taken in a browser test. Physical-device validation, other providers, deliberate access restrictions, work that needs a real repository, and cross-device conflicts are separate questions.

For Phase C2, feed the model an inventory based on the current target instead of the machine-wide list of things installed. Test the case where an operation moves, is absent or is available under a different capability. Require a receipt and a postcondition. Include a control where another observation is warranted. Keep the model-weight track separate. There was no training, hosted inference, rental or driver change.

To check the exported comparison, run `python -I -B -S outputs/studio-engine-kit/availability/verify.py` from a research checkout. It verifies the recorded data, without loading Studio or a model.

Uses RustingStrata by Vasyl Trefilov.
