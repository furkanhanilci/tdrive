"""Refresh Town04 critical events (C04 15m/25m, C05 CutIn, C07 VisPed, C08 OcclPed + G17 RGB)
with the fixed 4.5 s M23 forecast support (eliminating the 3.98s < 4.00s M13 horizon artifact),
merging cleanly into outputs/carla_extended_eval.json and re-exporting standard CSVs.
"""
from __future__ import annotations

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
    _select_clean_routes,
    export_standard_csvs,
    run_episode,
)


def main() -> int:
    import carla

    client = carla.Client("127.0.0.1", 2000)
    client.set_timeout(120.0)
    world = client.load_world("Town04")
    settings = world.get_settings()
    settings.synchronous_mode = True
    settings.fixed_delta_seconds = 0.05
    world.apply_settings(settings)
    world.tick()

    bridge = TaudriveBridgeClient("127.0.0.1", 9105)
    ping = bridge.call({"op": "ping"})
    print("Bridge ping:", ping, flush=True)

    saved = json.loads(OUT_JSON.read_text(encoding="utf-8"))
    old_eps = saved["episodes"]
    old_decs = saved.get("decisions", [])

    # Use exact Town04_R0_sp1 route
    wmap = world.get_map()
    spawns = wmap.get_spawn_points()
    stf0 = spawns[1]
    wp = wmap.get_waypoint(stf0.location)
    cur = wp
    for _ in range(16):
        cur = cur.next(6.0)[0]
    dloc0 = cur.transform.location
    rid0 = "Town04_R0_sp1"

    target_agents = ("C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full")
    target_scens = ("C04_LeadBrake_15m", "C04_LeadBrake_25m", "C05_SuddenCutIn", "C07_VisiblePed", "C08_OccludedPed")
    replace_keys = {(s, a) for s in target_scens for a in target_agents}

    kept_eps = [e for e in old_eps if (e.get("scenario"), e.get("agent")) not in replace_keys]
    replace_run_ids = {e["run_id"] for e in old_eps if (e.get("scenario"), e.get("agent")) in replace_keys}
    kept_decs = [d for d in old_decs if d.get("run_id") not in replace_run_ids]

    new_eps, new_decs = [], []
    specs = [
        ("C04_LeadBrake_15m", "lead_brake", 15.0, 180, False),
        ("C04_LeadBrake_25m", "lead_brake", 25.0, 180, False),
        ("C05_SuddenCutIn", "cut_in", 18.0, 180, False),
        ("C07_VisiblePed", "visible_ped", 24.0, 160, False),
        ("C08_OccludedPed", "occluded_ped", 24.5, 160, True),
    ]
    for scen, setup, param, steps, cap in specs:
        for ag in target_agents:
            run_id = f"{rid0}_{scen}_{ag}"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town="Town04", route_id=rid0,
                scenario=scen, weather_name="Clear", agent_name=ag,
                spawn_tf=stf0, dest_loc=dloc0, steps=steps,
                extra_setup=setup, setup_param=param,
                capture_g17=(cap and ag == "C8_tauDRIVE_Full"),
            )
            new_eps.append(ep)
            new_decs.extend(decs)

    bridge.close()
    all_eps = kept_eps + new_eps
    all_decs = kept_decs + new_decs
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
    print(f"REFRESHED {len(new_eps)} critical episodes -> total={len(all_eps)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
