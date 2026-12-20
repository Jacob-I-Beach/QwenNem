# Studio Local media on the RTX 4060

December 20, 2026 · Phase B field check · Windows · 8 GB RTX 4060 and 32 GB RAM

**Studio delivered both image models in the same conversation, remembered the selected model for a variation and read a new image and a short video locally.** SC117, its vision projector, sampling controls, 135,168 positions and parked history stayed in place. The image pipelines use the existing local weights. No fine-tuning, hosted teacher calls or rentals were involved.

## What changed

- Start with **+ → Create image** or send a direct request such as “Create an image of a lighthouse on a rocky shore.” An unspecified visual style gives a choice between Z-Image Photo and WAI Illustrious. An explicit pipeline or a clear photographic or anime request can skip the picker.
- The direct path handles a single recognized text request. It uses the submitted description. Advice, multi-part jobs, analysis of an attachment, ambiguous follow-ups and unsupported phrasings can stay in ordinary conversation. Only an immediate variation of a completed card can inherit the prior description and model. A variation is a fresh text-to-image render. It can change composition or lose a detail.
- The card shows progress, cancellation, recoverable failure and the actual PNG. A download uses those same bytes. **Ask about image** places the output in the draft for a question. It takes a user submission for the model to inspect the pixels. The job record is independent of visual understanding. A text-model round to announce the finished render is unnecessary.
- On the paired device choose **+ → Photos & videos**. On the desktop use file attachment, drag or paste. A prepared clip has one removable preview and up to 12 time-labelled samples in one or two JPEG sheets. The app decodes on the PC. It sends sampled frames into the chat and discards the decoder’s temporary input. Samples and ordinary chat attachments may remain in history. Audio, exact motion and events between samples are outside this check.
- Generated files belong to Studio Local. Removing a conversation removes its media records and derived files. A separately downloaded copy stays where the user put it. Chats with local image records follow the same project-move restriction as attachment-bearing chats. Historical images from the older app were left alone.

## What the machine did

The first pass used a disposable Studio profile. The repeat used the packaged client, interpreter and renderer in another disposable profile. Each followed the same prompts. Seconds measure end-to-end wait to an available preview from submission, or from model selection for the first image.

| Step | First pass | Packaged repeat |
|---|---:|---:|
| Prompt to picker | 2.49 s | 5.62 s |
| Z-Image Photo, 768 × 768, seed 177 | 30.55 s | 30.61 s |
| Immediate variation, same model, 512 × 512, seed 282 | 11.84 s | 14.02 s |
| Explicit WAI Illustrious, 768 × 768, seed 2026 | 31.67 s | 35.94 s |

The test scene was a coastal lighthouse. The photographic and illustrated descriptions, seeds, order and starting memory state differed. These are two observations per step. They do not establish a speed ranking or general artistic fidelity. All three downloads matched the recorded digests and all three previews returned after reload. The first test process left a database handle open during temporary-directory cleanup. The corrected test closed cleanly and reproduced all three PNGs byte for byte.

### Seeing and following up

The real student identified a new red circle in a still (60.24 seconds including model return from image work). In a nine-second synthetic clip, it reported the blue square, yellow triangle and red circle in the correct order (41.17 seconds). It answered “Yellow triangle” for the shape immediately before the last one (3.63 seconds). One simple sequence does not measure natural video, OCR, counting, orientation or dense temporal reasoning.

In a separate packaged trial, a 512-pixel sailboat render released the GPU at 28.3 seconds and appeared at 29.6 seconds. A text question submitted during generation got the correct answer, 59, at 75.1 seconds from the original image request. The language engine reloaded after the render. The next question used **Ask about image** and the model correctly identified the attached sailboat. The roughly 45.5-second gap from image preview to the queued answer includes model reload, reading the prompt and response generation. Reducing this delay without loading both weight sets into 8 GB is a practical follow-up.

## Isolation and regression checks

- The Windows host passed a disposable WebView2 launch, composer and shutdown check. The installed Local window relaunched with the existing Tailscale wake helper. Its authorized phone route decoded 12 frames and two sheets from the same synthetic clip. Anonymous access, a wrong origin and a nonexistent card were rejected. Touch layouts in Chromium and WebKit accepted a clip and presented the picker. These checks used the PC. Physical iPhone media selection and cellular interruptions remain open.
- Malformed clip handling preserved a valid still and never passed the broken clip as a document. The transport test observed one PNG for the still and two JPEG blocks for the clip. A provider test confirmed a rejected image stayed an error. Both workspace and no-workspace deletion removed disposable media while a separate owner retained its record. The host uses short-lived workers. Text generation waits during a render and an already busy text request can defer an image or yield a retryable card.
- Focused tests covered 29 Python checks, 17 provider cases, 858 composer and attachment cases, plus a second overlapping widget and editor run. A timing-sensitive paste case passed on serial repeat. A broader archive run recorded 303 passes, three skips and nine failures. Seven symlink setup errors and one executable-mode assertion also failed against the original archive implementation on Windows. A snapshot recovery timeout passed in an isolated run with a wider deadline. These limitations stay visible separately from the two successful UI deletion tests.

## Next checks

Verify an actual iPhone video on Wi-Fi and cellular. Use a neutral rotated MOV and a clip with a brief transition between sampled frames. Compare the image description against a visible object relationship, try a changed color in an immediate variation and check interrupted rendering. [Phase B2](studio-continuity.md) kept earlier histories separate at the user’s request. Verify scoped memory, return visits after restart and source continuity. Preserve the [native handoff](studio-native-handoff.md) and continue to the [computer-use study](studio-computer-use.md) before weight adaptation. [Roadmap](local-AI-master-roadmap.md)
