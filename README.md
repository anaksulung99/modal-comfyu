# modal-comfyui

Run ComfyUI on [Modal](https://modal.com) with auto-scaling, GPU snapshots, and persistent model caching.

Pre-configured for three video generation workflows:

| Workflow | Model | GPU VRAM |
|---|---|---|
| HunyuanVideo 1.5 Text-to-Video 720p | HunyuanVideo 1.5 T2V fp16 | ≥ 24 GB |
| HunyuanVideo 1.5 Image-to-Video 720p | HunyuanVideo 1.5 I2V fp16 | ≥ 24 GB |
| LTX-Video 2.3 All-In-One | LTX-Video 2.3 22B GGUF Q4_K_M | ≥ 24 GB |

---

## Prerequisites

- A [Modal](https://modal.com) account (free tier works for testing)
- Python 3.11+
- [`uv`](https://docs.astral.sh/uv/) installed

---

## Installation

```bash
# 1. Clone this repository
git clone https://github.com/anaksulung99/modal-comfyui.git
cd modal-comfyui

# 2. Install dependencies
uv sync

# 3. Authenticate with Modal (one-time setup)
modal setup
```

---

## Configuration

### 1. Models (`models.py`)

Copy the example and edit it:

```bash
cp models.example.py models.py
```

The file is pre-populated with all models needed for the three supported workflows. Two lists control what gets downloaded at image build time:

```python
# Hugging Face models — downloaded via huggingface_hub
models = [
    {
        "repo_id": "Comfy-Org/HunyuanVideo_1.5_repackaged",
        "filename": "split_files/diffusion_models/hunyuanvideo1.5_720p_t2v_fp16.safetensors",
        "model_dir": "diffusion_models",
    },
    # ...
]

# External models — downloaded via aria2c (civitai, direct URLs, etc.)
models_ext = [
    {
        "url": "https://huggingface.co/unsloth/LTX-2.3-GGUF/resolve/main/ltx-2.3-22b-dev-Q4_K_M.gguf",
        "filename": "ltx-2-3-22b-dev-Q4_K_M.gguf",
        "model_dir": "diffusion_models",
    },
]
```

**`model_dir` accepts two styles:**

| Style | Example | Resolves to |
|---|---|---|
| Relative (recommended) | `"diffusion_models"` | `/root/comfy/ComfyUI/models/diffusion_models` |
| Relative with sub-folder | `"loras/ltx"` | `/root/comfy/ComfyUI/models/loras/ltx` |
| Absolute | `"/root/comfy/ComfyUI/custom_nodes/MyNode/models"` | used as-is |

**Common sub-folders:** `checkpoints`, `diffusion_models`, `vae`, `loras`, `text_encoders`, `clip_vision`, `controlnet`, `latent_upscale_models`, `upscale_models`, `embeddings`.

> **HF_TOKEN**: If you need gated models (e.g. Gemma), add your token as a Modal secret named `hf-secret` with key `HF_TOKEN`, then mount it on the function.

### 2. Plugins / Custom Nodes (`plugins.py`)

```bash
cp plugins.example.py plugins.py
```

> **ComfyUI-Manager is installed automatically** via `git clone` — you do not need to add it here.

Custom nodes required by the three workflows are installed automatically from the workflow JSON files via `comfy node install-deps`. You only need to add extra nodes in `plugins.py` if they are not referenced in any workflow file.

```python
# plugins.py
comfy_plugins = [
    # Add registry IDs for extra nodes here, e.g.:
    # "comfyui-kjnodes",
]
```

### 3. Workflow Files

Place your workflow JSON files in the project root. The following files are detected and bundled into the image automatically:

| Local file | Purpose |
|---|---|
| `1b LTX 2.3 All-In-One 260406-05.json` | LTX-Video 2.3 all-in-one |
| `video_hunyuan_video_1.5_720p_t2v.json` | HunyuanVideo 1.5 T2V |
| `video_hunyuan_video_1.5_720p_i2v.json` | HunyuanVideo 1.5 I2V |
| `workflow_api.json` | Optional legacy workflow |

Custom nodes for each workflow are resolved and installed at build time.

---

## GPU & Cost

| GPU | VRAM | Good for | Approx. cost |
|---|---|---|---|
| A10G (default) | 24 GB | HunyuanVideo 1.5 + LTX GGUF | ~$1.10 / hr |
| L40S | 48 GB | Headroom for LTX FP8 (22 GB) | ~$1.95 / hr |
| A100-40GB | 40 GB | Best all-round | ~$3.04 / hr |

The app scales to **zero** when idle (no cold-start cost) and uses **GPU snapshots** to resume faster. `scaledown_window` is set to 5 minutes — increase it in `comfyui.py` if you want longer idle time before shutdown.

---

## Deploy

### Development (temporary URL)

```bash
modal serve comfyui.py
```

A temporary HTTPS URL is printed to your terminal. The server stays up while the command is running.

### Production (persistent URL)

```bash
modal deploy comfyui.py
```

> **First deploy is slow.** Modal builds the image, installs ComfyUI + all custom nodes, and downloads all models (~120 GB total) into the persistent volume. Subsequent deploys reuse the cached image and volume and finish in seconds.

---

## Model Sources

All models used by the default configuration:

### HunyuanVideo 1.5

| File | Repo |
|---|---|
| `hunyuanvideo1.5_720p_t2v_fp16.safetensors` | [Comfy-Org/HunyuanVideo_1.5_repackaged](https://huggingface.co/Comfy-Org/HunyuanVideo_1.5_repackaged) |
| `hunyuanvideo1.5_720p_i2v_fp16.safetensors` | same |
| `hunyuanvideo1.5_1080p_sr_distilled_fp16.safetensors` | same |
| `hunyuanvideo15_vae_fp16.safetensors` | same |
| `qwen_2.5_vl_7b_fp8_scaled.safetensors` | same |
| `byt5_small_glyphxl_fp16.safetensors` | same |
| `hunyuanvideo15_latent_upsampler_1080p.safetensors` | same |
| `sigclip_vision_patch14_384.safetensors` | [Comfy-Org/sigclip_vision_384](https://huggingface.co/Comfy-Org/sigclip_vision_384) |

### LTX-Video 2.3

| File | Repo |
|---|---|
| `ltx-2-3-22b-dev-Q4_K_M.gguf` *(active path)* | [unsloth/LTX-2.3-GGUF](https://huggingface.co/unsloth/LTX-2.3-GGUF) |
| `ltx-2.3-22b-dev_transformer_only_fp8_scaled.safetensors` *(high-VRAM alt)* | [Kijai/LTX2.3_comfy](https://huggingface.co/Kijai/LTX2.3_comfy) |
| `LTX23_video_vae_bf16.safetensors` | same |
| `LTX23_audio_vae_bf16.safetensors` | same |
| `taeltx2_3.safetensors` (tiny VAE) | same |
| `ltx-2.3_text_projection_bf16.safetensors` | same |
| `ltx-2.3-22b-distilled-lora-dynamic_fro09_avg_rank_105_bf16.safetensors` | same |
| `gemma_3_12B_it_fp4_mixed.safetensors` (9.5 GB) | [Comfy-Org/ltx-2](https://huggingface.co/Comfy-Org/ltx-2) |
| `ltx-2.3-spatial-upscaler-x2-1.0.safetensors` | [Lightricks/LTX-2.3](https://huggingface.co/Lightricks/LTX-2.3) |
| `ltx-2.3-22b-distilled-lora-384.safetensors` | same |
| `ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors` | [Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control](https://huggingface.co/Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control) |
| Camera control LoRAs (dolly L/R/in/out, jib up/down) | `Lightricks/LTX-2-19b-LoRA-Camera-Control-*` |

---

## Troubleshooting

### `RemoteEntryNotFoundError` / 404 on HuggingFace

The filename in `models.py` does not exist in the repository. Check the exact filename at the repo's file tree on HuggingFace and update `models.py` accordingly.

The most common mistake is using an old filename. For example, the wrong HunyuanVideo 1.5 entry looks like:

```python
# WRONG — this file does not exist
"filename": "split_files/diffusion_models/hunyuan_video_720_cfgdistill_fp8_e4n3fn.safetensors",

# CORRECT
"filename": "split_files/diffusion_models/hunyuanvideo1.5_720p_t2v_fp16.safetensors",
```

### GGUF URL returns 404

Verify the exact filename in [unsloth/LTX-2.3-GGUF](https://huggingface.co/unsloth/LTX-2.3-GGUF) and update the `url` in `models_ext`.

### ComfyUI-Manager not showing up

ComfyUI-Manager is installed via `git clone` as a dedicated image build step. If it is missing, re-deploy:

```bash
modal deploy comfyui.py
```

If it still fails, check the build logs for errors in the git clone step.

### Missing custom nodes after deploy

Run **Custom Nodes Manager → Install Missing Custom Nodes** inside the ComfyUI UI, or add the node's registry ID to `comfy_plugins` in `plugins.py` and re-deploy.

### Out-of-memory (OOM) on GPU

- For LTX-Video 2.3: the workflow defaults to the GGUF Q4_K_M path (≈12 GB). If you switch to the FP8 transformer (≈22 GB) you need a GPU with ≥40 GB VRAM (L40S or A100). Change `gpu="A10G"` in `comfyui.py`.
- For HunyuanVideo 1.5 fp16: needs ≥24 GB. Enable attention slicing in ComfyUI settings if you see OOM.

---

## Project Structure

```
modal-comfyui/
├── comfyui.py              # Modal app — image build + GPU function
├── models.py               # Your model list (gitignored)
├── models.example.py       # Template for models.py
├── plugins.py              # Extra custom nodes (gitignored)
├── plugins.example.py      # Template for plugins.py
├── requirements_comfy.txt  # comfy-cli + huggingface_hub
│
│   # Workflow files (gitignored, place them in the root)
├── 1b LTX 2.3 All-In-One 260406-05.json
├── video_hunyuan_video_1.5_720p_t2v.json
├── video_hunyuan_video_1.5_720p_i2v.json
└── workflow_api.json       # Optional legacy workflow
```

---

## Contributing

Pull requests are welcome. Performance improvements, new workflow presets, and cost optimisations are especially appreciated.
