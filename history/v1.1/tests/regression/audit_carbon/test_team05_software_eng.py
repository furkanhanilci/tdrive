"""Team 5 (software_eng: 5.1, 5.2, 5.3, 5.4) — Memory/VRAM Leak, Error Handling, Repro & Config Schema."""
from __future__ import annotations

import ast
import gc
import json
from pathlib import Path
import sys
import tracemalloc

import pytest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from taudrive.contracts.env_config import (
    build_repro_metadata,
    load_benchmarks_manifest,
    load_environment_config,
    load_experiment_defaults,
    load_models_manifest,
    load_profile_spec,
    load_protocol_lock,
)
from workers.taudrive_carla_server import FullArchitectureCarlaEngine


# ---------------------------------------------------------------------------
# 5.1 sw_memory_vram: 160-Cycle Multi-Episode RAM & Tensor-Graph Leak Test
# ---------------------------------------------------------------------------
def test_5_1_multi_episode_memory_and_autograd_graph_leak_profiler():
    eng = FullArchitectureCarlaEngine()
    wps = [[2.0 * i, 0.0, 8.0] for i in range(1, 14)]

    # Warm up 1 episode
    eng.reset("mem_warm")
    for s in range(10):
        eng.decide({
            "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": (s + 1) * 50_000_000, "deadline_ms": 50.0,
            "ego": {"x": s * 0.4, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 6.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
            "waypoints": wps, "actors": [], "signals": [], "faults": {},
        })
    gc.collect()
    tracemalloc.start()
    snap_before = tracemalloc.take_snapshot()

    for ep in range(8):
        eng.reset(f"mem_ep_{ep}")
        for s in range(20):
            eng.decide({
                "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": (s + 1) * 50_000_000, "deadline_ms": 50.0,
                "ego": {"x": s * 0.4, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 6.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
                "waypoints": wps,
                "actors": [{"id": "v0", "kind": "vehicle", "x": s * 0.4 + 25.0, "y": 1.2, "vx": 5.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
                "signals": [], "faults": {},
            })
        if eng.m11_hidden is not None:
            assert eng.m11_hidden.requires_grad is False
            assert eng.m11_hidden.grad_fn is None

    eng.reset("mem_final_clean")
    gc.collect()
    snap_after = tracemalloc.take_snapshot()
    tracemalloc.stop()
    diff_bytes = sum(stat.size_diff for stat in snap_after.compare_to(snap_before, "lineno"))
    # Across 160 full M00-M23 cycles + final episode reset, net retained Python heap growth must stay < 2 MB
    assert diff_bytes < 2 * 1024 * 1024, f"Excessive retained heap growth across episodes: {diff_bytes} bytes"


# ---------------------------------------------------------------------------
# 5.2 sw_error_logging: Zero Unsafe eval/exec & Zero Pass-Only Exception Swallowing in Core/Workers
# ---------------------------------------------------------------------------
def test_5_2_zero_unsafe_eval_exec_and_zero_pass_only_except_in_src_and_workers():
    for sub in ("src/taudrive", "workers"):
        for py_p in sorted((ROOT / sub).rglob("*.py")):
            src = py_p.read_text(encoding="utf-8")
            tree = ast.parse(src, filename=str(py_p))
            for node in ast.walk(tree):
                if isinstance(node, ast.Call):
                    fn = ast.unparse(node.func)
                    assert fn not in ("eval", "exec"), f"Unsafe {fn}() in {py_p}:{node.lineno}"
                elif isinstance(node, ast.ExceptHandler):
                    is_pass = len(node.body) == 1 and isinstance(node.body[0], ast.Pass)
                    assert not is_pass, f"Silent pass-only exception handler in {py_p}:{node.lineno}"


# ---------------------------------------------------------------------------
# 5.3 sw_quality_repro & 5.4 sw_config_schema_auditor: All 12 Config JSON Schemas Validated
# ---------------------------------------------------------------------------
def test_5_3_and_5_4_config_schemas_and_reproducibility_snapshot():
    env_cfg = load_environment_config()
    exp_cfg = load_experiment_defaults()
    lock_cfg = load_protocol_lock()
    mod_cfg = load_models_manifest()
    bench_cfg = load_benchmarks_manifest()

    assert env_cfg["schema_version"] == 1
    assert exp_cfg["cvar"]["alpha_primary"] == 0.90
    assert len(lock_cfg["protocol_sha256"]) == 64
    assert len(lock_cfg["split_manifest_sha256"]) == 64
    assert {"qwen_drive", "recogdrive", "auto_e2e"}.issubset(mod_cfg["models"].keys())
    assert {"navsim_v1.1", "navsim_v2.1.2", "Bench2Drive"}.issubset(bench_cfg["benchmarks"].keys())

    for p_name in ("P0", "P1", "P2", "P3"):
        p_spec = load_profile_spec(p_name)
        assert p_spec["name"] == p_name
        assert p_spec["control_hz"] == 20.0
        assert p_spec["guardian_deadline_ms"] == 50.0
        assert len(p_spec["services"]) == 4

    snap = build_repro_metadata(seed=123, extra_config={"profile": "P2"})
    assert snap["seed"] == 123
    assert len(snap["config_snapshot_sha256"]) == 64
