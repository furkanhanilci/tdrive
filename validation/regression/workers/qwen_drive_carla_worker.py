"""Live 3-Camera Qwen-Drive-1.0-4B Planner Worker for Closed-Loop CARLA C4 Evaluation.

Runs inside envs/qwen_drive on GPU 1 (TCP port 9106).
Maintains a rolling 4-frame history of 3 live CARLA RGB cameras (CAM_F0, CAM_L0, CAM_R0)
plus 16-step ego pose/velocity/acceleration history per episode, runs REAL Qwen-Drive-1.0-4B
(planner-rl, InferenceMode.DIRECT_PLANNING) in bfloat16, and returns the predicted 50-step
(5.0 s @ 0.1 s) ego-frame trajectory (x, y, yaw) and measured GPU latency.
"""
from __future__ import annotations

import base64
from collections import deque
import io
import json
import math
from pathlib import Path
import socketserver
import sys
import time

import numpy as np
from PIL import Image
import torch

from qwen_drive import InferenceMode, QwenDriveForPlanning
from qwen_drive.scene import CAMERA_VIEWS, CameraFrame, DrivingScene

ROOT = Path(__file__).resolve().parents[1]
MODEL_DIR = ROOT / "models" / "qwen_drive_1_0_4b"


def _decode_rgb(b64_jpeg: str) -> Image.Image:
    raw = base64.b64decode(b64_jpeg)
    return Image.open(io.BytesIO(raw)).convert("RGB")


class QwenDriveCarlaWorker:
    def __init__(self, planner: str = "planner-rl") -> None:
        self.device = "cuda:0" if torch.cuda.is_available() else "cpu"
        print(f"[QwenDriveCarlaWorker] Loading {planner} from {MODEL_DIR} on {self.device}...", flush=True)
        self.model = QwenDriveForPlanning.from_pretrained(
            str(MODEL_DIR),
            planner=str(MODEL_DIR / planner),
            dtype=torch.bfloat16,
            attn_implementation="sdpa",
        ).to(self.device).eval()
        self.n_hist = int(getattr(self.model.config, "num_history_points", 20))
        self.cam_keys = list(CAMERA_VIEWS)
        self.reset()
        print(f"[QwenDriveCarlaWorker] Ready (n_hist={self.n_hist}, views={self.cam_keys})", flush=True)

    def reset(self) -> None:
        self.img_hist: dict[str, deque[Image.Image]] = {k: deque(maxlen=4) for k in ("front", "front_left", "front_right")}
        self.pose_hist: deque[tuple[float, float, float, float, float, float, float]] = deque(maxlen=self.n_hist)
        self.last_traj: list[list[float]] | None = None

    def _map_view_name(self, q_view: str) -> str:
        s = str(q_view).lower()
        if "left" in s or s == "cam_l0":
            return "front_left"
        if "right" in s or s == "cam_r0":
            return "front_right"
        return "front"

    def infer(self, req: dict) -> dict:
        t0 = time.perf_counter()
        # Decode and validate the whole request before mutating episode state.
        full = "images_2hz" in req or "poses_10hz" in req
        raw = req["images_2hz"] if full else {k:[v] for k,v in req["images_b64"].items()}
        poses = np.asarray(req["poses_10hz"] if full else [req["ego_pose"]], dtype=float)
        if poses.shape != (self.n_hist if full else 1, 7) or not np.isfinite(poses).all():
            raise ValueError("invalid odometry history")
        if any(len(raw[k]) != (4 if full else 1) for k in self.img_hist):
            raise ValueError("invalid camera history")
        decoded = {k:[_decode_rgb(v) for v in raw[k]] for k in self.img_hist}
        for k,buf in self.img_hist.items():
            buf.extend(decoded[k] * (4 if not full and not buf else 1))
        self.pose_hist.extend(list(map(tuple,poses)) * (self.n_hist if not full and not self.pose_hist else 1))

        cx, cy, cyaw, cvx, cvy, cax, cay = self.pose_hist[-1]
        cos_y, sin_y = math.cos(-cyaw), math.sin(-cyaw)
        hist = np.zeros((self.n_hist, 3), dtype=np.float64)
        hist_v = np.zeros((self.n_hist, 2), dtype=np.float64)
        hist_a = np.zeros((self.n_hist, 2), dtype=np.float64)
        for i, (px, py, pyaw, pvx, pvy, pax, pay) in enumerate(self.pose_hist):
            dx, dy = px - cx, py - cy
            hist[i, 0] = cos_y * dx - sin_y * dy
            hist[i, 1] = sin_y * dx + cos_y * dy
            dpsi = math.atan2(math.sin(pyaw - cyaw), math.cos(pyaw - cyaw))
            hist[i, 2] = dpsi
            # Rotate historical body-frame velocity & acceleration into current ego frame (cx, cy, cyaw)
            cd, sd = math.cos(dpsi), math.sin(dpsi)
            hist_v[i, 0] = cd * pvx - sd * pvy
            hist_v[i, 1] = sd * pvx + cd * pvy
            hist_a[i, 0] = cd * pax - sd * pay
            hist_a[i, 1] = sd * pax + cd * pay

        # Qwen-Drive vocabulary (vendor/Qwen-Drive-1.0/src/qwen_drive/scene.py & docs/data.md):
        #   driving_command (one-hot [4]): [left, straight, right, unknown]
        #   nav_command (scalar): 0="GO STRAIGHT", 1="TURN LEFT", 2="TURN RIGHT"
        if "driving_command" in req and req["driving_command"] is not None:
            raw_dc = [float(v) for v in req["driving_command"][:4]]
            cmd4 = raw_dc + [0.0] * max(0, 4 - len(raw_dc))
            active_idx = int(np.argmax(cmd4[:3])) if sum(cmd4[:3]) > 0 else 1
            # Map driving_command index (0=left, 1=straight, 2=right) -> Qwen nav_command (1=left, 0=straight, 2=right)
            qwen_nav_cmd = {0: 1, 1: 0, 2: 2}[active_idx]
        else:
            # Caller passed Qwen scalar nav_command (or legacy dir_cmd: support explicit 'turn_dir' or Qwen scalar 0=straight,1=left,2=right)
            qwen_nav_cmd = max(0, min(2, int(req.get("qwen_nav_command", req.get("nav_command", 0)))))
            # Map Qwen nav_command (0=straight, 1=left, 2=right) -> driving_command one-hot [left, straight, right, unknown]
            dc_idx = {0: 1, 1: 0, 2: 2}[qwen_nav_cmd]
            cmd4 = [0.0, 0.0, 0.0, 0.0]
            cmd4[dc_idx] = 1.0

        views = {}
        for q_view in self.cam_keys:
            local_k = self._map_view_name(q_view)
            frames_buf = list(self.img_hist[local_k])
            # Keep history frames at ~320p and current frame (last) unset so model config current_image_pixels (~720p) applies
            views[q_view] = [
                CameraFrame(im, target_size=(None if idx == len(frames_buf) - 1 else (384, 216)))
                for idx, im in enumerate(frames_buf)
            ]

        scene = DrivingScene(
            views=views,
            history=hist,
            history_velocity=hist_v,
            history_acceleration=hist_a,
            ego_velocity=(cvx, cvy),
            ego_acceleration=(cax, cay),
            driving_command=tuple(cmd4),
            nav_command=qwen_nav_cmd,
            token=str(req.get("token", "carla_live")),
        )

        num_samples = int(req.get("num_samples", 1))
        torch.manual_seed(int(req.get("seed", 42)))
        with torch.no_grad():
            out = self.model.run(InferenceMode.DIRECT_PLANNING, scene=scene, num_samples=num_samples)
        trajs = np.asarray(out.trajectories, dtype=np.float64)  # (K, 50, 3)
        lat_ms = (time.perf_counter() - t0) * 1000.0
        if trajs.shape != (num_samples, 50, 3) or not np.isfinite(trajs).all():
            raise ValueError("invalid planner trajectory")
        self.last_traj = np.round(trajs[0], 4).tolist()
        return {
            "ok": True,
            "latency_ms": round(lat_ms, 2),
            "trajectory_50x3": self.last_traj,
            "trajectories_kx50x3": np.round(trajs, 4).tolist() if num_samples > 1 else None,
        }


import threading

WORKER: QwenDriveCarlaWorker | None = None
WORKER_LOCK = threading.RLock()


def _get_worker() -> QwenDriveCarlaWorker:
    global WORKER
    with WORKER_LOCK:
        if WORKER is None:
            WORKER = QwenDriveCarlaWorker()
        return WORKER


class Handler(socketserver.StreamRequestHandler):
    def handle(self) -> None:
        w = _get_worker()
        for line in self.rfile:
            if not line.strip():
                continue
            req = json.loads(line.decode("utf-8"))
            op = req.get("op", "infer")
            with WORKER_LOCK:
                if op == "ping":
                    resp = {"ok": True, "worker": "Qwen-Drive-1.0-4B-RL", "device": w.device}
                elif op == "reset":
                    w.reset()
                    resp = {"ok": True}
                else:
                    resp = w.infer(req)
            self.wfile.write((json.dumps(resp) + "\n").encode("utf-8"))
            self.wfile.flush()


class ReusableTCPServer(socketserver.ThreadingTCPServer):
    allow_reuse_address = True


def main() -> int:
    _get_worker()
    port = int(sys.argv[1]) if len(sys.argv) > 1 else 9106
    with ReusableTCPServer(("127.0.0.1", port), Handler) as srv:
        print(f"QWEN_DRIVE_CARLA_WORKER_LISTENING port={port}", flush=True)
        srv.serve_forever()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
