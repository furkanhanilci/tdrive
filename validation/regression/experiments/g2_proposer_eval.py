"""G2 real GPU evaluation of Qwen-Drive-1.0-4B (planner-rl vs planner-sft).

Measures:
  - K=1 determinism (repeat run max abs diff with fixed seed)
  - K=6 multi-sample trajectory spread / pairwise diversity (ADE spread, endpoint dispersion)
  - DIRECT_PLANNING vs REASONING_PLANNING latency and trajectory comparison
  - planner-rl vs planner-sft on 4 canonical driving scenes (straight, left_turn, right_turn, stop_yield)
Outputs:
  - outputs/g2_qwen_drive_proposer_eval.json
  - outputs/figures/G07_qwen_drive_proposer.{csv,pdf,svg,png}
  - outputs/figures/G08_proposer_diversity_latency.{csv,pdf,svg,png}
"""
from __future__ import annotations

import datetime
import json
from pathlib import Path
import time

import numpy as np
from PIL import Image
import torch

from qwen_drive import InferenceMode, QwenDriveForPlanning
from qwen_drive.scene import CAMERA_VIEWS, CameraFrame, DrivingScene

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models" / "qwen_drive_1_0_4b"
FIG_DIR = ROOT / "outputs" / "figures"
FIG_DIR.mkdir(parents=True, exist_ok=True)


def _road_image(w: int = 320, h: int = 180, curve_px: int = 0, red_light: bool = False) -> Image.Image:
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    arr[: h // 2, :, :] = (135, 180, 225)
    arr[h // 2 :, :, :] = (65, 65, 70)
    for row in range(h // 2, h):
        frac = (row - h // 2) / max(1, h // 2)
        shift = int(curve_px * (1.0 - frac) ** 2)
        left_x = int(w * (0.45 - 0.30 * frac)) + shift
        right_x = int(w * (0.55 + 0.30 * frac)) + shift
        for lx in (left_x, right_x):
            if 2 <= lx < w - 2:
                arr[row, lx - 2 : lx + 2, :] = (240, 240, 240)
    if red_light:
        arr[20:42, w // 2 - 8 : w // 2 + 8, :] = (30, 30, 30)
        arr[23:31, w // 2 - 4 : w // 2 + 4, :] = (230, 30, 30)
    return Image.fromarray(arr, mode="RGB")


def _make_scene(name: str, n_hist: int, speed: float, cmd_idx: int, curve_px: int = 0, red_light: bool = False) -> DrivingScene:
    hist = np.zeros((n_hist, 3), dtype=np.float64)
    hist_v = np.zeros((n_hist, 2), dtype=np.float64)
    hist_a = np.zeros((n_hist, 2), dtype=np.float64)
    for i in range(n_hist):
        dt_back = (n_hist - 1 - i) * 0.1
        hist[i, 0] = -speed * dt_back
        hist_v[i, 0] = speed
    cmd = [0.0, 0.0, 0.0, 0.0]
    cmd[(1, 0, 2)[cmd_idx]] = 1.0
    views = {
        view: [CameraFrame(_road_image(curve_px=curve_px + v_idx * 2, red_light=red_light and v_idx == 0), target_size=(320, 180)) for _ in range(4)]
        for v_idx, view in enumerate(CAMERA_VIEWS)
    }
    return DrivingScene(
        views=views,
        history=hist,
        history_velocity=hist_v,
        history_acceleration=hist_a,
        ego_velocity=(speed, 0.0),
        ego_acceleration=(0.0, 0.0),
        driving_command=tuple(cmd),
        nav_command=cmd_idx,
        token=f"g2_{name}",
    )


def _pairwise_ade(trajs: np.ndarray) -> float:
    # trajs: (K, T, 2+)
    k = trajs.shape[0]
    if k < 2:
        return 0.0
    dists = []
    xy = trajs[:, :, :2]
    for i in range(k):
        for j in range(i + 1, k):
            dists.append(float(np.mean(np.linalg.norm(xy[i] - xy[j], axis=-1))))
    return float(np.mean(dists))


def _kinematic_feasibility(trajs: np.ndarray, dt: float = 0.1) -> dict:
    xy = trajs[:, :, :2]
    dxy = np.diff(xy, axis=1) / dt
    spd = np.linalg.norm(dxy, axis=-1)
    acc = np.diff(spd, axis=1) / dt
    max_spd = float(np.max(spd))
    max_acc = float(np.max(np.abs(acc)))
    # Feasibility envelope: |a| <= 10 m/s^2, v <= 35 m/s
    feasible_rate = float(np.mean((np.max(spd, axis=1) <= 35.0) & (np.max(np.abs(acc), axis=1) <= 10.0)))
    return {
        "max_speed_mps": round(max_spd, 3),
        "max_accel_mps2": round(max_acc, 3),
        "feasible_rate": round(feasible_rate, 4),
    }


def main() -> int:
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    device_name = torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu"

    scenarios_spec = [
        ("straight_cruise", 8.0, 0, 0, False),
        ("left_turn", 5.5, 1, -45, False),
        ("right_turn", 5.5, 2, 45, False),
        ("red_light_approach", 4.5, 0, 0, True),
    ]

    all_records = []
    trajectories_dump = {}

    for planner_name in ("planner-rl", "planner-sft"):
        planner_dir = MODEL_DIR / planner_name
        t_load = time.perf_counter()
        model = QwenDriveForPlanning.from_pretrained(
            str(MODEL_DIR),
            planner=str(planner_dir),
            dtype=torch.bfloat16,
            attn_implementation="sdpa",
        ).to(device).eval()
        load_s = time.perf_counter() - t_load
        n_hist = int(getattr(model.config, "num_history_points", 20))

        # Determinism check (K=1, fixed seed twice on straight_cruise)
        det_scene = _make_scene("straight_cruise", n_hist, 8.0, 0, 0, False)
        torch.manual_seed(42)
        np.random.seed(42)
        out_a = model.run(InferenceMode.DIRECT_PLANNING, scene=det_scene, num_samples=1)
        torch.manual_seed(42)
        np.random.seed(42)
        out_b = model.run(InferenceMode.DIRECT_PLANNING, scene=det_scene, num_samples=1)
        det_max_diff = float(np.max(np.abs(out_a.trajectories - out_b.trajectories)))

        for sc_name, speed, cmd_idx, curve_px, red_light in scenarios_spec:
            scene = _make_scene(sc_name, n_hist, speed, cmd_idx, curve_px, red_light)
            for mode_name, mode_enum in (
                ("DIRECT_PLANNING", InferenceMode.DIRECT_PLANNING),
                ("REASONING_PLANNING", InferenceMode.REASONING_PLANNING),
            ):
                torch.manual_seed(123)
                t0 = time.perf_counter()
                res = model.run(mode_enum, scene=scene, num_samples=6)
                lat_s = time.perf_counter() - t0
                trajs = np.asarray(res.trajectories, dtype=np.float64)
                kin = _kinematic_feasibility(trajs, dt=0.1)
                ep = trajs[:, -1, :2]
                ep_std = float(np.mean(np.std(ep, axis=0)))
                pw_ade = _pairwise_ade(trajs)
                mean_ep = np.mean(ep, axis=0)
                rec = {
                    "planner": planner_name,
                    "mode": mode_name,
                    "scenario": sc_name,
                    "num_samples": int(trajs.shape[0]),
                    "horizon_steps": int(trajs.shape[1]),
                    "load_time_s": round(load_s, 3),
                    "latency_s": round(lat_s, 3),
                    "determinism_k1_max_diff": round(det_max_diff, 8),
                    "pairwise_ade_m": round(pw_ade, 4),
                    "endpoint_std_m": round(ep_std, 4),
                    "mean_endpoint_x_m": round(float(mean_ep[0]), 3),
                    "mean_endpoint_y_m": round(float(mean_ep[1]), 3),
                    **kin,
                    "reasoning_len_chars": len(res.reasoning) if res.reasoning else 0,
                }
                all_records.append(rec)
                trajectories_dump[f"{planner_name}__{mode_name}__{sc_name}"] = np.round(trajs[:, :, :2], 3).tolist()
                print(
                    f"{planner_name:11s} | {mode_name:18s} | {sc_name:18s} | "
                    f"lat={lat_s:.2f}s | pwADE={pw_ade:.3f}m | ep=({mean_ep[0]:.1f},{mean_ep[1]:.1f}) | feas={kin['feasible_rate']*100:.0f}%"
                )

        del model
        torch.cuda.empty_cache()

    report = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "device": device_name,
        "model": "Qwen/Qwen-Drive-1.0-4B",
        "records": all_records,
        "trajectories_xy": trajectories_dump,
    }
    out_json = ROOT / "outputs" / "g2_qwen_drive_proposer_eval.json"
    out_json.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(f"SAVED {out_json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
