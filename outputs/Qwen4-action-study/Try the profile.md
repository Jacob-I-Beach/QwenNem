# Optional Role Trial in Qwen Code Desktop

The existing **Open Role Trial.cmd** now selects the multi-turn experiment. If you want to try it, first save any work and close the normal Qwen Code Desktop window. Start the trial from its existing shortcut. The ordinary shortcut still launches your original configuration. Switching back requires closing the trial normally first. Both use the same local model and Desktop executable. The trial has its own profile and notebook and retains the earlier trial workspace. It is separate from the regular profile. The regular phone path has not been changed.

The updated mode provides three short examples and a pending-message check before supported file and memory changes. It can pause a proposed operation if a new user instruction is already waiting in the agent queue. It can also pause an action the user merely reconfirmed. It cannot undo completed writes, cover every tool or protect a write that already passed the check. The hook records a hashed session ID, pending flag and version in the trial profile. It does not write message text into those records.

For the previous short role guide, launch the PowerShell script in this folder with the -GuideOnly option. That mode skips the queue instrumentation. If the installed Desktop runtime changes, the experimental launcher checks the pinned module and may stop. Use the ordinary shortcut or the guide-only option in that case. The trial is not a sandbox for real work.

I checked both launcher branches in validation mode and loaded the installed trial hooks through a disposable Desktop agent. I did not use your visible window. [What the tests covered](../Qwen4-turns/report.md) · [Interactive results](../Qwen4-turns/explorer.html)

## Public research with a local fallback

Role Trial now tries online search or a live source read by default when Qwen chooses the workbench’s public research tools. A failed route can return a saved public excerpt with its original URL and retrieval time. Published search terms and requested URLs leave the PC. Keep personal details in local files or notes. An empty search, an unreachable source and an outdated saved result have different meanings.

The small index starts with six reference pages. Later eligible reads can add excerpts from selected public sites. For these two tools, use the offline_only argument or place an empty file named offline-sources.flag in trial-profile before use. Removing that flag restores the usual behavior. This is limited to the two workbench research tools. Other tools have their own network behavior.

The new conflict check and early answer experiment remain in the lab. GuideOnly also skips the new research route. [Evidence, retries and undo](../Qwen4-evidence-recovery/report.md) · [Compare examples](../Qwen4-evidence-recovery/explorer.html)

## Checking a saved function

The optional trial now includes check_saved_function. Qwen can run a short workspace Python function against example inputs. The checker reports its file hash and actual results. A mismatch includes the failing inputs and expected value. Ask for checks of the saved file if you need them. The normal approval classifier still applies. The guest cannot access the host project or network. It receives a single small module, with no sibling imports. The function must be self-contained. The current scope covers simple root-level filenames, up to 4,200 bytes and 16 short test cases. Any test can carry a wrong expectation.

A limited mixed-request rule also recognizes a direct instruction to put an artifact in one named new file after a question. The normal permission and pending-message checks still apply. It covers a subset of phrasings. The additional coaching prompt remains experimental. Close the trial and use the ordinary launcher to return to daily behavior. The guide-only option also skips these additions.

[Experiment, known limitations and verification](../Qwen4-initiative/report.md) · Optional review *(separate artifact)*

Uses RustingStrata by Vasyl Trefilov.
