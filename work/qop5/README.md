# Choosing the right final format in Qwen Code Desktop

This archive contains the measured synthetic trial, the Python selector, a local classification menu, a later output-only renderer, scoring rules, original synthetic task files, tool and answer receipts, and offline inspection code. Uses RustingStrata by Vasyl Trefilov.

## Verify the exported results

Extract the archive. At its root run `python -B -S work/qop5/audit.py` with a current Python 3 and assertions enabled. This is an offline consistency check. It reads saved synthetic task inputs and receipts, rechecks the triggered formats, recomputes the grades, reviews file hashes and checks the source locks. It cannot rerun a prior GPU generation from a hash. No model, account or outside service is required for this check.

Open `outputs/Qwen4-auto-format/explorer.html` locally. It reads embedded data and sends no requests. The numeric codes identify synthetic tasks. Within each of the first 18 cases the three arms are A, ordinary Qwen, S, an automatic CPU rule, and M, the manually provided type. The timing starts at native prompt submission. It includes tool use, inference and waits through the recorded native completion, question or 90-second deadline. A separate menu prompt tests what Qwen itself would choose. It did not drive the three arms. A later experiment uses 10 different tasks with a single actual session each. Its unformatted and delivered answers are paired observations on the same path.

## Boundaries

The live trial used a pinned Windows Qwen Code Desktop agent daemon in separate temporary projects on a loopback-only route with isolated notes, user state and scope checks. It did not operate the visible app or modify the installed profile. The saved sessions include tool arguments, results, visible synthetic replies and numeric usage. Any code in a recorded calculation is data. The offline verification does not run model-written commands. The scorer keeps deadlines, final format, evidence and file scope separate.

The analysis scripts and locked dependencies record the setup. The launcher and native benchmark helpers are source snapshots. Live execution requires the original Windows research workspace, Desktop build, GPU service, local tools and dependencies. The archive excludes model weights, application binaries, secrets, personal chat history and user media. Previous studies linked in the report live in the full workspace. The packaged reports are a research snapshot. No adapter or daily release is installed.

The native trial used the ordinary local RustingStrata runtime. The included LICENSE.md identifies the original author and covers RustingStrata. No engine source or engine modifications are required to run the offline checks.
