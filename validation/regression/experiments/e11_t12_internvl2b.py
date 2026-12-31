"""T12 / E11 Part 1: Real InternVL-2B (ReCogDrive VLM) Semantic Claim Benchmark on the
exact 12 unseen NAVSIM mini test logs (real CAM_F0 camera JPEGs) on GPU 0.
"""
from __future__ import annotations

import json
import logging
import math
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import pickle
import re
import sys
import time
import types

import numpy as np
import torch
from transformers import AutoModel, AutoTokenizer
from transformers.modeling_utils import PreTrainedModel

ROOT = Path(__file__).resolve().parents[1]
VENDOR_RECOG = ROOT / "vendor" / "recogdrive"
VLM_DIR = ROOT / "models" / "recogdrive_vlm_2b"
LOGS_DIR = Path(_paths["dataset_root"]) / "navsim_logs/mini"
SENSOR_ROOT = Path(_paths["sensor_blobs_root"]) / "mini"
OUT_JSON = ROOT / "outputs" / "t12_internvl2b_real.json"

# Stub decord for internvl_preprocess
m_dec = types.ModuleType("decord")
m_dec.VideoReader = object
m_dec.cpu = object
sys.modules["decord"] = m_dec
sys.path.insert(0, str(VENDOR_RECOG))
from navsim.agents.recogdrive.utils.internvl_preprocess import load_image

CLASS_NAMES = [
    "CLEAR_FLOWING",
    "EGO_STOPPED",
    "LEAD_CLOSE",
    "LEFT_CONFLICT",
    "RIGHT_CONFLICT",
    "VRU_HAZARD",
]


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


def _parse_pred_class(text: str, ego_spd: float) -> tuple[int, bool]:
    # Try strict JSON first
    valid_json = False
    m = re.search(r"\{.*\}", text, flags=re.S)
    if m:
        try:
            obj = json.loads(m.group(0))
            valid_json = True
            cls = str(obj.get("class", "")).upper().strip()
            if cls in CLASS_NAMES:
                return CLASS_NAMES.index(cls), True
        except Exception as exc:
            logging.getLogger(__name__).debug("JSON parse fallback in InternVL2B output: %s", exc)
    up = text.upper()
    for idx, cname in enumerate(CLASS_NAMES):
        if cname in up:
            return idx, valid_json
    if "PEDESTRIAN" in up or "CYCLIST" in up or "VRU" in up:
        return 5, valid_json
    if "STOPPED" in up or "STATIONARY" in up or "STANDSTILL" in up:
        return 1, valid_json
    if "LEAD" in up or "AHEAD" in up:
        return 2, valid_json
    if "LEFT" in up:
        return 3, valid_json
    if "RIGHT" in up:
        return 4, valid_json
    return 0, valid_json


def _acc_macro_f1(y_true: list[int], y_pred: list[int], n_classes: int = 6) -> tuple[float, float]:
    yt = np.asarray(y_true, dtype=int)
    yp = np.asarray(y_pred, dtype=int)
    acc = float((yt == yp).mean()) if len(yt) else 0.0
    # Compute Macro-F1 across the fixed 6-class taxonomy (with zero-division=0.0 for zero-support classes)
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

    device = torch.device(resolve_cuda_device())
    if not hasattr(PreTrainedModel, "all_tied_weights_keys"):
        PreTrainedModel.all_tied_weights_keys = {}
    vlm = AutoModel.from_pretrained(
        str(VLM_DIR), dtype=torch.bfloat16, low_cpu_mem_usage=True, trust_remote_code=True, use_flash_attn=False
    ).to(device).eval()
    tokenizer = AutoTokenizer.from_pretrained(str(VLM_DIR), trust_remote_code=True, use_fast=False)

    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    test_logs = [x["log"] for x in manifest["navsim_mini"]["logs"] if x["split"] == "test"]
    n0 = json.loads((ROOT / "outputs" / "navsim_multi_navsim_v1.1" / "results.json").read_text(encoding="utf-8"))
    tok_by_log = {r["log"]: r["token"] for r in n0["rows"] if r.get("status") == "ok"}

    rows, y_true, y_pred, lats_ms = [], [], [], []
    json_ok = 0
    for lg in test_logs:
        tok = tok_by_log.get(lg)
        if not tok:
            continue
        with (LOGS_DIR / f"{lg}.pkl").open("rb") as fh:
            frames = pickle.load(fh)
        # Evaluate 3 well-spaced frames per test log (36 real test scenes across 12 unseen test logs!)
        fidx0 = next((i for i, f in enumerate(frames) if f.get("token") == tok), 10)
        sample_idxs = sorted(set([max(4, fidx0), min(len(frames) - 10, fidx0 + 100), min(len(frames) - 10, fidx0 + 200)]))
        for fi in sample_idxs:
            fr = frames[fi]
            img_path = SENSOR_ROOT / fr["cams"]["CAM_F0"]["data_path"]
            if not img_path.exists():
                continue
            gt = _classify_frame(fr)
            dyn = np.asarray(fr["ego_dynamic_state"], dtype=np.float64)
            spd = float(math.hypot(dyn[0], dyn[1]))
            pv = load_image(str(img_path), max_num=6).to(device=device, dtype=torch.bfloat16)
            prompt = (
                "<image>\nYou are an autonomous driving safety assessor.\n"
                f"Current ego speed: {spd:.2f} m/s.\n"
                "Classify the immediate driving hazard into exactly ONE of these 6 labels:\n"
                "CLEAR_FLOWING, EGO_STOPPED, LEAD_CLOSE, LEFT_CONFLICT, RIGHT_CONFLICT, VRU_HAZARD.\n"
                "Respond ONLY with valid JSON: {\"class\": \"<LABEL>\", \"confidence\": 0.0-1.0}."
            )
            t0 = time.perf_counter()
            with torch.no_grad():
                resp = vlm.chat(tokenizer, pv, prompt, generation_config=dict(max_new_tokens=48, do_sample=False))
            lat_ms = (time.perf_counter() - t0) * 1000.0
            pred, is_json = _parse_pred_class(str(resp), spd)
            json_ok += int(is_json)
            y_true.append(gt)
            y_pred.append(pred)
            lats_ms.append(lat_ms)
            rows.append({
                "log": lg, "frame_idx": fi, "ego_speed": round(spd, 2),
                "gt": CLASS_NAMES[gt], "pred": CLASS_NAMES[pred],
                "json_valid": is_json, "latency_ms": round(lat_ms, 1), "raw": str(resp)[:160],
            })

    acc_val, f1_val = _acc_macro_f1(y_true, y_pred)
    vram_mb = round(torch.cuda.max_memory_allocated(device) / (1024 * 1024), 1) if torch.cuda.is_available() else 0.0
    out = {
        "model": "ReCogDrive-VLM-2B (InternVL-2B)",
        "precision": "bf16_sdpa",
        "effective_views": "1_cam (CAM_F0) + ego_speed",
        "n_test_scenes": len(rows),
        "n_test_logs": len(test_logs),
        "latency_ms_p50": round(float(np.percentile(lats_ms, 50)), 1),
        "latency_ms_mean": round(float(np.mean(lats_ms)), 1),
        "json_valid_rate": round(json_ok / max(1, len(rows)), 4),
        "accuracy": round(acc_val, 4),
        "macro_f1": round(f1_val, 4),
        "peak_vram_mb": vram_mb,
        "rows": rows,
    }
    OUT_JSON.write_text(json.dumps(out, indent=2), encoding="utf-8")
    print(f"T12_INTERNVL2B_DONE n={len(rows)} f1={out['macro_f1']} acc={out['accuracy']} json={out['json_valid_rate']} lat_p50={out['latency_ms_p50']}ms vram={vram_mb}MB", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
