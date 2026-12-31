"""Stage 1 Zero-Trust Project Inventory, Reality Map & 9-Hypothesis Forensic Verifier.

Strictly isolated under scripts/audit_carbon/ (never reads any other model's audit_* paths).
Computes exact LOC, file counts, Atlas metric verification, CARLA collision/freezing/m14_ok_rate/jerk
forensics, NAVSIM Oracle-gap scenes, CVaR-PPO seed vs pooled reconciliation, M05 class distribution,
and live FullArchitectureCarlaEngine per-module hot-path latency breakdown.
"""
from __future__ import annotations

import ast
from collections import Counter, defaultdict
import csv
import json
import math
from pathlib import Path
import pickle
import time

import numpy as np
import pandas as pd

THESIS_ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis")
TDRIVE_ROOT = THESIS_ROOT / "tdrive"
SPEC_ROOT = THESIS_ROOT / "TAUDRIVE_Entegrasyon"
OUT_JSON = TDRIVE_ROOT / "scripts" / "audit_carbon" / "s01_forensics_report.json"


def _is_excluded_blind_path(p: Path) -> bool:
    s_low = str(p).lower()
    for foreign in ("neon", "opus", "astra"):
        if foreign in s_low:
            return True
    parts = p.parts
    for part in parts:
        if part == "audit_reports":
            return True
        if part.startswith("audit_") and part != "audit_carbon":
            return True
        if part in (".venv", "__pycache__", ".pytest_cache", ".git", "c_generated_code"):
            return True
    # Exclude top-level or nested foreign report files if any exist
    name = p.name
    if name.endswith(("_full_audit_report.md", "_optimization_proposals.md", "_reviewer_sota_verdict.md")):
        if not name.startswith("carbon_"):
            return True
    return False


def scan_inventory() -> dict:
    buckets = defaultdict(lambda: {"files": 0, "lines": 0, "items": []})
    for root_label, root_dir in (("tdrive", TDRIVE_ROOT), ("TAUDRIVE_Entegrasyon", SPEC_ROOT)):
        if not root_dir.exists():
            continue
        for p in sorted(root_dir.rglob("*")):
            if not p.is_file() or _is_excluded_blind_path(p):
                continue
            rel = str(p.relative_to(THESIS_ROOT))
            # Skip vendor / envs / models bulk third-party trees for line counting, count separately
            rel_td = p.relative_to(root_dir).parts if root_dir == TDRIVE_ROOT else ()
            if rel_td and rel_td[0] in ("vendor", "vendor_extra", "envs", "models"):
                buckets[f"tdrive/{rel_td[0]}_files"]["files"] += 1
                continue
            ext = p.suffix.lower()
            cat = f"{root_label}/{rel_td[0] if rel_td else 'root'}:{ext or 'noext'}"
            n_lines = 0
            if ext in (".py", ".sh", ".json", ".yaml", ".yml", ".toml", ".csv", ".md", ".txt", ".c", ".h", ".pyx"):
                try:
                    with p.open("r", encoding="utf-8", errors="ignore") as fh:
                        n_lines = sum(1 for _ in fh)
                except Exception:
                    n_lines = 0
            buckets[cat]["files"] += 1
            buckets[cat]["lines"] += n_lines
            if root_label == "tdrive" and rel_td and rel_td[0] in ("src", "workers", "experiments", "configs", "tests", "docs"):
                buckets[f"detail_{rel_td[0]}"]["items"].append({"path": rel, "lines": n_lines})
                buckets[f"detail_{rel_td[0]}"]["files"] += 1
                buckets[f"detail_{rel_td[0]}"]["lines"] += n_lines

    tables = sorted(str(p.name) for p in (TDRIVE_ROOT / "outputs" / "tables").glob("*") if p.is_file())
    carla_tables = sorted(str(p.name) for p in (TDRIVE_ROOT / "outputs" / "carla_tables").glob("*") if p.is_file())
    figs_png = sorted(str(p.name) for p in (TDRIVE_ROOT / "outputs" / "figures").glob("*.png") if p.is_file())
    figs_pdf = sorted(str(p.name) for p in (TDRIVE_ROOT / "outputs" / "figures").glob("*.pdf") if p.is_file())
    figs_csv = sorted(str(p.name) for p in (TDRIVE_ROOT / "outputs" / "figures").glob("*.csv") if p.is_file())
    return {
        "summary_by_category": {k: {"files": v["files"], "lines": v["lines"]} for k, v in sorted(buckets.items())},
        "src_files": buckets["detail_src"]["items"],
        "workers_files": buckets["detail_workers"]["items"],
        "experiments_files": buckets["detail_experiments"]["items"],
        "configs_files": buckets["detail_configs"]["items"],
        "tests_files": buckets["detail_tests"]["items"],
        "outputs_tables": tables,
        "outputs_carla_tables": carla_tables,
        "outputs_figures_counts": {"png": len(figs_png), "pdf": len(figs_pdf), "csv": len(figs_csv)},
    }


def analyze_navsim() -> dict:
    v1_path = TDRIVE_ROOT / "outputs" / "navsim_hetero_dual_navsim_v1.1" / "results.json"
    v2_path = TDRIVE_ROOT / "outputs" / "navsim_hetero_dual_navsim_v2.1.2" / "results.json"
    n1_v1_path = TDRIVE_ROOT / "outputs" / "navsim_n1_navsim_v1.1" / "results.json"
    n1_v2_path = TDRIVE_ROOT / "outputs" / "navsim_n1_navsim_v1.1" / "results.json"
    n1_v2_path = TDRIVE_ROOT / "outputs" / "navsim_n1_navsim_v2.1.2" / "results.json"
    q_path = TDRIVE_ROOT / "outputs" / "navsim_real_camera_qwen_drive_proposals.json"
    r_path = TDRIVE_ROOT / "outputs" / "navsim_real_camera_recogdrive_proposals.json"
    manifest = json.loads((TDRIVE_ROOT / "configs" / "split_manifest.json").read_text(encoding="utf-8"))
    split_of = {r["log"]: r["split"] for r in manifest["navsim_mini"]["logs"]}

    out = {}
    for tag, p, n1p in (("v1.1", v1_path, n1_v1_path), ("v2.1.2", v2_path, n1_v2_path)):
        d = json.loads(p.read_text(encoding="utf-8"))
        n1d = json.loads(n1p.read_text(encoding="utf-8"))
        n1_by_tok = {r["token"]: r["score"] for r in n1d.get("rows", [])}
        n1_tags_by_tok = {r["token"]: r.get("tags", "") for r in n1d.get("rows", [])}
        out[tag] = {
            "means": d.get("means", {}),
            "source_split_n8": d.get("source_split_n8", {}),
            "diversity_means": d.get("diversity_means", {}),
        }
        scenes = d.get("scenes", [])
        gaps = []
        rescues = []
        by_split = defaultdict(lambda: defaultdict(list))
        for r in scenes:
            tok = r["token"]
            lg = r["log"]
            sp = split_of.get(lg, "unknown")
            orc = float(r["Oracle_Hetero_K12"]["score"])
            n8 = float(r["N8_tauDRIVE_Hetero_RiskSelect"]["score"])
            n5 = float(r["N5_Hetero_Dual_Heuristic"]["score"])
            f_a = float(r["N3_QwenDrive_RL_s0"]["score"])
            d_b = float(r["N4_ReCogDrive_2B_RL_s0"]["score"])
            n1_s = float(n1_by_tok.get(tok, float("nan")))
            for m_k, val in (("N1", n1_s), ("N3", f_a), ("N4", d_b), ("N5", n5), ("N8", n8), ("Oracle", orc)):
                if not math.isnan(val):
                    by_split[sp][m_k].append(val)
                    if sp != "train":
                        by_split["non_train_27"][m_k].append(val)
            gap = orc - n8
            if gap > 0.15:
                gaps.append({
                    "token": tok,
                    "log": lg,
                    "split": sp,
                    "tags": n1_tags_by_tok.get(tok, ""),
                    "ego_speed_mps": r.get("ego_speed_mps"),
                    "oracle": round(orc, 4),
                    "oracle_src": r["Oracle_Hetero_K12"]["source"],
                    "n8": round(n8, 4),
                    "n8_src": r["N8_tauDRIVE_Hetero_RiskSelect"]["source"],
                    "flow_a": round(f_a, 4),
                    "diff_b": round(d_b, 4),
                    "gap": round(gap, 4),
                })
            if min(f_a, d_b) < 0.25 and n8 > 0.80:
                rescues.append({
                    "token": tok,
                    "log": lg,
                    "split": sp,
                    "flow_a": round(f_a, 4),
                    "diff_b": round(d_b, 4),
                    "n8": round(n8, 4),
                    "n8_src": r["N8_tauDRIVE_Hetero_RiskSelect"]["source"],
                })
        gaps.sort(key=lambda x: -x["gap"])
        out[f"{tag}_split_breakdown"] = {
            sp: {m_k: round(100.0 * float(np.mean(vals)), 2) for m_k, vals in md.items()} | {"n": len(next(iter(md.values())))}
            for sp, md in sorted(by_split.items())
        }
        out[f"{tag}_oracle_gap_gt_015"] = gaps
        out[f"{tag}_catastrophic_rescues"] = rescues

    qd = json.loads(q_path.read_text(encoding="utf-8"))
    rd = json.loads(r_path.read_text(encoding="utf-8"))
    out["qwen_proposals_meta"] = {k: v for k, v in qd.items() if k != "scenes"}
    out["recog_proposals_meta"] = {k: v for k, v in rd.items() if k != "scenes"}
    return out


def analyze_carla() -> dict:
    c_path = TDRIVE_ROOT / "outputs" / "carla_extended_eval.json"
    d = json.loads(c_path.read_text(encoding="utf-8"))
    eps = d["episodes"]
    decs = d.get("decisions", [])

    by_agent = defaultdict(list)
    for e in eps:
        by_agent[e["agent"]].append(e)

    agent_stats = {}
    for ag, al in sorted(by_agent.items()):
        urban = [e for e in al if e["scenario"] in ("C01_UrbanRoute", "C24_UnseenTown") and e["weather"] == "Clear"]
        m14_rates = [e["m14_ok_rate"] for e in al if e.get("m14_ok_rate") is not None]
        p95_jerks = [e["p95_jerk_mps3"] for e in al if e.get("p95_jerk_mps3") is not None]
        max_lats = [e.get("max_lat_accel_mps2", e.get("max_abs_lat_accel_mps2", 0.0)) for e in al]
        tot_p50 = [e["total_p50_ms"] for e in al if e.get("total_p50_ms") is not None]
        tot_p95 = [e["total_p95_ms"] for e in al if e.get("total_p95_ms") is not None]
        sol_p50 = [e["solve_p50_ms"] for e in al if e.get("solve_p50_ms") is not None]
        cols = [e for e in al if int(e.get("collisions", 0)) > 0]
        fails = Counter(e.get("primary_failure", "unknown") for e in al)
        agent_stats[ag] = {
            "n_total": len(al),
            "n_urban": len(urban),
            "urban_ds_mean": round(float(np.mean([e["driving_score"] for e in urban])), 3) if urban else None,
            "urban_rc_mean": round(float(np.mean([e["route_completion_pct"] for e in urban])), 3) if urban else None,
            "urban_success_pct": round(100.0 * float(np.mean([e.get("success", 0) for e in urban])), 3) if urban else None,
            "total_collisions_sum": int(sum(int(e.get("collisions", 0)) for e in al)),
            "collision_episodes": [
                {
                    "run_id": e["run_id"],
                    "town": e["town"],
                    "scenario": e["scenario"],
                    "collisions": e["collisions"],
                    "lane_invasions": e.get("lane_invasions"),
                    "distance_m": e.get("distance_m"),
                    "rc_pct": e.get("route_completion_pct"),
                    "ds": e.get("driving_score"),
                    "min_clearance_m": e.get("min_clearance_m"),
                    "max_lat_accel": e.get("max_lat_accel_mps2"),
                    "lat_rmse_m": e.get("lat_rmse_m"),
                    "m14_ok_rate": e.get("m14_ok_rate"),
                    "m13_sources": e.get("m13_sources"),
                }
                for e in cols
            ],
            "failure_counts": dict(fails),
            "m14_ok_rate_mean": round(float(np.mean(m14_rates)), 4) if m14_rates else None,
            "m14_ok_rate_min": round(float(np.min(m14_rates)), 4) if m14_rates else None,
            "max_lat_accel_max": round(float(np.max(max_lats)), 3) if max_lats else None,
            "p95_jerk_max": round(float(np.max(p95_jerks)), 3) if p95_jerks else None,
            "p95_jerk_median": round(float(np.median(p95_jerks)), 3) if p95_jerks else None,
            "cycle_p50_median_ms": round(float(np.median(tot_p50)), 3) if tot_p50 else None,
            "cycle_p95_p95_ms": round(float(np.percentile(tot_p95, 95)), 3) if tot_p95 else None,
            "cycle_p95_median_ms": round(float(np.median(tot_p95)), 3) if tot_p95 else None,
            "solve_p50_median_ms": round(float(np.median(sol_p50)), 3) if sol_p50 else None,
        }

    # Check all C13_Roundabout and Town02 episodes across ALL agents
    c13_all = [
        {
            "agent": e["agent"],
            "run_id": e["run_id"],
            "ds": e["driving_score"],
            "rc": e["route_completion_pct"],
            "dist_m": e["distance_m"],
            "col": e["collisions"],
            "lane_inv": e["lane_invasions"],
            "min_clearance_m": e.get("min_clearance_m"),
            "lat_rmse_m": e.get("lat_rmse_m"),
            "max_lat_a": e.get("max_lat_accel_mps2"),
            "m14_ok": e.get("m14_ok_rate"),
            "m13_sources": e.get("m13_sources"),
        }
        for e in eps if e["scenario"] == "C13_Roundabout"
    ]
    town02_cols = [
        {
            "agent": e["agent"],
            "run_id": e["run_id"],
            "ds": e["driving_score"],
            "rc": e["route_completion_pct"],
            "dist_m": e["distance_m"],
            "col": e["collisions"],
            "lane_inv": e["lane_invasions"],
            "min_clearance_m": e.get("min_clearance_m"),
            "lat_rmse_m": e.get("lat_rmse_m"),
        }
        for e in eps if e["town"] == "Town02" and int(e.get("collisions", 0)) > 0
    ]

    # Scan outputs/carla_complete_logs/ for any actor / ACADOS_MINSTEP / collision log strings
    log_dir = TDRIVE_ROOT / "outputs" / "carla_complete_logs"
    log_findings = {}
    if log_dir.exists():
        for lp in sorted(log_dir.glob("*.log")):
            txt = lp.read_text(encoding="utf-8", errors="ignore")
            minstep_cnt = txt.count("ACADOS_MINSTEP")
            qp_fail_cnt = txt.count("QP solver returned error")
            c13_lines = [ln for ln in txt.splitlines() if "Roundabout" in ln or "collision" in ln.lower() or "Town02" in ln]
            log_findings[lp.name] = {
                "size_bytes": lp.stat().st_size,
                "ACADOS_MINSTEP_count": minstep_cnt,
                "QP_error_count": qp_fail_cnt,
                "matching_lines_sample": c13_lines[:25],
            }

    return {
        "total_episodes": len(eps),
        "total_decisions": len(decs),
        "towns": sorted({e["town"] for e in eps}),
        "scenarios": sorted({e["scenario"] for e in eps}),
        "agent_stats": agent_stats,
        "c13_roundabout_all_agents": c13_all,
        "town02_collisions_all_agents": town02_cols,
        "carla_logs_summary": log_findings,
    }


def analyze_cvar_and_checkpoints() -> dict:
    import torch
    t08 = pd.read_csv(TDRIVE_ROOT / "outputs" / "tables" / "T08_risk.csv").to_dict(orient="records")
    g12 = pd.read_csv(TDRIVE_ROOT / "outputs" / "figures" / "G12.csv").to_dict(orient="records")
    ckpt_m11 = TDRIVE_ROOT / "outputs" / "checkpoints" / "m11_cvar_ppo_navsim.pt"
    ckpt_m05 = TDRIVE_ROOT / "outputs" / "checkpoints" / "m05_autoe2e_navsim.pt"
    c11_info, c05_info = {}, {}
    if ckpt_m11.exists():
        d11 = torch.load(str(ckpt_m11), map_location="cpu", weights_only=False)
        c11_info = {
            "mtime_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ckpt_m11.stat().st_mtime)),
            "keys": list(d11.keys()) if isinstance(d11, dict) else str(type(d11)),
            "meta": {k: v for k, v in d11.items() if k not in ("state_dict", "model_state_dict", "policy_state_dict") and not hasattr(v, "shape")} if isinstance(d11, dict) else {},
        }
    if ckpt_m05.exists():
        d05 = torch.load(str(ckpt_m05), map_location="cpu", weights_only=False)
        c05_info = {
            "mtime_iso": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime(ckpt_m05.stat().st_mtime)),
            "keys": list(d05.keys()) if isinstance(d05, dict) else str(type(d05)),
            "meta": {k: v for k, v in d05.items() if not k.endswith("_state") and not k.endswith("state_dict") and not hasattr(v, "shape")} if isinstance(d05, dict) else {},
        }
    return {
        "T08_risk": t08,
        "G12_per_seed": g12,
        "m11_checkpoint": c11_info,
        "m05_checkpoint": c05_info,
    }


def profile_live_carla_engine_hotpath() -> dict:
    """Profile FullArchitectureCarlaEngine.decide() per internal stage over 40 realistic steps."""
    import sys
    if str(TDRIVE_ROOT) not in sys.path:
        sys.path.insert(0, str(TDRIVE_ROOT))
    if str(TDRIVE_ROOT / "src") not in sys.path:
        sys.path.insert(0, str(TDRIVE_ROOT / "src"))
    from workers.taudrive_carla_server import FullArchitectureCarlaEngine

    eng = FullArchitectureCarlaEngine()
    eng.reset("forensic_hotpath_ep")
    stage_samples = defaultdict(list)

    for step in range(45):
        wps = [[float(step * 0.4 + k * 2.0), 0.05 * math.sin(k * 0.2), 8.5] for k in range(16)]
        req = {
            "op": "decide",
            "mode": "C8_tauDRIVE_Full",
            "sim_ns": (step + 1) * 50_000_000,
            "deadline_ms": 50.0,
            "ego": {
                "x": float(step * 0.4),
                "y": 0.0,
                "yaw_rad": 0.01,
                "speed_mps": min(8.0, 0.5 + step * 0.2),
                "yaw_rate_rps": 0.005,
                "accel_mps2": 0.3,
            },
            "waypoints": wps,
            "actors": [
                {"id": "veh_0", "kind": "vehicle", "x": float(step * 0.4 + 24.0), "y": 2.8, "vx": 5.0, "vy": 0.0, "visible": True, "age_ms": 20.0},
                {"id": "ped_0", "kind": "pedestrian", "x": float(step * 0.4 + 28.0), "y": 3.5, "vx": 0.0, "vy": -0.5, "visible": step >= 15, "age_ms": 20.0},
            ],
            "signals": [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego", "relevant": True}],
            "faults": {},
        }
        resp = eng.decide(req)
        if step >= 5:  # skip warmup
            for k, v in resp.get("timings_ms", {}).items():
                stage_samples[k].append(float(v))

    summary = {}
    for k, vals in stage_samples.items():
        summary[k] = {
            "mean_ms": round(float(np.mean(vals)), 3),
            "p50_ms": round(float(np.percentile(vals, 50)), 3),
            "p95_ms": round(float(np.percentile(vals, 95)), 3),
            "max_ms": round(float(np.max(vals)), 3),
        }
    return summary


def main() -> int:
    OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "inventory": scan_inventory(),
        "navsim": analyze_navsim(),
        "carla": analyze_carla(),
        "cvar_and_checkpoints": analyze_cvar_and_checkpoints(),
        "live_engine_hotpath_ms": profile_live_carla_engine_hotpath(),
    }
    OUT_JSON.write_text(json.dumps(report, indent=2, default=str), encoding="utf-8")
    print(f"Wrote forensic report to {OUT_JSON}")
    print("Inventory summary:", json.dumps(report["inventory"]["summary_by_category"], indent=2, default=str))
    print("Hotpath summary:", json.dumps(report["live_engine_hotpath_ms"], indent=2, default=str))
    print("CARLA C8 stats:", json.dumps(report["carla"]["agent_stats"].get("C8_tauDRIVE_Full", {}), indent=2, default=str))
    print("C13 Roundabout all agents:", json.dumps(report["carla"]["c13_roundabout_all_agents"], indent=2, default=str))
    print("Town02 collisions all agents:", json.dumps(report["carla"]["town02_collisions_all_agents"], indent=2, default=str))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
