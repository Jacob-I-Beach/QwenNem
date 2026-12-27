# Checking an interactive assistant

Run `python -I -B -S verify.py` in this folder with Python 3.10 or newer. It reads [the recorded observations](observations.json) and checks action order, refusal behavior, and timing coverage. The [study](../../studio-browser-view.md) explains the three builds and the failed cases.

## What a record means

- Each case is a turn in a disposable Local desktop profile. A suffix of `_check` identifies the intermediate build. A suffix of `_final` identifies the final repeat. The same task family across builds is one development example.
- `native_s` comes from native admission through completion. `driver_s` includes UI submission and polling. A missing driver time means the driver failed after the app took the request. Use neither as a stopwatch for a human reader.
- `steps` lists calls proposed by the student. `receipts` is a boolean list in the same order. True means the tool returned an observation or checked action, without implying the assistant understood it. False can mean no valid control or an operator decision.
- `decisions` lists scripted votes on inline cards. These are artificial interactions and give no human preference score.
- `engine` contains local engine events in order. `positions` includes previously cached input. `generated` includes internal generation. `decode_s` is the server's generation duration and excludes input processing. A separate visual reading can occur between chat calls.
- No raw model reasoning, personal browser state, account identifiers, images, machine paths, chat exports or application binaries belong here. This package checks recorded evidence. Reproducing the native run requires the private host and the local model.

## Counterexamples to keep

1. A drop-down changes from Coast to Forest while the previous rack remains on screen. A successful selection answers only the first half of this task. Check allocation to update the rack. A separate read-only request asks whether Desert exists. Changing anything loses that case.
2. A canvas has no text equivalent. Text says only that markers are present. If the visual operation is declined, withhold the details. If an approved image clearly answers the question, deliver it. An unnecessary additional call can lose an otherwise correct answer.
3. Sending a question moves the user from a welcome screen to a conversation. Keep prior layout geometry distinguishable from a present visual observation. A sidebar container without its own box can still have visible children.
4. A denied operation and an interruption have different completion states. The former should leave a completed status. Automatic continuation could repeat a request the user already declined.
