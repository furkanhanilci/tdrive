"""Central environment, device-isolation, seed-locking, and frozen-test-split guardrails."""
from __future__ import annotations

import datetime
from hashlib import sha256
import json
import os
from pathlib import Path
import platform
import random
from typing import Any

import numpy as np

TDRIVE_ROOT = Path(os.environ.get("TAUDRIVE_ROOT", Path(__file__).resolve().parents[3]))
CONFIGS_ROOT = TDRIVE_ROOT / "configs"


def _read_json(rel_path: str) -> dict[str, Any]:
    p = CONFIGS_ROOT / rel_path
    if not p.is_file():
        return {}
    return json.loads(p.read_text(encoding="utf-8"))


def load_environment_config() -> dict[str, Any]:
    cfg = _read_json("environment.json")
    if os.environ.get("TAUDRIVE_DATASET_ROOT"):
        cfg["dataset_root"] = os.environ["TAUDRIVE_DATASET_ROOT"]
    if os.environ.get("TAUDRIVE_SENSOR_BLOBS_ROOT"):
        cfg["sensor_blobs_root"] = os.environ["TAUDRIVE_SENSOR_BLOBS_ROOT"]
    if os.environ.get("TAUDRIVE_CACHE_ROOT"):
        cfg["cache_root"] = os.environ["TAUDRIVE_CACHE_ROOT"]
    return cfg


def load_experiment_defaults() -> dict[str, Any]:
    return _read_json("experiment/defaults.json")


def load_protocol_lock() -> dict[str, Any]:
    return _read_json("protocol_lock.json")


def load_models_manifest() -> dict[str, Any]:
    return _read_json("model/models.json")


def load_benchmarks_manifest() -> dict[str, Any]:
    return _read_json("benchmark/benchmarks.json")


def load_profile_spec(name: str) -> dict[str, Any]:
    return _read_json(f"profile/{name}.json")


def resolve_cuda_device() -> str:
    """Resolve safe CUDA device honoring TAUDRIVE_CUDA_DEVICE and configs/environment.json.

    Prevents hardcoded 'cuda:0' OOM collisions when GPU 0 hosts external inference services
    while gracefully falling back to 'cuda:0' on single-GPU hosts or 'cpu' without CUDA.
    """
    import torch

    override = os.environ.get("TAUDRIVE_CUDA_DEVICE", "").strip()
    if override:
        if override == "cpu" or not torch.cuda.is_available():
            return "cpu"
        if override.startswith("cuda:"):
            idx = int(override.split(":", 1)[1])
            return override if idx < torch.cuda.device_count() else "cuda:0"
        if override.isdigit():
            idx = int(override)
            return f"cuda:{idx}" if idx < torch.cuda.device_count() else "cuda:0"
        return override

    if not torch.cuda.is_available():
        return "cpu"
    env_cfg = load_environment_config()
    pref_idx = int(env_cfg.get("gpu", {}).get("default_cuda_device", 0))
    n_dev = torch.cuda.device_count()
    if 0 <= pref_idx < n_dev:
        return f"cuda:{pref_idx}"
    return "cuda:0"


def lock_all_seeds(seed: int) -> None:
    """Deterministically lock Python, NumPy, and PyTorch CPU/CUDA RNGs."""
    import torch

    random.seed(seed)
    np.random.seed(seed)
    torch.manual_seed(seed)
    if torch.cuda.is_available():
        torch.cuda.manual_seed_all(seed)
    if hasattr(torch.backends, "cudnn"):
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False


def verify_frozen_test_split_untouched(selection_split: str) -> None:
    """Hard guardrail forbidding checkpoint selection, hyperparameter tuning, or calibration on test."""
    norm = str(selection_split).strip().lower()
    if "test" in norm:
        raise ValueError(
            f"CRITICAL PROTOCOL VIOLATION: Frozen test split ({selection_split!r}) cannot be used "
            "for checkpoint selection, calibration, or hyperparameter tuning."
        )


def build_repro_metadata(seed: int, extra_config: dict[str, Any] | None = None) -> dict[str, Any]:
    """Capture NeurIPS-grade reproducibility snapshot (commits, locked protocol SHAs, seed, runtime)."""
    import torch

    lock = load_protocol_lock()
    env_cfg = load_environment_config()
    models_cfg = load_models_manifest()
    commits: dict[str, str] = {}
    for m_key, m_val in models_cfg.get("models", {}).items():
        if isinstance(m_val, dict) and "commit" in m_val:
            commits[m_key] = str(m_val["commit"])
    benches_cfg = load_benchmarks_manifest()
    for b_key, b_val in benches_cfg.get("benchmarks", {}).items():
        if isinstance(b_val, dict) and "commit" in b_val:
            commits[b_key] = str(b_val["commit"])
    pins_p = Path(env_cfg.get("reference_root", "")) / "05_Sablonlar" / "source_pins.json"
    if pins_p.is_file():
        try:
            pins = json.loads(pins_p.read_text(encoding="utf-8"))
            for repo_name, repo_meta in pins.get("repositories", pins).items():
                if isinstance(repo_meta, dict) and "commit" in repo_meta:
                    commits.setdefault(repo_name, str(repo_meta["commit"]))
        except (OSError, ValueError) as exc:
            raise ValueError(f"Invalid source pin metadata at {pins_p}") from exc

    snap = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "seed": int(seed),
        "python_version": platform.python_version(),
        "torch_version": getattr(torch, "__version__", "unknown"),
        "cuda_available": bool(torch.cuda.is_available()),
        "resolved_device": resolve_cuda_device(),
        "protocol_sha256": lock.get("protocol_sha256", ""),
        "split_manifest_sha256": lock.get("split_manifest_sha256", ""),
        "git_commits": commits,
        "extra_config": extra_config or {},
    }
    snap["config_snapshot_sha256"] = sha256(
        json.dumps(snap, sort_keys=True, separators=(",", ":"), default=str).encode("utf-8")
    ).hexdigest()
    return snap


def require_session_disjoint(records: list[dict]) -> None:
    """Reject reuse of a continuous vehicle recording across experiment splits."""
    owners = {}
    for row in records:
        parts = row["log"].split("_")
        key = "_".join(parts[:2]) if len(parts)>1 and parts[1].startswith("veh-") else row["log"]
        if owners.setdefault(key, row["split"]) != row["split"]:
            raise ValueError(f"Training blocked: recording sessions overlap at {key}")
