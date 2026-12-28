"""T12 / E11 Part 2: Real Qwen-Drive-1.0-4B (REASONING_PLANNING) Multi-View VLM Benchmark
on the EXACT SAME 36 unseen NAVSIM mini test scenes (12 test logs x 3 frames) on GPU 0!
"""
from __future__ import annotations

import json
import math
from pathlib import Path
import pickle
import sys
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
OUT_JSON = ROOT / "outputs" / "t12_qwendrive_vlm_real.json"

CLASS_NAMES = [
    "CLEAR_FLOWING",
    "EGO_STOPPED",
    "LEAD_CLOSE",
    "LEFT_CONFLICT",
    "RIGHT_CONFLICT",
    "VRU_HAZARD",
]
CAM_KEY_MAP = {"front": "CAM_F0", "front_left": "CAM_L0", "front_right": "CAM_R0"}


def _classify_frame(frame: dict) -> int:
    dyn = np.asarray(frame["ego_dynamic_state"], dtype=np.float64)
    spd = float(math.hypot(dyn[0], dyn[1]))
    anns = frame.get("anns", {})
    boxes = np.asarray(anns.get("gt_boxes", []), dtype=np.float64)
    names = anns.get("gt_names", [])
    has_vru = has_lead = has_left = has_right = False
    if boxes.ndim == 2 and len(boxes) > 0:
        for i in range(len(boxes)):
            x, y = float(boxes[i, 0]), float(boxes[i, 1])
            nm = str(names[i]).lower() if i < len(names) else ""
            if ("pedestrian" in nm or "bicycle" in nm) and (-2.0 <= x <= 22.0 and abs(y) <= 5.5):
                has_vru = True
            elif "vehicle" in nm:
                if 1.0 <= x <= 22.0 and abs(y) <= 2.2:
                    has_lead = True
                elif -4.0 <= x <= 20.0 and 2.2 < y <= 6.5:
                    has_left = True
                elif -4.0 <= x <= 20.0 and -6.5 <= y < -2.2:
                    has_right = True
    if has_vru:
        return 5
    if spd < 0.8:
        return 1
    if has_lead:
        return 2
    if has_left:
        return 3
    if has_right:
        return 4
    return 0


def _build_scene(frames: list[dict], frame_idx: int, lg: str, n_hist: int = 16) -> DrivingScene:
    cur = frames[frame_idx]
    cur_pose = np.asarray(cur["ego2global_translation"], dtype=np.float64)
    qw, qx, qy, qz = [float(v) for v in cur["ego2global_rotation"]]
    cur_yaw = math.atan2(2.0 * (qw * qz + qx * qy), 1.0 - 2.0 * (qy * qy + qz * qz))
    c_y, s_y = math.cos(-cur_yaw), math.sin(-cur_yaw)
    kf_t = np.array([-1.5, -1.0, -0.5, 0.0], dtype=np.float64)
    kf_xy = np.zeros((4, 2)); kf_yaw = np.zeros(4); kf_v = np.zeros((4, 2)); kf_a = np.zeros((4, 2))
    for k, back in enumerate((3, 2, 1, 0)):
        f = frames[max(0, frame_idx - back)]
        p = np.asarray(f["ego2global_translation"], dtype=np.float64)
        dx, dy = p[0] - cur_pose[0], p[1] - cur_pose[1]
        kf_xy[k, 0] = c_y * dx - s_y * dy; kf_xy[k, 1] = s_y * dx + c_y * dy
        fw, fx, fy, fz = [float(v) for v in f["ego2global_rotation"]]
        fyaw = math.atan2(2.0 * (fw * fz + fx * fy), 1.0 - 2.0 * (fy * fy + fz * fz))
        dpsi = math.atan2(math.sin(fyaw - cur_yaw), math.cos(fyaw - cur_yaw))
        kf_yaw[k] = dpsi
        dyn = np.asarray(f["ego_dynamic_state"], dtype=np.float64)
        cd, sd = math.cos(dpsi), math.sin(dpsi)
        kf_v[k] = [cd * dyn[0] - sd * dyn[1], sd * dyn[0] + cd * dyn[1]]
        kf_a[k] = [cd * dyn[2] - sd * dyn[3], sd * dyn[2] + cd * dyn[3]]
    t_grid = np.linspace(-(n_hist - 1) * 0.1, 0.0, n_hist)
    hist = np.zeros((n_hist, 3)); hist_v = np.zeros((n_hist, 2)); hist_a = np.zeros((n_hist, 2))
    for d in range(2):
        hist[:, d] = np.interp(t_grid, kf_t, kf_xy[:, d])
        hist_v[:, d] = np.interp(t_grid, kf_t, kf_v[:, d])
        hist_a[:, d] = np.interp(t_grid, kf_t, kf_a[:, d])
    hist[:, 2] = np.interp(t_grid, kf_t, np.unwrap(kf_yaw))
    cmd = np.asarray(cur.get("driving_command", [0.0, 1.0, 0.0, 0.0]), dtype=np.float64).reshape(-1)
    if cmd.size < 4:
        cmd = np.pad(cmd, (0, 4 - cmd.size))
    dc_idx = int(np.argmax(cmd[:3])) if float(cmd[:3].sum()) > 0 else 1
    nav_cmd = {0: 1, 1: 0, 2: 2}[dc_idx]
    views = {}
    for qv in CAMERA_VIEWS:
        nc = qv if qv in ("CAM_F0", "CAM_L0", "CAM_R0") else CAM_KEY_MAP[str(qv).lower().removeprefix("<").removesuffix(" view>").replace(" ", "_")]
        frames_rgb = []
        for b in (3, 2, 1, 0):
            with Image.open(SENSOR_ROOT / frames[max(0, frame_idx - b)]["cams"][nc]["data_path"]) as im_raw:
                im_rgb = im_raw.convert("RGB")
            frames_rgb.append(CameraFrame(im_rgb, target_size=(None if b == 0 else (384, 216))))
        views[qv] = frames_rgb
    return DrivingScene(
        views=views, history=hist, history_velocity=hist_v, history_acceleration=hist_a,
        ego_velocity=(float(kf_v[-1, 0]), float(kf_v[-1, 1])),
        ego_acceleration=(float(kf_a[-1, 0]), float(kf_a[-1, 1])),
        driving_command=tuple(float(v) for v in cmd[:4]), nav_command=nav_cmd, token=f"{lg}_{frame_idx}",
    )


def _map_reasoning_to_class(reasoning: str, ego_spd: float) -> int:
    # Classify purely from VLM output text without leaking GT ego_spd < 0.8 stop threshold
    s = reasoning.lower()
    if any(w in s for w in ("pedestrian", "cyclist", "bicycle", "walker", "crosswalk")):
        return 5
    if any(w in s for w in ("remain stopped", "stationary", "standstill", "waiting at", "stopped")):
        return 1
    if any(w in s for w in ("vehicle ahead", "lead vehicle", "car ahead", "preceding", "follow the", "following distance", "brake")):
        return 2
    if "left lane" in s or "from the left" in s or "on the left" in s:
        return 3
    if "right lane" in s or "from the right" in s or "on the right" in s:
        return 4
    return 0


def _acc_macro_f1(y_true: list[int], y_pred: list[int], n_classes: int = 6) -> tuple[float, float]:
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_pred, dtype=int)
    acc = float((yt == yp).mean()) if len(yt) else 0.0
    f1s = []
    for c in range(n_classes):
        tp = int(((yt == c) & (yp == c)).sum())
        fp = int(((yt != c) & (yp == c)).sum())
        fn = int(((yt == c) & (yp != c)).sum())
        if (2 * tp + fp + fn) > 0:
            f1s.append((2.0 * tp) / (2 * tp + fp + fn))
        elif int((yt == c).sum()) > 0 or int((yp == c).sum()) > 0:
            f1s.append(0.0)
    return acc, float(np.mean(f1s)) if f1s else 0.0


def main() -> int:
    if str(ROOT / "src") not in sys.path:
        sys.path.insert(0, str(ROOT / "src"))
    from taudrive.contracts.env_config import resolve_cuda_device

    device = resolve_cuda_device()
    model = QwenDriveForPlanning.from_pretrained(
        str(MODEL_DIR), planner=str(MODEL_DIR / "planner-rl"), dtype=torch.bfloat16, attn_implementation="sdpa"
    ).to(device).eval()
    n_hist = int(getattr(model.config, "num_history_points", 20))

    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    test_logs = [x["log"] for x in manifest["navsim_mini"]["logs"] if x["split"] == "test"]
    n0 = json.loads((ROOT / "outputs" / "navsim_multi_navsim_v1.1" / "results.json").read_text(encoding="utf-8"))
    tok_by_log = {r["log"]: r["token"] for r in n0["rows"] if r.get("status") == "ok"}

    rows, y_true, y_pred, lats_ms = [], [], [], []
    for lg in test_logs:
        tok = tok_by_log.get(lg)
        if not tok:
            continue
        with (LOGS_DIR / f"{lg}.pkl").open("rb") as fh:
            frames = pickle.load(fh)
        fidx0 = next((i for i, f in enumerate(frames) if f.get("token") == tok), 10)
        sample_idxs = sorted(set([max(4, fidx0), min(len(frames) - 10, fidx0 + 100), min(len(frames) - 10, fidx0 + 200)]))
        for fi in sample_idxs:
            fr = frames[fi]
            if not (SENSOR_ROOT / fr["cams"]["CAM_F0"]["data_path"]).exists():
                continue
            gt = _classify_frame(fr)
            dyn = np.asarray(fr["ego_dynamic_state"], dtype=np.float64)
            spd = float(math.hypot(dyn[0], dyn[1]))
            sc = _build_scene(frames, fi, lg, n_hist=n_hist)
            torch.manual_seed(42)
            t0 = time.perf_counter()
            with torch.no_grad():
                out = model.run(InferenceMode.REASONING_PLANNING, scene=sc, num_samples=1)
            lat_ms = (time.perf_counter() - t0) * 1000.0
            txt = str(getattr(out, "reasoning", "") or "")
            pred = _map_reasoning_to_class(txt, spd)
            y_true.append(gt); y_pred.append(pred); lats_ms.append(lat_ms)
            rows.append({
                "log": lg, "frame_idx": fi, "ego_speed": round(spd, 2),
                "gt": CLASS_NAMES[gt], "pred": CLASS_NAMES[pred],
                "latency_ms": round(lat_ms, 1), "reasoning_snippet": txt[:200],
            })

    acc_val, f1_val = _acc_macro_f1(y_true, y_pred)
    vram_mb = round(torch.cuda.max_memory_allocated(device) / (1024 * 1024), 1) if torch.cuda.is_available() else 0.0
    out_obj = {
        "model": "Qwen-Drive-1.0-4B (REASONING_PLANNING)",
        "precision": "bf16_sdpa",
        "effective_views": "3_cam_x_4_frames + ego_history",
        "n_test_scenes": len(rows),
        "n_test_logs": len(test_logs),
        "latency_ms_p50": round(float(np.percentile(lats_ms, 50)), 1),
        "latency_ms_mean": round(float(np.mean(lats_ms)), 1),
        "accuracy": round(acc_val, 4),
        "macro_f1": round(f1_val, 4),
        "peak_vram_mb": vram_mb,
        "rows": rows,
    }
    OUT_JSON.write_text(json.dumps(out_obj, indent=2), encoding="utf-8")
    print(f"T12_QWENDRIVE_VLM_DONE n={len(rows)} f1={out_obj['macro_f1']} acc={out_obj['accuracy']} lat_p50={out_obj['latency_ms_p50']}ms vram={vram_mb}MB", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
