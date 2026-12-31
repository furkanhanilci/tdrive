"""Role 8 (ablation_failure): Complete Failure-Mode Taxonomy Across ALL CARLA (55/65 + 258) & NAVSIM Logs
+ Baseline Fairness Protocol Audit + Module/Subsystem Ablation Smoke-Test."""
from __future__ import annotations

from collections import Counter, defaultdict
import json
from pathlib import Path
import sys

import numpy as np
import pandas as pd

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
OUT = ROOT / "outputs"
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from experiments.carla_extended_campaign import classify_carla_outcome


def taxonomy_carla_extended() -> dict:
    data = json.loads((OUT / "carla_extended_eval.json").read_text(encoding="utf-8"))
    eps = data["episodes"]
    by_agent = defaultdict(Counter)
    zero_progress_eps = []
    collision_eps = []
    old_vs_new_success = defaultdict(lambda: {"stored_success_sum": 0, "classified_success_sum": 0, "safe_stop_sum": 0, "n": 0})

    for e in eps:
        ag = e["agent"]
        sc = e["scenario"]
        dist = float(e.get("distance_m", e.get("traveled_m", 0.0)))
        comp = float(e.get("route_completion_pct", 0.0))
        ncol = int(e.get("collisions", 0))
        nli = int(e.get("lane_invasions", 0))
        clr = e.get("min_clearance_m")
        s_stop, r_comp, d_succ, p_fail = classify_carla_outcome(
            scenario=sc, progress_pct=comp, distance_m=dist, n_col=ncol, n_li=nli, min_clearance=clr
        )
        by_agent[ag][p_fail] += 1
        old_vs_new_success[ag]["n"] += 1
        old_vs_new_success[ag]["stored_success_sum"] += int(e.get("success", 0))
        old_vs_new_success[ag]["classified_success_sum"] += d_succ
        old_vs_new_success[ag]["safe_stop_sum"] += s_stop
        if p_fail in ("freezing_standstill", "yield_recovery_stall"):
            zero_progress_eps.append({"run_id": e["run_id"], "agent": ag, "scenario": sc, "dist_m": dist, "comp_pct": comp, "fail": p_fail})
        if ncol > 0:
            collision_eps.append({"run_id": e["run_id"], "agent": ag, "scenario": sc, "town": e["town"], "collisions": ncol, "comp_pct": comp})

    # Check fairness of scenario counts & horizons across methods
    df = pd.DataFrame(eps)
    fairness = {}
    for ag, grp in df.groupby("agent"):
        fairness[ag] = {
            "n_episodes": int(len(grp)),
            "n_unique_scenarios": int(grp["scenario"].nunique()),
            "mean_steps": round(float(grp["steps_executed"].mean()), 1) if "steps_executed" in grp else None,
            "total_km": round(float(grp.get("distance_m", pd.Series([0])).fillna(0).sum()) / 1000.0, 3),
        }

    return {
        "total_episodes": len(eps),
        "failure_taxonomy_by_agent": {ag: dict(cnt) for ag, cnt in sorted(by_agent.items())},
        "stored_vs_reclassified_success": dict(old_vs_new_success),
        "zero_progress_or_stall_count": len(zero_progress_eps),
        "zero_progress_examples": zero_progress_eps[:15],
        "collision_count_episodes": len(collision_eps),
        "collision_examples": collision_eps[:15],
        "denominator_fairness": fairness,
    }


def taxonomy_carla_live_55() -> dict:
    p = OUT / "carla_live_full_eval.json"
    if not p.exists():
        return {"present": False}
    data = json.loads(p.read_text(encoding="utf-8"))
    recs = data.get("records", [])
    by_ag = defaultdict(Counter)
    false_success_0prog = []
    for r in recs:
        ag = r["agent"]
        dist = float(r.get("distance_m", 0.0))
        comp = float(r.get("route_completion_pct", 0.0))
        ncol = int(r.get("collisions", 0))
        stored_succ = int(r.get("success", 0))
        if stored_succ == 1 and (dist < 10.0 or comp < 15.0):
            false_success_0prog.append({"town": r["town"], "scenario": r["scenario"], "agent": ag, "dist_m": dist, "comp_pct": comp})
        if ncol > 0:
            by_ag[ag]["collision"] += 1
        elif dist < 10.0:
            by_ag[ag]["freezing_standstill"] += 1
        elif comp < 50.0:
            by_ag[ag]["incomplete"] += 1
        else:
            by_ag[ag]["success"] += 1
    return {
        "total_records": len(recs),
        "taxonomy_by_agent": {k: dict(v) for k, v in sorted(by_ag.items())},
        "stored_false_success_zero_progress_count": len(false_success_0prog),
        "examples": false_success_0prog[:10],
    }


def taxonomy_navsim_failures() -> dict:
    out = {}
    for suite in ("navsim_v1.1", "navsim_v2.1.2"):
        hd = json.loads((OUT / f"navsim_hetero_dual_{suite}" / "results.json").read_text(encoding="utf-8"))
        cats = defaultdict(Counter)
        for s in hd["scenes"]:
            for m in ("N3_QwenDrive_RL_s0", "N4_ReCogDrive_2B_RL_s0", "N5_Hetero_Dual_Heuristic", "N8_tauDRIVE_Hetero_RiskSelect"):
                rec = s[m]
                sc = float(rec["score"])
                c = rec["components"]
                if sc >= 0.85:
                    cats[m]["good_ge_0.85"] += 1
                elif c.get("no_at_fault_collisions", 1.0) < 1.0:
                    cats[m]["collision_failure"] += 1
                elif c.get("drivable_area_compliance", 1.0) < 1.0:
                    cats[m]["offroad_dac_failure"] += 1
                elif c.get("driving_direction_compliance", 1.0) < 1.0:
                    cats[m]["wrong_direction"] += 1
                elif c.get("traffic_light_compliance", 1.0) < 1.0:
                    cats[m]["red_light_violation"] += 1
                elif c.get("ego_progress", 1.0) < 0.5:
                    cats[m]["low_progress_stall"] += 1
                else:
                    cats[m]["comfort_or_lane_or_ttc"] += 1
        out[suite] = {m: dict(cnt) for m, cnt in cats.items()}
    return out


def ablation_smoke_test() -> dict:
    """Test whether PipelineConfig & FullArchitectureCarlaEngine ablation toggles actually run without crashing and produce distinct outputs."""
    from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
    from tests.fixtures.scenarios import build_fixtures

    fx = build_fixtures()["occluded_crosswalk"]
    toggles = [
        ("baseline_P0_heur_zerores_acados", PipelineConfig(profile="P0", selector_mode="heuristic", zero_residual=True, solver_backend="acados")),
        ("toggle_P2_compact", PipelineConfig(profile="P2", selector_mode="heuristic", zero_residual=True, solver_backend="acados")),
        ("toggle_P3_conditional", PipelineConfig(profile="P3", selector_mode="heuristic", zero_residual=True, solver_backend="acados")),
        ("toggle_learned_selector", PipelineConfig(profile="P0", selector_mode="learned", zero_residual=True, solver_backend="acados")),
        ("toggle_nonzero_residual", PipelineConfig(profile="P0", selector_mode="heuristic", zero_residual=False, solver_backend="acados")),
        ("toggle_k_flow_only_kdiff1", PipelineConfig(profile="P0", k_flow=3, k_diffusion=1, solver_backend="acados")),
        ("toggle_solver_casadi", PipelineConfig(profile="P0", solver_backend="casadi")),
        ("toggle_solver_shooting", PipelineConfig(profile="P0", solver_backend="shooting")),
    ]
    results = {}
    for name, cfg in toggles:
        try:
            s = run_cycle_on_fixture(fx, cfg)["summary"]
            results[name] = {
                "ok": True,
                "m06": s["m06_statuses"],
                "m11_idx": s["m11_selected_index"],
                "m13_src": s["m13_source"],
                "m14_status": s["m14_status"],
                "m14_cost": round(float(s["m14_cost"]), 4) if s["m14_cost"] is not None else None,
                "m15_sent": s["m15_sent"],
            }
        except Exception as exc:
            results[name] = {"ok": False, "error": f"{type(exc).__name__}: {exc}"}

    # Also test CARLA server mode ablation (C3 vs C6 vs C8 on occluded pedestrian!)
    from workers.taudrive_carla_server import FullArchitectureCarlaEngine
    eng = FullArchitectureCarlaEngine()
    carla_ablation = {}
    for mode in ("C3_Classical_NMPC", "C3_Kinematic_MPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"):
        eng.reset(f"abl_{mode}")
        r = eng.decide({
            "op": "decide", "mode": mode, "sim_ns": 100_000_000, "deadline_ms": 50.0,
            "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 8.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
            "waypoints": [[i * 2.0, 0.0, 8.5] for i in range(16)],
            "actors": [{"id": "ped_0", "kind": "pedestrian", "x": 18.0, "y": 1.0, "vx": 0.0, "vy": -1.2, "visible": False, "age_ms": 20.0}],
            "signals": [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego"}],
            "faults": {},
        })
        carla_ablation[mode] = {
            "throttle": r["throttle"], "brake": r["brake"], "steer": r["steer"],
            "m06_status": r["m06_status"], "selected_candidate": r["selected_candidate"],
            "m13_source": r["m13_source"], "m22_source": r["m22_source"],
        }
    return {"pipeline_toggles": results, "carla_occluded_ped_mode_ablation": carla_ablation}


def main() -> int:
    report = {
        "carla_extended_258": taxonomy_carla_extended(),
        "carla_live_55": taxonomy_carla_live_55(),
        "navsim_failures": taxonomy_navsim_failures(),
        "ablation_smoke": ablation_smoke_test(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
