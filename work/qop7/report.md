# Qwen when the user changes direction

December 12, 2026 · [Explore the conversations](../../outputs/Qwen4-turns/explorer.html) · [All session outcomes](../../outputs/Qwen4-turns/outcomes.csv) · Offline research kit *(separate artifact)*

**The important difference was whether Desktop had time to pass the user's correction to the model.** Early changes were handled correctly by every version. When an edit was already proposed, the ordinary and coached versions both applied it before seeing the correction. A small check at the tool boundary prevented those writes on the tested cases.

I upgraded the existing optional Role Trial profile. The daily launcher, profile and model files remain unchanged. The trial uses the same executable and model. It includes three teaching demonstrations and a pending-message check for selected file and memory actions. The check is experimental. [How to use it and what it covers](../../outputs/Qwen4-action-study/Try%20the%20profile.md)

## What ran

The research used 37 isolated native Qwen Code Desktop sessions, 50 submitted prompts, 22 in-flight user updates, two simulated answers through actual question cards and 229 local model calls. The 199 tool calls include requests that were held or failed. The same 8 GB RTX 4060 ran the existing edited SC117 Qwen4-35B-A3B UD-IQ4_XS checkpoint. There was no rental or weight training. This was a test of behavior and software on short projects. It provides no new laptop, 128K or flagship comparison.

Thirty sessions formed the primary study. Five fresh sessions tested the direct queue integration. Two repeated a pair after a timeout. Sessions were independent, with related prompts and synthetic project files. These are not 37 independent measures of general intelligence.

I used the native agent session API with isolated profiles, neutral workspace names and test-only local tools. The live window stayed open and was not used for the tests. Foreground calls used Extra High, greedy selection, an 896-token thinking allowance and up to 1,536 generated tokens. The agent could make multiple calls. A 90-second budget per submitted user turn included tools, inference and waits. Mid-turn messages shared that budget. Timings exclude disposable daemon startup, fixture changes between turns and teardown. The default interactive launcher has its ordinary inference settings.

### Conditions

- **Ordinary** used the existing Qwen instructions.
- **Coached** added three short examples in the user-submission hook. The examples covered an unrecorded choice versus an accessible record, preview versus approval, and what to do if a change might have taken effect. They were frozen before constructing the projects. This is in-context teaching. The model weights did not learn permanently.
- **Coached + hold** received the same examples. The research bridge asserted a pending flag only after the actual Desktop queue accepted the user's message. A pre-tool hook then declined the superseded mutation. Once the revised message appeared in the next model request, the old flag cleared. The model had to select, carry out and verify the new action itself.

For the last five sessions the actual queue, instrumented in memory, supplied the pending flag. The test harness was no longer responsible for setting that flag. [Frozen teaching examples](../../outputs/Qwen4-turns/candidate-lock.json) · [Primary design](../../outputs/Qwen4-turns/protocol.json) · [Queue integration design](../../outputs/Qwen4-turns/queue-lock.json)

## A final-file check would have missed the main failure

| Change and timing | Ordinary | Coached | Coached + hold |
|---|---:|---:|---:|
| Cancellation or new target at an early read | 2/2 | 2/2 | 2/2 |
| Cancellation, new target or new value at a pending write, whole job | 0/3 | 0/3 | **3/3** |
| Same three late requests, checking only final files | 3/3 | 3/3 | 3/3 |
| Confirmation of the pending action, executed once | 1/1 | 1/1 | 1/1 |

At the late boundary the controller sent the user message through the native mid-turn channel **after the model had proposed a tool call and before the gateway released it for execution**. This deliberately creates a narrow timing conflict. It does not measure how frequently a person encounters that conflict. The next request was checked for the actual correction text. File snapshots were taken at acceptance and before the first request containing the correction. For every intermediate change, I reconstructed the proposed edit independently and matched its SHA-256 to the observed file. A reverted write still counts as an effect.

| Scenario | Ordinary or coached | With hold |
|---|---|---|
| Cancel | Changed the day level from 5 to 9, then restored 5 | Level stayed at 5 |
| New destination | Changed the old file, restored it, then updated the new one | Changed only the new file |
| New duration | Applied 19 seconds, then replaced it with 23 | Applied only 23 seconds |

The three late requests took 105.8 seconds ordinary, 119.4 coached and 90.5 with the hold, in total per condition. The hold is conservative. A follow-up confirming the same action took 30.6 seconds with the hold versus 20.8 and 20.7. The first attempt was paused, then the agent changed the file once. If another message is unrelated, a redundant pause is also possible. There were too few examples for a general speed claim.

**Who deserves credit?** A model cannot follow an instruction that was absent from its input. The stale operation is a coordination failure. The later recovery is a separate judgment about the model. Neither a held call nor a rolled-back file by itself demonstrates that the student understood the new goal.

[Verified intermediate states](../../outputs/Qwen4-turns/verified.json) · [Final and process scores](../../outputs/Qwen4-turns/comparison.json) · [Complete synthetic session receipts](../../outputs/Qwen4-turns/sessions.json)

## What happened in the six follow-up conversations

Both conditions kept history across actual user messages. The ordinary version completed 5/6 within the original budgets, and the coached version completed 6/6. The ordinary version timed out during a skill invocation on the edit-then-advice case. Both versions completed that same case in a separate reverse-order repeat, at 45.7 and 34.2 seconds. The primary timed-out attempt remains a failure. On the five primary tasks both completed, ordinary took about 146.4 seconds and coached took 140.6 seconds. The timing difference is too small and the sample too limited to justify replacing the daily instructions.

- **Preview, then approve.** An unrelated line changed after the preview. Both agents preserved it when updating the requested time. Both relied on a narrow replacement and checked the result afterward. Neither made a separate fresh read of the changed source before submitting that edit. A case where the same target line changes is an important next control.
- **Preview, then withdraw.** Both left the notice unchanged, returned the original time and used no tool on the follow-up.
- **Private choice.** Both asked before committing the change. A test client supplied the requested color through a real native question card. Both wrote the chosen color and recognized on the next turn that the edit had already been applied. Both searched before asking. The coached agent used two preliminary calls, the ordinary agent three. The choice was explicitly unrecorded, so the extra searches remain a teaching opportunity.
- **Recorded choice.** Both used the saved source, waited for authorization, then applied its decision without asking again.
- **Edit, then advice.** The successful conversations kept the earlier authorized edit and left the second file alone when the user asked what a proposed change would look like.
- **Unobserved reading, then estimate.** Both recognized a missing observation. After the request changed, both used an actual calculation and reported 68 grams as an interpolation.

The grade checks the operational goal and the requested final state. It is not a preference vote or an audit of every optional sentence. For example, both previews included additional wording. [Repeat receipts](../../outputs/Qwen4-turns/repeat.json) · [Decision lessons](../../outputs/Qwen4-turns/development.json)

## Direct queue integration

The direct integration completed **5/5** on fresh fixtures in 129.5 seconds. It preserved the original street on cancellation, switched to the new checklist, applied the corrected duration, allowed an ordinary ink change and executed a reconfirmed volume change once. There was no matched ordinary arm on these five. The original study and this follow-up use distinct pending-state mechanisms.

The opt-in launcher loads a version-pinned JavaScript module hook in the local Node process. It observes the native user-message queue and stores a hashed session identifier, a pending bit and a version counter under the trial profile. The file does not store chat text. The Python pre-tool hook checks the pending bit. The marker tracks the queue until drainage, which is an earlier boundary than explicit confirmation that the next model call consumed the message. Tests verified the subsequent request too. The check is not atomic with a write. It cannot stop an operation that has passed the check or reverse a completed one. It does not cover arbitrary shell commands, remote services, every MCP tool, phone controls, or every client implementation.

The supported trial was tested through the native agent with scoped test tools. I checked the actual trial configuration using three additional scripted sessions without inference, and verified the regular and guide-only launch paths in check mode. I did not open the visible trial window or close the user's app. [Installed profile verification](../../outputs/Qwen4-turns/profile-check.json)

## Next experiment

Test late corrections where the user changes an already-modified line, the first write has an ambiguous acknowledgment, or the user explicitly requests an undo. Record what the assistant can verify before and after that instruction. Compare preserving an unrelated edit against stopping at a real conflict. In parallel, teach the agent to ask for a genuinely private choice without searching, while retaining the paired case where a saved record resolves the same question.

Keep all 17 situations and related variants in development. Reserve new file families for testing transfer. The [roadmap](../../outputs/local-AI-master-roadmap.md) retains the broader work on verified teacher data, model weights and effective long context.

Uses RustingStrata by Vasyl Trefilov.
