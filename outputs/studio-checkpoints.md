# Studio checkpoints and interactive results

December 20, 2026 · Local CPU verification · [Timing baseline](studio-engines.md) · [Engine experiment](studio-engine-kit/idle/README.md)

**The daily app received the interface changes only.** It retains RustingStrata 1.8.0, Q8 history, 135,168 positions, a 2,048-token batch and one draft. A separately packaged Windows Study build uses a modified RustingStrata 1.8.6 with a 4,096-token batch, two drafts and a 4,096 MiB RAM history. Its GPU acceptance test is pending. No new inference-speed claim, weight change, hosted comparison or rental.

## Why change checkpointing?

The earlier isolated large-batch test took 82.28 seconds to finish a 39-token update while a multi-GiB snapshot was being rewritten. Disabling persistent snapshots cut the measured time to 1.21 seconds on one replay. The default code calls the synchronous save path while preparing or parking a prompt. RAM-only loses the ability to resume a computational prefix after the process exits. Chat history has separate storage.

The trial disables the synchronous prompt-file path. After eight seconds without an active chat, it can capture one long prefix. A minimum length and growth step of 4,096 tokens avoids saving on every small extension. Available room in parked history and a 2,048 MiB payload ceiling bound admission. The writer owns one host copy. An arriving foreground request can cancel the disk writer at a write boundary. Only a completed, flushed and synchronized file can replace its predecessor. An interrupted session may lose recent computational progress. Startup discards abandoned staging files and attempts to reload the prior checkpoint.

When available, prefer the prefix before the generated reply. Rendering only the visible answer can invalidate tokens associated with a longer internal generation. No cache reuse is forced across different effort headers. Loading a file does not by itself establish that the next request will reuse it. The Study indicator separates the most recent checkpoint status from the number of tokens reused and read on the last engine request across trial chats.

**Limits.** A GPU-to-host snapshot still runs synchronously on the engine thread after the idle interval. An arrival during that copy or while storage is already saturated can still wait. The cap is an admission check against current cache occupancy, not an operating-system memory guarantee. The experiment saves one computational prefix. Another long conversation can replace it. An abrupt close before the next idle interval does not force a final costly save.

## Scope of the experiment

- The trial reserves a dedicated loopback address, an ephemeral local key and its own home, browser data, workspace, history, cache, slots and logs. A competing listener prevents startup. The normal daily profile retains phone wake, accounts, media and saved preferences. The trial excludes account connections, remote listeners, automatic media supervision and background memory extraction. This is profile separation, not an OS sandbox.
- A checkpoint filename includes an identity derived from the engine binary, settings and local model file paths, sizes and timestamps. The engine also checks its persisted state format. Treat a replacement that preserves model metadata as a new experiment and use a fresh cache location.
- The regular UI and trial both keep a verified bundled interactive view outside the work disclosure. Prior revisions are compact, with the original detail and navigation retained. Ordinary third-party app behavior is unchanged. Multiple market quotes from one turn now share a selectable comparison. Symbols, markets, currencies and time ranges stay distinct.
- The bundled renderer can accept exact changes to a recently rendered view or reuse unchanged fields. It keeps at most eight templates per server process, requires matching invocation identity and card ID, and expands updates before normal size and interpreter checks. Missing, expired or ambiguous targets require a full document. A restarted process may have an empty template cache. Game continuations request one turn, with coaching reserved for user questions. Previously stored cards can still carry their original control text.

## What ran on CPU

The Windows host, generated UI and trial engine were built in separate locations. Five Rust tests covered format, prior-file preservation, a blocked writer, coalescing and successful publication. Twenty-three Windows host and lifecycle tests, 134 generated-view checks, 423 targeted web-shell tests and a trial remote-listener rejection check passed. The installed chat surface was replayed from a disposable copy with the inference connection disabled. A loopback-only stub completed one authenticated trial prompt in a software-rendered browser. Native GPU startup, end-to-end restart and physical phone behavior were not measured.

## Acceptance run on the 4060

1. Start isolated copies of the daily control, the unmodified 1.8.6 RAM configuration and the Study candidate one at a time. Use fresh synthetic workspaces and the same output contract. Preserve the original daily cache and preferences.
2. Read the [dispatch and concert fixtures](studio-engine-kit/fixtures.py) at 128K with a fixed reasoning mode. Grade the complete first answer and both follow-ups. Record time spent reading, writing, waiting for storage, peak memory, and actual cached tokens. Repeat in reverse order.
3. Interrupt during a staged write and verify the previous file. Restart and compare reuse with an intact warm slot. Test an early document correction, a changed reasoning level, an unrelated project and returning to the previous project. Check that no stale fact, card or work state crosses sessions.
4. Require comparable first-pass accuracy and actual latency improvement. Confirm a synthetic visual input and explicit tool use. Keep the daily engine unchanged until the trial has a reliable recovery path. Compare compact interactive updates against full rewrites on fresh games with a legal-position check. Track time and unsolicited hints independently.

Uses RustingStrata by Vasyl Trefilov.
