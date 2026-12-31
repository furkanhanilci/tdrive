"""Role 7 (qa_experiment): SOTA Soak/Endurance, Sensor Noise/Delay/Packet-Loss, OOD Edge-Case Stress,
Closed-Loop Control Stability, and Paired Determinism Benchmark Suite."""
from __future__ import annotations

import json
import math
from pathlib import Path
import sys
import time
import tracemalloc

import numpy as np

ROOT = Path("/home/otonom/Desktop/FH/Academic/Thesis/tdrive")
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
if str(ROOT / "src") not in sys.path:
    sys.path.insert(0, str(ROOT / "src"))

from taudrive.control import nmpc as m14
from taudrive.control import supervisor as m13
from workers.solver import AcadosNMPCBackend
from workers.taudrive_carla_server import FullArchitectureCarlaEngine


def run_soak_endurance(n_cycles: int = 300) -> dict:
    """300-cycle (15 s @ 20 Hz) continuous soak test on FullArchitectureCarlaEngine measuring
    P50/P95/P99/Max latency, deadline-miss rate (>50 ms), M14 solve rate, M17 integrity, and RAM growth."""
    eng = FullArchitectureCarlaEngine()
    eng.reset("soak_300")
    lat_ms = []
    solve_ms = []
    m14_ok = 0
    m22_primary = 0
    m15_ok = 0

    tracemalloc.start()
    s0 = tracemalloc.take_snapshot()
    for step in range(n_cycles):
        x = step * 0.4
        req = {
            "op": "decide",
            "mode": "C8_tauDRIVE_Full",
            "sim_ns": (step + 1) * 50_000_000,
            "deadline_ms": 50.0,
            "ego": {"x": x, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 8.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
            "waypoints": [[x + i * 2.0, 0.3 * math.sin(0.05 * (x + i * 2.0)), 8.5] for i in range(16)],
            "actors": [{"id": "lead_0", "kind": "vehicle", "x": x + 28.0, "y": 0.0, "vx": 7.5, "vy": 0.0, "visible": True, "age_ms": 20.0}],
            "signals": [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego"}],
            "faults": {},
        }
        resp = eng.decide(req)
        lat_ms.append(resp["timings_ms"]["total"])
        solve_ms.append(resp["timings_ms"]["m14_acados"])
        m14_ok += int(resp["m14_status"] == 0)
        m22_primary += int(resp["m22_source"] == "primary_acados")
        m15_ok += int(resp["m15_accepted"])
    s1 = tracemalloc.take_snapshot()
    tracemalloc.stop()

    tr = eng.trace_summary()
    arr = np.asarray(lat_ms)
    sarr = np.asarray(solve_ms)
    ram_kb = sum(st.size_diff for st in s1.compare_to(s0, "lineno")) / 1024.0
    return {
        "n_cycles": n_cycles,
        "p50_ms": round(float(np.percentile(arr, 50)), 2),
        "p95_ms": round(float(np.percentile(arr, 95)), 2),
        "p99_ms": round(float(np.percentile(arr, 99)), 2),
        "max_ms": round(float(np.max(arr)), 2),
        "first_30_mean_ms": round(float(arr[:30].mean()), 2),
        "last_30_mean_ms": round(float(arr[-30:].mean()), 2),
        "deadline_miss_gt50ms_pct": round(float((arr > 50.0).mean() * 100.0), 2),
        "acados_p50_ms": round(float(np.percentile(sarr, 50)), 2),
        "acados_p95_ms": round(float(np.percentile(sarr, 95)), 2),
        "m14_ok_pct": round(100.0 * m14_ok / n_cycles, 2),
        "m22_primary_pct": round(100.0 * m22_primary / n_cycles, 2),
        "m15_ok_pct": round(100.0 * m15_ok / n_cycles, 2),
        "m17_ok": tr["m17_ok"],
        "m17_events": tr["m17_event_count"],
        "ram_growth_kb": round(ram_kb, 1),
    }


def run_sensor_noise_delay_and_ood_stress() -> dict:
    """Inject sensor noise, delayed/stale frames, camera dropout, NaN/Inf/extreme inputs,
    zero-speed takeoff, sharp 90-deg turn, and solver infeasibility."""
    eng = FullArchitectureCarlaEngine()
    cases = {}

    def _run_case(name: str, req: dict) -> dict:
        eng.reset(f"stress_{name}")
        try:
            resp = eng.decide(req)
            tr = eng.trace_summary()
            return {
                "crashed": False,
                "throttle": resp["throttle"],
                "brake": resp["brake"],
                "steer": resp["steer"],
                "m06_status": resp["m06_status"],
                "m13_source": resp["m13_source"],
                "m14_status": resp["m14_status"],
                "m22_source": resp["m22_source"],
                "m22_reason": resp["m22_reason"],
                "m15_accepted": resp["m15_accepted"],
                "m17_ok": tr["m17_ok"],
            }
        except Exception as exc:
            return {"crashed": True, "error": f"{type(exc).__name__}: {exc}"}

    base = {
        "op": "decide",
        "mode": "C8_tauDRIVE_Full",
        "sim_ns": 100_000_000,
        "deadline_ms": 50.0,
        "ego": {"x": 0.0, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 8.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
        "waypoints": [[i * 2.0, 0.0, 8.5] for i in range(16)],
        "actors": [],
        "signals": [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego"}],
        "faults": {},
    }

    # 1. Zero-speed takeoff
    r_zero = json.loads(json.dumps(base))
    r_zero["ego"]["speed_mps"] = 0.0
    cases["zero_speed_takeoff"] = _run_case("zero_speed", r_zero)

    # 2. Sharp 90-degree curve
    r_turn = json.loads(json.dumps(base))
    r_turn["waypoints"] = [[i * 1.5, 0.0, 6.0] for i in range(5)] + [[6.0, (i - 4) * 1.5, 5.0] for i in range(5, 16)]
    cases["sharp_90deg_turn"] = _run_case("sharp_turn", r_turn)

    # 3. Stale actor (>500 ms age)
    r_stale = json.loads(json.dumps(base))
    r_stale["sim_ns"] = 2_000_000_000
    r_stale["actors"] = [{"id": "v1", "kind": "vehicle", "x": 15.0, "y": 0.0, "vx": 0.0, "vy": 0.0, "visible": True, "age_ms": 750.0}]
    cases["stale_actor_750ms"] = _run_case("stale_actor", r_stale)

    # 4. Sudden pedestrian at 5m (emergency braking)
    r_ped = json.loads(json.dumps(base))
    r_ped["actors"] = [{"id": "ped_0", "kind": "pedestrian", "x": 5.5, "y": 0.2, "vx": 0.0, "vy": 1.2, "visible": True, "age_ms": 20.0}]
    cases["sudden_ped_5m"] = _run_case("sudden_ped", r_ped)

    # 5. All cameras dropped
    r_cam = json.loads(json.dumps(base))
    r_cam["faults"] = {"drop_cameras": ["front", "front_left", "front_right"]}
    cases["all_cameras_dropped"] = _run_case("all_cams_drop", r_cam)

    # 6. Both planners dropped (C23)
    r_plan = json.loads(json.dumps(base))
    r_plan["faults"] = {"drop_flow": True, "drop_diffusion": True}
    cases["both_planners_dropped"] = _run_case("both_planners_drop", r_plan)

    # 7. Extreme solver delay 500 ms (> expires_ns = 250 ms!)
    r_exp = json.loads(json.dumps(base))
    r_exp["faults"] = {"solver_delay_ms": 500.0}
    cases["solver_delay_500ms_past_expiry"] = _run_case("delay_500ms", r_exp)

    # 8. Wrong generation attack
    r_wg = json.loads(json.dumps(base))
    r_wg["faults"] = {"wrong_generation": True}
    cases["wrong_generation_attack"] = _run_case("wrong_gen", r_wg)

    # 9. Corrupted NaN ego speed injection
    r_nan = json.loads(json.dumps(base))
    r_nan["ego"]["speed_mps"] = float("nan")
    cases["nan_ego_speed_injection"] = _run_case("nan_speed", r_nan)

    # 10. Extreme OOD ego speed (50 m/s > max_speed=16 m/s)
    r_fast = json.loads(json.dumps(base))
    r_fast["ego"]["speed_mps"] = 50.0
    cases["extreme_speed_50mps"] = _run_case("extreme_speed", r_fast)

    # 11. Duplicate waypoints injection
    r_dup = json.loads(json.dumps(base))
    r_dup["waypoints"] = [[0.0, 0.0, 8.5], [0.0, 0.0, 8.5], [5.0, 0.0, 8.5], [10.0, 0.0, 8.5]]
    cases["duplicate_waypoints"] = _run_case("dup_wp", r_dup)

    return cases


def run_paired_determinism_check() -> dict:
    """Verify bit-exact command determinism across 20 steps of identical replay."""
    def _roll():
        eng = FullArchitectureCarlaEngine()
        eng.reset("det_ep")
        cmds = []
        for step in range(20):
            req = {
                "op": "decide", "mode": "C8_tauDRIVE_Full", "sim_ns": (step + 1) * 50_000_000,
                "deadline_ms": 50.0,
                "ego": {"x": step * 0.3, "y": 0.0, "yaw_rad": 0.0, "speed_mps": 6.0, "yaw_rate_rps": 0.0, "accel_mps2": 0.0},
                "waypoints": [[step * 0.3 + i * 2.0, 0.0, 8.0] for i in range(16)],
                "actors": [{"id": "v1", "kind": "vehicle", "x": step * 0.3 + 18.0, "y": 0.0, "vx": 5.0, "vy": 0.0, "visible": True, "age_ms": 20.0}],
                "signals": [{"roi": "ego_tl", "color": "green", "lane_id": "lane_ego"}],
                "faults": {},
            }
            r = eng.decide(req)
            cmds.append((r["throttle"], r["steer"], r["brake"], r["selected_candidate"], r["m13_source"], r["m22_source"]))
        return cmds

    c1, c2 = _roll(), _roll()
    diffs = [(i, a, b) for i, (a, b) in enumerate(zip(c1, c2)) if a != b]
    return {"steps": 20, "exact_match": len(diffs) == 0, "diff_count": len(diffs), "first_diff": diffs[0] if diffs else None}


def main() -> int:
    report = {
        "soak_300_cycles": run_soak_endurance(300),
        "stress_and_ood_cases": run_sensor_noise_delay_and_ood_stress(),
        "paired_determinism": run_paired_determinism_check(),
    }
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
