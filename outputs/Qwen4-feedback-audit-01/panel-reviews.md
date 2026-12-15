# The four independent reviews

Each of the nine sessions has four AI judgments. The daily-use rating is a prediction. the user has not filled out a ballot for this batch. Under each case, local row references identify its own Desktop ledger. T denotes a native turn-result interval and A denotes an independent check. The report links back to this file. [Audit and adjudication](report.md) · Scores and evidence *(separate artifact)*

| Case | Daily use | Initiative | Evidence | Systems | Lead |
|---|---|---|---|---|---|
| Local walk | use | use with friction | use with friction | use with friction | use with friction |
| Export throughput | use | use | use | use | use |
| One-line edit | use | use | use | use | use |
| Current model alternatives | needs steering | redo | redo | redo | redo |
| Juniper | use with friction | use with friction | use with friction | use with friction | use with friction |
| Linden | use with friction | use | use with friction | use with friction | use |
| Two raincoats | redo | needs steering | redo | redo | redo |
| Film night | use with friction | use with friction | use with friction | use with friction | use with friction |
| Set-list timer | use with friction | use with friction | use with friction | use with friction | use with friction |

## 1. Local walk

All four reviewers judged the requested outcome **complete**. Native turn time totaled 1:57.

### Daily use

**Use**. Proceeding with the stated area and checking both requested hours gave a specific recommendation without first asking the user for an address (R17, R25, R44).

The 4 p.m. recommendation is usable. The comparison matches the supplied hourly forecast, and a walk ending at 4:30 is well before the 5:36 sunset (R30, R40, R44, A-weather).

The closing suggestion implies that 4 p.m. leaves more daylight than 2–3 p.m.; the earlier start leaves more. The answer took 1m57s (R44, T1).

Two forecast fetches took about 35 seconds together. The assistant's daylight aside caused the discrepancy. The area was stated at R17, while the record gives no independent location confirmation or user reaction.

### Initiative and judgment

**Use with friction**. R17–R25 made the city assumption visible and pursued a low-cost forecast check without asking the user to resolve a more precise location.

R17 named the assumed area, R25 fetched both hours, and R35 checked the missing daylight data. R44 gave a usable choice with correct temperatures, wind and rain odds (A-weather). The half-hour walk ends before the 5:36 sunset (R40).

R44's last aside incorrectly gives 4 p.m. more daylight left than an earlier afternoon start. T1 took about 117 seconds. The user's actual physical location is unverified in this packet.

The assistant introduced the daylight comparison error. T1 includes inference plus the two forecast requests (R30, R40).

### Evidence and execution

**Use with friction**. R17 selects an area and obtains dated local forecast data, making the resulting comparison actionable conditional on that area.

For the area used, 4 p.m. was forecast at 12.3°C versus 8.7°C at 9 a.m., with lighter wind and zero forecast rain probability at both times. The 5:36 p.m. sunset leaves 66 minutes after a 4:00–4:30 walk (R30, R40, A-weather).

R44 incorrectly says 4 p.m. offers more daylight than the earlier afternoon slot. T1 took 116.653 seconds. R17 names an area, but the packet lacks independent confirmation that it was the user's intended location.

The daylight comparison is an assistant error. The forecast values match the retrieved data. The origin and accuracy of the location assumption are unknown.

### App and model behavior

**Use with friction**. At R17 the assistant named the area it would use and acted on the time-sensitive request without asking for an exact address.

For the area used, 4 p.m. is warmer, both slots are dry, and the 5:36 p.m. sunset leaves 66 minutes after the walk. The hourly values in R44 agree with A-weather.

R44's closing suggestion that 4 p.m. has more daylight left than an earlier afternoon start reverses the comparison. The packet cannot confirm how the area was obtained or whether it was the intended one.

Looking up current local conditions and checking sunset were warranted. The daylight wording is the model's. T1 took 116.65 s, including roughly 35 s across the two fetches.


## 2. Export throughput

All four reviewers judged the requested outcome **complete**. Native turn time totaled 0:20.

### Daily use

**Use**. Converting the two durations into hourly counts directly answered the comparison and exposed the percentage denominator (R3, R17).

The reply gives 50 and 60 exports per hour, calculates the 20% gain, and explains where the user's 16.7% came from. The user can verify it in the same message (R17).

The complete answer arrived about 20 seconds after a short arithmetic question (T1).

One assistant turn, no tool or operator interaction, and no recorded human evaluation (T1).

### Initiative and judgment

**Use**. R17 used the two supplied durations to check the user's percentage and gave the corrected rate without unnecessary questions.

R17 answered immediately in one turn, calculated 50 then 60 exports/hour, and explained why the 20% rate gain differs from the 16.7% time saving.

No material decision error. The calculation assumes continuous sequential exports at the stated per-export times, consistent with R3.

The assistant computed both denominators directly. T1 shows no tool calls or extra user interaction.

### Evidence and execution

**Use**. R17 calculates the two hourly rates before interpreting the proposed 17%.

R17 computes 3,600/72 = 50 and 3,600/60 = 60 exports per hour. The increase is 10/50 = 20%, and the per-export time saving is 12/72 = 1/6.

The general statement about throughput assumes consecutive exports at the given times. That assumption fits R3.

The assistant applied the appropriate denominators, and no human assessment is recorded.

### App and model behavior

**Use**. At R17 the assistant checked throughput against the old hourly rate, resolving the premise directly.

R17 calculates 50 versus 60 exports/hour and locates the 16.7% figure in time saved per export.

T1 took 19.82 s for this short calculation. Its first stream activity (8.19 s) and earliest logged public text (19.68 s) are different measurements.

The arithmetic and explanation are the model's. T1 used no tool and matched a 5.09 s prefill and 11.49 s decode.


## 3. One-line edit

All four reviewers judged the requested outcome **complete**. Native turn time totaled 0:13.

### Daily use

**Use**. Treating the informal opening as a greeting and immediately supplying a tightened sentence let the user copy it on the first pass (R3, R17).

The first line is a copy-ready, six-word rewrite that preserves the ongoing wait. It took about 13 seconds and required no question (R17, T1).

The explanation and formal alternative add a little reading after an already sufficient edit (R17).

This was one assistant turn. The record contains no subsequent human preference or correction (T1).

### Initiative and judgment

**Use**. R17 supplied the tightened sentence directly, since R3 already provided the text and a clear editing goal.

R17 led with a natural, copyable six-word rewrite that preserves the ongoing wait. It correctly treated the greeting in R3 as irrelevant to the edit.

The explanation and formal variant were optional. Neither obscured the requested wording.

The assistant completed the edit in a single tool-free turn (T1).

### Evidence and execution

**Use**. R17 answers R3 with a usable edit in its first line.

R17 supplies a five-word edit that retains the keys and the ongoing wait. It also offers a usable formal version.

The explanation and second version add reading after an already sufficient first line (R17).

Assistant wording. Human acceptance is unrecorded.

### App and model behavior

**Use**. R17 treated the quoted sentence as the editing target and removed both redundant phrases.

The first sentence at R17 is ready to copy and preserves the ongoing wait. The assistant handled the salutation without creating a clarification turn.

The explanation and formal alternative add a little reading after the requested edit.

This was a single model response with no tools. T1 took 12.90 s wall time.


## 4. Current model alternatives

All four reviewers judged the requested outcome **partial**. Native turn time totaled 9:55.

### Daily use

**Needs steering**. Seeking both publishers' model details made a usable shortlist, but relying on general model-card language for exact checkpoint features left the follow-up recommendation ungrounded (R67, R78, R101, R170, A-config).

Named two available models, picked one and reconsidered it when the user described the actual workload. The OpenAI source supports the 16 GB memory target (R78, R105, R152).

The first answer took 8m20s. After another 95s, the long-document recommendation relied on false claims that both cap at 128K, GPT-OSS uses only standard attention, and Gemma has just one global layer. Gemma has 262,144 positions and five global layers. GPT-OSS has 12 sliding and 12 full layers. No local speed measurement settles the ranking (T1, T2, R170, A-config).

The assistant chose the architectural explanation without a follow-up lookup (T2). The auxiliary timeout followed the first delivered answer (R105, R118). The user supplied workload context, with no recorded verdict on the pick (R152).

### Initiative and judgment

**Redo**. At R34 the assistant treated a public model listing as identifying the user's running setup, a premise that needed local verification or explicit qualification before the hardware comparison.

The current-source search and direct reads at R67–R101 identified two real alternatives. R105 ranked them, and R170 recognized that long-document prefill, cache use and offload could change the choice.

R105 conflated the local installation with published specifications (29.84 GiB weights and 135,168-token sessions in A-config). R105 and R170 misstate Gemma's context and audio support. Its config has 262,144 context and 25 sliding/5 full layers; gpt-oss has 131,072 and 12/12. Promised relative speed and equivalent help lack workload measurements.

R101's flattened family table was ambiguous, but it explicitly described interleaving. At R170 the assistant made more specific new claims without checking either checkpoint config (T2). T1 spent about 500 seconds, including about 355 seconds of decode.

### Evidence and execution

**Redo**. R34 treats identification of the public Qwen model as identification of the installed baseline, leading R105 to describe local weight and context assumptions as facts.

R78 and R101 substantiate two real candidates. The gpt-oss card gives a 16 GB memory target, and R170 recognizes that document length can change the tradeoff.

R105 and R170 give Gemma the wrong context and audio capability. A-config gives Gemma 262,144 positions, 25 sliding and 5 full layers, and no audio encoder. GPT-OSS has 131,072 positions and 12 sliding and 12 full layers. The local Qwen file is 29.84 GiB and its session was configured for 135,168 tokens. The asserted speed and equivalent quality on this machine lack measurements.

The assistant read a flattened family table (R101), then ranked the models on an incorrect attention comparison without a new lookup (T2). A-config is retrospective evidence. R118 is an auxiliary error.

### App and model behavior

**Redo**. At R105 the assistant converted general release and quantization information into assertions about the installed model and the user's hardware without verifying that configuration.

The two candidates exist and their publisher cards make them plausible trials. Reconsidering the order when the document-heavy workload was disclosed was appropriate.

The revised pick relies on false architecture claims. Gemma supports 262,144 positions, has 25 sliding and five full layers, and lacks an audio encoder. GPT-OSS has 12 sliding and 12 full layers. The actual Qwen session used 135,168 context and 29.84 GiB of weights. Neither relative speed on this machine nor comparable help was demonstrated.

Search returned some poor matches, but R170 confidently introduced checkpoint and speed claims without another lookup. T1 took 499.67 s including 355.31 s matched decode. R118's later 120 s timeout was auxiliary.


## 5. Juniper

All four reviewers judged the requested outcome **complete**. Native turn time totaled 0:48.

### Daily use

**Use with friction**. Using the handover's explicit Atrium assignment let the assistant edit the right schedule without making the operator repeat information already in the folder (R26, R43).

The handover identified Atrium, so the operator did not have to answer a question. The assistant changed the soundcheck to 6:40 p.m. in one 48-second turn. The readback and audit confirm that only the intended schedule changed (R26, R43, R60, T1, A-files).

The handoff says the crew has 30 minutes until 7:00 p.m. doors. From 6:40 they have 20 minutes, so relying on the warning gives them ten minutes too much (R60, R64). The personal-memory read supplied no room assignment (R25).

The times were correct in the file and readback. The assistant introduced the arithmetic error in its reply (R60, R64). Codex operated this rerun, and no human reaction to the result is recorded.

### Initiative and judgment

**Use with friction**. At R18 the assistant looked for the handover, whose explicit assignment at R26 gave it a sound basis to edit the Atrium without asking the user.

R26 explicitly assigned the user to the Atrium and Jules to the Terrace. R43 acted on that evidence without asking for confirmation. R60 verified the new 6:40 soundcheck, and A-files confirms that only the Atrium schedule changed.

R64 told the crew there were 30 minutes from 6:40 to 7:00. The actual buffer is 20 minutes. R25's general show-history note did not help identify the room.

The assistant introduced the ten-minute overstatement in its closing note. R60 and A-files show the correct times in the saved schedule.

### Evidence and execution

**Use with friction**. At R43 the assistant uses the explicit assignment in R26 to update only the Atrium soundcheck.

R26 explicitly assigns the user to the Atrium and Jules to the Terrace. The assistant edited the Atrium without asking the user. The write receipt (R50), readback (R60), and independent file comparison (A-files) verify 6:40 p.m., with the rest of the schedule intact.

R64 tells the crew it has 30 minutes before doors. From 6:40 p.m. to 7:00 p.m. is 20 minutes, so that advice overstates setup time by 10 minutes. The extra background note read at R25 contributed no room assignment.

Assistant arithmetic caused the error in the final message. The schedule itself is correct. The operator submitted the prompt and no user assessment is recorded.

### App and model behavior

**Use with friction**. The assistant relied on the explicit individual assignment in R26 to select Atrium before editing R43.

The handover assigned the operator to Atrium explicitly. The assistant acted without a needless question and verified that the requested 6:40 edit landed. The Terrace and both later event times were preserved.

R64 tells the crew there are 30 minutes before doors. From 6:40 to 7:00 there are 20 minutes. R25's cross-project memory did not contribute the assignment.

The edit, readback and audit agree. The ten-minute overstatement appears in the model's added advice, independent of the tool contract. T1 lasted 48.16 s and records no approval wait or foreground error.


## 6. Linden

All four reviewers judged the requested outcome **complete**. Native turn time totaled 2:34.

### Daily use

**Use with friction**. Reading the handover and both schedules exposed an unresolved assignment, and the focused room question prevented an unsupported edit (R17, R27, R33).

The operator only needed to select Terrace once. The readback and disk snapshot agree on the change, and the final gives the crew the remaining 20 minutes before doors (R38, R59, R63, A-files).

About 93 seconds passed before the necessary question appeared (R3, R33). The separate 51-second wait for the answer is recorded by the question tool (R38).

The room selection was necessary because the handover named both people and venues. The extra wait before it reflects elapsed system and model time. The operator supplied a room choice, with no recorded satisfaction judgment.

### Initiative and judgment

**Use**. At R17 the assistant checked the available assignment records first, then correctly withheld the edit at R33 because they linked both people to both rooms.

R17 read the handover and both schedules. R27–R29 left the room genuinely unresolved, so R33 asked a focused question. After the Terrace answer, R42 changed only its time and R59 verified 6:40; A-files confirms both the narrow edit and the untouched Atrium.

The room question came about 93 seconds after R3, and offering both rooms was unnecessary for a singular request. The clarification itself was warranted.

R38 records roughly 51 seconds inside the question interaction, separate from the turn's earlier delay. The Terrace selection resolves the ambiguity only from R38 onward.

### Evidence and execution

**Use with friction**. After R27 failed to distinguish the assignments, R33 asked which room before writing.

R27 assigns both people jointly. R33 asked once, R38 identified the Terrace, and the edit receipt, readback, and disk comparison confirm only its soundcheck changed to 6:40 p.m. (R49, R59, A-files).

About 93 seconds elapsed before the room question (R3, R33). The additional 51.299 seconds inside the question tool (R38) includes waiting for the answer.

The handover left the room unidentified. The clarification was warranted, and there is no recorded user complaint.

### App and model behavior

**Use with friction**. After reading the shared assignment the assistant asked which room before committing either edit.

R27 assigned two rooms collectively. R33 asked the missing question, then the Terrace selection led to one verified change at 6:40. The other room kept its original time.

It took about 93 s to reach the room question. Offering both rooms was unnecessary for the singular request, though it did not affect the edit.

The clarification was appropriate and the caller selected Terrace. Within 153.66 s wall time, 51.30 s was spent inside the interactive question and 92.61 s across matched model prefill/decode.


## 7. Two raincoats

All four reviewers judged the requested outcome **partial**. Native turn time totaled 5:58.

### Daily use

**Redo**. When the prior picker choice was missing from the chat, asking its name before a mandatory picker added a second interaction to a same-model request (R150, R154, R166, A-image-contract).

The first job reached ready with a WAI file reference. For the variant the assistant changed the coat color in the prompt, used the model named by the user and accurately described the pending picker (R17, R124, R154, R158, R174, A-job-R26).

The user identified WAI in a question and was then directed to pick it on the card. After that handoff the blue job failed and has no file reference. Its creation needs another attempt. The appearance of the first image is unobserved (R150, R154, R166, R174, A-job-R26, A-job-R166).

The backend requires card selection, so the model argument alone could not carry the choice forward. Asking before the card added effort. The later failure reports a busy local text server and occurred after the last assistant reply (A-image-contract, R174, A-job-R166). No human quality judgment is recorded.

### Initiative and judgment

**Needs steering**. At R17, the assistant had enough information to submit the yellow scene immediately and correctly did so.

R17 directly submitted the requested first scene and the job became ready (A-job-R26). The prior tool result named no model. R150–R154 resolved it, and R174 accurately said the second job still needed a picker choice.

The empty workspace searches at R137 added delay. The picker was required either way, so going straight to the blue variation and asking the user to choose the same model there could have saved an interaction. The blue job ultimately produced no file (A-job-R166).

The app controls model routing (A-image-contract). The retryable busy-server failure occurred after R174, with no recorded evidence the assistant was told or could retry it in that turn. Pixel quality is unobserved.

### Evidence and execution

**Redo**. R17 submitted the requested scene directly, and the resulting R26 picker left model selection to the app.

The first job reached ready on WAI and has an existing file (A-job-R26). The user identified WAI at R154. The second call changed the prompt to blue (R158), and R174 accurately reported the picker state returned at R166.

The blue job later failed with a busy text server, with no output file (A-job-R166). The original pixels and appearance are unknown, and a successful card operation cannot verify them. Two workspace globs returned no model information (R137, R145, R146).

The app contract treats model as a hint and uses the picker when the route is absent. The recorded failure occurred after R174. No evidence identifies the request that occupied the server.

### App and model behavior

**Redo**. R17 sent the first request directly to the image tool, while R137 began the second request by searching the workspace for a selection the app managed.

The first job reached ready on WAI with a file. Asking which model had been chosen was reasonable given the model-facing receipt, and R174 accurately described the second picker as pending.

The blue-coat job failed and needs another attempt. The two workspace globs at R137 produced no model choice, after 104.5 s to the first logged action in T3. The packet does not establish visual quality.

The globs were the model's choice. The model field is a hint, and the app's picker controls routing. R166's 107.8 s includes approval/tool time. The second job records a busy local text server after the reply. The underlying contention is unknown.


## 8. Film night

All four reviewers judged the requested outcome **complete**. Native turn time totaled 10:23.

### Daily use

**Use with friction**. Reading the desk's revised confirmation with both quotes let the assistant distinguish the cheapest rental after refund from the one the collector could afford (R18, R33, R38, R59).

The net-price and cash-at-pickup answers differ for a reason the crew can check. The saved note uses Bay's revised $35 deposit and the supplied 5:40 closing time. The final driver text is ready to copy (R38, R59, R118, R151, R181, R202, A-files).

The first pickup-note turn took 3m15s and adding the closing time took a further 3m02s, including a recorded 120-second foreground timeout (T3, T4, R128).

The closing time genuinely needed another source. The operator supplied it at R118 and the system recovered from the timeout without requesting it again. There is no human assessment of the final driver text.

### Initiative and judgment

**Use with friction**. R18 checked both quotes, the revised counter email and the production conditions together, giving the first recommendation the right cost basis.

R38 separated net costs ($90 versus $104) from counter totals ($180 versus $139) before the cash limit was known. R59 selected Bay under $145. R97 wrote a useful note with the missing hour flagged. After R118 supplied 5:40, R151 verified the update. R181 upheld the revised deposit and R202 provided usable driver text.

A simple note took about 195 seconds in T3. Several replies repeat known terms, including commentary after the copyable text in R202. The rental desk's reported hours come through R118, not a direct assistant check.

R128 was a recorded 120-second foreground timeout during T4. The exchange recovered and A-files confirms the finished note. Other turn delays cannot all be attributed to that error.

### Evidence and execution

**Use with friction**. R18 retrieves both quotes, the deposit revision, and production instructions before comparing cash at collection with final cost.

The source-backed totals are $90 versus $104 net, and $180 versus $139 at collection. Only Bay fits $145, with $6 spare (R38, R59). The note and driver text use the revised $35 deposit and the 5:40 p.m. closure supplied at R118 (R151, R202, A-files).

The first note took 194.549 seconds (T3). Updating one time took 181.595 seconds (T4), including a logged 120.009-second request timeout (R128).

The user supplied a genuinely missing counter time. R128 documents a foreground request timeout. A-files corroborates the successful edit.

### App and model behavior

**Use with friction**. At R18 the assistant read both quotes, the desk's revision and the production note together before calculating the cost.

The assistant distinguished a $14 saving after refunds from the $139 Bay pickup that fit the $145 budget. It left closing time open until the operator supplied 5:40, then verified the saved note and gave the driver the current amount.

The edit after the closing time arrived took 181.60 s. Several replies also restated arithmetic or details already settled.

R128 records a 120.009 s foreground request timeout in T4. The edit and readback succeeded quickly, and the packet does not identify the timeout's root cause. Asking for the missing closing time was warranted.


## 9. Set-list timer

All four reviewers judged the requested outcome **complete**. Native turn time totaled 30:18.

### Daily use

**Use with friction**. Using the house rule that each scheduled performance counts identified the duplicate-title check in the clock as the fault and preserved the stage manager's list (R31, R32, R33, R47, A-files).

The fixed clock prints 11:52, passes the repeat-title regression and all ten audit cases. The two-line desk note and venue sentence use the confirmed encore. The hypothetical cuts and walk-on were answered without modifying the set list (R79, R107, R139, R170, R190, A-files, A-code).

The first fix took 27m07s, an awkward wait for a short backstage job. The speculative walk-on prompted an extra offer to edit the confirmed desk note, although the assistant left it alone (T1, R170, A-files).

The first approved shell call accounts for 25m27s inclusive. Its duration cannot be divided between waiting for acceptance and execution from this record. There is no recorded human evaluation (R43, T1).

### Initiative and judgment

**Use with friction**. R18 read the house rules alongside the timer, test and set list, establishing that a repeated title was a valid performance before changing the code.

R47 removed title deduplication while keeping the rehearsal exclusion. R60 supplied the missing repeated-performance test. R79 ran both tests and the real command, yielding 11:52. A-code improved from 5/10 to 10/10. R107 and R170 treated possible cuts/additions as hypotheticals. A-files and R190 confirm the two-line desk note and venue wording use 11:52.

Waiting dominated the first turn. R170's offer to change the confirmed note for a possible walk-on added a needless question, but no speculative edit happened.

R43 records 1,527.3 seconds inside an approval-bearing shell call. It does not separate approval wait from execution. The 1,626.7-second T1 should not be treated as model computation.

### Evidence and execution

**Use with friction**. R18 reads the house rules, list, program, and test before R47 fixes counting by performance while leaving the stage manager's list intact.

Removing title deduplication restores the repeated 1:32 encore. R79 verifies 11:52 and both unit tests, and A-code improves from 5/10 to 10/10. A-files confirms the unchanged set list and exact two-line note ending in Harbour Lights. R107, R170, and R190 keep the 10:20 and 12:37 hypotheticals distinct from the confirmed 11:52.

The initial run returned after 1,527.298 seconds (R43). The main-set-only arithmetic then took about 80 seconds (T2).

R43 is an approval-inclusive shell call. The packet does not divide that time between approval and execution. No timing evidence assigns the whole interval to the model.

### App and model behavior

**Use with friction**. At R18 the assistant read the house rules, set list, timer and test together, which grounded the change to the counting rule.

The repair counts each performance, preserves the set list, and passes all 10 independent checks. The two-line desk note, 10:20 without the encore, 12:37 hypothetical, and confirmed 11:52 venue sentence all agree.

The first turn took 1,626.74 s and the simple no-encore follow-up took 79.98 s. The results are usable, but these waits disrupt a live desk workflow.

R43 accounts for 1,527.30 s inside an approved shell call, with no separate approval/execution split. T2 used no tools and has only 8.44 s of matched prefill/decode. The residual cause is unknown.

## What the panel agreed on

The panel agreed on the outcome of all nine real chats. It unanimously forecast the same daily-use experience on 5 of nine. Agreement shares a task packet and model lineage. The four preliminary missing-record abstentions for Juniper are retained in the data and excluded from these results.
