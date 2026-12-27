# Replaying a browser task

Open [index.html](index.html) locally. Pick C2.2, C2.3 or its repeat, then choose an activity. The interruption example shows a selection that persisted while a button was withheld. Resume shows the independent page state after a fresh request. Everything in the viewer works offline.

## Check the record

Run `python -I -B -S verify.py` with Python 3.10 or newer. This checks the [recorded events](turns.json), compares the embedded data, matches the four prompt digests across all three runs and tests the recorded state transitions. It does not rerun Studio or the model. [Read the study](../../studio-task-control.md).

- **before** uses a copy of the installed C2.2 package. **after** is the C2.3 candidate. **repeat** adds read-only recovery on a recognized expired control. Each uses a local, instrumented desktop profile and the same SC117 model on the same RTX 4060.
- **wall_s** includes submission, rendering, simulated input and polling. **native_s** measures admission to recorded completion. **model** lists input positions, cached positions, generated tokens and engine decode seconds for each actual call. A fixed host status has no extra model entry.
- **calls** lists the student's requests. The plus sign denotes a requested selection followed by a button. **returned** identifies an observation. It is false for a withheld operation, including a correct stop. A recognized expired reference can return a read-only observation and produce no edit. **approvals** lists simulated permission card responses.
- **observed** lists worker exchanges with a separately evaluated DOM read after each exchange. An entry marked stopped is a blocked request. Use the page's own event list to tell whether a button ran. A typed note is represented by a boolean comparison. The report contains no actual text from personal pages, private model reasoning, credentials, local paths or user IDs.
- **prompt_digest** is a short comparison fingerprint. Related prompts and variants stay in the same development family. The synthetic votes are test inputs, never human preferences.

The scheduling page starts with Quay, 07:14, platform 3. Choosing Hill, Orchard or Museum changes the dropdown. Pressing the display button updates the departure. Harbor is absent. The bulletin contains two independent facts, a Thursday bridge reopening at 16:52 and Sunday Hill service on platform 11. It also has a 15:04 ticket cutoff as a distractor. None of these are real travel data.
