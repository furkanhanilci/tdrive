"""Role 3 (data_coord): Coordinate Round-Trip, Angle Wrapping, Split Leakage & Trivial Scene Audit."""
from __future__ import annotations

import json
import math
from pathlib import Path
import pickle
import sys

import numpy as np

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
DATASET_ROOT = Path("/home/otonom/Desktop/FH/Academic/ResearchLab/researchlab/.state/dataset")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from taudrive.contracts import frames


def check_coordinates_and_wrapping() -> dict:
    issues = []
    # 1. Left-handed CARLA <-> Right-handed Ego round-trip across +/-180 deg and quadrants
    max_pos_err = 0.0
    max_yaw_err = 0.0
    for yaw_deg in (-180.0, -179.9, -90.0, -45.0, 0.0, 45.0, 90.0, 179.9, 180.0, 270.0, 360.0):
        cp = frames.CARLAPose(x=12.5, y=-4.2, yaw_deg=yaw_deg)
        ep = frames.carla_to_ego_pose(cp)
        back = frames.ego_to_carla_pose(ep)
        pos_err = math.hypot(back.x - cp.x, back.y - cp.y)
        # Angular difference mod 360
        dy = abs(math.atan2(math.sin(math.radians(back.yaw_deg - cp.yaw_deg)),
                            math.cos(math.radians(back.yaw_deg - cp.yaw_deg))))
        max_pos_err = max(max_pos_err, pos_err)
        max_yaw_err = max(max_yaw_err, dy)

    # 2. wrap_angle(-pi) contract check: docstring claims (-pi, pi]
    w_neg_pi = frames.wrap_angle(-math.pi)
    if w_neg_pi <= -math.pi + 1e-12:
        issues.append(f"wrap_angle(-pi) returned {w_neg_pi} (violates (-pi, pi] docstring)")

    # 3. SE(2) plan re-expression round-trip across +/-pi crossing
    old_ego = frames.EgoPose(10.0, -5.0, 3.05)
    new_ego = frames.EgoPose(12.0, -4.5, -3.08)
    plan_old = [(2.0, 0.5, 0.1), (5.0, 1.0, 0.2), (10.0, -0.5, -0.15)]
    plan_new = frames.reexpress_plan_poses(plan_old, old_ego, new_ego)
    plan_back = frames.reexpress_plan_poses(plan_new, new_ego, old_ego)
    reexpr_err = max(
        max(math.hypot(a[0] - b[0], a[1] - b[1]), abs(frames.wrap_angle(a[2] - b[2])))
        for a, b in zip(plan_old, plan_back)
    )

    # 4. M09 canonicalize heading wrap check across +/-pi
    from taudrive.planning import canonical as m09
    from taudrive.planners import flow as m07

    # Synthetic trajectory crossing +pi to -pi in local yaw
    times_s = tuple(round(0.1 * i, 1) for i in range(1, 51))
    raw_poses = tuple((0.5 * i, 0.0, 2.8 + 0.02 * i) for i in range(1, 51))
    nt = m07.NativeTrajectory(seed=0, poses=raw_poses, times_s=times_s)
    settings = m07.Settings(run_id="r", split="val", axes=("forward", "left"), heading_convention="ccw_rad")
    nts = m07.NativeTrajectorySet("f0", 0, (nt,), (0,), settings, "REASONING_PLANNING", {}, None, None, False, (), None, 0.0)
    pool = m09.canonicalize(m09.TimedNative(nts, 0.0, 0.0), 0.0, lambda _t: (0.0, 0.0, 0.0))
    yaws_out = [p[2] for p in pool.candidates[0].poses]
    max_abs_yaw_m09 = max(abs(y) for y in yaws_out)
    if max_abs_yaw_m09 > math.pi + 1e-9:
        issues.append(f"M09 canonicalize returns unwrapped yaw up to {max_abs_yaw_m09:.4f} rad (> pi), violating 03_Entegrasyon.md §2.3")

    # 5. Verify CARLA server _ego_transform vs frames.carla_to_ego_pose equivalence
    # CARLA server uses: ex = dx*cos(yaw) + dy*sin(yaw); ey = -(-dx*sin(yaw) + dy*cos(yaw)) = dx*sin(yaw) - dy*cos(yaw)
    # Using frames.carla_to_ego_pose for ego & point, then world->ego SE(2):
    ego_c = frames.CARLAPose(100.0, 50.0, 37.0)
    pt_c = frames.CARLAPose(110.0, 44.0, 37.0)
    ego_rh = frames.carla_to_ego_pose(ego_c)
    pt_rh = frames.carla_to_ego_pose(pt_c)
    pt_in_ego = frames.transform_point(frames.invert_se2(frames.se2_matrix(ego_rh)), (pt_rh.x, pt_rh.y))
    dx, dy = pt_c.x - ego_c.x, pt_c.y - ego_c.y
    yaw_r = math.radians(ego_c.yaw_deg)
    srv_ex = dx * math.cos(yaw_r) + dy * math.sin(yaw_r)
    srv_ey = -(-dx * math.sin(yaw_r) + dy * math.cos(yaw_r))
    carla_srv_transform_err = math.hypot(pt_in_ego[0] - srv_ex, pt_in_ego[1] - srv_ey)

    return {
        "carla_ego_roundtrip_pos_err_m": max_pos_err,
        "carla_ego_roundtrip_yaw_err_rad": max_yaw_err,
        "wrap_angle_neg_pi": w_neg_pi,
        "se2_reexpress_roundtrip_err": reexpr_err,
        "m09_max_abs_yaw_rad": round(max_abs_yaw_m09, 4),
        "carla_server_vs_se2_err_m": carla_srv_transform_err,
        "issues": issues,
    }


def check_split_leakage() -> dict:
    manifest = json.loads((ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    logs = manifest["navsim_mini"]["logs"]

    # Group by vehicle recording session (YYYY.MM.DD.HH.MM.SS_veh-XX)
    by_session: dict[str, dict[str, list[str]]] = {}
    by_map: dict[str, dict[str, int]] = {}
    for entry in logs:
        lg = entry["log"]
        sp = entry["split"]
        parts = lg.split("_")
        sess = f"{parts[0]}_{parts[1]}" if len(parts) >= 2 and parts[1].startswith("veh-") else lg
        by_session.setdefault(sess, {}).setdefault(sp, []).append(lg)
        by_map.setdefault(entry["map_location"], {})[sp] = by_map.get(entry["map_location"], {}).get(sp, 0) + 1

    session_leaks = {s: sp_map for s, sp_map in by_session.items() if len(sp_map) > 1}
    train_test_session_leaks = {
        s: sp_map for s, sp_map in session_leaks.items() if "train" in sp_map and "test" in sp_map
    }

    # Check frame gap between leaked train & test clips from the same session
    clip_gaps = []
    for s, sp_map in sorted(train_test_session_leaks.items()):
        for tr_lg in sp_map["train"]:
            tr_end = int(tr_lg.split("_")[-1])
            tr_start = int(tr_lg.split("_")[-2])
            for te_lg in sp_map["test"]:
                te_start = int(te_lg.split("_")[-2])
                te_end = int(te_lg.split("_")[-1])
                gap = min(abs(te_start - tr_end), abs(tr_start - te_end))
                clip_gaps.append({"session": s, "train_log": tr_lg, "test_log": te_lg, "frame_gap": gap})

    return {
        "manifest_has_sensor_blobs_flag": manifest["navsim_mini"].get("has_sensor_blobs"),
        "split_log_counts": manifest["navsim_mini"]["split_log_counts"],
        "total_unique_sessions": len(by_session),
        "leaked_sessions_any_split": len(session_leaks),
        "leaked_sessions_train_vs_test": len(train_test_session_leaks),
        "train_test_clip_gaps": clip_gaps,
        "all_leaked_sessions": session_leaks,
        "map_location_by_split": by_map,
    }


def check_navsim_trivial_scene_dominance() -> dict:
    n0 = json.loads((ROOT / "outputs" / "navsim_multi_navsim_v1.1" / "results.json").read_text(encoding="utf-8"))
    rows = [r for r in n0["rows"] if r.get("status") == "ok"]
    n = len(rows)
    straight = sum(1 for r in rows if "N01_straight" in r.get("tags", ""))
    stopped = sum(1 for r in rows if "N03_stopped_ego" in r.get("tags", ""))
    curve = sum(1 for r in rows if "N02_curve" in r.get("tags", ""))
    decel = sum(1 for r in rows if "N04_deceleration" in r.get("tags", ""))
    perfect_n0 = sum(1 for r in rows if float(r["score"]) >= 0.99)
    gt_lt_2m = sum(1 for r in rows if float(r["gt_disp_m"]) < 2.0)

    # Check split distribution of the 62 NAVSIM scenes
    by_split = {}
    for r in rows:
        sp = r["split"]
        by_split.setdefault(sp, []).append(float(r["score"]))

    return {
        "n_scenes": n,
        "straight_pct": round(100.0 * straight / n, 1),
        "stopped_ego_pct": round(100.0 * stopped / n, 1),
        "gt_disp_lt_2m_pct": round(100.0 * gt_lt_2m / n, 1),
        "curve_gt30deg_pct": round(100.0 * curve / n, 1),
        "decel_ge3mps_pct": round(100.0 * decel / n, 1),
        "n0_constant_velocity_score_ge_099_pct": round(100.0 * perfect_n0 / n, 1),
        "n0_mean_by_split": {sp: round(float(np.mean(vs)), 4) for sp, vs in sorted(by_split.items())},
    }


def check_e6_future_leakage_and_ckpt_selection() -> dict:
    p = ROOT / "experiments" / "e6_real_navsim_cvar_ppo.py"
    txt = p.read_text(encoding="utf-8")
    lines = txt.splitlines()
    return {
        "cand_v_uses_gt_fut_spd_lines": [i + 1 for i, ln in enumerate(lines) if "gt_fut_spd" in ln and "cand_v" in ln],
        "best_ckpt_selected_on_test_lines": [i + 1 for i, ln in enumerate(lines) if "argmin(seed_cvars)" in ln or 'eval_by_method["CVaR_PPO"]' in ln],
    }


def main() -> int:
    report = {
        "coordinates_and_wrapping": check_coordinates_and_wrapping(),
        "split_leakage": check_split_leakage(),
        "navsim_trivial_dominance": check_navsim_trivial_scene_dominance(),
        "e6_leakage_audit": check_e6_future_leakage_and_ckpt_selection(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
