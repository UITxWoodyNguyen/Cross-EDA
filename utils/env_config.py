"""Environment configuration, dataset discovery/extraction, GPU profiling, and checkpoint I/O
for Kaggle Cloud (2x T4) and Google Colab (T4 / L4 / A100).
"""

from __future__ import annotations

import gzip
import hashlib
import json
import os
import shutil
import tarfile
import urllib.request
from pathlib import Path
from typing import Any, Dict, Iterable, List, Optional

ZENODO_BINDEOBF_URL = "https://zenodo.org/records/19226167/files/BinDeobfBench.gz?download=1"
ZENODO_BINDEOBF_MD5 = "0bf0a8fda94b105054e8b3ceaabaf0ea"


def detect_environment() -> str:
    """Detect runtime environment: 'kaggle', 'colab', or 'local'."""
    if os.path.exists("/kaggle/working") or "KAGGLE_KERNEL_RUN_TYPE" in os.environ:
        return "kaggle"
    if "COLAB_GPU" in os.environ or "COLAB_RELEASE_TAG" in os.environ or os.path.exists("/content"):
        return "colab"
    return "local"


def get_paths(
    drive_root: str = "/content/drive/MyDrive/BINDEOFBENCH_EDA",
    ensure_dirs: bool = True,
) -> Dict[str, Any]:
    """Return environment-aware directories and candidate Kaggle/Colab input paths.

    Obeys Kaggle disk limits by routing heavy HuggingFace caches and extracted datasets
    into ``tmp_dir`` (``/kaggle/tmp``) while saving lightweight results into ``work_dir``.
    """
    env = detect_environment()

    if env == "kaggle":
        work_dir = "/kaggle/working"
        tmp_dir = "/kaggle/tmp"
        hf_cache = "/kaggle/tmp/hf_cache"
        extract_dir = "/kaggle/tmp/bindeobf_extracted"
        bindeobf_candidates = [
            "/kaggle/input/datasets/wood1enqxyn/bindeobfbench",
            "/kaggle/input/bindeobfbench",
            "/kaggle/input/datasets/wood1enqxyn/bindeobfbench/BinDeobfBench.gz",
            "/kaggle/working/BinDeobfBench.gz",
        ]
        repos_candidates = [
            "/kaggle/input/datasets/wood1enqxyn/sk2decompile-autodecomp-repos",
            "/kaggle/input/sk2decompile-autodecomp-repos",
        ]
        gguf_candidates = [
            "/kaggle/input/datasets/wood1enqxyn/autodecompiler-30b-pscode-q4-k-m",
            "/kaggle/input/autodecompiler-30b-pscode-q4-k-m",
            "/kaggle/input/datasets/wood1enqxyn/autodecompiler-30b-gguf",
            "/kaggle/input/autodecompiler-30b-gguf",
        ]
        sk2_outputs_candidates = [
            "/kaggle/input/datasets/wood1enqxyn/sk2-outputs",
            "/kaggle/input/sk2-outputs",
        ]
    elif env == "colab":
        drive_mounted = os.path.exists("/content/drive/MyDrive")
        work_dir = drive_root if drive_mounted else "/content/bindeobf_work"
        tmp_dir = "/content/tmp"
        hf_cache = "/content/tmp/hf_cache"
        extract_dir = "/content/tmp/bindeobf_extracted"
        bindeobf_candidates = [
            f"{work_dir}/BinDeobfBench.gz",
            f"{work_dir}/bindeobf_extracted",
            "/content/BinDeobfBench.gz",
            "/content/BINDEOFBENCH/raw-source/BinDeObfBench_rmGit",
        ]
        repos_candidates = [
            f"{work_dir}/repos",
            "/content/repos",
        ]
        gguf_candidates = [
            f"{work_dir}/models/autodecompiler-30b-gguf",
            "/content/models/autodecompiler-30b-gguf",
        ]
        sk2_outputs_candidates = [
            f"{work_dir}/sk2-outputs",
            "/content/sk2-outputs",
        ]
    else:
        repo_root = Path(__file__).resolve().parent.parent
        work_dir = str(repo_root / "working")
        tmp_dir = str(repo_root / "tmp")
        hf_cache = str(repo_root / "tmp" / "hf_cache")
        extract_dir = str(repo_root / "tmp" / "bindeobf_extracted")
        bindeobf_candidates = [
            str(repo_root / "raw-source" / "BinDeObfBench_rmGit"),
            str(repo_root / "BinDeobfBench.gz"),
        ]
        repos_candidates = [str(repo_root.parent)]
        gguf_candidates = [str(repo_root / "models")]
        sk2_outputs_candidates = [str(repo_root.parent / "SK2Decompile-EDA" / "dataset" / "sk2-outputs")]

    os.environ["HF_HOME"] = hf_cache
    os.environ["TRANSFORMERS_CACHE"] = hf_cache
    os.environ["VLLM_WORKER_MULTIPROC_METHOD"] = "spawn"

    output_dir = os.path.join(work_dir, "outputs")
    log_dir = os.path.join(work_dir, "logs")
    chart_dir = os.path.join(work_dir, "charts")

    if ensure_dirs:
        for d in (work_dir, tmp_dir, hf_cache, extract_dir, output_dir, log_dir, chart_dir):
            os.makedirs(d, exist_ok=True)

    return {
        "env": env,
        "work_dir": work_dir,
        "tmp_dir": tmp_dir,
        "hf_cache": hf_cache,
        "extract_dir": extract_dir,
        "output_dir": output_dir,
        "log_dir": log_dir,
        "chart_dir": chart_dir,
        "bindeobf_input_candidates": bindeobf_candidates,
        "repos_dir_candidates": repos_candidates,
        "gguf_candidates": gguf_candidates,
        "sk2_outputs_candidates": sk2_outputs_candidates,
        "zenodo_url": ZENODO_BINDEOBF_URL,
        "zenodo_md5": ZENODO_BINDEOBF_MD5,
    }


def resolve_existing_path(candidates: Iterable[str]) -> Optional[str]:
    """Return the first existing path from ``candidates``, or None."""
    for p in candidates:
        if p and os.path.exists(p):
            return p
    return None


def compute_md5(file_path: str, chunk_size: int = 1024 * 1024) -> str:
    """Compute hex MD5 checksum of a file."""
    h = hashlib.md5()
    with open(file_path, "rb") as f:
        while True:
            chunk = f.read(chunk_size)
            if not chunk:
                break
            h.update(chunk)
    return h.hexdigest()


def _dir_has_json(directory: str) -> bool:
    p = Path(directory)
    if not p.is_dir():
        return False
    return any(p.rglob("*.json")) or any(p.rglob("*.jsonl"))


def _is_gzip_magic(file_path: str) -> bool:
    try:
        with open(file_path, "rb") as f:
            return f.read(2) == b"\x1f\x8b"
    except OSError:
        return False


def discover_and_extract_bindeobf(
    candidates: Iterable[str],
    extract_dir: str,
    allow_download: bool = False,
    download_target: Optional[str] = None,
) -> str:
    """Locate or download BinDeobfBench data and safely extract it into ``extract_dir``.

    Handles four layout formats seamlessly:
      1. Already-extracted directory containing ``.json`` / ``.jsonl`` files.
      2. Directory containing ``BinDeobfBench.gz`` (or path directly to ``BinDeobfBench.gz``).
      3. ``.tar.gz`` archive or single-file gzip stream (``.gz`` wrapping a tar or raw JSON/JSONL).
      4. Optional Zenodo download on Colab when ``allow_download=True``.
    """
    os.makedirs(extract_dir, exist_ok=True)
    if _dir_has_json(extract_dir):
        return extract_dir

    source_path = resolve_existing_path(candidates)

    if source_path is None and allow_download:
        target = download_target or os.path.join(extract_dir, "BinDeobfBench.gz")
        print(f"[INFO] Downloading BinDeobfBench.gz from Zenodo -> {target}")
        urllib.request.urlretrieve(ZENODO_BINDEOBF_URL, target)
        md5_val = compute_md5(target)
        print(f"[INFO] Downloaded MD5={md5_val} (expected {ZENODO_BINDEOBF_MD5})")
        source_path = target

    if source_path is None:
        raise FileNotFoundError(
            "Could not locate BinDeobfBench dataset or archive in candidates: "
            + ", ".join(candidates)
        )

    archive_file: Optional[str] = None
    if os.path.isdir(source_path):
        gz_matches = sorted(Path(source_path).rglob("*.gz"))
        tar_matches = sorted(Path(source_path).rglob("*.tar*"))
        if gz_matches:
            archive_file = str(gz_matches[0])
        elif tar_matches:
            archive_file = str(tar_matches[0])
        elif _dir_has_json(source_path):
            return source_path
    else:
        archive_file = source_path

    if archive_file is None:
        return source_path

    if tarfile.is_tarfile(archive_file):
        print(f"[INFO] Extracting tar archive {archive_file} -> {extract_dir}")
        with tarfile.open(archive_file, "r:*") as tf:
            tf.extractall(extract_dir)
        return extract_dir

    if _is_gzip_magic(archive_file):
        out_name = os.path.basename(archive_file)[:-3] if archive_file.endswith(".gz") else "BinDeobfBench_decompressed"
        if not out_name:
            out_name = "BinDeobfBench.json"
        out_path = os.path.join(extract_dir, out_name)
        print(f"[INFO] Decompressing gzip stream {archive_file} -> {out_path}")
        with gzip.open(archive_file, "rb") as fin, open(out_path, "wb") as fout:
            shutil.copyfileobj(fin, fout)
        if tarfile.is_tarfile(out_path):
            print(f"[INFO] Inner tar detected, unpacking -> {extract_dir}")
            with tarfile.open(out_path, "r:*") as tf:
                tf.extractall(extract_dir)
            os.remove(out_path)
        elif not out_path.endswith((".json", ".jsonl")):
            with open(out_path, "rb") as f:
                head = f.read(64).lstrip()
            new_ext = ".json" if head.startswith((b"[", b"{")) else ".jsonl"
            renamed = out_path + new_ext
            os.replace(out_path, renamed)
        return extract_dir

    raise RuntimeError(f"Unsupported BinDeobfBench file format: {archive_file}")


def load_checkpoint_jsonl(path: str, key_field: str = "sample_id") -> Dict[str, dict]:
    """Load completed records from a JSONL checkpoint keyed by ``key_field``."""
    completed: Dict[str, dict] = {}
    if not path or not os.path.exists(path):
        return completed
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
                key = str(rec.get(key_field, ""))
                if key:
                    completed[key] = rec
            except json.JSONDecodeError:
                continue
    return completed


def append_jsonl(path: str, records: Iterable[dict]) -> int:
    """Append records atomically as JSON lines and flush to disk."""
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    count = 0
    with open(path, "a", encoding="utf-8") as f:
        for rec in records:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")
            count += 1
        f.flush()
    return count


def get_gpu_profile() -> Dict[str, Any]:
    """Inspect available CUDA GPUs and recommend vLLM / llama.cpp resource settings."""
    try:
        import torch

        if not torch.cuda.is_available():
            return {
                "cuda_available": False,
                "num_gpus": 0,
                "gpu_names": [],
                "total_vram_gb": 0.0,
                "tensor_parallel_size": 1,
                "recommended_max_model_len": 2048,
                "recommended_n_gpu_layers": 0,
            }
        num_gpus = torch.cuda.device_count()
        gpu_names = [torch.cuda.get_device_name(i) for i in range(num_gpus)]
        vram_per_gpu = [
            round(torch.cuda.get_device_properties(i).total_memory / (1024 ** 3), 2)
            for i in range(num_gpus)
        ]
        total_vram = round(sum(vram_per_gpu), 2)
        min_vram = min(vram_per_gpu) if vram_per_gpu else 0.0

        if total_vram >= 38:
            n_gpu_layers = -1 if num_gpus == 1 and min_vram >= 38 else 32
            max_len = 8192
        elif total_vram >= 28:
            # Kaggle 2x T4 (15-16 GB x 2)
            n_gpu_layers = 30
            max_len = 8192
        elif total_vram >= 20:
            # Colab L4 (24 GB)
            n_gpu_layers = 26
            max_len = 4096
        else:
            # Single T4 (15-16 GB)
            n_gpu_layers = 18
            max_len = 4096

        return {
            "cuda_available": True,
            "num_gpus": num_gpus,
            "gpu_names": gpu_names,
            "vram_per_gpu_gb": vram_per_gpu,
            "total_vram_gb": total_vram,
            "tensor_parallel_size": num_gpus,
            "recommended_max_model_len": max_len,
            "recommended_n_gpu_layers": n_gpu_layers,
        }
    except Exception as exc:
        return {
            "cuda_available": False,
            "num_gpus": 0,
            "gpu_names": [],
            "total_vram_gb": 0.0,
            "tensor_parallel_size": 1,
            "recommended_max_model_len": 2048,
            "recommended_n_gpu_layers": 0,
            "error": str(exc),
        }
