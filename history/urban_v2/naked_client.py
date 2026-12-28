"""CARLA-only phase 1 legacy stimulus and scoring. Descriptive metrics recomputed from logs."""
from __future__ import annotations

import argparse
import os
import csv
import datetime
import json
import logging
import math
from pathlib import Path
import random
import socket
import sys
import time

_LOG = logging.getLogger(__name__)
class TaudriveBridgeClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 19641) -> None:
        self.sock = socket.create_connection((host, port), timeout=20.0)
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


def classify_carla_outcome(
    *,
    scenario: str,
    progress_pct: float,
    distance_m: float,
    n_col: int,
    n_li: int,
    min_clearance: float | None = None,
) -> tuple[int, int, int, str]:
    """Disambiguate safe_stop, route_completed, driving_success, and mutually-exclusive primary_failure.

    Eliminates the 0-progress 'success=1' metric inflation bug where vehicles that froze 5-11 m
    into a 95 m route on C04/C07/C08 were labeled 'successful' simply because n_col == 0.
    """
    is_hazard_event = any(
        scenario.startswith(pref)
        for pref in ("C04_", "C05_", "C06_", "C07_", "C08_", "C09_", "C11_", "C12_", "C14_", "C15_", "C16_")
    )
    safe_stop = int(n_col == 0)  # Legacy positional field measures collision freedom only.
    route_completed = int(progress_pct >= 100.0)
    # True driving success requires zero collisions AND either >=60% route completion OR
    # on a short-window hazard event, safe clearance AND meaningful post-hazard recovery (>=35% & >=25 m).
    clr_ok = (min_clearance is None) or (min_clearance >= 0.35)
    driving_success = int(
        n_col == 0
        and clr_ok
        and (progress_pct >= 60.0 or (is_hazard_event and progress_pct >= 35.0 and distance_m >= 25.0))
    )
    if driving_success == 1:
        primary_failure = "none"
    elif n_col > 0:
        primary_failure = "collision"
    elif distance_m < 8.0 or progress_pct < 8.0:
        primary_failure = "freezing_standstill"
    elif is_hazard_event and distance_m < 25.0:
        primary_failure = "yield_recovery_stall"
    elif scenario.startswith("C11_") and progress_pct < 35.0:
        primary_failure = "signal_hold_timeout"
    elif n_li >= 3:
        primary_failure = "lane_rule_violation"
    else:
        primary_failure = "incomplete_route_timeout"
    return safe_stop, route_completed, driving_success, primary_failure
def _route_waypoints(world_map, start_loc, end_loc, sampling_res: float = 2.0):
    from agents.navigation.global_route_planner import GlobalRoutePlanner
    grp = GlobalRoutePlanner(world_map, sampling_res)
    route = grp.trace_route(start_loc, end_loc)
    return [(wp.transform.location.x, wp.transform.location.y) for wp, _ in route]


def _lookahead_waypoints(route_xy, ego_x: float, ego_y: float, target_speed: float, n_pts: int = 16):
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
    bridge: TaudriveBridgeClient,
    *,
    run_id: str,
    town: str,
    route_id: str,
    scenario: str,
    weather_name: str,
    agent_name: str,
    spawn_tf,
    dest_loc,
    steps: int = 620,
    extra_setup: str | None = None,
    setup_param: float = 22.0,
    faults_schedule: dict | None = None,
    capture_g17: bool = False,
    low_grip: bool = False,
    v2_inputs: bool = False,
    shadow_dir=None,
    target_kmh,
    rgb_config=None,
) -> tuple[dict, list[dict]]:
    import carla
    bp_lib = world.get_blueprint_library()
    veh_bp = bp_lib.find("vehicle.lincoln.mkz_2020")
    col_bp = bp_lib.find("sensor.other.collision")
    lane_bp = bp_lib.find("sensor.other.lane_invasion")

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
        return {"run_id": run_id, "town": town, "route_id": route_id, "scenario": scenario, "weather": weather_name, "agent": agent_name, "status": "spawn_failed"}, []
    spawned_actors.append(veh)

    if low_grip:
        phys = veh.get_physics_control()
        wheels = phys.wheels
        for w in wheels:
            w.tire_friction = 1.1  # Reduced wet/low-grip tire friction (nominal ~3.5)
        phys.wheels = wheels
        veh.apply_physics_control(phys)
        if v2_inputs:
            world.tick()
            friction = [w.tire_friction for w in veh.get_physics_control().wheels]
            if len(friction) != 4 or any(not math.isclose(x, 1.1, abs_tol=1e-5) for x in friction):
                veh.destroy()
                raise RuntimeError(f"Unconfirmed wheel friction {friction}")

    collisions = []
    lane_invasions = []
    col_sensor = world.spawn_actor(col_bp, carla.Transform(), attach_to=veh)
    lane_sensor = world.spawn_actor(lane_bp, carla.Transform(), attach_to=veh)
    spawned_actors.extend([col_sensor, lane_sensor])
    col_sensor.listen(lambda ev: collisions.append(collision_record(ev)))
    lane_sensor.listen(lambda ev: lane_invasions.append(ev.frame))

    # Scenario actors (lead_brake, cut_in, visible_ped, occluded_ped)
    scenario_actors = []
    wmap = world.get_map()
    wp0 = wmap.get_waypoint(spawn_tf.location)
    if extra_setup == "lead_brake" and wp0 is not None:
        lw = wp0.next(float(setup_param))
        if lw:
            ltf = lw[0].transform
            ltf.location.z += 0.4
            lv = world.try_spawn_actor(bp_lib.find("vehicle.audi.a2"), ltf)
            if lv is not None:
                spawned_actors.append(lv)
                scenario_actors.append((lv, "vehicle", None))
    elif extra_setup == "cut_in" and wp0 is not None:
        cw = wp0.next(18.0)
        if cw:
            ctf = cw[0].transform
            rv = ctf.get_right_vector()
            cloc = ctf.location + carla.Location(x=rv.x * 3.2, y=rv.y * 3.2, z=0.4)
            cv = world.try_spawn_actor(bp_lib.find("vehicle.audi.a2"), carla.Transform(cloc, ctf.rotation))
            if cv is not None:
                spawned_actors.append(cv)
                scenario_actors.append((cv, "vehicle", None))
    elif extra_setup == "visible_ped" and wp0 is not None:
        pw = wp0.next(24.0)
        if pw:
            ptf = pw[0].transform
            pr = ptf.get_right_vector()
            ploc = ptf.location + carla.Location(x=pr.x * 2.8, y=pr.y * 2.8, z=0.8)
            pa = world.try_spawn_actor(bp_lib.find("walker.pedestrian.0001"), carla.Transform(ploc, ptf.rotation))
            if pa is not None:
                spawned_actors.append(pa)
                scenario_actors.append((pa, "pedestrian", None))
    elif extra_setup == "occluded_ped" and wp0 is not None:
        vw = wp0.next(20.0)
        if vw:
            vtf = vw[0].transform
            rv = vtf.get_right_vector()
            vloc = vtf.location + carla.Location(x=rv.x * 2.5, y=rv.y * 2.5, z=0.4)
            van = world.try_spawn_actor(bp_lib.find("vehicle.mercedes.sprinter"), carla.Transform(vloc, vtf.rotation))
            if van is not None:
                van.set_simulate_physics(False)
                spawned_actors.append(van)
                scenario_actors.append((van, "van", None))
            pw = [] if scenario=="van_only" else wp0.next(24.5)
            if pw:
                ptf = pw[0].transform
                pr = ptf.get_right_vector()
                ploc = ptf.location + carla.Location(x=pr.x * 2.9, y=pr.y * 2.9, z=0.8)
                pa = world.try_spawn_actor(bp_lib.find("walker.pedestrian.0001"), carla.Transform(ploc, ptf.rotation))
                if pa is not None:
                    spawned_actors.append(pa)
                    scenario_actors.append((pa, "pedestrian", van))

    world.tick()
    is_taudrive = agent_name not in ("C0_BasicAgent", "C1_BehaviorAgent")
    if is_taudrive:
        bridge.call({"op": "reset", "episode_id": run_id})

    route_xy = _route_waypoints(wmap, spawn_tf.location, dest_loc, sampling_res=2.0)
    assert is_taudrive and v2_inputs and rgb_config and steps==620 and target_kmh in (30,40,50)
    agent=None
    dt = 0.05
    start_loc = veh.get_location()
    init_goal_dist = max(1.0, start_loc.distance(dest_loc))
    prev_v, prev_a = 0.0, 0.0
    speeds, accels, lat_accels, jerks, lat_errors = [], [], [], [], []
    solve_ms_list, total_ms_list = [], []
    m14_ok_count, m22_primary_count, m22_alt_count, m15_ok_count = 0, 0, 0, 0
    m22_wrong_accept = 0
    m06_counts = {}
    m13_sources = {}
    min_clearance = 999.0
    g17_trace = []
    decision_rows = []
    traveled_arc = 0.0
    prev_loc = start_loc

    rgb=None
    if rgb_config:
        from scripts.v2.visual import RGB
        from taudrive.v2.observer import Observer
        observer=Observer(.24)
        rgb=RGB(world,veh,spawned_actors,*rgb_config)
    shadow=None
    ped_start=330 if scenario=="late_cross" else 25
    start_ns=time.monotonic_ns()
    for step in range(steps):
        # Animate scenario actors
        if extra_setup == "lead_brake" and scenario_actors:
            lv = scenario_actors[0][0]
            if step < 45 or (scenario == "lead_resume" and step >= 340):
                lv.apply_control(carla.VehicleControl(throttle=0.45, brake=0.0))
            else:
                lv.apply_control(carla.VehicleControl(throttle=0.0, brake=1.0))
        elif extra_setup == "cut_in" and scenario_actors:
            cv = scenario_actors[0][0]
            if step < 25:
                cv.apply_control(carla.VehicleControl(throttle=0.40, steer=0.0))
            elif step < 55:
                cv.apply_control(carla.VehicleControl(throttle=0.35, steer=-0.22))
            elif step < 80:
                cv.apply_control(carla.VehicleControl(throttle=0.30, steer=0.18))
            else:
                cv.apply_control(carla.VehicleControl(throttle=0.25, steer=0.0))
        elif extra_setup in ("visible_ped", "occluded_ped"):
            for act, kind, _ in scenario_actors:
                if kind == "pedestrian" and step >= ped_start:
                    rv = spawn_tf.get_right_vector()
                    act.apply_control(carla.WalkerControl(direction=carla.Vector3D(x=-rv.x, y=-rv.y, z=0.0), speed=1.35))

        capture_wall_ns = time.monotonic_ns()
        observation_frame = world.get_snapshot().frame
        tf = veh.get_transform()
        vel = veh.get_velocity()
        acc = veh.get_acceleration()
        ang = veh.get_angular_velocity()
        spd = math.hypot(vel.x, vel.y)
        yaw_rad = math.radians(tf.rotation.yaw)
        long_a = acc.x * math.cos(yaw_rad) + acc.y * math.sin(yaw_rad)
        lat_a = -acc.x * math.sin(yaw_rad) + acc.y * math.cos(yaw_rad)

        cte = min((math.hypot(tf.location.x - rx, tf.location.y - ry) for rx, ry in route_xy), default=0.0)
        lat_errors.append(cte)

        actors_payload = []
        for idx_a, (act, kind, van_ref) in enumerate(scenario_actors):
            atf = act.get_transform()
            avel = act.get_velocity()
            d = tf.location.distance(atf.location)
            if kind in ("vehicle", "pedestrian"):
                min_clearance = min(min_clearance, max(0.0, d - 2.3))
            actors_payload.append({
                "id": f"{kind}_{idx_a}",
                "kind": kind,
                "x": atf.location.x,
                "y": atf.location.y,
                "vx": avel.x,
                "vy": avel.y,
                "yaw":math.radians(atf.rotation.yaw), "extent":[act.bounding_box.extent.x,act.bounding_box.extent.y],
                "age_ms": 20.0,
            })

        signals_payload = []
        if extra_setup == "irrelevant_light":
            signals_payload = [
                {"roi": "ego_tl", "color": "green", "lane_id": "lane_ego", "relevant": True},
                {"roi": "neighbor_tl", "color": "red" if (step // 30) % 2 == 1 else "green", "lane_id": "lane_left", "relevant": False},
            ]

        step_faults = {}
        if faults_schedule and (faults_schedule.get("start_step", 0) <= step < faults_schedule.get("end_step", steps)):
            step_faults = dict(faults_schedule.get("faults", {}))

        t_step0 = time.perf_counter()
        if is_taudrive:
            wps = _lookahead_waypoints(route_xy, tf.location.x, tf.location.y, target_speed=target_kmh/3.6)
            req = {
                "op": "decide",
                "mode": agent_name,
                "sim_ns": (step + 1) * 50_000_000,
                "deadline_ms": 50.0, "observation_ns": capture_wall_ns,
                "ego": {
                    "x": tf.location.x, "y": tf.location.y, "yaw_rad": yaw_rad,
                    "speed_mps": spd, "yaw_rate_rps": math.radians(ang.z), "accel_mps2": long_a,
                },
                "waypoints": wps,
                "actors": [],
                "signals": signals_payload,
                "faults": step_faults,
            }
            if v2_inputs:
                req['ego']['vy_mps'] = vel.x * math.sin(yaw_rad) - vel.y * math.cos(yaw_rad)
                req['ego']['steer_rad'] = -math.radians((veh.get_wheel_steer_angle(carla.VehicleWheelLocation.FL_Wheel)+veh.get_wheel_steer_angle(carla.VehicleWheelLocation.FR_Wheel))/2)
                if veh.is_at_traffic_light():
                    signals_payload.append(dict(roi='ego_tl', color=str(veh.get_traffic_light_state()).lower(),
                                                lane_id='lane_ego', relevant=True))
            if rgb:
                visual=rgb.step(observation_frame,spd,capture_wall_ns)
                req['visual_source'],req['actors']=rgb.evidence(observation_frame,tf,spd,visual)
                visual['injected']=req['actors']
                if not visual['fresh']:
                    for wp in wps:
                        wp[2]=0.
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
            if resp["m22_source"] in ("primary_acados","primary_v2"):
                m22_primary_count += 1
                if step_faults.get("solver_delay_ms", 0.0) > 50.0 or step_faults.get("wrong_generation"):
                    m22_wrong_accept += 1
            elif resp["m22_source"] == "m22_alternative":
                m22_alt_count += 1
            if resp.get("m15_accepted"):
                m15_ok_count += 1
            st_m06 = resp.get("m06_status", "N/A")
            m06_counts[st_m06] = m06_counts.get(st_m06, 0) + 1
            st_m13 = resp.get("m13_source", "N/A")
            m13_sources[st_m13] = m13_sources.get(st_m13, 0) + 1

        command_wall_ns = time.monotonic_ns()
        origin = dispatch_origin(resp, capture_wall_ns, command_wall_ns) if is_taudrive else "native"
        if origin not in ("native", "m15"):
            ctrl = carla.VehicleControl(throttle=0.0, steer=0.0, brake=max(0.5, ctrl.brake))
        veh.apply_control(ctrl)
        actuate_ns = time.monotonic_ns()
        carla_frame = world.tick()

        if rgb:
            visual['observer']=observer.update(spd,-math.radians(ang.z),req['ego']['steer_rad'],-ctrl.steer)
        shadow_data = shadow.submit(observation_frame,capture_wall_ns,tf,yaw_rad,vel,acc,wps) if shadow else None
        decision_rows.append({
            "yaw":yaw_rad,"pitch":tf.rotation.pitch,"signals":signals_payload,"m13_source":resp.get("m13_source"),
            "target_kmh":target_kmh,"m05_class":resp.get('m05_class'),"m10_feasible":resp.get('m10_feasible'),
            "m12_feasible":resp.get("m12_feasible"),"m13_failure":resp.get("m13_failure"),
            "m15_reason":resp.get("m15_reason"),"timings":resp["timings_ms"],"yaw_rate":math.radians(ang.z),
            **({"rgb":visual,"cycle_ms":(time.monotonic_ns()-capture_wall_ns)/1e6} if rgb else {}),
            **({"cameras":shadow_data,"cycle_ms":(time.monotonic_ns()-capture_wall_ns)/1e6} if shadow else {}),
            **({"pose_xy":[tf.location.x,tf.location.y],"cte_sample":cte,"gear":veh.get_control().gear} if v2_inputs else {}),
            "run_id": run_id, "frame": step, "capture_ns": capture_wall_ns,
            "command_ns": command_wall_ns, "actuate_ns": actuate_ns,
            "world_frame": carla_frame, "observation_frame": observation_frame, "command_origin": origin,
            "brake_reason": resp.get("brake_reason") if origin == "m15" else origin,
            "authority_ns": resp.get("authority_ns"), "authority_reason": resp.get("authority_reason"),
            "write_ns": resp.get("write_ns"), "wall_ms": (actuate_ns - capture_wall_ns) / 1e6,
            "speed_mps": spd, "ax_mps2": long_a, "ay_mps2": lat_a,
            "jerk_mps3": (long_a - prev_a) / dt if step else None,
            "clock": "host_monotonic", "sim_ns": (step + 1) * 50_000_000,
            "throttle": ctrl.throttle, "brake": ctrl.brake, "steer": ctrl.steer,
            **({key: resp.get(key) for key in ['m06_status', 'm13_accepted', 'm14_raw_status', 'm14_reason', 'm22_source', 'm15_accepted', 'target_speed_mps']} if is_taudrive else {}),
            **({"v2":resp.get("v2"),"vy":req["ego"]["vy_mps"],"angle":req["ego"]["steer_rad"],
                "actors":actors_payload,"m14_ms":resp["timings_ms"]["m14_acados"]} if v2_inputs and is_taudrive else {}),
            **({"wheel_friction": friction} if v2_inputs and low_grip else {}),
            "trace_available": 1 if is_taudrive else 0,
            "evidence_linked": None,
            "replay_ok": None,
        })

        new_loc = veh.get_location()
        traveled_arc += prev_loc.distance(new_loc)
        prev_loc = new_loc
        v_now = math.hypot(veh.get_velocity().x, veh.get_velocity().y)
        # Use IMU/body longitudinal acceleration derivative (not raw double-diff speed which amplifies PhysX jitter 400x)
        j_fd = (long_a - prev_a) / dt
        speeds.append(v_now)
        accels.append(long_a)
        lat_accels.append(lat_a)
        if step > 0:
            jerks.append(j_fd)
        prev_v = v_now
        prev_a = long_a

        if new_loc.distance(dest_loc) < 5.0:
            break

    wall_s=(time.monotonic_ns()-start_ns)/1e9
    trace_sum = bridge.call({"op": "trace_summary"}) if is_taudrive else {"m17_ok": False, "m17_event_count": 0}
    m17_verified = int(bool(trace_sum.get("m17_ok", False)))
    for drow in decision_rows:
        drow["trace_available"] = m17_verified if is_taudrive else 0
        # Integrity is not a replay or a causal linkage measurement.

    rig_counts=[len(q) for q in rgb.q]
    radar_count=len(rgb.radar)
    if rgb:rgb.close()
    # Cleanup
    for a in reversed(spawned_actors):
        try:
            a.destroy()
        except Exception as exc:
            _LOG.debug("Actor destroy error during episode cleanup: %s", exc)
    world.tick()

    final_dist = prev_loc.distance(dest_loc)
    progress = max(0.0, min(100.0, 100.0 * (init_goal_dist - final_dist) / init_goal_dist))
    n_col = len(set(e["frame"] for e in collisions))
    n_li = len(lane_invasions)
    # Standard CARLA driving score penalty model
    infraction_penalty = (0.5 ** n_col) * (0.985 ** min(n_li, 15))
    driving_score = round(progress * infraction_penalty, 2)
    lat_rmse = math.sqrt(sum(e * e for e in lat_errors) / max(1, len(lat_errors)))
    max_lat_a = max((abs(x) for x in lat_accels), default=0.0)
    import numpy as np
    p95_jerk = float(np.percentile(np.abs(jerks),95)) if jerks else 0.0
    solve_sorted = sorted(solve_ms_list)
    tot_sorted = sorted(total_ms_list)

    def _pct(arr, p):
        if not arr:
            return None
        idx = int(min(len(arr) - 1, max(0, round((len(arr) - 1) * p))))
        return round(arr[idx], 3)

    clr_val = round(min_clearance, 3) if min_clearance < 900 else None
    safe_stop, route_completed, driving_success, primary_failure = classify_carla_outcome(
        scenario=scenario,
        progress_pct=progress,
        distance_m=traveled_arc,
        n_col=n_col,
        n_li=n_li,
        min_clearance=clr_val,
    )

    ep = {
        "run_id": run_id,
        "town": town,
        "route_id": route_id,
        "scenario": scenario,
        "weather": weather_name,
        "agent": agent_name,
        "status": "completed",
        "steps_executed": len(speeds),
        "sim_duration_s": round(len(speeds) * dt, 2),
        "distance_m": round(traveled_arc, 2),
        "route_completion_pct": round(progress, 2),
        "driving_score": driving_score,
        "collision_free": safe_stop,
        "safe_stop": int(bool(safe_stop) and bool(speeds) and speeds[-1] <= 0.1 and (clr_val is None or clr_val >= 0.35)),
        "route_completed": route_completed,
        **({"goal_within_5m":final_dist<5., "remaining_m":final_dist} if v2_inputs else {}),
        "success": driving_success,
        "primary_failure": primary_failure,
        "collisions": n_col,
        "collision_actor_types": sorted({e["type_id"] for e in collisions}),
        "lane_invasions": n_li,
        **({"lane_frames":lane_invasions,"target_kmh":target_kmh,"wall_s":wall_s,"rig_counts":rig_counts,"radar_count":radar_count,"route":route_xy,"end":[dest_loc.x,dest_loc.y],"scenario_kinds":[k for _,k,_ in scenario_actors]} if v2_inputs else {}),
        "mean_speed_mps": round(sum(speeds) / max(1, len(speeds)), 3),
        "lat_rmse_m": round(lat_rmse, 4),
        "max_lat_accel_mps2": round(max_lat_a, 3),
        "p95_jerk_mps3": round(p95_jerk, 3),
        "rms_jerk_mps3": round(float(np.sqrt(np.mean(np.square(jerks)))),3) if jerks else None,
        "collision_events": list(collisions),
        "jerk_samples_mps3": jerks,
        "server_samples_ms": total_ms_list,
        "min_clearance_m": clr_val,
        "m14_ok_rate": round(m14_ok_count / max(1, len(solve_ms_list)), 4) if solve_ms_list else None,
        "m22_primary_rate": round(m22_primary_count / max(1, len(solve_ms_list)), 4) if solve_ms_list else None,
        "m22_alt_count": m22_alt_count,
        "m22_wrong_accept": m22_wrong_accept,
        "m15_ok_rate": round(m15_ok_count / max(1, len(solve_ms_list)), 4) if solve_ms_list else None,
        "m06_counts": m06_counts,
        "m13_sources": m13_sources,
        "m17_ok": bool(trace_sum.get("m17_ok", False)),
        "m17_event_count": int(trace_sum.get("m17_event_count", 0)),
        "solve_p50_ms": _pct(solve_sorted, 0.50),
        "solve_p95_ms": _pct(solve_sorted, 0.95),
        "total_p50_ms": _pct(tot_sorted, 0.50),
        "total_p95_ms": _pct(tot_sorted, 0.95),
        "g17_trace": g17_trace if g17_trace else None,
    }
    print(
        f"[{town:12s}|{route_id}|{scenario:20s}|{weather_name:9s}|{agent_name:18s}] "
        f"steps={ep['steps_executed']:3d} dist={ep['distance_m']:6.1f}m comp={ep['route_completion_pct']:5.1f}% "
        f"DS={ep['driving_score']:5.1f} col={n_col} clr={ep['min_clearance_m']} "
        f"m17={ep['m17_ok']} tot_p50={ep['total_p50_ms']}ms",
        flush=True,
    )
    return ep, decision_rows


def collision_record(ev):
    impulse = ev.normal_impulse
    return dict(frame=ev.frame, actor_id=ev.other_actor.id, type_id=ev.other_actor.type_id,
                impulse=[impulse.x, impulse.y, impulse.z])


def dispatch_origin(resp, capture, now):
    if resp.get("m15_accepted") is not True:
        return "emergency_brake"
    issued, written = resp.get("authority_ns"), resp.get("write_ns")
    if (resp.get("observation_ns") != capture or type(issued) is not int or type(written) is not int
            or not capture <= issued <= written <= now):
        return "clock_mismatch"
    if not resp.get("m22_token") or resp.get("m13_accepted") is not True:
        return "invalid_authority"
    return "m15" if now - capture <= 50_000_000 else "expired_in_transit"


