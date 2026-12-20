# Studio for Windows · Application and process ownership

December 19, 2026 · 32 GB system RAM, 8 GB RTX 4060

**[December 20 follow-up](studio-native-handoff.md)** · The native switch, first cold model load, owned shutdown and paired iPhone handoff have now been verified. The following is the original build record.

## Decision

Use the installed Windows host as the primary entry point. Start agent workers on demand. Keep the original model, context allocation and full default tool list. Preserve the older clients as a compatibility path for private phone wake, native video, image generation and their private history until each migration is tested.

The new window is a WinForms executable with an embedded [WebView2 control](https://learn.microsoft.com/en-us/microsoft-edge/webview2/get-started/winforms). The existing Studio interface, service and local tools are packaged alongside it. The packaging includes Node and Python. Windows still needs the WebView2 Runtime and .NET Framework. Model files remain in place. The native app manages an authenticated loopback listener, with its launch credential passed over a private pipe. It does not require a separate browser tab or a manual web server command. This is an unsigned local installation.

## Why the older machine stayed busy

Three environments were running. The former Windows client, the custom development server and the later Studio preview shared the PC with one model engine. In two short samples the custom development server spent 0.93–0.99 logical CPU cores. Its main thread accounted for nearly all of that activity. There was no active client or agent child in the observed interval.

I started an isolated server from the same legacy checkout and sampled its Node process before, during and after a disposable browser visit. The isolated run had a temporary profile, no real inference and no external tools. That configuration does not reproduce all of the original launch conditions.

| Process | CPU cores after browser close | Other I/O operations per second |
|---|---:|---:|
| Original long-lived server | 0.982 | 420,054 |
| Clean server from the older checkout | 0.003 | 8 |

The original launch command waits for an independent stop after opening a browser. That explains how a server stays resident. The clean comparison did not reproduce the CPU loop. Most of the original time was spent in kernel calls, with very few ordinary reads or writes. The exact triggering event and Windows call remain unknown. The isolated legacy test reported an unclean child shutdown. Its managed test processes were subsequently verified gone.

## Resource experiment

Each native sample used its own temporary welcome page with a mock inference destination. Model memory is excluded. Each measurement covered about eight seconds after the composer loaded.

| Native startup | Private resident memory | Background agent workers | Tool processes |
|---|---:|---:|---:|
| Eager | 639.4 MiB | 2 | 5 |
| On demand | 313.1 MiB | 0 | 0 |

The observed difference was 326.3 MiB, about 51%. Memory can rise when the first actual chat starts. The smaller startup moved work to first use. In separate synthetic runs one first prompt took roughly two seconds longer to reach the agent. These figures are single-machine observations. Check multiple cold and warm openings before treating them as stable performance guarantees.

## Verification

The packaged window displayed a synthetic reply, preserved an appearance choice, received a second activation and shut down its helper tree. An interrupted startup test found no remaining worker after the cleanup interval. Two independent idle measurements left no owned children. A real local arithmetic check on the installed build returned the correct 221 for 17 × 13. The shared model remained available after exit. An isolated test project also passed through the packaged Python test runner.

The native launcher uses the existing profile locks and separates Local from Connected. Opening another launch mode requires finishing the current window. Its model starter checks for a matching existing listener first. A new owned model gets separate runtime state and a private Windows job. Mock tests exercised refusal, cancellation, incorrect model identity and the ownership paths. Actual first load on an otherwise empty GPU still needs independent verification. No private conversation migration, real provider authorization or Tailscale handoff occurred in this experiment.

The previous launchers were backed up and their restoration was checked before installing the native shortcuts. Keep the earlier installation available until real profile handoff, model lifecycle and phone access are all verified together.

[Studio history](studio-status.md) · [Context experiment](studio-context-audit.md) · [Master roadmap](local-AI-master-roadmap.md)
