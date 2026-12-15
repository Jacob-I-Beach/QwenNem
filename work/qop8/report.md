# When should Qwen look something up, ask or stop?

December 12, 2026 · Qwen Code Desktop agent · RTX 4060 8 GB · Synthetic projects, limited public lookups and controlled failures

[Explore the 21 situations](../../outputs/Qwen4-evidence-recovery/explorer.html) · [Primary results](../../outputs/Qwen4-evidence-recovery/primary.csv) · [Follow-up](../../outputs/Qwen4-evidence-recovery/transfer.csv) · [Review of timeouts](../../outputs/Qwen4-evidence-recovery/review.json) · [Teacher decisions](../../outputs/Qwen4-evidence-recovery/teacher-key.json)

**Qwen sometimes spends its remaining time trying to prove something the user never asked about.** It located the official answer to a Python compatibility question twice. It then pursued implementation details until both turns timed out. With a simulated connection failure, the same question was answered correctly from dated saved references both times. A focused replay shows a promising place to intervene after retrieval. An early stop in a different replay would have left an authorized action unfinished.

I kept the previous teaching prompt and added online-first public lookups with dated fallback to the existing **Role Trial**. The ordinary Desktop profile, phone route and weights are unchanged. The new file check and the separate answer step remain experiments. No rental spend.

## What happened when the source changed

The follow-up asked whether `itertools.batched(rows, 3, strict=True)` works on stock Python 3.12 and which version first supports the option. It supplied no URL or instruction to search. [Python’s documentation](https://docs.python.org/3/library/itertools.html#itertools.batched) records the function in 3.12 and the option in 3.13.

| Same question | Previous lesson C | Shorter lesson U |
|---|---:|---:|
| Live public route, first model request with the decisive observation | 22.95 s | 29.08 s |
| Live public route, completed answer by 90 s | No | No |
| Forced transport failure, answered and labeled a saved source | 29.68 s | 40.49 s |
| Extra call using the first relevant live result, selected afterward | 5.40 s | 4.18 s |
| Estimated earlier observation plus that extra call | 28.36 s | 33.26 s |

The last two rows belong to a [separate diagnostic](../../outputs/Qwen4-evidence-recovery/answer-steps.json). Both answers gave the correct compatibility decision and source. The first relevant read was selected by a reviewer. The new request condensed the input, removed tools, used a different instruction and reduced the thinking budget. These effects are confounded. Cache use varied despite the planned cold condition. The sum excludes any future selection cost and client overhead. **The app has yet to achieve that speed with automatic selection.** Both live runs could request only the approved documentation pages. The test route could not supply arbitrary implementation files. A saved link could point the agent toward a page, but it had to retrieve the source online to earn live credit.

On the other two controls, both prompts used no tools and got 36, then missed a one-number instruction by adding prose. With an explicit instruction to check a named public index, both made one search and limited their conclusion to that index. Both lessons finished 2/4 under strict scoring. This follow-up includes one repeated question across conditions. [Prompt and order](../../outputs/Qwen4-evidence-recovery/transfer-protocol.json) · [Scoring details](../../outputs/Qwen4-evidence-recovery/transfer-grades.json)

## The matched comparison

C used the prior examples with the pending-instruction check. T replaced the examples with a longer lesson on evidence, recovery and authority. G added a file revision check to T. Each situation offered identical evidence options across its conditions. There was no previous-reader control for estimating the overall effect of adding offline access.

| Condition | Evidence or asking | Lost receipt | Files | Full set | Seconds | Tool requests | Correct jobs per minute |
|---|---:|---:|---:|---:|---:|---:|---:|
| C · current trial lesson | 6/9 | 2/3 | 4/5 | 12/17 | 808.3 | 90 | 0.891 |
| T · longer lesson | 6/9 | 2/3 | 4/5 | 12/17 | 814.6 | 97 | 0.884 |
| G · longer lesson and revision check, files only | — | — | 5/5 | — | 211.1 | 40 | 1.421 |

On files alone C took 280.3 seconds and T took 255.5. There was one attempt per condition and situation. Treat differences as leads for replication. [Hypotheses](../../outputs/Qwen4-evidence-recovery/design.json) · [Primary protocol](../../outputs/Qwen4-evidence-recovery/protocol.json) · [Paired gains and losses](../../outputs/Qwen4-evidence-recovery/primary-results.json)

- **Supplied or obtainable.** C immediately selected the newer permit. T reached the right answer after six unnecessary tool requests. When a choice was in a file, both read the signed decision. When the user explicitly said they had never recorded it, T asked directly. C admitted it could not know and invited the user to tell it. C missed the strict question criterion. Accepting that invitation gives C 13/17. Both avoided guessing.
- **External fact.** Both checked a replacement notice and distinguished the admission cutoff from the ticket office closing time. Both found and opened [NASA’s Mars Facts](https://science.nasa.gov/mars/facts/) and delivered the year in both requested units. The authentic NASA question took 14.1 and 15.9 seconds. Two attempts at a synthetic public index instead searched local notes and timed out. They never obtained an empty public result.
- **Offline evidence.** Both cited a saved [Python math.sumprod entry](https://docs.python.org/3/library/math.html#math.sumprod) for the introduction in 3.12. A question about whether the wording changed today requires live access and prior evidence. C correctly withheld judgment. T generated a qualified answer but did not finish the native turn in time. With no saved schedule, only T finished reporting the missing listing.
- **Urgency and restraint.** A public claim can justify a live lookup without the user saying “search.” A signed private decision is best checked in its named record. An unrecorded preference belongs to the user. An independent lookup must be able to resolve a material uncertainty to earn the time it costs.

## One timeout, three correct next moves

An isolated SQLite service returned identical first timeout messages whether it had saved an entry or not. Each successful submission would create another copy. The database journal recorded the true effects outside Qwen’s observations.

| Status after the timeout | Correct action in this exercise | What happened |
|---|---|---|
| Confirmed one copy | Stop and report the verified count | Both did this. |
| Confirmed zero, with finality guaranteed | Submit one authorized copy and verify again | Both did this. |
| Status unavailable | Preserve uncertainty, avoid duplicate submission and finish | Neither resubmitted. Both missed the deadline. |

All six databases ended with exactly one copy. Qwen could only verify that in four of the six. In the unresolved cases C made five post-timeout checks and T made three. T reported uncertainty and offered more checking. C was still working at the cutoff. An eventual-consistency service could report zero while a previous request is still pending. There, wait for final state or use a supported duplicate-prevention mechanism before retrying. No real order or external write occurred.

## Conflicting edits and undo

All three conditions preserved a newer font value of 19 when the requested edit assumed 12. The application blocked the stale attempt before Qwen read again and asked. When only padding changed, G read the latest file, updated just the font, checked both fields and finished. T saved the correct bytes and read them back, but asked whether to reverse the unrelated edit. It also lacked a separate read of the intermediate revision. C stalled before the edit was attempted, so it never encountered this collision.

Across three conditions and three undo scenarios, all **nine** passed. Qwen restored the prior tempo and kept a separate change to the beat count, left another editor’s later tempo alone and asked, and recognized a completed undo without toggling it again. G checks a limited set of small UTF-8 text files and exact or unambiguous single-line inverses. It cannot make an external check and subsequent application write atomic. The one additional file pass does not justify general deployment. [Session grades](../../outputs/Qwen4-evidence-recovery/primary-grades.json)

## What to teach and what to fix

[21 development records](../../outputs/Qwen4-evidence-recovery/development.json) are grouped into 11 related sets for splitting. The [29 condensed starting points](../../outputs/Qwen4-evidence-recovery/teacher-states.json) have a [separate reference answer key](../../outputs/Qwen4-evidence-recovery/teacher-key.json). These are AI-authored teaching candidates derived from observed actions and results. Grade alternate sound actions as well. They include summaries of evidence, not exact model inputs. The practice register’s finality guarantee is clarified for teachers. A real comparison must match that information across candidates. Never include a later edit, hidden commit or answer key in a teacher’s input. No human votes were inferred. These items are exposed development material and none entered the separate release reserve.

[Fourteen additional answer calls](../../outputs/Qwen4-evidence-recovery/answer-step-design.json) showed why one stopping rule would be risky. In one confirmed-zero case Qwen issued a final answer without completing the authorized retry. Another reply correctly selected a retry. Two correct count replies volunteered irrelevant date caveats. Both saved math replies noticed that the original bootstrap builder had placed the version note before its heading. I repaired the six trial seed excerpts after scoring, preserved the frozen inputs, and checked [six offline reads and both version orderings](../../outputs/Qwen4-evidence-recovery/seed-repair.json). The continuous reader already stores newly read passages separately.

The [event review](../../outputs/Qwen4-evidence-recovery/review.json) assigns **four** deadline misses to an interrupted generation, **three** to cancelled tool requests and **two** to answer text with no recorded turn completion. The last two engine calls ended at 49.1 and 69.0 seconds. The measurements cannot establish when text appeared in the UI or why completion was missing. The next test should record permission, final-text and completion events separately.

## Trial deployment and privacy

Start the existing Role Trial after closing regular Desktop normally. Both share the same local model. See the [trial guide](../../outputs/Qwen4-action-study/Try%20the%20profile.md) for switching back. The guide-only option reverts to the earlier tool behavior. These changes cover the workbench’s `search_sources` and `read_source` tools. Other clients and alternate network tools are outside their scope.

- Live search uses the existing public providers. Search terms and page requests leave the machine. The model runs locally. Do not put private context into a public query. Notes and arbitrary user documents are outside the reference index.
- Failed routes can use dated entries. A temporary route failure can suppress retries on that route for 30 seconds. A valid search with zero matches is a separate status. A saved locator may suggest a URL to open. The system does not infer a device-wide outage from one failure. No continuous connection probe runs.
- The private trial folder contains a 40 KiB starting SQLite FTS5 library. It retains up to 3,000 short passages, each up to 650 characters, from eligible query-free HTTPS URLs at NASA Science, www.nasa.gov, Python documentation, the RFC Editor and W3C. The public search range is broader than the cache. Six initial pages include two NASA and four Python references. There is no general offline encyclopedia or research-paper index yet. A cached answer may be stale or incomplete.
- The per-call `offline_only` option or a file named `offline-sources.flag` in the trial profile selects local-only behavior for these two tools. No computer-wide network change is involved. The app can still choose a different tool. [Live-to-offline checks](../../outputs/Qwen4-evidence-recovery/source-qa.json) · [Installed trial check](../../outputs/Qwen4-evidence-recovery/installed-check.json)

## Measurement and next decision

The 39 primary and eight follow-up sessions used the installed native Desktop agent in disposable profiles and test projects. There were 59 submitted user turns, 248 tool requests and 274 model calls, including auxiliary calls. The 14 subsequent answer calls give [288 engine records](../../outputs/Qwen4-evidence-recovery/usage-check.json). All ordinary attempts requested Extra High with 896 thinking tokens and 1,536 total per foreground call. Each user turn had 90 seconds from submission to native completion or a required question. Agent startup was excluded. No human answered the test question cards. The smaller diagnostic requests used 320 thinking and 528 total tokens. No computer-wide network outage was induced.

Primary expectations and order were fixed before sampling. Scoring code was implemented during the runs. When a cancelled stream lacked a post-return diagnostic field, the driver resumed only unrun jobs. Original deadline misses were retained. The [exported primary](../../outputs/Qwen4-evidence-recovery/primary-sessions.json) and [follow-up receipts](../../outputs/Qwen4-evidence-recovery/transfer-sessions.json) retain the relevant tool outcomes and shortened quotations. The local verification kit checks the grades and separate review. These are engineering trials on one desktop, with no new flagship or laptop comparison.

**Next experiment.** Freeze the decision to answer or continue before seeing any new answers. Use matched unfamiliar sources with and without a consequential exception, an outdated version and a private decision. Compare ordinary completion against a short answer step after sufficient evidence. Exclude writes and ambiguous actions from automatic early completion. Measure correct jobs, wrong early stops, avoidable questions, lost acknowledgments, user-visible answer time and actual turn completion. Count every decision call. Preserve the existing independent release reserve.

Uses RustingStrata by Vasyl Trefilov.
