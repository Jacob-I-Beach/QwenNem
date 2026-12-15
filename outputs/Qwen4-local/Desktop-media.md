# Seeing pictures and clips in local Qwen Code Desktop

Open **Qwen Code Desktop** from your Windows desktop or Start menu for the regular local profile. The model picker shows **Local Qwen4 35B · RTX 4060**. You can also use the [regular local launcher](Start%20Local%20Qwen%20Desktop.cmd) or Student R1 launcher *(separate artifact)*. Drop a picture or clip into the composer. If Desktop offers a choice, select **Attach to message**. A short prompt such as “What changed between the beginning and the end?” is enough. You can refer back to the attachment in a follow-up.

## What Qwen sees

The video composer uses its active workspace’s authenticated connection, including after its startup credential cache is cleared. On opening a workspace it completes a media-free request and acknowledgment over the same local video route. [Using Qwen from the iPhone](Phone-and-lifecycle.md)

Both profiles use the BF16 vision projector published with the exact SC117 checkpoint revision used for the local language weights. The projector emits 2,048-dimensional visual embeddings, matching the language model’s input width. R1 also applies its existing learned tensor overlay. The added model file is 902,822,144 bytes. Its verified SHA-256 is `db3ccef727493272bd338ca87a3e186caaf5fe442118de1c561f7e07ac15a70e`. [Checkpoint file](https://huggingface.co/SC117/Qwen4-35B-A3B-abliterated-UD-GGUF/blob/adc42b50ad912f36717a5c8836bd1922a18caac7/mmproj-BF16.gguf)

| Input | Delivered to the model |
|---|---|
| JPEG, PNG, or WebP within the normal Desktop attachment limit | The original encoded image. Larger or other browser-decodable raster stills are converted locally to fit. |
| A video selected in the Windows composer | One **Video** card with its clip name, duration, frame count and image thumbnails. Select a thumbnail to expand its timestamped frames. Removing the card removes the whole clip from the draft. |
| An 8–15 second clip | The project-local native FFmpeg libraries decode the clip in one pass. Qwen receives up to 12 frames in chronological order on up to two sheets. The preview and sampling progress appear before Send. |
| An unreadable file | The composer displays the failed stage and skips the file. Other valid attachments in the same message remain available. |

Desktop streams the file you select to its own authenticated loopback endpoint. The decoder accepts only those bytes. Inputs up to 24 MiB stay in memory. Larger ones spill into a Windows delete-on-close temporary file that closes after sampling or cancellation. Normal chat storage retains the submitted JPEG sheets and their sample times. The model receives the visual track. Brief events between samples and the soundtrack are outside that evidence. [Native decoder API](https://pyav.org/docs/stable/api/container.html) · [RustingStrata vision documentation](https://github.com/RustingStudio/RustingStrata/blob/v1.8.0/docs/VISION.md)

If a draft still contains an **unreadable.txt** attachment made by the earlier decoder, remove that item and attach the original clip again. The text item only contains the old error.

## Research and user questions

For pages that need extraction, WebFetch returns source-linked excerpts that match the fetched text. It reports an access barrier or the absence of a verified excerpt when appropriate. An excerpt shows what the page says. The assistant must still decide whether it supports the requested claim.

The local aliases send the chosen reasoning effort through the native model control. Low is the default for an unconfigured chat. High and Extra High are available. Desktop keeps reasoning collapsed by default. The assistant should put a needed decision in a visible reply or the native question control. If a turn ends with private reasoning alone, the local Stop hook can request one visible conclusion without repeating completed tools.

Clearly informational turns receive a native write/edit check. The check uses the current question and keeps only an expiring turn identifier and a read-only flag. Explicitly requested project edits continue through the normal permission system. The estimation guidance asks for evidence appropriate to the precision of a claim. Background memory extraction is also instructed to omit speculative personal assessments. [Neutral comparison on the 4060](../Qwen4-evaluation/neutral-evidence-pilot.md)

## Verification

New colored-shape fixtures exercised the full composer in the installed Windows WebView2 runtime, with separate empty app profiles and a loopback model recorder. The regular profile’s file-input handler processed an eight-second 1080p H.264 MP4. Student R1’s drop handler processed a fifteen-second rotated 4K, 10-bit HEVC MOV. Both inputs exceeded 32 MiB and used long gaps between keyframes. Each produced one visible video card, two expandable preview tiles and twelve ordered frames in the request. Follow-up questions retained the evidence. CPU worker time in a separate run was 1.08 s and 2.94 s respectively. Real video complexity and hardware load affect timing. The tests did not use personal media or evaluate the model’s description of a real clip.
