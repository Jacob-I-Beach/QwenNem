# Recheck Studio Runtime Phase 4

[Open the offline viewer](index.html) · [Read the decision](../../studio-runtime-phase4.md) · [Study protocol](protocol.md) · [Methods and limits](methods.md)

Run `python -I -B -S validate.py` from this directory with Python 3.10 or later. Standard library only. It checks the published evidence, including paired input fingerprints, native cache counts, complete turns, partial runs, ranking, ordering and the data embedded in the viewer. It runs without the app, network, any model or a GPU.

| Record | Meaning |
|---|---|
| [dialogue](dialogue.json), [turns](turns.json) and [protocol cases](protocol-cases.json) | Synthetic user prompts and reduced metadata for nine completed conversations, with repeated variants and direct control messages. 61 turns, 66 foreground model requests, 15 auxiliary reviews. A separate set of 19 request-boundary checks uses markers. |
| [first stop](stopped.json), [intermediate stop](intermediate.json) and [last replay](page.json) | Two additional public attempts reached a limit of 12 returned tools. Calls still awaiting a result are separate. First answer and later overclaim have distinct grades. |
| [entity](entity.json) | Scores on 28 initial, eight additional and 22 lowercase prompts. Each group includes no-target controls. Identical digests within each set. The first lowercase candidate preceded review. Later passes use known tasks. |
| [public questions](public-queries.json), [leads](ranked.json) and [rendered test](rendered.json) | Paired discovery on public queries and a separate synthetic page extraction check. The public set includes reused development cases. The meaning of a claim cannot be proved from the host score. |
| [build identifiers](build.json), [input generator](fixtures.py) and [engine receipts](engine.json) | Two new synthetic ledgers on three engine configurations. Static inert tool declarations, no performed operations. Within each ledger, every arm shares the same ordered request fingerprints. |

These are reduced, self-consistency checks. They cannot reproduce private implementation details or rerun native inference. Raw private logs, device addresses, credential material, provider pages, full conversation exports and the separate evaluation reserve are excluded. The new user prompts are test fixtures. They were never ballots or training labels.
