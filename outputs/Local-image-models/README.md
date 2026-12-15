# Local image generation on the RTX 4060

To discuss a picture or video you already have, attach it directly in Desktop. [Viewing pictures and clips](../Qwen4-local/Desktop-media.md)

**Performance research, December 12.** Compare Z-Image and WAI within their own pipelines. Keep seeds, dimensions, scene, steps and output verification fixed within a comparison. Measure model loading, text encoder, diffusion, decode, card delivery and the time until the next text request separately. Use approved synthetic scenes and retain separate human checks for subject fidelity. No GPU modifications have been applied. [GPU research plan](../Qwen4-backend-study/precision-and-throughput.md)

**Fidelity control, roadmap item 108.** Compare ordinary rendering with any accelerated version and an equal-time fewer-step control. Check exact text, counts, color binding, object placement and reversed relationships in addition to overall quality. Use separate baselines for each backend and user-approved neutral test material. A technique requiring two guidance branches may not apply to the Turbo configuration. [Research sources](../Qwen4-routing-research/evidence.md)

For a simple image request, the confirmed render ends the turn with **Your image is ready in the chat card.** An ambiguous request ends at the model picker. A request that also asks for an explanation or more work continues normally. The Desktop image tool lets RustingStrata reload the text model on the next actual text request. An isolated text-receipt test measured about 0.3 seconds from the tool’s recorded success to the visible end of a simple turn. That test exercised the agent and hooks without rendering an image.

In a live Qwen Code Desktop chat, ask for an image in your own words. Reopen your usual local Desktop launcher after installing this update. Both the regular profile and Student R1 use the picker.

| What you type | What the chat does |
|---|---|
| “Make an image of a mountaintop observatory.” | Asks you to choose **Z-Image Photo** or **WAI Illustrious**. Select a button to render the original request, or cancel. |
| “Make a photorealistic image of a mountaintop observatory.” | Routes to **Z-Image Photo**. |
| “Draw a manga illustration of a mountaintop observatory.” | Routes to **WAI Illustrious**. |
| “Use WAI to make a realistic portrait.” | Uses the model you named. |

The card shows the finished PNG in the conversation together with its saved path. It keeps the subject, seed and dimensions through the picker. A new request gets its own selection. The regular Desktop tool permission prompt can still appear when rendering. The preview reads only the saved output belonging to that card and transfers it locally, outside the language model's context. Standalone generation is also available through [Generate Local Image](Generate%20Local%20Image.cmd).

| Pipeline | Actual local components | Measured cold run |
|---|---|---|
| Photo | Z-Image-Turbo 6B, Q4_K diffusion weights, BennyDaBall’s abliterated Qwen3 4B text encoder at Q4_K_M, and a FLUX-family VAE | 1024×1024, 8 Euler steps, 62.6 s including loading. Sampling took 43.6 s. |
| WAI | WAI0731’s WAI Illustrious SDXL v17.0 all-in-one Safetensors checkpoint | 1024×1024, 24 Euler ancestral steps, 38.7 s including loading. Sampling took 29.0 s. |

Both used the actual NVIDIA GeForce RTX 4060 via stable-diffusion.cpp's Vulkan backend with CPU weight offload. The table covers two different prompts and pipelines, one measured run each. A separate end-to-end call through the registered MCP tool rendered a 768-square fictional mechanic portrait in 20.6 seconds, saved a valid PNG, and restored the regular local text model. The image timing ends at renderer completion and excludes switching the text model back onto the GPU. The desktop may have to read an earlier conversation prefix again after switching models. MCP tool receipt *(separate artifact)*

**Model provenance.** The photo model’s edited component is the prompt encoder. Its denoiser is the published Z-Image-Turbo. The WAI file’s SHA-256 matches the creator’s v17.0 release. The linked page describes an anime fine-tune. A distinct refusal-direction edit to WAI v17 could not be verified from the creator’s record. The file is identified by its actual release name. [Z-Image-Turbo](https://huggingface.co/Tongyi-MAI/Z-Image-Turbo) · [Edited prompt encoder](https://huggingface.co/BennyDaBall/Qwen3-4b-Z-Image-Turbo-AbliteratedV1) · [Requested WAI page](https://illustriousxl.org/wai-illustrious-sdxl) · [Creator’s WAI version](https://civitai.com/models/827184?modelVersionId=2883731)

The four model files occupy 13,634,876,142 bytes altogether (12.70 GiB). Exact revisions, file sizes, SHA-256 values and the pinned Windows runtime are in the [installation manifest](model-manifest.json). [stable-diffusion.cpp release](https://github.com/leejet/stable-diffusion.cpp/releases/tag/master-1218-1f84309)

For reproducible generation, use [the PowerShell entry point](Generate%20Local%20Image.ps1) with a model, prompt and seed. A PNG, prompt/settings receipt and renderer log are written for every successful generation. The CLI accepts an unused output filename. The native tool writes under the local `generations` directory.

```powershell
& '.\Generate Local Image.ps1' -Model photo -Prompt 'A photograph of a blue ceramic bowl beside an old window' -Seed 47
& '.\Generate Local Image.ps1' -Model wai -Prompt 'Anime background illustration, an alpine railway station at dawn, fine ink lines' -Seed 47
```

For the next image research cycle, prepare matched prompts and seeds for texture, anatomy, spatial relationships, typography and lighting. Keep photorealism and illustration separate in blind human preferences. Include difficult prompts and a plain comparison encoder before attributing a quality change to the edit. A small image LoRA can then target a reproducible visual weakness and be judged on new subjects.
