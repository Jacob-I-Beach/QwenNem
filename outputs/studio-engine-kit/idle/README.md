# Idle checkpoint experiment

Uses RustingStrata by Vasyl Trefilov.

[Studio trial report](../../studio-checkpoints.md) · [Engine patch](studio.patch) · [RustingStrata License 1.0](LICENSE.md)

The [upstream 1.8.6 source](https://github.com/RustingStudio/RustingStrata/tree/55905881ac20e52de28438e4883c3a0daf41da86) is the base. The patch is a modification under the same license. It adds opt-in idle checkpoint admission, a pre-reply history path for compatible prefix recovery, one cancellable CPU writer, numeric status events and five CPU tests. The underlying model and weights are external. This directory contains no model binary or session data.

## Reproduction on a CPU

In a clean source checkout at revision `55905881ac20e52de28438e4883c3a0daf41da86` using LF endings, run the following with the absolute patch path. Use a compatible Rust compiler and the upstream locked dependencies.

```sh
git apply --check /path/to/studio.patch
git apply /path/to/studio.patch
cargo test --locked --lib studio_checkpoint -- --test-threads=1
cargo build --locked --release --bin rustingstrata
```

The test filter matters because the rest of the upstream suite includes GPU tests. The SHA-256 of the patch with LF endings is `c439f82d3c88f32e5fa03885ed4d4fc9db89980747978d9034685920c7df40b4`. A clean application to the three relevant source paths was checked against the locally compiled source.

## Behavior and remaining risks

Only a single-slot GPU serving process with a dedicated absolute `STRATA_STUDIO_CHECKPOINT` path, no synchronous prompt cache and no distributed worker enters the experimental path. Give each engine, model, precision, access scope and profile its own location. Checkpoints contain sensitive, reconstructible token history. Keep them private. The file format stays compatible with the upstream reader. No arbitrary path should come from a chat or tool call.

The Windows trial sets its own authentication and separate local state before engine launch. RAM history works independently of the file. The last confirmed file stays usable if an attempted save fails before replacement. Removing or clearing conversation history is a separate operation. Never share a cache with the daily app. The load status is separate from the actual next prefix hit. The physical restart, sustained latency and interruption measurements in the [test plan](../../studio-checkpoints.md#acceptance-run-on-the-4060) remain open.
