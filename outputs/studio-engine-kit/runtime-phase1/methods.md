# How to read the measurements

## The comparison worth making

Start with the installed 1.8.6 reference and the combined 1.9.1 engine with protection enabled if the question is whether to switch. The installed engine already saves a fixed 12,288-position opening. It was copied into a separate Windows project with the same tool stack, its native prefix code, the daily client and verified original model. Phone handoff, desktop control and media supervision were left out. This supplemental control ran last. An adapter cannot claim to be faster in everyday use just because it fixed a regression in another engine.

For the narrower engineering question use the six runs on one 1.9.1 binary with protection disabled and enabled. The off arm receives the same host routing metadata and runs with the experimental switch absent. Neither arm gets the older disk-opening optimization. See the [frozen procedure](protocol.md) and [prompts and files](tasks.json). The first and last of the three pairs ran off first. The middle pair ran on first. These are three task templates with two public sources from the same publisher. The attempts share infrastructure, subject matter and graders. No independent release sample was used.

## Time and receipts

- **Whole job** is the native turn end timestamp minus its start. It includes model loading on demand, tool work, review, operator wait and any worker restart during that turn. It excludes starting the app, opening the project, selecting a model and checking the result afterward. Driver seconds include some of those interface delays around submit and collection. These clocks are separate.
- **First review through return** uses the client API event time at the end of the first review minus that review's duration as the inferred start. The end is the completion timestamp of the next main model request, which may itself request another tool. It includes time spent generating. This analysis window was defined when inspecting the logs. It is shorter than the full interrupted task when further actions occur.
- **Input on return** is the engine prefill time for the first main request after that review. It excludes decoding and separate helper work. Rounding per request to milliseconds can change sums by a few milliseconds. Reuse counts measure positions across separate requests. They do not extend the model window.
- **Service timing** covers the managed request after worker selection. **Model timing** uses the client API timer. **Tool windows** can contain model work, including permission review. Never sum overlapping clocks. The first visible offset recorded by the client can refer to progress or a tool request. We did not measure first usable information at the display.
- **Device memory** and temperature are whole-device samples roughly three seconds apart. Available RAM is the minimum sampled host reading. These measures cannot exclude brief higher peaks. File snapshots cover the designated workspace before and after, with additional readbacks. They cannot prove that no temporary write occurred elsewhere.

## Recorded fields

In results.json each record describes a single attempt. Event 1 asks to arm the foreground, 2 is an eligible interruption, 3 requests restoration, 0 carries no protected state and null is the earlier reference. Event numbers record broker intent even when protection is off. Only a positive worker return corroborated by an engine receipt counts. In slot.copies, n counts serialized bytes. In slot.hits, n counts positions. The installed engine reports ordinary reuse in requests, never as an experimental hit. Each classifier is tagged by Studio telemetry. Native classifier decisions and the limited, individually reviewed test approvals are distinguished by the tool records. A generated phrase that sounds like approval never grants permission.

The committed records contain the synthetic final replies, operation categories, source fingerprints when available and file hashes. The private reducer joins the session recording, API events, engine usage, returned positions, worker events where available, tool outcomes, and independent file reads. The offline validator checks internal consistency from that boundary. It does not replay the GPU or independently attest to private logs.

## Evidence and scope

Use the source for the positive leap-second ceiling and normal maximum. [RFC 3339 §5.7](https://www.rfc-editor.org/rfc/rfc3339.html#section-5.7) The status job uses the heading for code 418. [RFC 9110 §15.5.19](https://www.rfc-editor.org/rfc/rfc9110.html#section-15.5.19) The supplemental chain follows the predecessor relationships declared in the official headers. [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259.html) · [RFC 7159](https://www.rfc-editor.org/rfc/rfc7159.html)

All projects in this bundle are now exposed development data. The run used no hosted teachers or rentals. No training examples or votes are inferred from tool approvals, automated tests or the operator's decisions.

Uses RustingStrata by Vasyl Trefilov.

## Revision boundaries

The first six runs shared the frozen client and combined-engine identity in identity.json. The installed reference is a separate copy. The two-source comparison, HTTP repetition and explicit file check used the second experimental build. It preserves worker residency for a fully delivered output-limit review without interpreting it as consent. Its renewed mode additionally arms a fresh revision after a successful restore. The corrected lookup used the same second build with an updated evidence module. Stopping, switching and the first denial tests are separate controls. The first reconnect check matched the sidebar text on a welcome screen. Only the subsequent selected-chat check demonstrates restoration. The data retains both observations.

The report replaces one local fixture path with its basename and omits the long unsolicited quotation in the slower two-source reply. The requested identifiers, links and conclusion are retained. The time and token receipts include the entire reply. The pass on that row describes required facts, source links and unchanged files. The repeated work and excessive quotation hurt delivery quality.

Final code review tightened parsing of engine replies, handling of unconfirmed user queues, title and table evidence, and isolation of auxiliary routes. Those changes were checked on CPU after the timed runs. They are outside the GPU comparison. The timed builds suppressed the phone handoff and media supervisor but still carried local media environment settings. No media jobs or remote sessions were used in any timed task. The subsequent text-only launcher omits those settings and pairing and disables general remote activation. It retains the local state directory. Media-gated auxiliary routes including memory, window selection and actions therefore require separate qualification. Only the private test launcher selects the trial.
