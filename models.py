# models.py
# All models required for the three target workflows:
#   1. HunyuanVideo 1.5 T2V 720p
#   2. HunyuanVideo 1.5 I2V 720p
#   3. LTX-Video 2.3 All-In-One (22B GGUF, active path in workflow)

_HUNYUAN_REPO = "Comfy-Org/HunyuanVideo_1.5_repackaged"

models = [
    # ─────────────────────────────────────────────────────────────────
    # HunyuanVideo 1.5  (used by t2v + i2v workflows)
    # ─────────────────────────────────────────────────────────────────

    # Diffusion models
    {
        "repo_id": _HUNYUAN_REPO,
        "filename": "split_files/diffusion_models/hunyuanvideo1.5_720p_t2v_fp16.safetensors",
        "model_dir": "diffusion_models",
    },
    {
        "repo_id": _HUNYUAN_REPO,
        "filename": "split_files/diffusion_models/hunyuanvideo1.5_720p_i2v_fp16.safetensors",
        "model_dir": "diffusion_models",
    },
    # SR upscaler (1080p output)
    {
        "repo_id": _HUNYUAN_REPO,
        "filename": "split_files/diffusion_models/hunyuanvideo1.5_1080p_sr_distilled_fp16.safetensors",
        "model_dir": "diffusion_models",
    },
    # VAE
    {
        "repo_id": _HUNYUAN_REPO,
        "filename": "split_files/vae/hunyuanvideo15_vae_fp16.safetensors",
        "model_dir": "vae",
    },
    # Text encoders
    {
        "repo_id": _HUNYUAN_REPO,
        "filename": "split_files/text_encoders/qwen_2.5_vl_7b_fp8_scaled.safetensors",
        "model_dir": "text_encoders",
    },
    {
        "repo_id": _HUNYUAN_REPO,
        "filename": "split_files/text_encoders/byt5_small_glyphxl_fp16.safetensors",
        "model_dir": "text_encoders",
    },
    # Latent upscaler
    {
        "repo_id": _HUNYUAN_REPO,
        "filename": "split_files/latent_upscale_models/hunyuanvideo15_latent_upsampler_1080p.safetensors",
        "model_dir": "latent_upscale_models",
    },
    # CLIP Vision — required by the i2v workflow
    {
        "repo_id": "Comfy-Org/sigclip_vision_384",
        "filename": "sigclip_vision_patch14_384.safetensors",
        "model_dir": "clip_vision",
    },

    # ─────────────────────────────────────────────────────────────────
    # LTX-Video 2.3 22B  (All-In-One workflow)
    # Active generation path uses the GGUF model (see models_ext).
    # The FP8 transformer is included as a high-VRAM (≥40 GB) option.
    # ─────────────────────────────────────────────────────────────────

    # FP8 transformer (for GPU with ≥40 GB VRAM, e.g. A100)
    {
        "repo_id": "Kijai/LTX2.3_comfy",
        "filename": "diffusion_models/ltx-2.3-22b-dev_transformer_only_fp8_scaled.safetensors",
        "model_dir": "diffusion_models",
    },

    # VAEs
    {
        "repo_id": "Kijai/LTX2.3_comfy",
        "filename": "vae/LTX23_video_vae_bf16.safetensors",
        "model_dir": "vae",
    },
    {
        "repo_id": "Kijai/LTX2.3_comfy",
        "filename": "vae/LTX23_audio_vae_bf16.safetensors",
        "model_dir": "vae",
    },
    # Tiny VAE — fast preview encoder
    {
        "repo_id": "Kijai/LTX2.3_comfy",
        "filename": "vae/taeltx2_3.safetensors",
        "model_dir": "vae",
    },

    # Text encoders
    # Gemma 3 12B fp4 (9.5 GB) — main text encoder
    {
        "repo_id": "Comfy-Org/ltx-2",
        "filename": "split_files/text_encoders/gemma_3_12B_it_fp4_mixed.safetensors",
        "model_dir": "text_encoders",
    },
    # Text projection layer for the DualCLIPLoader (ltxv type)
    {
        "repo_id": "Kijai/LTX2.3_comfy",
        "filename": "text_encoders/ltx-2.3_text_projection_bf16.safetensors",
        "model_dir": "text_encoders",
    },

    # Spatial upscaler (x2)
    {
        "repo_id": "Lightricks/LTX-2.3",
        "filename": "ltx-2.3-spatial-upscaler-x2-1.0.safetensors",
        "model_dir": "latent_upscale_models",
    },

    # LoRAs
    # Distilled LoRA 384 (required by Distilled path, ~7.6 GB)
    {
        "repo_id": "Lightricks/LTX-2.3",
        "filename": "ltx-2.3-22b-distilled-lora-384.safetensors",
        "model_dir": "loras",
    },
    # Dynamic distilled LoRA (low-step, lower VRAM variant)
    {
        "repo_id": "Kijai/LTX2.3_comfy",
        "filename": "loras/ltx-2.3-22b-distilled-lora-dynamic_fro09_avg_rank_105_bf16.safetensors",
        "model_dir": "loras",
    },
    # IC LoRA Union Control (multi-signal image control)
    {
        "repo_id": "Lightricks/LTX-2.3-22b-IC-LoRA-Union-Control",
        "filename": "ltx-2.3-22b-ic-lora-union-control-ref0.5.safetensors",
        "model_dir": "loras",
    },

    # Camera control LoRAs (trained on LTX-2 19B, compatible with 2.3)
    {
        "repo_id": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Left",
        "filename": "ltx-2-19b-lora-camera-control-dolly-left.safetensors",
        "model_dir": "loras",
    },
    {
        "repo_id": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Right",
        "filename": "ltx-2-19b-lora-camera-control-dolly-right.safetensors",
        "model_dir": "loras",
    },
    {
        "repo_id": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-In",
        "filename": "ltx-2-19b-lora-camera-control-dolly-in.safetensors",
        "model_dir": "loras",
    },
    {
        "repo_id": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Dolly-Out",
        "filename": "ltx-2-19b-lora-camera-control-dolly-out.safetensors",
        "model_dir": "loras",
    },
    {
        "repo_id": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Up",
        "filename": "ltx-2-19b-lora-camera-control-jib-up.safetensors",
        "model_dir": "loras",
    },
    {
        "repo_id": "Lightricks/LTX-2-19b-LoRA-Camera-Control-Jib-Down",
        "filename": "ltx-2-19b-lora-camera-control-jib-down.safetensors",
        "model_dir": "loras",
    },
]

models_ext = [
    # LTX 2.3 22B GGUF Q4_K_M (~12 GB, active model path in the workflow)
    # The filename is normalised (dots→hyphens in version) to match the
    # widget_value used in the workflow JSON.
    # If you get a 404, verify the exact filename at:
    #   https://huggingface.co/unsloth/LTX-2.3-GGUF
    {
        "url": "https://huggingface.co/unsloth/LTX-2.3-GGUF/resolve/main/ltx-2.3-22b-dev-Q4_K_M.gguf",
        "filename": "ltx-2-3-22b-dev-Q4_K_M.gguf",
        "model_dir": "diffusion_models",
    },
]
