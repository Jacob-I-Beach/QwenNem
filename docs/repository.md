# What the repository contains

**Current identity.** Teleonomic is the research organization. Asterwick is the application. See [Phase 7.0](../outputs/asterwick-phase7.md) and the [migration boundaries](../outputs/asterwick/architecture.md). The existing repository URL, earlier executable names and all original study IDs retain historical meaning.

## Origin

The starting snapshot was prepared on December 15, 2026 from the Qwen'Nem research handoff. The review export was the base. Selected project source files, license notices and checksum lists were added from the local research copy. The original deployment and the Downloads handoff remain separate. This checkout has its own Git history. Changes in those other folders do not automatically appear here.

## Layout and verification

[Source-to-study map and replay limits](replication.md) · [Earlier project history](history.md) · [Independent reproduction](reproduction.md)

The relative paths in the research tree preserve relationships between experiments. The most useful entry points are the [study map](studies.md), the [agent baseline](../outputs/Qwen4-program/report.md) and the [evidence-policy report](../outputs/Qwen4-evidence-policy/report.md).

- The [initial reasoning comparison](../outputs/Qwen4-phase-two/README.md), [adaptive replication](../outputs/Qwen4-evidence-policy/README.md) and [live assessment](../outputs/Qwen4-live-assessment/README.md) keep the exact bytes identified in their SHA-256 lists. The code inside a kit records the implementation tested. The corresponding working source can evolve independently.
- The baseline verifier checks the released 720-entry catalog, its teaching labels and the experiment results. It reports that source-history verification is unavailable. The historical text examples and personal feedback exports were deliberately excluded.
- Older records originate from the filtered review handoff. Names and local paths may be generalized. Legacy hashes may describe the original local files. Links to unavailable artifacts are marked where practical. The local viewer index is checked by the offline verifier.
- The source code under the Windows application and research directories is for inspection and controlled reproduction. Some scripts expect a prebuilt runtime, SDKs, licensed data, previous experiment folders or services on the original host. The set of Desktop source changes is a partial working tree. There is no automatic installer in this release.

## What stays local

The application profile, private messages, operator feedback records, credentials, model weights, generated media, downloaded software, compiler caches, personal endpoints and hidden evaluation projects stay local. The repository retains anonymized findings, synthetic agent sessions and selected public evidence. An exposed task belongs to development in later rounds.

## Keeping the research useful

1. Keep an immutable copy of each completed experiment. Give changed prompts, graders or runtime behavior a new version.
2. Compare input fingerprints, tool observations and placement before interpreting differences. Separate a model decision from an application intervention.
3. Check saved artifacts, factual support, handoff format, latency, side effects and user effort independently.
4. Use a fresh task family when deciding whether to deploy an improvement. Keep the baseline and a rollback path.

Uses RustingStrata by Vasyl Trefilov.
