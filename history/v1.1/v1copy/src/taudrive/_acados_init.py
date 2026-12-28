"""Configure acados environment variables without polluting global BLAS symbols."""
from __future__ import annotations

import json
import logging
import os
from pathlib import Path

_LOG = logging.getLogger(__name__)


def _resolve_acados_dir() -> str:
    env_dir = os.environ.get("ACADOS_SOURCE_DIR")
    if env_dir:
        return env_dir
    cfg_path = Path(__file__).resolve().parents[2] / "configs" / "environment.json"
    if cfg_path.is_file():
        try:
            cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
            explicit_dir = cfg.get("acados_source_dir")
            if isinstance(explicit_dir, str) and explicit_dir and Path(explicit_dir).is_dir():
                return explicit_dir
            cache_root = cfg.get("cache_root")
            if isinstance(cache_root, str) and cache_root:
                candidate = Path(cache_root) / "acados"
                if candidate.is_dir():
                    return str(candidate)
        except (OSError, ValueError) as exc:
            _LOG.debug("Failed reading acados path from environment.json: %s", exc)
    return str(Path(__file__).resolve().parents[2] / "vendor/acados")


_ACADOS_DIR = os.environ.setdefault("ACADOS_SOURCE_DIR", _resolve_acados_dir())
_LIB_DIR = os.path.join(_ACADOS_DIR, "lib")
if os.path.isdir(_LIB_DIR):
    cur = os.environ.get("LD_LIBRARY_PATH", "")
    if _LIB_DIR not in cur.split(":"):
        os.environ["LD_LIBRARY_PATH"] = f"{_LIB_DIR}:{cur}" if cur else _LIB_DIR
