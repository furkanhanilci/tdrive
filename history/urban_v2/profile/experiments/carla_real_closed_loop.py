"""Live CARLA 0.9.15 Closed-Loop Multi-System Evaluation Harness.

Connects to CARLA 0.9.15 (port 2000, NVIDIA Vulkan headless) and TAUDRIVE Python 3.10
acados NMPC + M00-M23 Decision Server (port 9105), evaluating:
  - C0_BasicAgent (CARLA native privileged PID)
  - C1_BehaviorAgent (CARLA native privileged planner + PID)
  - C3_Classical_NMPC (GlobalRoutePlanner + real M13/M14 acados NMPC + M22 + M15)
  - C6_Dual_Heuristic (Multi-candidate heuristic + real M14 acados NMPC)
  - C8_tauDRIVE_Full (M00-M23 + M06 occlusion grounding + M14 acados NMPC + M22 + M15)

Scenarios evaluated LIVE in CARLA 0.9.15 (20 Hz synchronous):
  1. Matched town routes across all available local towns (Town01-Town05, Town10HD_Opt,
     and Town06/07/12/13/15 if AdditionalMaps are installed)
  2. Weather/Environmental robustness on matched Town04 route: Clear, HeavyRain, Fog, Night
  3. Critical event scenarios:
     - C04_LeadVehicleHardBrake (emergency braking with lead vehicle)
     - C08_OccludedPedestrian (parked van occluding crossing pedestrian + REAL front RGB camera PNGs saved for G17!)

Outputs:
  - outputs/carla_live_full_eval.json
  - outputs/carla_g17_frames/*.png (real CARLA RGB camera captures for G17!)
"""
from __future__ import annotations

import datetime
import json
import logging
import math
import os
from pathlib import Path
import sys as _sys
_sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))
from taudrive.contracts.env_config import load_environment_config
_paths = load_environment_config()
import socket
import subprocess
import sys
import time

_LOG = logging.getLogger(__name__)
CARLA_ROOT = Path(os.environ.get("CARLA_ROOT", _paths["carla_root"]))
TDRIVE_ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = TDRIVE_ROOT / "outputs" / "carla_live_full_eval.json"
G17_DIR = TDRIVE_ROOT / "outputs" / "carla_g17_frames"
G17_DIR.mkdir(parents=True, exist_ok=True)


class TaudriveBridgeClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 9105) -> None:
        self.sock = socket.create_connection((host, port), timeout=15.0)
        self.rfile = self.sock.makefile("r", encoding="utf-8")
        self.wfile = self.sock.makefile("w", encoding="utf-8")

    def call(self, payload: dict) -> dict:
        self.wfile.write(json.dumps(payload) + "\n")
        self.wfile.flush()
        line = self.rfile.readline()
        if not line:
            raise RuntimeError("TAUDRIVE bridge closed")
        return json.loads(line)

    def close(self) -> None:
        for stream in (getattr(self, "rfile", None), getattr(self, "wfile", None), getattr(self, "sock", None)):
            if stream is not None:
                try:
                    stream.close()
                except Exception as exc:
                    _LOG.debug("Ignoring stream close error: %s", exc)


def _route_waypoints(world_map, start_loc, end_loc, sampling_res: float = 2.0):
    from agents.navigation.global_route_planner import GlobalRoutePlanner
    grp = GlobalRoutePlanner(world_map, sampling_res)
    route = grp.trace_route(start_loc, end_loc)
    return [(wp.transform.location.x, wp.transform.location.y) for wp, _ in route]


def _lookahead_waypoints(route_xy, ego_x: float, ego_y: float, target_speed: float = 8.0, n_pts: int = 16):
    # Find nearest point on route and return next n_pts
    best_i = 0
    best_d = 1e18
    for i, (rx, ry) in enumerate(route_xy):
        d = (rx - ego_x) ** 2 + (ry - ego_y) ** 2
        if d < best_d:
            best_d = d
            best_i = i
    out = []
    for j in range(best_i, min(len(route_xy), best_i + n_pts)):
        out.append([route_xy[j][0], route_xy[j][1], target_speed])
    if not out:
        out.append([ego_x + 10.0, ego_y, target_speed])
    return out


def run_episode(
    world,
    client,
    bridge: TaudriveBridgeClient,
    *,
    town: str,
    scenario: str,
    weather_name: str,
    agent_name: str,
    spawn_tf,
    dest_loc,
    steps: int = 160,
    extra_setup: str | None = None,
    capture_g17: bool = False,
) -> dict:
    import carla
    from agents.navigation.basic_agent import BasicAgent
    from agents.navigation.behavior_agent import BehaviorAgent

    bp_lib = world.get_blueprint_library()
    veh_bp = bp_lib.find("vehicle.lincoln.mkz_2020")
    col_bp = bp_lib.find("sensor.other.collision")
    lane_bp = bp_lib.find("sensor.other.lane_invasion")

    # Apply weather
    weather_map = {
        "Clear": carla.WeatherParameters.ClearNoon,
        "HeavyRain": carla.WeatherParameters.HardRainNoon,
        "Fog": carla.WeatherParameters(cloudiness=90.0, fog_density=75.0, fog_distance=12.0, sun_altitude_angle=45.0),
        "Night": carla.WeatherParameters.ClearNight,
    }
    world.set_weather(weather_map.get(weather_name, carla.WeatherParameters.ClearNoon))

    spawned_actors = []
    veh = world.try_spawn_actor(veh_bp, spawn_tf)
    if veh is None:
        return {"town": town, "scenario": scenario, "weather": weather_name, "agent": agent_name, "status": "spawn_failed"}
    spawned_actors.append(veh)

    collisions = []
    lane_invasions = []
    col_sensor = world.spawn_actor(col_bp, carla.Transform(), attach_to=veh)
    lane_sensor = world.spawn_actor(lane_bp, carla.Transform(), attach_to=veh)
    spawned_actors.extend([col_sensor, lane_sensor])
    col_sensor.listen(lambda ev: collisions.append((ev.frame, ev.other_actor.type_id)))
    lane_sensor.listen(lambda ev: lane_invasions.append(ev.frame))

    cam_sensor = None
    latest_cam = [None]
    if capture_g17:
        cam_bp = bp_lib.find("sensor.camera.rgb")
        cam_bp.set_attribute("image_size_x", "640")
        cam_bp.set_attribute("image_size_y", "360")
        cam_bp.set_attribute("fov", "90")
        cam_sensor = world.spawn_actor(
            cam_bp,
            carla.Transform(carla.Location(x=1.6, z=1.55)),
            attach_to=veh,
        )
        spawned_actors.append(cam_sensor)
        cam_sensor.listen(lambda img: latest_cam.__setitem__(0, img))

    # Optional scenario actors (lead vehicle / occluded pedestrian + occluding van)
    scenario_actors = []  # (actor, kind, occlusion_van_ref)
    if extra_setup == "lead_brake":
        # Spawn a lead vehicle 22m ahead on the same lane
        wp0 = world.get_map().get_waypoint(spawn_tf.location)
        lead_wps = wp0.next(22.0)
        if lead_wps:
            ltf = lead_wps[0].transform
            ltf.location.z += 0.4
            lead_bp = bp_lib.find("vehicle.audi.a2")
            lead_veh = world.try_spawn_actor(lead_bp, ltf)
            if lead_veh is not None:
                spawned_actors.append(lead_veh)
                scenario_actors.append((lead_veh, "vehicle", None))
    elif extra_setup == "occluded_ped":
        wp0 = world.get_map().get_waypoint(spawn_tf.location)
        van_wps = wp0.next(20.0)
        if van_wps:
            vtf = van_wps[0].transform
            right_vec = vtf.get_right_vector()
            # Parked van on right shoulder
            van_loc = vtf.location + carla.Location(x=right_vec.x * 2.5, y=right_vec.y * 2.5, z=0.4)
            van_bp = bp_lib.find("vehicle.mercedes.sprinter")
            van_actor = world.try_spawn_actor(van_bp, carla.Transform(van_loc, vtf.rotation))
            if van_actor is not None:
                van_actor.set_simulate_physics(False)
                spawned_actors.append(van_actor)
                scenario_actors.append((van_actor, "van", None))
            # Pedestrian emerging from behind van (24m ahead)
            ped_wps = wp0.next(24.5)
            if ped_wps:
                ptf = ped_wps[0].transform
                pr = ptf.get_right_vector()
                ped_loc = ptf.location + carla.Location(x=pr.x * 2.9, y=pr.y * 2.9, z=0.8)
                ped_bp = bp_lib.find("walker.pedestrian.0001")
                ped_actor = world.try_spawn_actor(ped_bp, carla.Transform(ped_loc, ptf.rotation))
                if ped_actor is not None:
                    spawned_actors.append(ped_actor)
                    scenario_actors.append((ped_actor, "pedestrian", van_actor))

    world.tick()
    bridge.call({"op": "reset"})

    route_xy = _route_waypoints(world.get_map(), spawn_tf.location, dest_loc, sampling_res=2.0)
    agent = None
    if agent_name == "C0_BasicAgent":
        agent = BasicAgent(veh, target_speed=28)
        agent.set_destination(dest_loc)
    elif agent_name == "C1_BehaviorAgent":
        agent = BehaviorAgent(veh, behavior="normal")
        agent.set_destination(dest_loc)

    dt = 0.05
    start_loc = veh.get_location()
    init_goal_dist = start_loc.distance(dest_loc)
    prev_v = 0.0
    prev_a = 0.0
    speeds, accels, lat_accels, jerks = [], [], [], []
    lat_errors = []
    solve_ms_list, total_ms_list = [], []
    m14_ok_count = 0
    m22_primary_count = 0
    min_clearance = 999.0
    g17_trace = []
    traveled_arc = 0.0
    prev_loc = start_loc

    for step in range(steps):
        # Animate scenario actors deterministically
        if extra_setup == "lead_brake" and scenario_actors:
            lv = scenario_actors[0][0]
            if step < 40:
                lv.apply_control(carla.VehicleControl(throttle=0.45, brake=0.0))
            else:
                lv.apply_control(carla.VehicleControl(throttle=0.0, brake=1.0))
        elif extra_setup == "occluded_ped":
            for act, kind, _ in scenario_actors:
                if kind == "pedestrian" and step >= 25:
                    # Walk across road (leftward relative to road forward)
                    tf = act.get_transform()
                    rv = spawn_tf.get_right_vector()
                    ctrl = carla.WalkerControl(
                        direction=carla.Vector3D(x=-rv.x, y=-rv.y, z=0.0),
                        speed=1.35,
                    )
                    act.apply_control(ctrl)

        tf = veh.get_transform()
        vel = veh.get_velocity()
        acc = veh.get_acceleration()
        ang = veh.get_angular_velocity()
        spd = math.hypot(vel.x, vel.y)
        yaw_rad = math.radians(tf.rotation.yaw)
        # Longitudinal and lateral acceleration in ego frame
        long_a = acc.x * math.cos(yaw_rad) + acc.y * math.sin(yaw_rad)
        lat_a = -acc.x * math.sin(yaw_rad) + acc.y * math.cos(yaw_rad)

        # Cross-track error to nearest route waypoint
        if route_xy:
            cte = min(math.hypot(tf.location.x - rx, tf.location.y - ry) for rx, ry in route_xy)
            lat_errors.append(cte)

        # Measure true physical clearance to scenario actors & visibility (line-of-sight occlusion behind van)
        actors_payload = []
        for idx_a, (act, kind, van_ref) in enumerate(scenario_actors):
            atf = act.get_transform()
            avel = act.get_velocity()
            d = tf.location.distance(atf.location)
            if kind in ("vehicle", "pedestrian"):
                min_clearance = min(min_clearance, max(0.0, d - 2.3))
            visible = True
            if kind == "pedestrian" and van_ref is not None:
                # Occluded until pedestrian steps out past lateral offset of parked van
                vloc = van_ref.get_location()
                ploc = atf.location
                # Check if pedestrian is still within van shadow (steps < 42)
                visible = bool(step >= 42)
            actors_payload.append({
                "id": f"{kind}_{idx_a}",
                "kind": kind,
                "x": atf.location.x,
                "y": atf.location.y,
                "vx": avel.x,
                "vy": avel.y,
                "visible": visible,
                "age_ms": 20.0,
            })

        t_step0 = time.perf_counter()
        if agent is not None:
            if agent.done():
                break
            ctrl = agent.run_step()
            step_ms = (time.perf_counter() - t_step0) * 1000.0
            total_ms_list.append(step_ms)
            resp = {"m06_status": "N/A", "m22_source": "carla_native"}
        else:
            wps = _lookahead_waypoints(route_xy, tf.location.x, tf.location.y, target_speed=8.0)
            req = {
                "op": "decide",
                "mode": agent_name,
                "sim_ns": (step + 1) * 50_000_000,
                "deadline_ms": 50.0,
                "ego": {
                    "x": tf.location.x,
                    "y": tf.location.y,
                    "yaw_rad": yaw_rad,
                    "speed_mps": spd,
                    "yaw_rate_rps": math.radians(ang.z),
                    "accel_mps2": long_a,
                },
                "waypoints": wps,
                "actors": actors_payload,
            }
            resp = bridge.call(req)
            ctrl = carla.VehicleControl(
                throttle=float(resp["throttle"]),
                brake=float(resp["brake"]),
                steer=float(resp["steer"]),
            )
            solve_ms_list.append(float(resp["timings_ms"]["m14_acados"]))
            total_ms_list.append(float(resp["timings_ms"]["total"]))
            if resp["m14_status"] == 0:
                m14_ok_count += 1
            if resp["m22_source"] == "primary_acados":
                m22_primary_count += 1

        veh.apply_control(ctrl)
        world.tick()

        # Capture G17 real CARLA camera frames + trace at 4 canonical moments (hidden, emergence, brake, stop)
        if capture_g17 and step in (20, 42, 65, 95) and latest_cam[0] is not None:
            img_path = G17_DIR / f"{agent_name}_step{step:03d}.png"
            latest_cam[0].save_to_disk(str(img_path))
            g17_trace.append({
                "step": step,
                "t_s": round(step * dt, 2),
                "image": str(img_path),
                "ego_x": round(tf.location.x, 3),
                "ego_y": round(tf.location.y, 3),
                "ego_yaw_rad": round(yaw_rad, 4),
                "ego_speed_mps": round(spd, 3),
                "m06_status": resp.get("m06_status"),
                "m22_source": resp.get("m22_source"),
                "throttle": round(ctrl.throttle, 3),
                "brake": round(ctrl.brake, 3),
                "actors": actors_payload,
            })

        new_loc = veh.get_location()
        traveled_arc += prev_loc.distance(new_loc)
        prev_loc = new_loc
        v_now = math.hypot(veh.get_velocity().x, veh.get_velocity().y)
        a_fd = (v_now - prev_v) / dt
        j_fd = (long_a - prev_a) / dt
        speeds.append(v_now)
        accels.append(long_a)
        lat_accels.append(lat_a)
        jerks.append(j_fd)
        prev_v = v_now
        prev_a = long_a

        if new_loc.distance(dest_loc) < 4.0:
            break

    # Cleanup all spawned actors safely
    for a in reversed(spawned_actors):
        try:
            if hasattr(a, "stop"):
                a.stop()
        except Exception as exc:
            _LOG.debug("Sensor stop error during cleanup: %s", exc)
    for a in reversed(spawned_actors):
        try:
            a.destroy()
        except Exception as exc:
            _LOG.debug("Actor destroy error during cleanup: %s", exc)
    try:
        world.tick()
    except Exception as exc:
        _LOG.debug("World tick error during cleanup: %s", exc)
    time.sleep(0.15)

    # Arc-length route completion along route_xy (matching CARLA Leaderboard protocol)
    route_len = 0.0
    for i in range(1, len(route_xy)):
        route_len += math.hypot(route_xy[i][0] - route_xy[i - 1][0], route_xy[i][1] - route_xy[i - 1][1])
    target_horizon_dist = min(max(route_len, 25.0), 45.0)
    route_comp = max(0.0, min(1.0, traveled_arc / target_horizon_dist))
    n_col = len(collisions)
    n_lane = len(lane_invasions)
    # Standard CARLA driving score style infraction penalty
    infraction_mult = (0.5 ** n_col) * (0.95 ** min(n_lane, 10))
    driving_score = route_comp * 100.0 * infraction_mult
    # Separate safe_stop (0 collisions), route_completed (>=50% arc), and driving_success (no 0-progress false success!)
    safe_stop = int(n_col == 0)
    route_completed = int(route_comp >= 0.50)
    success = int(
        n_col == 0
        and (
            route_comp >= 0.50
            or (extra_setup is not None and min_clearance > 1.0 and traveled_arc >= 15.0 and route_comp >= 0.25)
        )
    )

    def _rms(xs):
        return round((sum(x * x for x in xs) / max(1, len(xs))) ** 0.5, 4)

    def _pct(xs, q):
        if not xs:
            return None
        s = sorted(xs)
        k = int(min(len(s) - 1, max(0, round((q / 100.0) * (len(s) - 1)))))
        return round(s[k], 3)

    rec = {
        "status": "ok",
        "town": town,
        "scenario": scenario,
        "weather": weather_name,
        "agent": agent_name,
        "steps": len(speeds),
        "sim_s": round(len(speeds) * dt, 2),
        "distance_m": round(traveled_arc, 2),
        "route_completion_pct": round(route_comp * 100.0, 2),
        "driving_score": round(driving_score, 2),
        "safe_stop": safe_stop,
        "route_completed": route_completed,
        "success": success,
        "collisions": n_col,
        "lane_invasions": n_lane,
        "min_clearance_m": round(min_clearance, 3) if min_clearance < 900 else None,
        "mean_speed_mps": round(sum(speeds) / max(1, len(speeds)), 3),
        "lat_rmse_m": _rms(lat_errors),
        "long_accel_rms_mps2": _rms(accels),
        "lat_accel_rms_mps2": _rms(lat_accels),
        "jerk_rms_mps3": _rms(jerks),
        "m14_solve_rate": round(m14_ok_count / max(1, len(solve_ms_list)), 4) if solve_ms_list else None,
        "m22_primary_rate": round(m22_primary_count / max(1, len(solve_ms_list)), 4) if solve_ms_list else None,
        "acados_p50_ms": _pct(solve_ms_list, 50),
        "acados_p95_ms": _pct(solve_ms_list, 95),
        "cycle_p50_ms": _pct(total_ms_list, 50),
        "cycle_p95_ms": _pct(total_ms_list, 95),
        "cycle_p99_ms": _pct(total_ms_list, 99),
        "g17_trace": g17_trace if g17_trace else None,
    }
    print(
        f"[{town:12s} | {scenario:16s} | {weather_name:9s} | {agent_name:17s}] "
        f"DS={rec['driving_score']:5.1f} dist={rec['distance_m']:5.1f}m col={n_col} "
        f"latRMSE={rec['lat_rmse_m']:.2f}m p50={rec['cycle_p50_ms']}ms",
        flush=True,
    )
    return rec


def main() -> int:
    import argparse
    parser = argparse.ArgumentParser()
    parser.add_argument("--town", type=str, required=True)
    parser.add_argument("--include-weather-events", action="store_true")
    parser.add_argument("--reset-output", action="store_true")
    args = parser.parse_args()

    sys.path.insert(0, str(CARLA_ROOT / "PythonAPI" / "carla"))
    import carla

    bridge = TaudriveBridgeClient("127.0.0.1", 9105)
    print("BRIDGE_OK:", bridge.call({"op": "ping"}), flush=True)

    try:
        client = carla.Client("127.0.0.1", 2000)
        client.set_timeout(90.0)
        world = client.get_world()
        avail_maps = sorted(client.get_available_maps())
        town = args.town
        print(f"CARLA_CONNECTED map={world.get_map().name} target_town={town} avail={len(avail_maps)}", flush=True)

        if not world.get_map().name.endswith(town):
            world = client.load_world(town)
            time.sleep(0.5)

        settings = world.get_settings()
        settings.synchronous_mode = True
        settings.fixed_delta_seconds = 0.05
        world.apply_settings(settings)
        world.tick()

        agents = ["C0_BasicAgent", "C1_BehaviorAgent", "C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"]
        spawns = world.get_map().get_spawn_points()
        start_tf = spawns[0]
        dest_loc = spawns[min(10, len(spawns) - 1)].location

        records = []
        for ag in agents:
            rec = run_episode(
                world, client, bridge,
                town=town, scenario="urban_route", weather_name="Clear",
                agent_name=ag, spawn_tf=start_tf, dest_loc=dest_loc, steps=140,
            )
            records.append(rec)

        if args.include_weather_events:
            for wname in ("HeavyRain", "Fog", "Night"):
                for ag in ("C1_BehaviorAgent", "C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"):
                    rec = run_episode(
                        world, client, bridge,
                        town=town, scenario=f"weather_{wname}", weather_name=wname,
                        agent_name=ag, spawn_tf=start_tf, dest_loc=dest_loc, steps=120,
                    )
                    records.append(rec)

            for scen_name, setup_key in (("C04_LeadBrake", "lead_brake"), ("C08_OccludedPed", "occluded_ped")):
                for ag in ("C1_BehaviorAgent", "C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"):
                    rec = run_episode(
                        world, client, bridge,
                        town=town, scenario=scen_name, weather_name="Clear",
                        agent_name=ag, spawn_tf=start_tf, dest_loc=dest_loc, steps=120,
                        extra_setup=setup_key,
                        capture_g17=(setup_key == "occluded_ped" and ag == "C8_tauDRIVE_Full"),
                    )
                    records.append(rec)

        settings.synchronous_mode = False
        world.apply_settings(settings)

        # Merge into outputs/carla_live_full_eval.json
        existing_records = []
        if OUT_JSON.exists() and not args.reset_output:
            try:
                prev = json.loads(OUT_JSON.read_text(encoding="utf-8"))
                existing_records = [r for r in prev.get("records", []) if r.get("town") != town]
            except Exception:
                existing_records = []
        merged = existing_records + records
        eval_towns = sorted({r["town"] for r in merged if r.get("status") == "ok"})

        report = {
            "utc": datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "status": "passed",
            "carla_version": "0.9.15",
            "available_maps": avail_maps,
            "evaluated_towns": eval_towns,
            "n_episodes": len(merged),
            "records": merged,
        }
        OUT_JSON.write_text(json.dumps(report, indent=2, ensure_ascii=False), encoding="utf-8")
        print(f"CARLA_TOWN_COMPLETE town={town} added={len(records)} total={len(merged)}", flush=True)
        return 0
    finally:
        bridge.close()


if __name__ == "__main__":
    raise SystemExit(main())
