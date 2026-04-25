from __future__ import annotations

import subprocess
from pathlib import Path

import modal

from models import models, models_ext
from plugins import comfy_plugins

root_dir = Path(__file__).parent

COMFY_MODELS_ROOT = Path("/root/comfy/ComfyUI/models")


def resolve_model_dir(model_dir: str) -> Path:
    """Resolve model_dir: absolute paths are used as-is, relative paths are
    placed under /root/comfy/ComfyUI/models/ (e.g. "checkpoints")."""
    p = Path(model_dir)
    return p if p.is_absolute() else COMFY_MODELS_ROOT / p


def hf_download(
    repo_id: str,
    filename: str,
    model_dir: str = "checkpoints",
):
    import os
    import subprocess

    # Download model from Hugging Face
    from huggingface_hub import hf_hub_download

    model = hf_hub_download(
        repo_id=repo_id,
        filename=filename,
        cache_dir="/cache",
        token=os.environ.get("HF_TOKEN"),
    )

    target_dir = resolve_model_dir(model_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    local_filename = Path(filename).name
    target_path = target_dir / local_filename
    if target_path.exists() or target_path.is_symlink():
        target_path.unlink()
    _ = subprocess.run(
        f"ln -s {model} {target_path}",
        shell=True,
        check=True,
    )
    print(f"Downloaded {repo_id}/{filename} to {target_path}")


def download_external_model(url: str, filename: str, model_dir: str):
    import subprocess

    cache_dir = "/cache"
    Path(cache_dir).mkdir(parents=True, exist_ok=True)

    cached_path = Path(cache_dir) / filename
    if not cached_path.exists():
        print(f"Downloading {filename} from {url}...")
        _ = subprocess.run(
            [
                "aria2c",
                "--console-log-level=error",
                "--summary-interval=0",
                "-x",
                "16",
                "-s",
                "16",
                "-o",
                filename,
                "-d",
                cache_dir,
                url,
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )

    target_dir = resolve_model_dir(model_dir)
    target_dir.mkdir(parents=True, exist_ok=True)
    target_path = target_dir / filename

    # Remove existing file/link if it exists to ensure fresh link
    if target_path.exists() or target_path.is_symlink():
        target_path.unlink()

    # Create symlink
    target_path.symlink_to(cached_path)
    print(f"Linked {filename} to {target_path}")


def download_all():
    for model in models:
        hf_download(model["repo_id"], model["filename"], model["model_dir"])

    for model in models_ext:
        download_external_model(model["url"], model["filename"], model["model_dir"])


vol = modal.Volume.from_name("hf-hub-cache", create_if_missing=True)

# construct images and install deps/custom nodes
image = (
    modal.Image.debian_slim(python_version="3.11")
    .add_local_python_source("models", "plugins", copy=True)
    .apt_install("git", "git-lfs", "libgl1-mesa-dev", "libglib2.0-0", "aria2")
    .pip_install_from_requirements(str(root_dir / "requirements_comfy.txt"))
    .run_commands("comfy --skip-prompt install --nvidia")
    .run_commands("git lfs install")
)

# download models
image = image.env({"HF_HUB_ENABLE_HF_TRANSFER": "1"}).run_function(
    download_all, volumes={"/cache": vol}
)


# setup custom nodes
# Install deps from every workflow file found next to this script.
# comfy node install-deps reads each workflow JSON and installs the required
# custom nodes (ComfyUI-GGUF, ComfyUI-LTXVideo, kjnodes, etc.) automatically.
_workflow_files = [
    ("1b LTX 2.3 All-In-One 260406-05.json", "/root/ltx_workflow.json"),
    ("video_hunyuan_video_1.5_720p_t2v.json", "/root/hunyuan_t2v_workflow.json"),
    ("video_hunyuan_video_1.5_720p_i2v.json", "/root/hunyuan_i2v_workflow.json"),
    # legacy single-workflow API file (optional)
    ("workflow_api.json", "/root/workflow_api.json"),
]

_installed_any_workflow = False
for _local_name, _remote_path in _workflow_files:
    _local_path = Path(__file__).parent / _local_name
    if _local_path.exists():
        image = image.add_local_file(
            _local_path, _remote_path, copy=True
        ).run_commands(f"comfy node install-deps --workflow={_remote_path}")
        _installed_any_workflow = True

if not _installed_any_workflow:
    print("Warning: no workflow JSON files found. Custom nodes will not be installed.")

if comfy_plugins:
    image = image.run_commands("comfy node install " + " ".join(comfy_plugins))

# Install ComfyUI-Manager via git clone so it is always present regardless
# of registry availability. Must be the last image step so the custom_nodes
# directory already exists after comfy's initial install.
_manager_dir = "/root/comfy/ComfyUI/custom_nodes/ComfyUI-Manager"
image = image.run_commands(
    f"git clone --depth 1 https://github.com/ltdrdata/ComfyUI-Manager.git {_manager_dir}"
    f" && pip install -q -r {_manager_dir}/requirements.txt"
)

app = modal.App(name="modal-comfyui", image=image)


@app.function(
    max_containers=1,
    gpu="A10G",  # 24 GB VRAM — minimum for HunyuanVideo 1.5 fp16 + LTX 2.3 GGUF
    volumes={"/cache": vol},
    scaledown_window=300,  # idle 5 minutes to shutdown (video gen can take several minutes)
    enable_memory_snapshot=True,
    experimental_options={"enable_gpu_snapshot": True},
)
@modal.concurrent(max_inputs=10)
@modal.web_server(8000, startup_timeout=60)
def ui():
    _ = subprocess.Popen(
        "comfy launch --background -- --listen 0.0.0.0 --port 8000", shell=True
    )
# @modal.web_server(8188, wait_for_network=True)
# def ui():
#     subprocess.Popen("comfy launch -- --listen 0.0.0.0 --port 8188", shell=True)