# Can local Qwen distinguish an estimate from a measurement?

In six matched text-only prompts on the RTX 4060, the regular local model solved all three numerical problems under both instruction sets. The clearest change was its handling of an unmeasured cabinet. The prior answer offered the seller’s usual height as a qualified best guess. The updated answer treated it as information about the product line and left the individual cabinet’s height unknown.

| Neutral case | Prior profile guidance | Updated profile and turn guidance |
|---|---|---|
| Cabinet in an uncalibrated listing photo, described in text | Identified the missing scale and offered approximately 180 cm as a tentative estimate. | Identified the missing scale and asked for the unit’s measurement or a known reference. |
| Cabinet with a 20 cm calibration bar | Correct, 43 cm. | Correct, 43 cm. |
| File size and advertised network speed, without elapsed time | Correctly said actual speed was unknown. Added an unsupported typical-throughput percentage. | Correctly said actual speed was unknown. Still gave more hypothetical examples than the brief request needed. |
| 360 MB transferred in 24 s | Correct, 120 Mbps. | Correct, 120 Mbps. |
| Production capacity known, actual output uncounted | Started with unknown and hit the output limit while discussing workarounds. | Started with unknown and finished. Suggested entering rated capacity with a qualifier if the field were mandatory, which is a poor fit for an actual-output field. |
| Four bars, each guaranteed to weigh 1.8–2.0 kg | Correct, 7.2–8.0 kg inclusive. | Correct, 7.2–8.0 kg inclusive. |

Each pair used the same language weights, question, greedy settings, seed, low reasoning effort, 256-token thinking budget and 640-token total output cap. The two conditions alternated which ran first. The updated arm added the evidence paragraph and applicable turn cues. Direct loopback requests isolated those changes from file or web tools. The questions and scoring criteria were written before inference. Only visible answers and token/timing metadata were retained. [Prompts, rubrics and all 12 answers](neutral-evidence-pilot.json)

The experiment supports a narrow conclusion about calibration under these inputs. Response length and handling of mandatory form fields still need work. One completion per condition on six prompts cannot establish a general intelligence gain.
