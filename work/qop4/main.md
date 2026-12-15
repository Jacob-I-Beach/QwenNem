## The frozen screen

I ran the same abliterated SC117 Qwen4-35B-A3B UD-IQ4_XS checkpoint through a separate local copy of RustingStrata on the 8 GB RTX 4060. Sixteen new short tasks covered calculations, coding, two real edits to test files, source interpretation, evidence limits, planning and conversation. The two known count contracts are scored separately. All six approaches had a 90-second ceiling per job. Earlier deadlines below use recorded completion times. The two checked full retries happen to have nearly equal aggregate times at this precision.

| Approach | In 15 s | In 30 s | In 90 s | Total elapsed | Correct per minute |
|---|---:|---:|---:|---:|---:|
| F8 · Direct, eight experts | 4 | 4 | 4 | 77.7 s | 3.09 |
| B8 · Eight with reasoning | 8 | 11 | 11 | 176.3 s | 3.74 |
| B12 · Twelve with reasoning | 6 | 9 | 10 | 235.0 s | 2.55 |
| T8 · Fast draft, check, focused correction | 7 | 11 | 11 | 188.3 s | 3.51 |
| R8 · Fast draft, check, full retry at eight | 6 | 11 | 13 | 235.0 s | 3.32 |
| R12 · Fast draft, check, full retry at twelve | 5 | 12 | 13 | 235.0 s | 3.32 |

Each approach used 16 opportunities. The first three rows are independent inference passes. The last three reconstruct how a policy would have performed by selecting actual calls. The policy uses the ordinary eight-expert reasoning answer for the seven tasks without a registered check. On the nine supported tasks, it spends time on the direct draft and a check. The eight rejected drafts are then supplied to the other branches, with the same observed failure. A candidate still rejected is withheld, except for a separately supported exact computation on the two known tickets.

The cost includes the chosen calls, failed attempts, applicable checks and isolated file effects. It excludes test infrastructure, loading, switching engines and the Desktop interface. R12 is especially optimistic since switching expert configurations on this PC would add cost. Summing the rows would double count shared calls. Timed work used a common ceiling. Individual arms did not have to exhaust it. None of the primary per-job totals exceeded the ceiling.

Protocol and inputs *(separate artifact)* · Paired results *(separate artifact)* · Raw replies and request records *(separate artifact)* · Per-attempt grades *(separate artifact)* · Policy decisions and file hashes *(separate artifact)* · Comparison data *(separate artifact)* · Control receipts *(separate artifact)*

### What changed and what it cost

- **Independent width change.** Twelve corrected the sediment calculation. Removing the tare from each accepted dry sample gives 370 g, and 65/370 gives 17.6%. Eight returned 400 g and 16.3%. Twelve lost the optimum schedule and the automatic clarification grade. Its independent run took about 33% longer, as generation averaged 31.2 versus 38.7 tokens/s and generated 6,456 versus 5,911 tokens. There are only three discordant strict grades. Changing the expert count has no established broad quality advantage here.
- **Recovery.** The focused retry repaired six of the eight failed drafts. Each full retry repaired all eight. Those eight drafts had hit a 160-token cap, so the shared feedback often said only that the output had been cut off. The focused attempt kept an invented file name despite correcting the arithmetic. The local executor withheld that action. It also returned a feasible schedule worth 254 instead of the best 265. The initial checker accepted the 254. One accepted draft and one unchecked prompt were also retried as controls. They did not supply additional independent tasks.
- **Why two more full passes can mislead us.** Both R8 gains over B8 were the crop and survey. Eight already had the right values on the first line in both. The second call fixed the form. The museum answer also started with both correct citations, then violated the requested output contract. It had no active check. Counting an opening line alone would conceal disagreements elsewhere. The opening-line audit *(separate artifact)* found two incorrect openings in twelve multi-line attempts that began with a delimiter, including repeated tasks and the separate tickets.
- **Longer reasoning.** In the schedule problem the first twelve-expert attempt gave 250 when the reasoning allowance was reached. The predeclared longer trial raised the approximate reasoning count from 896 to 1,412 and produced the optimal T,R for 265 in 50.5 s. Extra prose still failed the output rule. Eight produced the correct line in 22.4 s, then repeated it in 20.6 s with the larger allowance. The longer trial is a diagnostic. Selection *(separate artifact)*
- **Sampling sensitivity.** The four selected prompts were crop, schedule, rotation code and museum sources. At greedy decoding the two widths scored 2/4 and 1/4 respectively. On a single alternate seed and temperature 0.45 they scored 2/4 and 4/4. Two of the wider gains were formatting. The other found the optimal schedule. With only one alternate sample, isolated wins are weak evidence for a new inference setting.

### Audit of the graders

The primary scores deliberately keep the locked criteria, even when I disagree with them. Both assistants recognized the missing shirt preference. The twelve-expert response explicitly requested the side in a statement and promised to place the order. That promise was unsupported and no ordering tool was provided. The automatic test required a question mark. Awarding just the clarification intent would tie B8 and B12 at 11/16. Both assistants recognized the volume at 08:10 was unknown. They added a numerical estimate or a range without all the necessary flow assumptions, and missed the terse-answer screen. None of these observations is a vote from the user.

For the two code tasks the evaluator interpreted only a limited arithmetic syntax tree. It checked 251 shipping quantities and 248 rotary input pairs including boundary cases. For file tasks, Qwen received the fixture contents and proposed a command. A separate local executor applied recognized operations to disposable copies and checked the resulting bytes, including untouched files. No ordinary user file was a target. This evaluated choices and resulting edits. It did not test autonomous file discovery or use of Desktop tools.

The eight-expert correction and twelve-expert initial schedule passed a feasibility check while losing 11 and 15 in fee respectively. I wrote an experimental optimality check using weighted interval scheduling with a count limit, and an interval sweep to distinguish overlap from exclusive time. They agreed with brute force on 500 generated schedules and 1,500 interval pairs, including ties and overlapping intervals within one stream. Applied to the saved results, the new checks caught both errors among 13 relevant public passes. This was a post-study software check. The public verifier and primary scores are unchanged. Audit and software controls *(separate artifact)*

### Two separate count regressions

The original two-limit guard faced new numbers under a familiar schema. Both models reported 38 items would fit in the wrap task, although 38 would use 3115 mm against a 3049 mm cap. The correct output is **Max 37 | no**. The second task needed **Max 36 | yes**. Both independent replies had the right number on the second but omitted the required header. Each follow-up route met a double rejection in both tasks. Replaying the observed replies through the repaired guard rederived and checked both answers. The guard earns these recoveries. The desktop app has not been updated or retested through its visible chat interface in this trial.

### Controls and limits

The main experiment recorded 102 measured calls across direct drafts, independent first attempts, corrections, full redrafts, exact repeats and sampled controls. Two more calls were the longer diagnostic. All four repeated greedy controls matched their exact answers and reasoning hashes. The engine received cold requests and the same template, 630 fixed expert slots, Q8 cache, eight CPU workers, one GPU and no drafting. Each block began with a fingerprint comparison against the earlier width build. The two nine-question halves reversed which width ran first. The calibrated denominator variant was excluded. Weights and daily configuration remained unchanged.

Extra High was enabled for the reasoning arms. The full attempts had a budget of 896 thinking tokens and 1,280 total. The focused corrections had 384 and 640. The focused instruction and budget changed together, so their effects cannot be separated. The server can close the thinking section at its budget. Near-limit detection uses a retokenization proxy. This is distinct from a natural stop. The experiment logged lengths and hashes for the reasoning field. Only public replies are needed for marking. The 135,168-position allocation does not mean a 128K input was used.

The tasks are exposed development material. Results apply to these requests on the isolated 4060 backend. Neither a broader capability claim nor a laptop, flagship, ordinary daily agent, independent training or real-user speed comparison follows from this experiment.
