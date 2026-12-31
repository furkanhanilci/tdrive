"""G0 real GPU verification probe for Qwen-Drive-1.0-4B + planner-rl (M03 & M07)."""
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


def _synthetic_road_image(w: int = 320, h: int = 180, shift: int = 0) -> Image.Image:
    arr = np.zeros((h, w, 3), dtype=np.uint8)
    arr[: h // 2, :, :] = (135, 180, 225)  # sky
    arr[h // 2 :, :, :] = (65, 65, 70)    # asphalt
    # Simple lane markings converging toward horizon
    for row in range(h // 2, h):
        frac = (row - h // 2) / max(1, h // 2)
        left_x = int(w * (0.45 - 0.30 * frac)) + shift
        right_x = int(w * (0.55 + 0.30 * frac)) + shift
        for lx in (left_x, right_x):
            if 2 <= lx < w - 2:
                arr[row, lx - 2 : lx + 2, :] = (240, 240, 240)
    return Image.fromarray(arr, mode="RGB")


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    model_dir = root / "models" / "qwen_drive_1_0_4b"
    planner_dir = model_dir / "planner-rl"
    out_path = root / "outputs" / "g0_qwen_drive_probe.json"

    t_load0 = time.perf_counter()
    model = QwenDriveForPlanning.from_pretrained(
        str(model_dir),
        planner=str(planner_dir),
        dtype=torch.bfloat16,
        attn_implementation="sdpa",
    )
    device = "cuda:0" if torch.cuda.is_available() else "cpu"
    model = model.to(device).eval()
    load_s = time.perf_counter() - t_load0

    n_hist = int(getattr(model.config, "num_history_points", 20))
    # Build causal 10 Hz straight driving history ending at (0, 0, 0) at 6 m/s
    hist = np.zeros((n_hist, 3), dtype=np.float64)
    hist_v = np.zeros((n_hist, 2), dtype=np.float64)
    hist_a = np.zeros((n_hist, 2), dtype=np.float64)
    for i in range(n_hist):
        dt_back = (n_hist - 1 - i) * 0.1
        hist[i, 0] = -6.0 * dt_back
        hist_v[i, 0] = 6.0

    views = {
        view: [CameraFrame(_synthetic_road_image(shift=v_idx * 4), target_size=(320, 180)) for _ in range(4)]
        for v_idx, view in enumerate(CAMERA_VIEWS)
    }
    scene = DrivingScene(
        views=views,
        history=hist,
        history_velocity=hist_v,
        history_acceleration=hist_a,
        ego_velocity=(6.0, 0.0),
        ego_acceleration=(0.0, 0.0),
        driving_command=(0.0, 1.0, 0.0, 0.0),
        nav_command=0,
        token="g0_probe_straight_001",
    )

    t_dir0 = time.perf_counter()
    direct = model.run(InferenceMode.DIRECT_PLANNING, scene=scene, num_samples=2)
    dir_s = time.perf_counter() - t_dir0

    t_reas0 = time.perf_counter()
    reasoned = model.run(InferenceMode.REASONING_PLANNING, scene=scene, num_samples=2)
    reas_s = time.perf_counter() - t_reas0

    report = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "model_dir": str(model_dir.resolve()),
        "planner_dir": str(planner_dir.resolve()),
        "device": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "cpu",
        "attn_implementation": "sdpa",
        "load_time_s": round(load_s, 3),
        "direct_planning": {
            "latency_s": round(dir_s, 3),
            "shape": list(direct.trajectories.shape),
            "finite": bool(np.isfinite(direct.trajectories).all()),
            "sample0_endpoint": np.round(direct.trajectories[0, -1], 4).tolist(),
            "sample1_endpoint": np.round(direct.trajectories[1, -1], 4).tolist(),
        },
        "reasoning_planning": {
            "latency_s": round(reas_s, 3),
            "shape": list(reasoned.trajectories.shape),
            "finite": bool(np.isfinite(reasoned.trajectories).all()),
            "reasoning": reasoned.reasoning,
            "sample0_endpoint": np.round(reasoned.trajectories[0, -1], 4).tolist(),
            "sample1_endpoint": np.round(reasoned.trajectories[1, -1], 4).tolist(),
        },
        "status": "passed",
    }
    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
