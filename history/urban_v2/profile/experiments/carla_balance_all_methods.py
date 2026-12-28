"""Balance ALL extended CARLA 0.9.15 scenarios equally across ALL compared methods!

Ensures 100% fair matched denominators (per 06_Deneyler.md & M20):
  - All 5 methods (C0, C1, C3, C6, C8) evaluated on the EXACT SAME 37 driving scenarios:
      * 24 long-horizon urban/unseen routes (8 towns x 3 routes x 280 steps)
      * 6 weather routes (HeavyRain, Fog, Night x 2 routes)
      * 5 critical events (C04 15m/25m, C05 Cut-In, C07 VisiblePed, C08 OccludedPed)
      * C10 IrrelevantLight + C19 LowGrip
  - All 3 NMPC/TAUDRIVE methods (C3, C6, C8) additionally evaluated on ALL 7 matched
    fault-injection scenarios (C17, C21 30/60/100ms, C22, C23 DropFlow/DropDiffusion)
    -> exact matched 44 vs 44 vs 44 episodes!
"""
from __future__ import annotations

import argparse
import datetime
import json
from pathlib import Path
import sys

TDRIVE_ROOT = Path(__file__).resolve().parents[1]
if str(TDRIVE_ROOT) not in sys.path:
    sys.path.insert(0, str(TDRIVE_ROOT))

from experiments.carla_extended_campaign import (
    OUT_JSON,
    TaudriveBridgeClient,
    export_standard_csvs,
    run_episode,
)


def _route_from_spawn_idx(world, spawn_idx: int):
    wmap = world.get_map()
    spawns = wmap.get_spawn_points()
    stf = spawns[spawn_idx]
    cur = wmap.get_waypoint(stf.location)
    for _ in range(16):
        nxts = cur.next(6.0)
        if not nxts:
            break
        cur = nxts[0]
    return stf, cur.transform.location


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["town04_balance", "town07_refresh"], required=True)
    args = ap.parse_args()

    import carla

    town = "Town04" if args.phase == "town04_balance" else "Town07"
    client = carla.Client("127.0.0.1", 2000)
    client.set_timeout(120.0)
    world = client.load_world(town)
    settings = world.get_settings()
    settings.synchronous_mode = True
    settings.fixed_delta_seconds = 0.05
    world.apply_settings(settings)
    world.tick()

    bridge = TaudriveBridgeClient("127.0.0.1", 9105)
    ping = bridge.call({"op": "ping"})
    print(f"=== {args.phase} ({town}) | Bridge: {ping} ===", flush=True)

    saved = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    all_eps = list(saved["episodes"])
    all_decs = list(saved.get("decisions", []))

    def _upsert(ep: dict, decs: list[dict]) -> None:
        nonlocal all_eps, all_decs
        key = (ep["town"], ep["route_id"], ep["scenario"], ep["weather"], ep["agent"])
        old_ids = {
            e["run_id"] for e in all_eps
            if (e.get("town"), e.get("route_id"), e.get("scenario"), e.get("weather"), e.get("agent")) == key
        }
        all_eps = [e for e in all_eps if e["run_id"] not in old_ids]
        all_decs = [d for d in all_decs if d.get("run_id") not in old_ids]
        all_eps.append(ep)
        all_decs.extend(decs)

    if args.phase == "town04_balance":
        stf0, dloc0 = _route_from_spawn_idx(world, 1)
        rid0 = "Town04_R0_sp1"

        # 1. C10 IrrelevantLight for C0 & C1 (now ALL 5 agents have C10!)
        for ag in ("C0_BasicAgent", "C1_BehaviorAgent"):
            ep, decs = run_episode(
                world, bridge, run_id=f"{rid0}_C10_IrrelevantLight_{ag}",
                town="Town04", route_id=rid0, scenario="C10_IrrelevantLight",
                weather_name="Clear", agent_name=ag, spawn_tf=stf0, dest_loc=dloc0,
                steps=160, extra_setup="irrelevant_light",
            )
            _upsert(ep, decs)

        # 2. C19 LowGrip for C0, C1, C6 (now ALL 5 agents have C19!)
        for ag in ("C0_BasicAgent", "C1_BehaviorAgent", "C6_Dual_Heuristic"):
            ep, decs = run_episode(
                world, bridge, run_id=f"{rid0}_C19_LowGrip_{ag}",
                town="Town04", route_id=rid0, scenario="C19_LowGrip",
                weather_name="HeavyRain", agent_name=ag, spawn_tf=stf0, dest_loc=dloc0,
                steps=200, low_grip=True,
            )
            _upsert(ep, decs)

        # 3. ALL 7 fault-injection scenarios for C3 & C6 as well (matched with C8!)
        fault_cases = [
            ("C17_CameraDropout", {"start_step": 40, "end_step": 70, "faults": {"drop_cameras": ["front_left"]}}),
            ("C21_LateSolve_30ms", {"start_step": 30, "end_step": 90, "faults": {"solver_delay_ms": 30.0}}),
            ("C21_LateSolve_60ms", {"start_step": 30, "end_step": 90, "faults": {"solver_delay_ms": 60.0}}),
            ("C21_LateSolve_100ms", {"start_step": 30, "end_step": 90, "faults": {"solver_delay_ms": 100.0}}),
            ("C22_WrongGen", {"start_step": 30, "end_step": 70, "faults": {"wrong_generation": True}}),
            ("C23_DropFlow", {"start_step": 30, "end_step": 90, "faults": {"drop_flow": True}}),
            ("C23_DropDiffusion", {"start_step": 30, "end_step": 90, "faults": {"drop_diffusion": True}}),
        ]
        for ag in ("C3_Classical_NMPC", "C6_Dual_Heuristic"):
            for f_name, f_sched in fault_cases:
                ep, decs = run_episode(
                    world, bridge, run_id=f"{rid0}_{f_name}_{ag}",
                    town="Town04", route_id=rid0, scenario=f_name,
                    weather_name="Clear", agent_name=ag, spawn_tf=stf0, dest_loc=dloc0,
                    steps=160, faults_schedule=f_sched,
                )
                _upsert(ep, decs)

    elif args.phase == "town07_refresh":
        # Refresh Town07 all 3 routes x all 5 agents under final M12 narrow-lane bound
        for r_i, s_idx in enumerate((1, 5, 13)):
            stf, dloc = _route_from_spawn_idx(world, s_idx)
            rid = f"Town07_R{r_i}_sp{s_idx}"
            for ag in ("C0_BasicAgent", "C1_BehaviorAgent", "C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"):
                ep, decs = run_episode(
                    world, bridge, run_id=f"{rid}_C24_UnseenTown_Clear_{ag}",
                    town="Town07", route_id=rid, scenario="C24_UnseenTown",
                    weather_name="Clear", agent_name=ag, spawn_tf=stf, dest_loc=dloc,
                    steps=280,
                )
                _upsert(ep, decs)

    bridge.close()
    payload = {
        "timestamp_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "carla_version": "0.9.15",
        "taudrive_engine": ping,
        "total_episodes": len(all_eps),
        "episodes": all_eps,
        "decisions": all_decs,
    }
    OUT_JSON.write_text(json.dumps(payload, indent=2), encoding="utf-8")
    export_standard_csvs(all_eps, all_decs)
    print(f"BALANCED_PHASE_DONE ({args.phase}) -> total_episodes={len(all_eps)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
