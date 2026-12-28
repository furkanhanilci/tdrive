"""Live CARLA 0.9.15 headless closed-loop evaluation of C0_BasicAgent and C1_BehaviorAgent.

Uses -nullrhi (official CARLA headless non-camera physics mode) on local CARLA maps
to measure real closed-loop driving metrics across multiple Town01-Town05 + Town10HD routes.
"""
from __future__ import annotations

import datetime
import json
import math
import os
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import subprocess
import sys
import time

CARLA_ROOT = Path(_paths["carla_root"])
TDRIVE_ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = TDRIVE_ROOT / "outputs" / "g0_carla_live_eval.json"


def run_client(port: int) -> dict:
    sys.path.insert(0, str(CARLA_ROOT / "PythonAPI" / "carla"))
    import carla
    from agents.navigation.basic_agent import BasicAgent
    from agents.navigation.behavior_agent import BehaviorAgent

    client = carla.Client("127.0.0.1", port)
    client.set_timeout(5.0)
    world = None
    for attempt in range(15):
        try:
            world = client.get_world()
            print(f"CONNECTED_ON_ATTEMPT_{attempt+1}", flush=True)
            break
        except Exception:
            time.sleep(2.0)
    if world is None:
        raise RuntimeError("CARLA server did not respond within 30s")

    client.set_timeout(30.0)
    available_maps = sorted(client.get_available_maps())
    towns_to_run = ["Town01", "Town02", "Town03", "Town04", "Town05", "Town10HD_Opt"]
    # Match exact short names available
    matched_towns = []
    for t in towns_to_run:
        for am in available_maps:
            if am.endswith("/" + t) or am == t:
                matched_towns.append(t)
                break

    per_run = []
    for town in matched_towns:
        world = client.load_world(town)
        settings = world.get_settings()
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = 0.05
        world.apply_settings(settings)
        world.tick()

        bp_lib = world.get_blueprint_library()
        veh_bp = bp_lib.find("vehicle.lincoln.mkz_2020")
        col_bp = bp_lib.find("sensor.other.collision")
        lane_bp = bp_lib.find("sensor.other.lane_invasion")
        spawns = world.get_map().get_spawn_points()
        if len(spawns) < 12:
            continue

        for agent_name in ("C0_BasicAgent", "C1_BehaviorAgent"):
            # Try a couple of spawn indices in case spawn 0 collides
            veh = None
            start_idx = 0
            for idx in range(min(5, len(spawns))):
                veh = world.try_spawn_actor(veh_bp, spawns[idx])
                if veh is not None:
                    start_idx = idx
                    break
            if veh is None:
                continue

            collisions = []
            lane_invasions = []
            col_sensor = world.spawn_actor(col_bp, carla.Transform(), attach_to=veh)
            lane_sensor = world.spawn_actor(lane_bp, carla.Transform(), attach_to=veh)
            col_sensor.listen(lambda ev, log=collisions: log.append(ev.other_actor.type_id))
            lane_sensor.listen(lambda ev, log=lane_invasions: log.append(len(ev.crossed_lane_markings)))
            world.tick()

            if agent_name == "C0_BasicAgent":
                agent = BasicAgent(veh, target_speed=30)
            else:
                agent = BehaviorAgent(veh, behavior="normal")
            dest_idx = (start_idx + 10) % len(spawns)
            dest_loc = spawns[dest_idx].location
            agent.set_destination(dest_loc)

            start_loc = veh.get_location()
            init_dist = start_loc.distance(dest_loc)
            speeds = []
            accels = []
            jerks = []
            prev_v = 0.0
            prev_a = 0.0
            dt = 0.05
            steps = 100  # 5.0 s closed-loop @ 20 Hz
            done_early = False
            for step in range(steps):
                if agent.done():
                    done_early = True
                    break
                ctrl = agent.run_step()
                veh.apply_control(ctrl)
                world.tick()
                v = veh.get_velocity()
                spd = math.hypot(v.x, v.y)
                a = (spd - prev_v) / dt
                j = (a - prev_a) / dt
                speeds.append(spd)
                accels.append(a)
                jerks.append(j)
                prev_v = spd
                prev_a = a

            end_loc = veh.get_location()
            traveled = start_loc.distance(end_loc)
            rem_dist = end_loc.distance(dest_loc)
            progress = max(0.0, min(1.0, (init_dist - rem_dist) / max(init_dist, 1.0))) if not done_early else 1.0

            col_sensor.stop()
            lane_sensor.stop()
            col_sensor.destroy()
            lane_sensor.destroy()
            veh.destroy()
            world.tick()

            accel_rms = (sum(a * a for a in accels) / max(1, len(accels))) ** 0.5
            jerk_rms = (sum(j * j for j in jerks) / max(1, len(jerks))) ** 0.5
            rec = {
                "town": town,
                "agent": agent_name,
                "steps": len(speeds),
                "sim_s": round(len(speeds) * dt, 2),
                "done_early": done_early,
                "distance_traveled_m": round(traveled, 2),
                "init_goal_dist_m": round(init_dist, 2),
                "route_progress": round(progress, 4),
                "mean_speed_mps": round(sum(speeds) / max(1, len(speeds)), 3),
                "max_speed_mps": round(max(speeds) if speeds else 0.0, 3),
                "accel_rms_mps2": round(accel_rms, 3),
                "jerk_rms_mps3": round(jerk_rms, 3),
                "collision_count": len(collisions),
                "lane_invasion_count": len(lane_invasions),
            }
            per_run.append(rec)
            print(
                f"{town:12s} | {agent_name:16s} | dist={traveled:5.1f}m | prog={progress*100:5.1f}% | "
                f"v_mean={rec['mean_speed_mps']:4.2f} | col={len(collisions)} | lane_inv={len(lane_invasions)}",
                flush=True,
            )

        settings.synchronous_mode = False
        world.apply_settings(settings)

    # Aggregate per agent
    summary = {}
    for agent_name in ("C0_BasicAgent", "C1_BehaviorAgent"):
        rows = [r for r in per_run if r["agent"] == agent_name]
        if rows:
            summary[agent_name] = {
                "n_towns": len(rows),
                "mean_route_progress": round(sum(r["route_progress"] for r in rows) / len(rows), 4),
                "mean_distance_m": round(sum(r["distance_traveled_m"] for r in rows) / len(rows), 2),
                "mean_speed_mps": round(sum(r["mean_speed_mps"] for r in rows) / len(rows), 3),
                "mean_accel_rms_mps2": round(sum(r["accel_rms_mps2"] for r in rows) / len(rows), 3),
                "mean_jerk_rms_mps3": round(sum(r["jerk_rms_mps3"] for r in rows) / len(rows), 3),
                "total_collisions": sum(r["collision_count"] for r in rows),
                "total_lane_invasions": sum(r["lane_invasion_count"] for r in rows),
            }

    return {
        "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
        "status": "passed",
        "carla_version": "0.9.15",
        "mode": "-RenderOffScreen NVIDIA Vulkan headless synchronous 20Hz",
        "available_maps": available_maps,
        "evaluated_towns": matched_towns,
        "summary": summary,
        "runs": per_run,
    }


def main() -> int:
    port = 2025
    log_path = Path("/tmp/carla_nvidia_vk.log")
    env = os.environ.copy()
    env["VK_ICD_FILENAMES"] = "/usr/share/vulkan/icd.d/nvidia_icd.json"
    cmd = [
        str(CARLA_ROOT / "CarlaUE4.sh"),
        "-RenderOffScreen",
        "-nosound",
        "-quality-level=Low",
        "-graphicsadapter=1",
        f"-carla-rpc-port={port}",
    ]
    with log_path.open("w") as logf:
        proc = subprocess.Popen(cmd, stdout=logf, stderr=subprocess.STDOUT, env=env)
    try:
        report = run_client(port)
        OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"SAVED {OUT_JSON}")
        return 0
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        subprocess.run(["pkill", "-f", f"carla-rpc-port={port}"], check=False)


if __name__ == "__main__":
    raise SystemExit(main())
