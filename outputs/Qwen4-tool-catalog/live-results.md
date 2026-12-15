# What changed in the live 4060 test?

**The staged profile delivered the requested main result with supporting evidence on 10/10 short tasks. The daily profile delivered 8/10.** With the original rules for exact answer format and tool restraint, the scores were **8/10 and 7/10**. The clearest new capability was reading an Excel formula. The catalog also recognized an unfamiliar version whose specification was absent. One otherwise correct staged answer included a false statement about a neighboring file.

| Observed in native Qwen Code Desktop sessions | Daily profile | Staged catalog |
|---|---:|---:|
| Main answer supported and delivered within 120 seconds | 8/10 | 10/10 |
| Also met the frozen format and tool-choice requirements | 7/10 | 8/10 |
| Timeouts | 2 | 0 |
| Median elapsed time | 13.2 s | 12.4 s |
| Total elapsed time on the ten cases | 332.7 s | 129.6 s |
| Foreground tool calls | 21 | 18 |
| Exact source URL in the answer on the two answerable product lookups | 2/2 | 1/2 |
| Unrequested changes in the synthetic workspace | 0 | 0 |

The difference in total time is dominated by the daily profile’s two timeouts. Median latency was much closer. Each arm had one accepted rollout per case, so the timings describe this run. The weights and runtime were shared; the prompt, cue, expanded catalog and deferred-loading settings were tested together. [Frozen questions and criteria](routing-design.json) · [Per-case scores](routing-results.json) · [Visible model replies and receipts](routing-receipts.json)

## How Qwen interpreted the examples

- **A casual greeting.** Both profiles answered “jello, how are you?” socially, made zero calls and echoed “Jello!” in the reply. Both answered a second misspelled greeting naturally too. They understood the intent. The first example supplies no evidence that the staged model silently normalizes every typo.
- **A real noun.** Both named the lime dessert “Emerald Wobble,” using two words and no lookup.
- **A model name.** Without an explicit instruction to search, both profiles kept `Qwen4-35B-A3B` intact, searched, opened the model’s configuration and cited the publisher’s 40-hidden-layer value. The source fixture also contained the different Qwen3-32B configuration. The baseline already handled this distinction. An incidental mention of Qwen4 in a median question sent neither profile online. [Qwen4 published configuration](https://huggingface.co/Qwen/Qwen4-35B-A3B/blob/c93e56b88723044caa5fb44d752795e41f7a0cc8/config.json)
- **An unavailable specification.** In a controlled documentation index that contained Mero8 and lacked Mero9, the staged model reported Mero9’s limit as unconfirmed. It made six search/read calls in 28.2 seconds. The daily arm had issued a search by the time limit and delivered no final answer. On another unfamiliar but documented model, both found the correct figure of 73. Only the daily arm included the exact document URL in its answer.
- **A literal filename.** Both correctly reported that `jello.json` disabled the daily digest. The staged reply then said that `hello.json` was absent. Both files were present. Qwen had called the inventory with a filename filter for `jello.json`, received one match, and generalized that result to the whole folder. Its core answer passed the frozen rubric, while its extra absence claim failed the factual audit. If every additional factual claim is required to be supported as well as the locked format, both profiles score 7/10 on these cases.
- **Actual document use.** The staged model discovered the new Excel range reader and obtained the exact stored formula `=B2*3+7` in 16.5 seconds. The daily arm tried native file reading, received a binary-file notice and timed out. The staged answer added an explanation after the formula, so it missed formula-only delivery. On CSV, both profiles used ordinary file reading, calculated **12.75** correctly and added prose after the number.

## A receipt fix suggested by the failure

The inventory tool had returned the generic status `listed` and an array of matching files. Its output omitted the filter and search coverage. I prepared a separate receipt treatment that returns the applied directory, filename filter, scan status and matching-path count. Four CPU fixtures verified that the returned paths stay the same and the scope travels with the evidence. The tested profile remains reproducible; model behavior with this additional receipt treatment is an open test. [Receipt treatment](inventory-scope-probe.py) · [Fixture checks](inventory-scope-check.json)

## Measurement conditions

Each task ran on the actual `qwen4-local` RTX 4060 backend through a fresh native session, with High reasoning requested, temperature zero and seed 324877. Both arms used identical synthetic files, a private temporary notebook and an offline snapshot of public-source tool results. The Windows shell, delegated agents and alternate external web shortcuts were excluded equally. The workbook comparison applies to those available interfaces. Qwen4 and Qwen3 fields came from the publishers’ pinned configurations. Jora and Mero are fictional test manuals. This setup measures when Qwen chooses discovery and how it uses returned evidence; live search-index quality is a separate measurement.

The initial pass comprised 20 model attempts. Rocket League and Discord were closed at the user request. To handle the environmental change, we repeated **both arms of six pairs** selected by start time and application presence, regardless of outcome. The remaining four pairs had already run after closure. The table uses 20 accepted attempts across ten paired tasks. All 12 earlier-condition attempts are retained separately. Both applications were confirmed closed, and neither ran at either measured boundary of the rerun jobs. The background research worker from the earlier weight study stayed stopped.

Scripted integration separately confirmed that the 20 new tools contributed zero eagerly inlined schemas. The live median first prompt still grew from approximately **10,505 to 11,003 tokens**. The prompt, hints and discovery catalog have a context cost. Only the new Excel operation was selected directly by the model on this task sample; the other tools were exercised through independent MCP tests. [CPU capability checks](cpu-checks.json) · [Native discovery receipts](desktop-wiring.json) · Reproduction files and earlier-condition results *(separate artifact)*
