"""G0 checkpoint integrity and key-schema verification across downloaded models."""
from __future__ import annotations

import datetime
import json
from pathlib import Path

import torch


def main() -> int:
    root = Path(__file__).resolve().parents[1]
    models = root / "models"
    out_path = root / "outputs" / "g0_checkpoints_probe.json"

    report: dict = {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "checks": {},
    }

    # 1. ReCogDrive-2B-RL diffusion planner checkpoint
    rd_ckpt = models / "recogdrive_2b_rl" / "ReCogDrive_Diffusion_Planner_2B_RL.ckpt"
    if rd_ckpt.is_file():
        data = torch.load(str(rd_ckpt), map_location="cpu", weights_only=False)
        sd = data.get("state_dict", data) if isinstance(data, dict) else {}
        report["checks"]["recogdrive_2b_rl"] = {
            "path": str(rd_ckpt.resolve()),
            "size_mb": round(rd_ckpt.stat().st_size / 1e6, 2),
            "tensor_count": len(sd),
            "sample_keys": list(sd.keys())[:8],
            "status": "loaded_ok",
        }

    # 2. ReCogDrive-VLM-2B config + safetensors
    rd_vlm = models / "recogdrive_vlm_2b"
    if (rd_vlm / "config.json").is_file():
        cfg = json.loads((rd_vlm / "config.json").read_text(encoding="utf-8"))
        st_files = sorted(p.name for p in rd_vlm.glob("*.safetensors"))
        report["checks"]["recogdrive_vlm_2b"] = {
            "path": str(rd_vlm.resolve()),
            "architectures": cfg.get("architectures"),
            "model_type": cfg.get("model_type"),
            "safetensors_files": st_files,
            "status": "config_and_weights_ok" if st_files else "missing_weights",
        }

    # 3. Bench2DriveZoo UniAD-Tiny checkpoint
    uniad_ckpt = models / "bench2drive_zoo" / "uniad_tiny_b2d.pth"
    if uniad_ckpt.is_file():
        data = torch.load(str(uniad_ckpt), map_location="cpu", weights_only=False)
        sd = data.get("state_dict", data) if isinstance(data, dict) else {}
        report["checks"]["uniad_tiny_b2d"] = {
            "path": str(uniad_ckpt.resolve()),
            "size_mb": round(uniad_ckpt.stat().st_size / 1e6, 2),
            "tensor_count": len(sd),
            "has_track_head": any("track" in k for k in sd),
            "has_motion_head": any("motion" in k for k in sd),
            "has_occ_head": any("occ" in k for k in sd),
            "has_planning_head": any("planning" in k for k in sd),
            "status": "loaded_ok",
        }

    # 4. Traffic light classifier ONNX models + labels
    tl_dir = models / "traffic_light_classifier"
    if tl_dir.is_dir():
        onnx_files = sorted(p.name for p in tl_dir.glob("*.onnx"))
        labels = (tl_dir / "lamp_labels.txt").read_text(encoding="utf-8").splitlines() if (tl_dir / "lamp_labels.txt").is_file() else []
        report["checks"]["traffic_light_classifier"] = {
            "path": str(tl_dir.resolve()),
            "onnx_files": onnx_files,
            "labels": labels,
            "status": "onnx_ready" if onnx_files else "missing_onnx",
        }

    # 5. AutoE2E directory check
    ae_dir = models / "auto_e2e"
    if ae_dir.is_dir():
        ckpts = sorted(str(p.relative_to(ae_dir)) for p in ae_dir.rglob("*") if p.is_file() and p.suffix in (".ckpt", ".pt", ".pth", ".safetensors"))
        report["checks"]["auto_e2e"] = {
            "path": str(ae_dir.resolve()),
            "checkpoint_count": len(ckpts),
            "sample_checkpoints": ckpts[:8],
            "status": "weights_present" if ckpts else "downloading_or_metadata_only",
        }

    out_path.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
