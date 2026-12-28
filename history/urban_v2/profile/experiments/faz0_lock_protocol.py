"""Faz 0: Freeze protocol, build SHA-256 connected-group split manifests for real NAVSIM mini
logs (62 logs) and local CARLA Bench2Drive routes (23/220 routes), verify repeat tolerance,
and emit T01_models.csv, T02_methods.csv, and G02 coverage chart.
"""
from __future__ import annotations

import csv
import datetime
import hashlib
import json
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import pickle
import sys
from xml.etree import ElementTree

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np


ROOT = Path(__file__).resolve().parents[1]
DATASET = Path(_paths["dataset_root"])
VENDOR = ROOT / "vendor"
CARLA = Path(_paths["carla_root"])
OUT_TABLES = ROOT / "outputs" / "tables"
OUT_FIGS = ROOT / "outputs" / "figures"


def sha256_text(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def assign_splits_connected_groups(group_ids: list[str], has_official_test: bool = False) -> dict[str, str]:
    """Implement protocol.json split rule:
    - Order connected group IDs by SHA256.
    - If no official test split, reserve last 20% groups as test.
    - Split remaining groups 70/15/15 into train/calibration/validation.
    """
    ordered = sorted(set(group_ids), key=lambda g: sha256_text(g))
    n = len(ordered)
    if n < 4:
        raise ValueError("need at least 4 groups for non-empty splits")
    if has_official_test:
        test_groups: list[str] = []
        dev_groups = ordered
    else:
        n_test = max(1, round(n * 0.20))
        test_groups = ordered[-n_test:]
        dev_groups = ordered[:-n_test]
    m = len(dev_groups)
    n_train = max(1, round(m * 0.70))
    n_cal = max(1, round(m * 0.15))
    if n_train + n_cal >= m:
        n_train = max(1, m - 2)
        n_cal = 1
    assignments = {}
    for g in dev_groups[:n_train]:
        assignments[g] = "train"
    for g in dev_groups[n_train : n_train + n_cal]:
        assignments[g] = "calibration"
    for g in dev_groups[n_train + n_cal :]:
        assignments[g] = "validation"
    for g in test_groups:
        assignments[g] = "test"
    # Verify non-empty splits
    counts = {s: sum(1 for v in assignments.values() if v == s) for s in ("train", "calibration", "validation", "test")}
    if any(counts[s] == 0 for s in ("train", "calibration", "validation")):
        raise ValueError(f"empty split detected: {counts}")
    return assignments


def extract_recording_session_id(log_stem: str) -> str:
    """Extract continuous vehicle recording session origin ('YYYY.MM.DD.HH.MM.SS_veh-XX')
    from nuPlan/OpenScene clip stems ('YYYY.MM.DD.HH.MM.SS_veh-XX_start_end') per protocol.json
    connected-origin rule ('kayıt kökeni ortak olan örnekleri tek bağlı grupta tut').
    """
    parts = log_stem.split("_")
    if len(parts) >= 2 and parts[1].startswith("veh-"):
        return f"{parts[0]}_{parts[1]}"
    return log_stem


def audit_session_split_leakage(log_records: list[dict]) -> list[dict]:
    """Detect any continuous recording sessions shared across multiple splits."""
    by_sess: dict[str, dict[str, list[str]]] = {}
    for r in log_records:
        sess = extract_recording_session_id(r["log"])
        by_sess.setdefault(sess, {}).setdefault(r["split"], []).append(r["log"])
    leaks = []
    for sess, sp_map in sorted(by_sess.items()):
        if len(sp_map) > 1:
            leaks.append({"session_origin": sess, "splits": sp_map})
    return leaks


def build_navsim_manifest(group_by_session: bool = True) -> dict:
    mini_dir = DATASET / "navsim_logs" / "mini"
    pkl_files = sorted(mini_dir.glob("*.pkl"))
    # Group by continuous vehicle recording session origin (YYYY.MM.DD.HH.MM.SS_veh-XX) so sub-clips
    # from the same drive never leak across train/calibration/validation/test!
    if group_by_session:
        session_ids = [extract_recording_session_id(p.stem) for p in pkl_files]
        sess_assignments = assign_splits_connected_groups(session_ids, has_official_test=False)
        assignments = {p.stem: sess_assignments[extract_recording_session_id(p.stem)] for p in pkl_files}
    else:
        log_names = [p.stem for p in pkl_files]
        assignments = assign_splits_connected_groups(log_names, has_official_test=False)

    # Count scenes/frames per log without touching future labels for training
    log_records = []
    split_counts = {"train": 0, "calibration": 0, "validation": 0, "test": 0}
    scene_counts = {"train": 0, "calibration": 0, "validation": 0, "test": 0}
    for p in pkl_files:
        split = assignments[p.stem]
        split_counts[split] += 1
        with p.open("rb") as fh:
            frames = pickle.load(fh)
        n_frames = len(frames) if isinstance(frames, list) else 0
        map_name = frames[0].get("map_location", "unknown") if n_frames and isinstance(frames[0], dict) else "unknown"
        scene_counts[split] += n_frames
        log_records.append(
            {
                "log": p.stem,
                "session_origin": extract_recording_session_id(p.stem),
                "split": split,
                "frames": n_frames,
                "map_location": map_name,
                "sha256": sha256_file(p),
            }
        )
    alt_sensor = Path(_paths["sensor_blobs_root"])
    return {
        "dataset": "NAVSIM_mini",
        "grouping": "recording_session_origin" if group_by_session else "clip_stem_legacy",
        "log_count": len(pkl_files),
        "has_sensor_blobs": (DATASET / "sensor_blobs").is_dir() or alt_sensor.is_dir(),
        "session_split_leaks": audit_session_split_leakage(log_records),
        "split_log_counts": split_counts,
        "split_frame_counts": scene_counts,
        "logs": log_records,
    }


def build_carla_manifest() -> dict:
    xml_path = VENDOR / "Bench2Drive" / "leaderboard" / "data" / "bench2drive_0.0.4_val.xml"
    maps_dir = CARLA / "CarlaUE4" / "Content" / "Carla" / "Maps"
    routes = ElementTree.parse(xml_path).findall("route")
    supported, missing_map = [], []
    for r in routes:
        rid = r.get("id")
        town = r.get("town")
        has_map = (maps_dir / "OpenDrive" / f"{town}.xodr").is_file() and (maps_dir / f"{town}.umap").is_file()
        entry = {"route_id": rid, "town": town}
        if has_map:
            supported.append(entry)
        else:
            missing_map.append(entry)

    # Group connected routes by town (harita kökeni)
    towns = sorted({e["town"] for e in supported})
    town_splits = assign_splits_connected_groups(towns, has_official_test=False)
    for e in supported:
        e["split"] = town_splits[e["town"]]

    split_counts = {s: sum(1 for e in supported if e["split"] == s) for s in ("train", "calibration", "validation", "test")}
    return {
        "dataset": "Bench2Drive_0.0.4_val",
        "xml_sha256": sha256_file(xml_path),
        "total_routes": len(routes),
        "supported_local_routes": len(supported),
        "missing_map_routes": len(missing_map),
        "town_splits": town_splits,
        "split_route_counts": split_counts,
        "supported": supported,
        "missing_towns": sorted({e["town"] for e in missing_map}),
    }


def write_t01_and_t02() -> None:
    OUT_TABLES.mkdir(parents=True, exist_ok=True)
    weights_manifest = json.loads((ROOT / "models" / "weights_manifest.json").read_text(encoding="utf-8"))

    t01_rows = [
        {
            "model_id": "M07_QwenDrive_RL",
            "repo_commit": "28091c1532e8",
            "hf_id": "Qwen/Qwen-Drive-1.0-4B (planner-rl)",
            "training_source": "Pretrained Qwen-Drive-1.0-4B + RL planning expert",
            "effective_inputs": "3 cameras (FRONT, FRONT_LEFT, FRONT_RIGHT) x 4 frames + 16-step ego history + 8-D ego_status + nav_cmd",
            "frozen_layers": "Full VLM + planning expert frozen for G0-G2",
            "native_output": "50 poses x 0.1s (5.0s, ego forward-left CCW rad) + reasoning text",
            "local_status": "VERIFIED_GPU1" if "qwen_drive_1_0_4b" in weights_manifest["models"] else "MISSING",
            "adaptation_decision": "M09 resamples 5.0s->4.0s canonical grid; M01 maps rig cameras",
        },
        {
            "model_id": "M08_ReCogDrive_2B_RL",
            "repo_commit": "5831ee83c7a6",
            "hf_id": "owl10/ReCogDrive-VLM-2B + owl10/ReCogDrive-2B-RL",
            "training_source": "InternVL-2B VLM + GRPO RL diffusion planner",
            "effective_inputs": "Front camera (single view) + 4-step ego history + 3-class high-level nav cmd",
            "frozen_layers": "InternVL backbone & DiT action head frozen (cache_hidden_state=False for B02)",
            "native_output": "8 poses x 0.5s (4.0s, ego forward-left)",
            "local_status": "MEASURED_NAVSIM_62_GPU1" if "recogdrive_2b_rl" in weights_manifest["models"] else "MISSING",
            "adaptation_decision": "B02 online memory/recorded parity verified; offline NAVSIM 62/62 measured; CARLA uses surrogate",
        },
        {
            "model_id": "M02_UniAD_Tiny",
            "repo_commit": "d9caa0af805e",
            "hf_id": "rethinklab/Bench2DriveZoo (uniad_tiny_b2d.pth)",
            "training_source": "Bench2Drive CARLA Stage-2 E2E (2021 tensors)",
            "effective_inputs": "6 surround CARLA cameras + calibration + ego pose",
            "frozen_layers": "Full perception/track/motion/occ frozen; optional M02 export hook",
            "native_output": "tracks, boxes, lanes, occupancy, motion, C10 plan",
            "local_status": "CHECKPOINT_ONLY_NO_MMCV_RUNTIME",
            "adaptation_decision": "Checkpoint verified; live CARLA uses privileged GT actor adapter (_bev_provider) in place of UniAD",
        },
        {
            "model_id": "M02_TrafficLight_ONNX",
            "repo_commit": "5f8fccaaf85d",
            "hf_id": "AutowareFoundation/traffic_light_classifier",
            "training_source": "Autoware MobileNetV2 ONNX traffic light classifier",
            "effective_inputs": "Cropped traffic light ROI + lane/stop-line association",
            "frozen_layers": "ONNX frozen",
            "native_output": "11-class lamp state (green, red, yellow, arrows, unknown)",
            "local_status": "ONNX_PRESENT_BYPASSED_BY_CARLA_GT",
            "adaptation_decision": "ONNX weights verified; live CARLA passes simulator traffic-light state directly",
        },
        {
            "model_id": "M05_AutoE2E_Horizon",
            "repo_commit": "bc7e27cdfaa9",
            "hf_id": "AutowareFoundation/auto_e2e (kitscenes & nuplan epoch-5)",
            "training_source": "Trained HorizonReasoningHead (outputs/checkpoints/m05_autoe2e_navsim.pt)",
            "effective_inputs": "1 Hz VisualHistory [896] + EgoContext [256] (GT-BEV rasterized features)",
            "frozen_layers": "HorizonReasoningHead trained on NAVSIM mini train split + Platt calibrated",
            "native_output": "5 horizons (0..4s) x 6 spatial hazard classes + calibrated confidence",
            "local_status": "TRAINED_AND_CALIBRATED_NAVSIM_MINI",
            "adaptation_decision": "Trained on 35 logs, Platt-calibrated on 8 logs, evaluated on 12 held-out logs + loaded in CARLA",
        },
        {
            "model_id": "M14_Dynamic_NMPC",
            "repo_commit": "7d43f571d8ea",
            "hf_id": "acados (compiled SQP-RTI/HPIPM) + CasADi/IPOPT",
            "training_source": "Analytical 8-state dynamic bicycle + low-speed kinematic blend",
            "effective_inputs": "State [X,Y,psi,vx,vy,r,delta,a] + M13 AcceptedReference + limits",
            "frozen_layers": "Physics parameters locked per blueprint",
            "native_output": "Control sequence [delta_dot, jerk] + predicted states + slack",
            "local_status": "COMPILED_AND_VERIFIED",
            "adaptation_decision": "M22 independent deadline/generation guardian + M15 single-owner writer",
        },
    ]
    with (OUT_TABLES / "T01_models.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t01_rows[0].keys()))
        w.writeheader()
        w.writerows(t01_rows)

    t02_rows = [
        {"method_id": "N0", "name": "ConstantVelocityAgent", "domain": "NAVSIM", "perception": "none", "planner": "kinematic CV", "controller": "PDMS simulator", "privileges": "ego_velocity_only", "status": "MEASURED_62_LOGS"},
        {"method_id": "N1", "name": "EgoStatusMLP", "domain": "NAVSIM", "perception": "none", "planner": "MLP", "controller": "PDMS simulator", "privileges": "ego_status_only", "status": "TRAINED_AND_MEASURED_62_LOGS"},
        {"method_id": "N2", "name": "TransFuser", "domain": "NAVSIM", "perception": "cam+lidar", "planner": "TransFuser", "controller": "PDMS simulator", "privileges": "lidar_and_camera_blobs", "status": "NOT_MEASURED_NO_LIDAR_BLOBS_OR_CKPT"},
        {"method_id": "N3", "name": "Qwen-Drive only (A)", "domain": "NAVSIM", "perception": "3-cam history", "planner": "M07 flow (Qwen-Drive-1.0-4B)", "controller": "PDMS simulator", "privileges": "3_cam_sensor_blobs", "status": "MEASURED_REAL_3CAM_62_LOGS"},
        {"method_id": "N4", "name": "ReCogDrive only (B)", "domain": "NAVSIM", "perception": "1-cam front", "planner": "M08 diffusion (ReCogDrive-2B-RL)", "controller": "PDMS simulator", "privileges": "front_cam_sensor_blobs", "status": "MEASURED_REAL_CAM_62_LOGS"},
        {"method_id": "N5", "name": "Dual Heuristic (A+B)", "domain": "NAVSIM", "perception": "common rig", "planner": "M07+M08 kinematic heuristic", "controller": "PDMS simulator", "privileges": "3_cam_sensor_blobs", "status": "MEASURED_HETERO_62_LOGS"},
        {"method_id": "N8", "name": "tauDRIVE Hetero RiskSelect", "domain": "NAVSIM", "perception": "3-cam (M02/M06/M11 bypassed in offline scorer)", "planner": "M07+M08 risk-weighted heuristic", "controller": "PDMS simulator", "privileges": "3_cam_sensor_blobs", "status": "MEASURED_HETERO_HEURISTIC_62_LOGS"},
        {"method_id": "C0", "name": "CARLA BasicAgent", "domain": "CARLA", "perception": "privileged_gt", "planner": "rule_based", "controller": "PID", "privileges": "simulator_gt_map_actors", "status": "MEASURED_LIVE_CARLA_46_EPS"},
        {"method_id": "C1", "name": "CARLA BehaviorAgent", "domain": "CARLA", "perception": "privileged_gt", "planner": "rule_based", "controller": "PID", "privileges": "simulator_gt_map_actors", "status": "MEASURED_LIVE_CARLA_46_EPS"},
        {"method_id": "C3", "name": "Classical Route + NMPC", "domain": "CARLA/Sim", "perception": "GT-bridged M02/M23", "planner": "route_ref", "controller": "M13+M14(acados)+M22+M15", "privileges": "route_and_simulator_gt_actors", "status": "MEASURED_LIVE_CARLA_53_EPS_AND_E8"},
        {"method_id": "C4", "name": "Qwen-Drive + NMPC", "domain": "CARLA/Sim", "perception": "live 3-cam RGB + GT safety", "planner": "real Qwen-Drive-1.0-4B (5 Hz)", "controller": "M13+M14(acados)+M22+M15", "privileges": "camera_rig_plus_gt_actors", "status": "MEASURED_LIVE_3CAM_CARLA_7_EPS"},
        {"method_id": "C5", "name": "ReCogDrive + NMPC", "domain": "CARLA/Sim", "perception": "1-cam", "planner": "M08", "controller": "M13+M14(acados)+M22+M15", "privileges": "front_camera", "status": "NOT_RUN_LIVE_CARLA_FIXTURES_ONLY"},
        {"method_id": "C6", "name": "Dual Heuristic + NMPC", "domain": "CARLA/Sim", "perception": "GT-bridged M02+M23", "planner": "kinematic surrogate M07+M08+M10", "controller": "M13+M14(acados)+M22+M15", "privileges": "route_and_simulator_gt_actors", "status": "MEASURED_LIVE_CARLA_53_EPS_SURROGATE_PLANNERS"},
        {"method_id": "C8", "name": "tauDRIVE Full", "domain": "CARLA/Sim", "perception": "GT-bridged M02+M23+M05(GPU)", "planner": "surrogate M07+M08+M06+M11(GPU)+M12", "controller": "M13+M14(acados)+M22+M15", "privileges": "route_and_simulator_gt_actors", "status": "MEASURED_LIVE_CARLA_53_EPS_HYBRID_GT"},
        {"method_id": "C9", "name": "SimLingo", "domain": "CARLA", "perception": "camera", "planner": "SimLingo", "controller": "native", "privileges": "vendor_cloned_no_weights", "status": "NOT_MEASURED_NO_WEIGHTS"},
        {"method_id": "C10", "name": "UniAD-Tiny", "domain": "CARLA", "perception": "6-cam BEV", "planner": "UniAD native", "controller": "native", "privileges": "uniad_tiny_ckpt_ready", "status": "CKPT_VERIFIED_NEEDS_MMCV_ENV"},
        {"method_id": "AW", "name": "Autoware Classic", "domain": "CARLA", "perception": "ROS2 stack", "planner": "Autoware", "controller": "Autoware", "privileges": "requires_ros2_bridge", "status": "NOT_MEASURED_NO_ROS2"},
    ]
    with (OUT_TABLES / "T02_methods.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(t02_rows[0].keys()))
        w.writeheader()
        w.writerows(t02_rows)


def render_g02_coverage(navsim_m: dict, carla_m: dict) -> None:
    OUT_FIGS.mkdir(parents=True, exist_ok=True)
    splits = ["train", "calibration", "validation", "test"]
    nav_logs = [navsim_m["split_log_counts"][s] for s in splits]
    carla_ok = [carla_m["split_route_counts"][s] for s in splits]
    carla_missing = carla_m["missing_map_routes"]

    # Export G02 summary CSV
    rows = []
    for i, s in enumerate(splits):
        rows.append({"dataset": "NAVSIM_mini_logs", "split": s, "valid_count": nav_logs[i], "missing_count": 0, "frames": navsim_m["split_frame_counts"][s]})
        rows.append({"dataset": "Bench2Drive_0.0.4_routes", "split": s, "valid_count": carla_ok[i], "missing_count": 0, "frames": 0})
    rows.append({"dataset": "Bench2Drive_0.0.4_routes", "split": "missing_maps", "valid_count": 0, "missing_count": carla_missing, "frames": 0})
    with (OUT_FIGS / "G02_coverage.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=["dataset", "split", "valid_count", "missing_count", "frames"])
        w.writeheader()
        w.writerows(rows)

    fig, (ax1, ax2) = plt.subplots(1, 2, figsize=(9.5, 4.0), layout="constrained")
    ax1.bar(splits, nav_logs, color="#2B5B84")
    for idx, v in enumerate(nav_logs):
        ax1.text(idx, v + 0.5, f"{v}\n({navsim_m['split_frame_counts'][splits[idx]]} fr)", ha="center", va="bottom", fontsize=8)
    ax1.set_title("NAVSIM mini logs (n=62, connected-log SHA256 split)")
    ax1.set_ylabel("Log count")
    ax1.spines[["top", "right"]].set_visible(False)
    ax1.grid(axis="y", alpha=0.2)

    labels2 = splits + ["missing_maps"]
    vals2 = carla_ok + [carla_missing]
    colors2 = ["#2E7D32"] * 4 + ["#C62828"]
    ax2.bar(labels2, vals2, color=colors2)
    for idx, v in enumerate(vals2):
        ax2.text(idx, v + 2.5, str(v), ha="center", va="bottom", fontsize=8)
    ax2.set_title("Bench2Drive 0.0.4 routes (23 valid / 197 missing maps)")
    ax2.set_ylabel("Route count")
    ax2.tick_params(axis="x", rotation=20)
    ax2.spines[["top", "right"]].set_visible(False)
    ax2.grid(axis="y", alpha=0.2)

    fig.suptitle("G02 · Dataset & Split Coverage (Faz 0 Frozen Manifest)", fontsize=11)
    for ext in ("pdf", "svg", "png"):
        fig.savefig(OUT_FIGS / f"G02.{ext}", dpi=300)
    plt.close(fig)


def main() -> int:
    # A rerun must never reassign a frozen split or refresh its fingerprint.
    if any((ROOT / "configs" / f).exists() for f in ("split_manifest.json","protocol_lock.json")):
        raise FileExistsError("Existing frozen split or protocol lock. Use a fresh experiment root.")
    # Repeatability tolerance check on deterministic M00..M17 fixture pipeline
    sys.path.insert(0, str(ROOT))
    from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
    from tests.fixtures.scenarios import build_fixtures

    fixtures = build_fixtures()
    diffs = []
    for name, fx in fixtures.items():
        cfg = PipelineConfig(run_id=f"faz0_pil_{name}", episode_id=f"ep_{name}", solver_backend="acados", seed=0)
        r1 = run_cycle_on_fixture(fx, cfg)
        r2 = run_cycle_on_fixture(fx, cfg)
        c1 = r1["summary"]["m14_cost"]
        c2 = r2["summary"]["m14_cost"]
        diffs.append(abs(float(c1) - float(c2)))
    p95_repeat_tol = float(np.percentile(diffs, 95))

    navsim_m = build_navsim_manifest()
    carla_m = build_carla_manifest()

    split_manifest = {
        "schema_version": 1,
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "rule": "SHA256 connected-group 70/15/15 dev + 20% held-out test",
        "navsim_mini": navsim_m,
        "bench2drive": carla_m,
    }
    split_path = ROOT / "configs" / "split_manifest.json"
    with split_path.open("x", encoding="utf-8") as f:
        json.dump(split_manifest, f, indent=2)

    protocol_path = ROOT / "configs" / "protocol.json"
    lock = {
        "schema_version": 1,
        "locked_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "protocol_sha256": sha256_file(protocol_path),
        "split_manifest_sha256": sha256_file(split_path),
        "primary_experiments": ["E2", "E3", "E5", "E6", "E8", "E10", "E18"],
        "seeds": [0, 1, 2],
        "bootstrap_resamples": 2000,
        "pilot_repeat_diffs_acados_cost": diffs,
        "repeat_tolerance_p95": max(1e-9, p95_repeat_tol),
        "failure_definition": "timeout, crash, NaN, empty feasible candidate pool, or unauthorized control cycle",
        "risk_cost_units": {"collision": 10.0, "infraction": 2.0, "near_miss": 1.0, "control_failure": 3.0},
    }
    lock_path = ROOT / "configs" / "protocol_lock.json"
    with lock_path.open("x", encoding="utf-8") as f:
        json.dump(lock, f, indent=2)

    write_t01_and_t02()
    render_g02_coverage(navsim_m, carla_m)
    print(json.dumps({
        "split_manifest_sha256": lock["split_manifest_sha256"],
        "protocol_sha256": lock["protocol_sha256"],
        "repeat_tolerance_p95": lock["repeat_tolerance_p95"],
        "navsim_splits": navsim_m["split_log_counts"],
        "carla_splits": carla_m["split_route_counts"],
        "carla_missing_map_routes": carla_m["missing_map_routes"],
    }, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
