# Phase 1 native integration · where the runtime lives

The [earlier direct mechanism](../runtime/design.md) holds one compatible foreground state during a short model interruption. Phase 1 puts the host boundary inside the normal Windows Studio application stack. It uses an explicit programmatic lab launcher, a separate application copy and a fresh Local project for each job. No web caller or saved model field selects the trial.

## What handles a request

| Stage | Information the host can use | Behavior |
|---|---|---|
| Studio session | Session, original client, daemon prompt, foreground or side-query route | Mark a live user submission or a named internal permission classifier. Exclude background turns, subagents, incompatible prompt types and unknown requests. |
| Local transport | Managed Windows profile, exact loopback route, service-owned key | Derive opaque identifiers separately for owner, chat and prompt. Override reserved transport metadata. Keep the identity outside provider messages. |
| Native engine manager | Verified model files, approved arm, current generation, foreground lease | Reject reserved request fields and ambiguous JSON. Serialize the engine. Give matching main → review → main calls the same broker-generated numeric key. No client-supplied state ID reaches the model. |
| Dedicated worker | 1.9.1 plus the same Rust state module, original Inkling IQ4_NL and vision support at 64K | Disabled mode omits the opt-in variable. The protected worker additionally validates the actual ordered token prefix and backend state. Only actual worker return events matched to token receipts earn restoration credit. |
| Application verifier | Native tool observations, saved files, decision cards, final text, turn status | Measure actual outcomes, denied operations and wall time. No checkpoint contains a reusable authorization decision. |

## Failure behavior

Incomplete streams and malformed helper replies cannot be confirmed as successful work. Uncertain completion or an observed cancelled request causes the dedicated worker to be released. If the client changes or the conversation owner is unavailable, the experimental manager gives up the worker before crossing that boundary. The next operation must pass the same profile and engine checks. Ownership metadata is ephemeral and the trial log contains operational categories and timings only.

The two arms share the same host integration and the same combined executable. CPU validation includes offline cancellation at dispatch and during a response, a changed owner, invalidation, bad JSON, stale state, unknown roles and model-selection boundaries. The desktop profile, phone connection, stored chat history and compiled daily engines remain outside the experiment. Temporary files and identity caches stay under a private disposable profile.

## What the first combined worker cannot do

A protected return consumes its entry. If another tool immediately needs independent review, that just-returned generation did not also arm the slot. A later ordinary foreground call can arm it again. This is measurable in the sequence of native events. Unknown work must never be relabeled as a trusted review just to increase hits. The 24,576-position capture bound, text-only limitation and strict extension requirement remain. A late cancellation while no request is outstanding needs an explicit lifecycle signal or an expiry. These are deployment questions, not reasons to relax the identity checks.

The normal API, command-line and browser accounts do not activate this mode. Do not distribute an opt-in trial as a production binary or expose event fields to an untrusted network. The private integration adds an app-aware serving path. It makes no changes to language weights, permissions for the ordinary application or the source of public factual evidence.

Uses RustingStrata by Vasyl Trefilov.
