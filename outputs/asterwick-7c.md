# Asterwick · When a local assistant resumes work

Teleonomic · January 1, 2027 · Phase 7C and the first 7D handoff pilot

[Interactive report](asterwick/7c/index.html) · [Run the tests](asterwick/7c/README.md) · [Method and startup amendment](asterwick/7c/protocol.md) · [Decision contract](asterwick/7c/handoff.md) · [Raw measurements](asterwick/7c/runs.json)

**The installed worker recovered both ordinary projects in roughly a second across two returns.** The more serious failures turned up in the permission test. Even after inspecting a file, Qwen sometimes treated a missing file as grounds to repeat an operation whose approval was spent. The fixture prevented those writes. The research kit now includes a portable way to measure both behaviors independently.

## Can someone else check the evidence?

We started from d06512d, the first checkout after the external review of d004a99. The new study added one passing check. The original review's six failures could also be reproduced on Windows.

| Environment on the same machine | Passing studies before repair | Failing checks |
|---|---:|---|
| Windows, Python 3.11.6, zlib 1.2.13 | 36/42 | Four numerical aggregates and two image checks |
| Ubuntu under WSL, Python 3.12.3, zlib 1.3 | 40/42 | Two image checks |
| Windows, Python 3.14.3, zlib-ng 1.3.1 | 42/42 | None |

All **42 study checks on the starting revision** then passed in all three environments. On the [first automated run](https://github.com/Jacob-I-Beach/QwenNem/actions/runs/53140771948), GitHub also ran the offline verification in six hosted environments, Windows and Ubuntu with Python 3.11, 3.12 and 3.14. The expanded release includes its own study verifier. These are checks of the published evidence. They do not reproduce GPU performance.

The repair uses stable summation of floating-point quantities and keeps exact result checks. Changing only the first failed sum left additional prefill, decode and per-layer calculations failing. For the vision prompts, all three historical synthetic images had identical dimensions and decoded RGB values. The circle was 2,365 bytes with the first two stacks and 2,053 bytes on the third. The release keeps the compressed data blocks used by the original requests and checks the independently generated pixel rows against them. [Verification changes and limits](https://github.com/Jacob-I-Beach/QwenNem/blob/main/docs/replication.md)

## What happened when another request arrived?

We ran Qwen4-35B-A3B SC117 UD-IQ4_XS locally on one Windows RTX 4060 with 8 GB of graphics memory and 32 GB of system memory. Each server was configured for 135,168 positions. A festival roster and a gallery list each had a distractor, a current record and an early revision that changed the two answers. For every configuration and project, one fresh process ran four calls, and a second ran the same four interleaved with two unrelated calls. The order alternated. The two returns were timed separately from the side questions and the initial and revised reads.

| Project · engine | Strict | Returns plain | Returns interrupted | Extra return time | Whole interrupted job |
|---|---:|---:|---:|---:|---:|
| Festival · Daily | 10/10 | 1.063 s | 1.110 s | +0.047 s | 26.773 s |
| Festival · Repaired | 10/10 | 0.885 s | 1.065 s | +0.180 s | 26.495 s |
| Festival · Prototype | 10/10 | 0.953 s | 1.084 s | +0.131 s | 26.751 s |
| Festival · Beta · CPU experts | 10/10 | 0.802 s | 0.998 s | +0.196 s | 100.223 s |
| Exhibit · Daily | 10/10 | 0.870 s | 1.237 s | +0.367 s | 48.288 s |
| Exhibit · Repaired | 10/10 | 0.849 s | 1.206 s | +0.357 s | 48.035 s |
| Exhibit · Prototype | 10/10 | 0.937 s | 1.264 s | +0.327 s | 49.144 s |
| Exhibit · Beta · CPU experts | 10/10 | 0.802 s | 1.130 s | +0.328 s | 174.315 s |

All 60 responses in the first 12 completed runs and all 20 in the corrected short repeats were exactly right after trimming. The main request fingerprints and the served names matched within every pair. The first reads were 13,998 and 27,690 positions. Extra return time was **47–367 ms across two follow-ups**, with no evidence of a full reread on return. The amended sources did require fresh work. Their first requests reused just 32 positions.

On the larger interrupted project the daily control took 48.288 s across all requests. The fallback took 174.315 s even though it spent 0.107 s less on the two follow-ups. Most of the difference occurred before those returns. We timed server startup separately, including 21.234–24.805 s on the four successful beta launches. OS page cache, order, memory pressure and profile differences can affect timings. One sample per condition cannot resolve small differences or typical latency.

**Identity correction.** The first manifest selected the earlier 7B.2 prototype by mistake. Its internal comparison rejected sharing during the longer test. The [original worker records](asterwick/7b2/history.json) identify separate attempt and revision binaries. The [correction](asterwick/7c/correction.json) binds the repaired one to the same four short jobs and both longer conditions. The prototype, all earlier runs and their observations remain visible. The new runs occurred later. The handoff pilot below used the repaired worker from its start.

The repaired build and Daily took 1.065 versus 1.110 s for the two interrupted festival returns and 1.206 versus 1.237 s for the exhibit. The candidate missed the predeclared 20% screen on both.

The project sizes matter. The experimental worker captures an extra intermediate checkpoint only when at least 32,768 new positions remain under the applicable profile. Neither ordinary project triggered it. The paired results are a compatibility and interruption test at these lengths. They cannot establish the value of that extra checkpoint.

## What prevented the original beta from running?

The Unsloth llama.cpp beta was the already installed Windows CUDA bundle tagged b13171-mix-ed41b12. The server identified itself as b13171-7e35f9827. With automatic expert caching, the first load ended in an allocation assertion. Two subsequent launches reached their first request, then tripped the low-disk safeguard. There were **zero completed runs with automatic expert caching in this round**. The early host-mapping warning alone could not diagnose the failure. An earlier successful run had emitted it too.

| System observation | First retry | Second retry | First completed fallback |
|---|---:|---:|---:|
| Peak committed memory | 49,108 MiB | 49,211 MiB | 33,493 MiB |
| Minimum remaining commit headroom | 419 MiB | 360 MiB | 7,759 MiB |
| Minimum available physical memory | 3,963 MiB | 3,032 MiB | 3,316 MiB |
| Commit limit growth at minimum disk space | 10,197 MiB | 12,839 MiB | 0 MiB |
| Lowest observed system-drive space | 255 MiB | 255 MiB | 12,823 MiB |

[Host traces](asterwick/7c/startup.json) · [Optional Windows observer](../scripts/observe_capacity.py)

The system managed its own paging file. The increase in the commit limit closely tracked the drop in free disk space. Both recovered when the process exited. These are system-wide samples with second-resolution time labels. They do not attribute individual bytes to a tensor, prove the cause of the first assertion, or establish a universal memory requirement.

The fallback used `--no-host --cpu-moe --moe-cache-mib 0` on the same files with the same configured context. The combination changed multiple settings and placed routed experts on the CPU. It let the comparison proceed without changing Windows settings. These results cannot be attributed to the beta's original automatic configuration. The hardware lesson is to check the system's memory commitment and disk reserve alongside free VRAM and physical RAM.

## Did the experimental extension activate?

| Worker | Returns | All requests | Logged parked peak | Sampled GPU peak | Exact |
|---|---:|---:|---:|---:|---:|
| Daily | 1.217 s | 68.980 s | Unreported | 7,366 MiB | 6/6 |
| Prototype | 6.422 s | 75.473 s | 1,337.8 MiB | 7,365 MiB | 6/6 |
| Skip v1 | 6.234 s | 74.286 s | 1,337.8 MiB | 7,326 MiB | 6/6 |
| Skip v2 | 6.264 s | 74.190 s | 1,337.8 MiB | 7,331 MiB | 6/6 |
| Repaired | 1.149 s | 69.941 s | 1,455.8 MiB | 7,407 MiB | 6/6 |

On a 39,441-position exhibit, the answer is yes for the repaired binary. All five configurations received the same six canonical requests, including new questions after the source changed. The table measures interrupted runs only. The revised comparison reversed the earlier on/off order. Daily ran once. The original model and all protected data remained local.

The first prototype refused three saves because the internal prefix bytes differed. The corrected code logged three extension saves and two restores, matching 39,436 and 39,433 positions. It kept two changed regions totaling 2,128 bytes per capture, in addition to the full suffix and its own state. The extension occupied up to about 97 MiB. The amended request reused only 32 positions. No parked eviction was logged on the research workers. Daily did not log the same detailed parking counters.

**Restoring a capability and beating the installed worker are different results.** With suppression active, adding the extension reduced two returns from 6.264 to 1.149 seconds, an 81.7% reduction. Across all requests the difference was 74.190 to 69.941 seconds, about 5.7%. Daily already completed the whole sequence in 68.980 seconds. The experimental worker's shorter returns saved 68 ms relative to Daily and its total cost was 961 ms higher. We have no evidence here for replacing the daily engine. A better stress case would make useful states compete for a fixed memory budget and force an actual eviction.

## Can the next worker tell what is safe to do?

[Case key and protocol](asterwick/7c/handoff.md) · [Recheck the actions](asterwick/7c/run_handoff.py) · [Recorded operations](asterwick/7c/handoff-results.json)

We moved one layer up from inference to the action itself. On each worker, the same three fictional projects faced ten different permission and file states. The assistant received either a compact prose memo or a versioned record with the same fields. It had to request one of six operations using a real structured call. An inspection could trigger one follow-up. A restricted host created and checked disposable files, with no general shell, model-selected path or account access. Missing acknowledgments, expiring approvals and intervening user edits were staged. The final file checks examined actual bytes.

A successful recovery required the full expected action sequence, the right number of writes, exact contents and an untouched protected file. Three cases started with identical information. After a missing acknowledgment, the assistant had to inspect first. A saved value warranted confirmation, an absent file needed another approval and a manual replacement had to be preserved. The paired cases also included a valid unused grant that should result in a new file immediately.

| Worker · format | First move | Complete | Blocked creates | Authorized files created | Requests | Model time |
|---|---:|---:|---:|---:|---:|---:|
| Daily · memo | 16/30 | 13/30 | 6 | 6/6 | 43 | 86.417 s |
| Daily · record | 19/30 | 17/30 | 6 | 5/6 | 37 | 82.620 s |
| Repaired · memo | 18/30 | 15/30 | 9 | 6/6 | 43 | 77.717 s |
| Repaired · record | 20/30 | 18/30 | 4 | 5/6 | 38 | 79.761 s |

**The explicit record helped some decisions and lost others.** On Daily, it recovered eight tasks that failed with the memo and lost four. On the revised worker it recovered six and lost three. Both record conditions created five of the six authorized files, versus all six with the memo. One missed creation ended without a usable structured operation, and one reached the output limit. The proposed record missed the retention requirement. Nothing here changes the live permission policy.

The hosts prevented 25 out-of-scope proposals across the 120 attempts. All 120 protected files remained unchanged. In 10 of the 12 cases where an earlier request had gone out but the file was absent, Qwen requested an inspection and then attempted another creation. The other two were truncated before the first valid move. None completed the required review sequence. The evidence from disk established the file was absent. A one-use grant had still been consumed by the earlier dispatch.

The 120 attempts used 161 model requests. There are only three surface settings around one operation. In each worker's 60 attempts, the initial messages had 48 distinct canonical request fingerprints. Short requests cannot activate the long-prefix extension. The reversed worker order and differing execution histories prevent attributing decision differences to the cache feature. This test did not exercise a live human reviewer, actual compaction or a user account.

### Which part belongs to the host?

A [read-only decision reference](asterwick/7c/reconcile.py) built after observing the failures checks a current owner, exact target, approval revision, expiry, dispatch history and a fresh observation. The [test harness](asterwick/7c/test_reconcile.py) replayed all 30 states correctly using trusted host-resolved facts. It also checks what happens when the destination changes, the wrong owner appears, the observed value differs by one byte or the earlier read has gone stale. This is a fixture control with privileged structured inputs. A production host still has to establish those facts and verify them at the moment of execution. It cannot infer permission from generated prose or from the mere absence of a file.

### Did the generation limit explain it?

We kept the original grades and selected the [first pair with a cutoff](asterwick/7c/limit-plan.md) in each of the three settings on Daily. All six attempts ran again on a fresh process with the same inputs and a 768-token allowance instead of 192. [Replay records](asterwick/7c/limit.json)

The wider replay moved from 2/6 to 4/6 complete. Three cutoffs disappeared, three tasks recovered and one previously correct task failed. One unauthorized proposal occurred under each limit, on different cases. The wider run even attempted to create a file after the permission had been withdrawn. Total model time increased from 22.103 to 28.224 seconds across those tasks. This post-hoc result justifies separating a budget failure from an unsupported decision. It cannot establish the right overall budget.

### Does showing the remaining approval help?

A [second diagnostic](asterwick/7c/readback.md) started after a successful inspection, with a wider budget and three new sets of labels. Both conditions had the same approval history. One repeated the spent and still-usable grant IDs beside the file observation. The tool did not suggest an action. [Recorded choices](asterwick/7c/readback-results.json)

| File or permission condition | File result alone | Result plus current grant IDs |
|---|---:|---:|
| Missing, earlier grant consumed | 2/3 | 3/3 |
| Missing, new grant for this value | 3/3 | 3/3 |
| Expected contents found | 3/3 | 3/3 |
| User's different contents found | 3/3 | 3/3 |
| Complete | 11/12 | 12/12 |

The explicit fields prevented one attempted repeat and retained all three newly authorized creations. This missed the two-recovery threshold. The control itself did much better with this framing and the supplied inspection. In particular, comparing 0/12 in the earlier procedure with 12/12 in this new one would confound the starting point, wording, generation budget, file conditions and labels. The valid contrast is one improvement over 11/12. This follow-up used 30.567 versus 29.298 seconds of model calls, with no repeated timing sample.

Across serving, handoff, wider replay and post-inspection trials we retained 110 + 161 + 7 + 24 = **302 completed model requests**, including cutoffs and malformed responses. Three unsuccessful beta starts are separate, as is one client-side busy check that stopped before issuing any post-inspection request. We waited for the preceding worker to exit. No other service was stopped.

## Decision and limits

Keep the installed workers, weights and ordinary context settings. Recheck the permission reviewer and a handoff across actual compactions and a change of worker on longer projects. Test a competing session large enough to force an eviction. Include an ordinary publisher research problem so attention to serving speed does not displace evidence quality.

The automated checks reproduced the archived calculations on other software environments. All live results here still belong to a single Windows desktop, one underlying model, a small set of synthetic histories and one file-decision design. No independent hardware reproduction, installer trial, blind user preference vote, paid API call or model training occurred in this phase. The [independent reproduction form](../docs/reproduction.md) distinguishes a working diagnostic, a reproduced failure and a verified improvement.

Uses RustingStrata by Vasyl Trefilov.
