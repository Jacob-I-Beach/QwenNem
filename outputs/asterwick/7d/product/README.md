# Can I switch models and keep my draft?

**Asterwick by Teleonomic · Phase 7D**

[Competing products and a test that could change our minds](alternatives.md) · [Independent beta protocol](beta.md) · [Distribution review](distribution.md)

An editor approves a draft. The save leaves no confirmation. From a phone, the editor switches models and asks to continue. The next assistant should find the latest draft, preserve any manual changes and say what remains undecided. If the first save used up permission, a missing file calls for a new decision. With fresh permission it should actually save.

That last distinction matters. In [7C](../../../asterwick-7c.md), Qwen proposed another write after inspecting an absent file in **10 of 12** spent-approval trials. Two attempts hit the generation limit. The host blocked the repeats. On each worker the structured handoff also lost one legitimate creation, from 6/6 with the memo to 5/6. The test covered one operation on one PC. Whether a different assistant or a real model switch would fare better is open.

## Try the model picker logic offline

With Python 3.11 or newer, run the checks from this directory. The second command prints an example with three possible outcomes for one switch.

```sh
python -I -B -S validate.py
python -I -B -S validate.py --example
```

The [17 tests](validate.py) use invented profiles, byte strings and capacities. The [planner](onboarding.py) reads no model files, queries no device and makes no calls to a worker. Nothing here installs the app or changes a preference.

| What changes | Expected result |
|---|---|
| No models, unknown files or an incomplete copy | Stay in setup. An exact, enabled addition appears on the next inventory update. |
| A matching successor arrives | Offer the upgrade. Keep the saved choice until the user selects it and a fresh readiness check succeeds. |
| The saved model disappears | Keep the project and ask for a choice. No silent fallback to another model or provider. |
| The user replaces one worker | Recheck actual free resources after release. Never budget assumed savings. |
| The user wants both resident | Require separate evidence for the exact pair, workload and host. Check both workers at readiness. |
| The trial fails | Keep the prior selection. Report restoration only after a separate successful probe, otherwise pause. |

`trial-only` means the synthetic example permits a supervised test. It makes no claim about fit, speed, safety or user permission. A production host still owes trustworthy inventory, fresh measurements, single-use attempt IDs, cancellation, real rollback and a final check at dispatch. The project journal owns task continuity separately. [Application contract](../../architecture.md) · [7D procedure](../protocol.md) · [Existing profile requirements](../../../studio-engine-kit/portable-profiles/profiles.md)

Uses RustingStrata by Vasyl Trefilov.
