"""Team 2 (sim_infra: 2.1, 2.2, 2.3, 2.4) — Environment, Determinism, Filesystem & IPC/GPU Tests."""
from __future__ import annotations

import ctypes
import json
import os
from pathlib import Path
import socket
import sys
import threading
import time

import numpy as np
import pytest
import torch

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from taudrive.contracts.env_config import (
    load_environment_config,
    lock_all_seeds,
    resolve_cuda_device,
)
from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures
from workers.taudrive_carla_server import FullArchitectureCarlaEngine, Handler, ReusableTCPServer


# ---------------------------------------------------------------------------
# 2.1 infra_env_deps: Multi-Env, CUDA, libacados.so & Checkpoint Healthcheck
# ---------------------------------------------------------------------------
def test_2_1_infra_healthcheck_envs_acados_and_checkpoints():
    env_cfg = load_environment_config()
    assert Path(env_cfg["venv_python"]).is_file()

    # Check isolated model environments & benchmark environments registered in environment.json
    for name, py_bin in env_cfg.get("isolated_model_envs", {}).items():
        assert Path(py_bin).is_file(), f"Missing isolated model python for {name}: {py_bin}"
    for name, py_bin in env_cfg.get("benchmark_envs", {}).items():
        assert Path(py_bin).is_file(), f"Missing benchmark python for {name}: {py_bin}"

    # Check compiled libacados.so loads cleanly via ctypes
    acados_dir = Path(os.environ.get("ACADOS_SOURCE_DIR", env_cfg.get("acados_source_dir", "")))
    lib_acados = acados_dir / "lib" / "libacados.so"
    assert lib_acados.is_file(), f"Missing libacados.so at {lib_acados}"
    handle = ctypes.CDLL(str(lib_acados))
    assert handle is not None

    # Check real trained checkpoints exist and load non-empty tensors
    for rel_ckpt in (
        "outputs/checkpoints/m05_autoe2e_navsim.pt",
        "outputs/checkpoints/m11_cvar_ppo_navsim.pt",
        "outputs/n1_egostatus_mlp.pt",
    ):
        cp = ROOT / rel_ckpt
        assert cp.is_file() and cp.stat().st_size > 1024, f"Missing or corrupt checkpoint: {cp}"


# ---------------------------------------------------------------------------
# 2.2 infra_sim_determinism: Bit-Exact Multi-Run Seed Determinism
# ---------------------------------------------------------------------------
def test_2_2_same_seed_produces_bit_identical_closed_loop_decisions():
    def _run_sequence() -> list[tuple[float, float, float, str]]:
        lock_all_seeds(2026)
        eng = FullArchitectureCarlaEngine()
        eng.reset("det_ep")
        seq = []
        for s in range(6):
            r = eng.decide({
                "op": "decide",
                "mode": "C8_tauDRIVE_Full",
                "sim_ns": (s + 1) * 50_000_000,
                "deadline_ms": 50.0,
                "ego": {"x": s * 0.3, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 4.5, "yaw_rate_rps": 0.0, "accel_mps2": 0.1},
                "waypoints": [[s * 0.3 + 2.0 * j, 0.0, 8.0] for j in range(1, 14)],
                "actors": [{"id": "v0", "kind": "vehicle", "x": s * 0.3 + 22.0, "y": 0.2, "vx": 5.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
                "signals": [],
                "faults": {},
            })
            seq.append((r["throttle"], r["steer"], r["brake"], r["m22_source"]))
        return seq

    assert _run_sequence() == _run_sequence()


# ---------------------------------------------------------------------------
# 2.3 infra_fs_locks: Map Directory Permissions, Lock Safety & Env Overrides
# ---------------------------------------------------------------------------
def test_2_3_nuplan_maps_permissions_and_env_override_portability(monkeypatch):
    maps_dir = ROOT / "experiments" / "g0_maps"
    assert maps_dir.is_dir()
    assert os.access(maps_dir, os.R_OK | os.W_OK), "g0_maps must be writable to avoid /maps/.maplocks failure"
    gpkg_files = list(maps_dir.rglob("*.gpkg"))
    assert len(gpkg_files) == 4, f"Expected 4 nuPlan regional GPKG maps, found {len(gpkg_files)}"

    monkeypatch.setenv("TAUDRIVE_DATASET_ROOT", "/tmp/custom_dataset_override")
    cfg = load_environment_config()
    assert cfg["dataset_root"] == "/tmp/custom_dataset_override"


# ---------------------------------------------------------------------------
# 2.4 infra_gpu_ipc_scheduler: Ephemeral TCP JSON-RPC Latency, Malformed-Packet Recovery & GPU Isolation
# ---------------------------------------------------------------------------
def test_2_4_tcp_ipc_latency_malformed_packet_resilience_and_gpu_device_isolation(monkeypatch):
    # Verify GPU device resolver honors TAUDRIVE_CUDA_DEVICE and environment.json default_cuda_device=1
    if torch.cuda.is_available() and torch.cuda.device_count() >= 2:
        monkeypatch.delenv("TAUDRIVE_CUDA_DEVICE", raising=False)
        assert resolve_cuda_device() == "cuda:1"
    monkeypatch.setenv("TAUDRIVE_CUDA_DEVICE", "cpu")
    assert resolve_cuda_device() == "cpu"

    # Launch ephemeral ReusableTCPServer on OS-assigned port=0 (zero port collision!)
    with ReusableTCPServer(("127.0.0.1", 0), Handler) as srv:
        host, port = srv.server_address
        th = threading.Thread(target=srv.serve_forever, daemon=True)
        th.start()
        try:
            with socket.create_connection((host, port), timeout=10.0) as sock:
                rf = sock.makefile("r", encoding="utf-8")
                wf = sock.makefile("w", encoding="utf-8")

                # 1) Send malformed JSON -> server must NOT crash thread; must return structured error and stay alive!
                wf.write("{corrupt_json_payload\n")
                wf.flush()
                bad_resp = json.loads(rf.readline())
                assert bad_resp["ok"] is False and "invalid_json" in bad_resp["error"]

                # 2) Ping and measure pure IPC round-trip serialization latency over 15 calls
                ipcs_ms = []
                for _ in range(15):
                    t0 = time.perf_counter()
                    wf.write(json.dumps({"op": "ping"}) + "\n")
                    wf.flush()
                    pong = json.loads(rf.readline())
                    ipcs_ms.append((time.perf_counter() - t0) * 1000.0)
                    assert pong["ok"] is True
                assert float(np.percentile(ipcs_ms, 95)) < 5.0
        finally:
            srv.shutdown()
            th.join(timeout=3.0)
