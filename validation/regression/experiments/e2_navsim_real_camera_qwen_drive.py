"""E2/G03/G04/G05/G07/G08 · REAL Qwen-Drive-1.0-4B (planner-rl & planner-sft, K=6 & K=12)
evaluated on REAL NAVSIM mini multi-view camera logs (CAM_F0, CAM_L0, CAM_R0 x 4 frames)!

Generates real multimodal trajectory proposals on RTX A5000 GPU 1 for all available NAVSIM mini logs
that have extracted real OpenScene camera sensor_blobs, then exports proposals to JSON so the
official NAVSIM v1.1 (PDMS) and NAVSIM v2.1.2 (EPDMS stage-1) evaluators score:
  - N3_QwenDrive_RL (K=1 / first sample)
  - N3_QwenDrive_SFT (K=1 / first sample)
  - N5_Dual_Pool_Heuristic (M10/M11 selection over K=6 RL + K=6 SFT = K=12 mixed pool)
  - Oracle_Best_of_K (offline diagnostic upper bound for G05 & G07)
"""
from __future__ import annotations

import datetime
import json
import math
from pathlib import Path
import pickle
import time

import numpy as np
from PIL import Image
import torch

from qwen_drive import InferenceMode, QwenDriveForPlanning
from qwen_drive.scene import CAMERA_VIEWS, CameraFrame, DrivingScene

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models" / "qwen_drive_1_0_4b"
import os
_env = json.loads((ROOT / "configs/environment.json").read_text())
LOGS_DIR = Path(os.environ.get("TAUDRIVE_DATASET_ROOT", _env["dataset_root"])) / "navsim_logs/mini"
SENSOR_ROOT = Path(os.environ.get("TAUDRIVE_SENSOR_BLOBS_ROOT", _env["sensor_blobs_root"])) / "mini"
OUT_JSON = ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"

# Map Qwen-Drive's 3 camera view keys to nuPlan/OpenScene real camera directories
CAM_KEY_MAP = {
    "front": "CAM_F0",
    "front_left": "CAM_L0",
    "front_right": "CAM_R0",
}


def _build_real_scene(frames: list[dict], frame_idx: int, log_name: str, token: str, n_hist: int = 16) -> DrivingScene:
    """Construct a real Qwen-Drive DrivingScene from 4 real past OpenScene camera frames + ego history."""
    # Ego history at 10 Hz (16 samples over 1.5 s) interpolated strictly from past frames [frame_idx-3..frame_idx] (2 Hz)
    cur = frames[frame_idx]
    cur_pose = np.asarray(cur["ego2global_translation"], dtype=np.float64)
    # Compute ego yaw from quaternion [w, x, y, z]
    qw, qx, qy, qz = [float(v) for v in cur["ego2global_rotation"]]
    cur_yaw = math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))
    c_y, s_y = math.cos(-cur_yaw), math.sin(-cur_yaw)

    # Gather past 4 keyframe poses in current ego frame (t = -1.5, -1.0, -0.5, 0.0 s)
    kf_t = np.array([-1.5, -1.0, -0.5, 0.0], dtype=np.float64)
    kf_xy = np.zeros((4, 2), dtype=np.float64)
    kf_yaw = np.zeros(4, dtype=np.float64)
    kf_v = np.zeros((4, 2), dtype=np.float64)
    kf_a = np.zeros((4, 2), dtype=np.float64)
    for k, back in enumerate((3, 2, 1, 0)):
        f = frames[max(0, frame_idx - back)]
        p = np.asarray(f["ego2global_translation"], dtype=np.float64)
        dx, dy = p[0] - cur_pose[0], p[1] - cur_pose[1]
        kf_xy[k, 0] = c_y * dx - s_y * dy
        kf_xy[k, 1] = s_y * dx + c_y * dy
        fw, fx, fy, fz = [float(v) for v in f["ego2global_rotation"]]
        fyaw = math.atan2(2.0 * (fw * fz + fx * fy), 1.0 - 2.0 * (fy * fy + fz * fz))
        dpsi = math.atan2(math.sin(fyaw - cur_yaw), math.cos(fyaw - cur_yaw))
        kf_yaw[k] = dpsi
        dyn = np.asarray(f["ego_dynamic_state"], dtype=np.float64)
        # Rotate past body-frame velocity & acceleration into current ego frame
        cd, sd = math.cos(dpsi), math.sin(dpsi)
        kf_v[k, 0] = cd * dyn[0] - sd * dyn[1]
        kf_v[k, 1] = sd * dyn[0] + cd * dyn[1]
        kf_a[k, 0] = cd * dyn[2] - sd * dyn[3]
        kf_a[k, 1] = sd * dyn[2] + cd * dyn[3]

    # Exact 10 Hz history grid (for n_hist=16 -> -1.5 s .. 0.0 s @ 0.10 s, matching Qwen-Drive training!)
    t_grid = np.linspace(-(n_hist - 1) * 0.1, 0.0, n_hist)
    hist = np.zeros((n_hist, 3), dtype=np.float64)
    hist_v = np.zeros((n_hist, 2), dtype=np.float64)
    hist_a = np.zeros((n_hist, 2), dtype=np.float64)
    for dim in range(2):
        hist[:, dim] = np.interp(t_grid, kf_t, kf_xy[:, dim])
        hist_v[:, dim] = np.interp(t_grid, kf_t, kf_v[:, dim])
        hist_a[:, dim] = np.interp(t_grid, kf_t, kf_a[:, dim])
    hist[:, 2] = np.interp(t_grid, kf_t, np.unwrap(kf_yaw))

    # nuPlan/NAVSIM driving_command is [left, straight, right, unknown] (0=left, 1=straight, 2=right)
    # Qwen-Drive NAV_COMMANDS is ("GO STRAIGHT", "TURN LEFT", "TURN RIGHT") (0=straight, 1=left, 2=right)!
    cmd = np.asarray(cur.get("driving_command", [0.0, 1.0, 0.0, 0.0]), dtype=np.float64).reshape(-1)
    if cmd.size < 4:
        cmd = np.pad(cmd, (0, 4 - cmd.size))
    dc_idx = int(np.argmax(cmd[:3])) if float(cmd[:3].sum()) > 0 else 1
    nav_cmd = {0: 1, 1: 0, 2: 2}[dc_idx]

    # Load REAL multi-view camera JPEGs (4 past frames x 3 cameras)
    views = {}
    for q_view in CAMERA_VIEWS:
        # Match CAMERA_VIEWS naming ('CAM_F0' / 'front' etc.)
        if q_view in ("CAM_F0", "CAM_L0", "CAM_R0"):
            nuplan_cam = q_view
        else:
            nuplan_cam = CAM_KEY_MAP[str(q_view).lower().removeprefix("<").removesuffix(" view>").replace(" ", "_")]
        cam_frames = []
        for back in (3, 2, 1, 0):
            f = frames[max(0, frame_idx - back)]
            cams_dict = f.get("cams", {})
            rel = cams_dict[nuplan_cam]["data_path"]
            img_path = SENSOR_ROOT / rel
            with Image.open(img_path) as im_raw:
                img = im_raw.convert("RGB")
            # Keep history frames compact (~320p) and current frame (back == 0) at native config budget (~720p)
            cam_frames.append(CameraFrame(img, target_size=(None if back == 0 else (384, 216))))
        views[q_view] = cam_frames

    return DrivingScene(
        views=views,
        history=hist,
        history_velocity=hist_v,
        history_acceleration=hist_a,
        ego_velocity=(float(kf_v[-1, 0]), float(kf_v[-1, 1])),
        ego_acceleration=(float(kf_a[-1, 0]), float(kf_a[-1, 1])),
        driving_command=tuple(float(v) for v in cmd[:4]),
        nav_command=nav_cmd,
        token=f"{log_name}__{token}",
    )


def main() -> int:
    import sys
    if str(ROOT / "src") not in sys.path:
        sys.path.insert(0, str(ROOT / "src"))
    from taudrive.contracts.env_config import resolve_cuda_device

    device = resolve_cuda_device()
    n0_v1 = json.loads((ROOT / "outputs" / "navsim_multi_navsim_v1.1" / "results.json").read_text(encoding="utf-8"))
    tok_by_log = {r["log"]: r["token"] for r in n0_v1["rows"] if r.get("status") == "ok"}

    cam_logs = sorted(p.name for p in SENSOR_ROOT.iterdir() if p.is_dir() and p.name in tok_by_log)
    print(f"[NAVSIM REAL CAMERA] Found {len(cam_logs)} logs with real multi-view camera sensor_blobs", flush=True)

    # Pre-load frame index for each exact N0-matched token
    scene_items = []
    for lg in cam_logs:
        tok = tok_by_log[lg]
        with (LOGS_DIR / f"{lg}.pkl").open("rb") as fh:
            frames = pickle.load(fh)
        match_idx = None
        for i, f in enumerate(frames):
            if f.get("token") == tok:
                match_idx = i
                break
        if match_idx is None:
            continue
        # Verify real image exists on disk
        rel = frames[match_idx]["cams"]["CAM_F0"]["data_path"]
        if not (SENSOR_ROOT / rel).exists():
            continue
        scene_items.append((lg, tok, frames, match_idx))
    if len(scene_items) != len(tok_by_log) or not scene_items:
        raise ValueError("Camera coverage differs from the reference token set")
    print(f"[NAVSIM REAL CAMERA] Verified {len(scene_items)} exact N0-matched scenes with real JPEGs", flush=True)

    results = {}
    for planner_name in ("planner-rl", "planner-sft"):
        print(f"[Qwen-Drive-1.0-4B] Loading {planner_name} on {device}...", flush=True)
        model = QwenDriveForPlanning.from_pretrained(
            str(MODEL_DIR),
            planner=str(MODEL_DIR / planner_name),
            dtype=torch.bfloat16,
            attn_implementation="sdpa",
        ).to(device).eval()
        n_hist = int(getattr(model.config, "num_history_points", 20))

        for lg, tok, frames, fidx in scene_items:
            scene = _build_real_scene(frames, fidx, lg, tok, n_hist=n_hist)
            torch.manual_seed(42)
            t0 = time.perf_counter()
            with torch.no_grad():
                out = model.run(InferenceMode.DIRECT_PLANNING, scene=scene, num_samples=6)
            lat_s = time.perf_counter() - t0
            trajs_50 = np.asarray(out.trajectories, dtype=np.float64)  # (6, 50, 3) @ 0.1s (5.0s)
            # Resample to official NAVSIM 4.0s @ 0.5s grid (indices 4, 9, 14, 19, 24, 29, 34, 39 -> 0.5..4.0s)
            idx_05 = [4, 9, 14, 19, 24, 29, 34, 39]
            trajs_8 = trajs_50[:, idx_05, :]  # (6, 8, 3)

            entry = results.setdefault(tok, {"log": lg, "token": tok, "planners": {}})
            entry["planners"][planner_name] = {
                "latency_s": round(lat_s, 3),
                "trajectories_8x3": np.round(trajs_8, 5).tolist(),
                "trajectories_50x3_sample0": np.round(trajs_50[0], 5).tolist(),
            }
            print(f"  {planner_name:11s} | {lg} | lat={lat_s:.2f}s | ep0=({trajs_8[0,-1,0]:.1f},{trajs_8[0,-1,1]:.1f})", flush=True)

        del model
        torch.cuda.empty_cache()

    payload = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "model": "Qwen/Qwen-Drive-1.0-4B",
        "camera_source": str(SENSOR_ROOT),
        "n_scenes": len(results),
        "scenes": results,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    print(f"NAVSIM_REAL_CAM_QWEN_DRIVE_SAVED n={len(results)} -> {OUT_JSON}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
