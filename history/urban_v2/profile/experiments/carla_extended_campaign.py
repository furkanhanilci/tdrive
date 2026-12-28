"""Extended Long-Horizon Multi-Route CARLA 0.9.15 Closed-Loop Campaign (Full M00-M23).

Connects to CARLA 0.9.15 (port 2000) and the upgraded FULL M00-M23 TAUDRIVE server (port 9105)
running genuine M00..M23 + real NAVSIM-trained M05 AutoE2E + real NAVSIM-trained M11 CVaR-PPO
+ compiled acados SQP-RTI dynamic bicycle NMPC + M22 Guardian + M15 Single-Owner Writer + M17 Trace.

Run mode: invoked per-town by run_carla_extended.sh (1 fresh CARLA server process per town
to avoid CARLA 0.9.15 Vulkan multi-load_world segfault) with `--town <TOWN_NAME>` and `--suite <suite>`.
Appends all episodes cleanly to outputs/v1_1_optimized/carla_extended_eval.json and exports exact
TAUDRIVE_Entegrasyon/06_Deney_Tasarimi schemas (episodes.csv, events.csv, E18_runs.csv, E18_decisions.csv).
"""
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
TDRIVE_ROOT = Path(__file__).resolve().parents[1]
OUT_JSON = TDRIVE_ROOT / "outputs" / "v1_1_optimized" / "carla_extended_eval.json"
OUT_CSV_DIR = TDRIVE_ROOT / "outputs" / "v1_1_optimized" / "carla_tables"
G17_DIR = TDRIVE_ROOT / "outputs" / "v1_1_optimized" / "carla_g17_frames"
OUT_CSV_DIR.mkdir(parents=True, exist_ok=True)
G17_DIR.mkdir(parents=True, exist_ok=True)


class TaudriveBridgeClient:
    def __init__(self, host: str = "127.0.0.1", port: int = 9105) -> None:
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


def _lookahead_waypoints(route_xy, ego_x: float, ego_y: float, target_speed: float = 8.5, n_pts: int = 16):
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


def _select_clean_routes(world, n_routes: int = 3) -> list[tuple[int, object, object]]:
    """Find n_routes verified drivable (spawn_tf, dest_loc) pairs with >= 70 m road route & flat clearance."""
    import carla
    wmap = world.get_map()
    spawns = wmap.get_spawn_points()
    bp_lib = world.get_blueprint_library()
    veh_bp = bp_lib.find("vehicle.lincoln.mkz_2020")

    chosen = []
    # Try deterministic spread of spawn indices (skipping known bad curb spawn 0 on Town07)
    step = max(1, len(spawns) // max(24, n_routes * 8))
    candidates = [i for i in range(1, len(spawns), step)] + [0]
    for s_idx in candidates:
        if len(chosen) >= n_routes:
            break
        stf = spawns[s_idx]
        # Require flat road (not an uphill/downhill highway ramp) and non-junction start
        if abs(stf.rotation.pitch) > 2.0 or abs(stf.rotation.roll) > 2.0:
            continue
        wp = wmap.get_waypoint(stf.location)
        if wp is None or wp.is_junction:
            continue
        cur = wp
        ok_chain = True
        for _ in range(16):
            nxts = cur.next(6.0)
            if not nxts:
                ok_chain = False
                break
            cur = nxts[0]
        if not ok_chain:
            continue
        dest_loc = cur.transform.location
        if stf.location.distance(dest_loc) < 55.0:
            continue
        # 35-tick (1.75s) flat motion check to guarantee zero spawn-stuck/curb/ramp artifact!
        test_v = world.try_spawn_actor(veh_bp, stf)
        if test_v is None:
            continue
        moved = 0.0
        try:
            world.tick()
            p0 = test_v.get_location()
            for _ in range(35):
                test_v.apply_control(carla.VehicleControl(throttle=0.75, steer=0.0, brake=0.0))
                world.tick()
            moved = p0.distance(test_v.get_location())
        finally:
            test_v.destroy()
            world.tick()
        if moved >= 1.5:
            chosen.append((s_idx, stf, dest_loc))
    return chosen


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
    steps: int = 280,
    extra_setup: str | None = None,
    setup_param: float = 22.0,
    faults_schedule: dict | None = None,
    capture_g17: bool = False,
    low_grip: bool = False,
    v2_inputs: bool = False,
    shadow_dir=None,
    launch_first=False,
    rgb_config=None,
) -> tuple[dict, list[dict]]:
    import carla
    from agents.navigation.basic_agent import BasicAgent
    from agents.navigation.behavior_agent import BehaviorAgent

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

    latest_cam = [None]
    if capture_g17:
        cam_bp = bp_lib.find("sensor.camera.rgb")
        cam_bp.set_attribute("image_size_x", "640")
        cam_bp.set_attribute("image_size_y", "360")
        cam_bp.set_attribute("fov", "90")
        cam_sensor = world.spawn_actor(cam_bp, carla.Transform(carla.Location(x=1.6, z=1.55)), attach_to=veh)
        spawned_actors.append(cam_sensor)
        cam_sensor.listen(lambda img: latest_cam.__setitem__(0, img))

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
    agent = None
    if agent_name == "C0_BasicAgent":
        agent = BasicAgent(veh, target_speed=30)
        agent.set_destination(dest_loc)
    elif agent_name == "C1_BehaviorAgent":
        agent = BehaviorAgent(veh, behavior="normal")
        agent.set_destination(dest_loc)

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
    if shadow_dir is not None and v2_inputs and is_taudrive:
        from scripts.v2.shadow import Shadow
        shadow=Shadow(world,veh,spawned_actors,shadow_dir)
    stimuli=None
    if scenario in ('acc_sample','pie_short','pie_median','pie_long'):
        stimuli=json.loads(Path('outputs/v2/traffic/stimuli.json').read_text())
    ped_start=330 if scenario=="late_cross" else 25
    if scenario in ('pie_short','pie_median','pie_long'):
        q=('pie_short','pie_median','pie_long').index(scenario)
        ped_start+=round(stimuli['pie']['delay_frames'][q]*20/30)
    for step in range(steps):
        # Animate scenario actors
        if extra_setup == "lead_brake" and scenario_actors:
            lv = scenario_actors[0][0]
            if scenario=='acc_sample':
                # Only the non-ego stimulus receives the reference speed.
                trace=stimuli['acc']['lead']
                target=trace[min(step//2,len(trace)-1)]
                lv.set_target_velocity(lv.get_transform().get_forward_vector()*float(target))
            elif step < 45 or (scenario == "lead_resume" and step >= 340):
                lv.apply_control(carla.VehicleControl(throttle=0.45, brake=0.0))
            else:
                lv.apply_control(carla.VehicleControl(throttle=0.0, brake=1.0))
        elif extra_setup == "cut_in" and scenario_actors:
            cv = scenario_actors[0][0]
            if scenario=="merge":
                # Non-ego scripted stimulus on the straight development route.
                # Translate 3.2 m into our lane over 4 seconds, then stop.
                u=max(0.,min(1.,(step-70)/80))
                tangent=spawn_tf.get_forward_vector()
                normal=spawn_tf.get_right_vector()
                offset=cv.get_location()-spawn_tf.location
                cross=normal.x*offset.x+normal.y*offset.y
                desired=3.2*(1.-u*u*(3.-2.*u))
                correction=max(-2.5,min(2.5,3.*(cross-desired)))
                cv.set_target_velocity(tangent*(.75 if step<155 else 0.)-normal*correction)
            elif step < 25:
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
            visible = True
            if kind == "pedestrian" and van_ref is not None:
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
        if agent is not None:
            if agent.done():
                break
            ctrl = agent.run_step()
            step_ms = (time.perf_counter() - t_step0) * 1000.0
            total_ms_list.append(step_ms)
            resp = {"m06_status": "N/A", "m22_source": "carla_native", "m13_source": "carla_native", "m15_accepted": True}
        else:
            wps = _lookahead_waypoints(route_xy, tf.location.x, tf.location.y, target_speed=8.5)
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
                "actors": actors_payload,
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
                if scenario=="camera_gap" and 100<=step<112:
                    visual.update(fresh=False,cap=0.,injected_dropout=True)
                if rgb.mode=='tracks':
                    req['visual_source'],req['actors']=rgb.evidence(observation_frame,tf,spd,visual)
                    visual['injected']=req['actors']
                if not rgb.mode.startswith('observe'):
                    for wp in wps:
                        wp[2]=min(wp[2],visual['cap'])
                if rgb.mode.startswith('only'):
                    req['actors']=[]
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
        if launch_first and v2_inputs and is_taudrive and (step==0 or first_active):
            first_active = spd < 2.
            if first_active:
                ctrl.manual_gear_shift = True
                ctrl.gear = 1
        veh.apply_control(ctrl)
        actuate_ns = time.monotonic_ns()
        carla_frame = world.tick()

        if rgb:
            visual['observer']=observer.update(spd,-math.radians(ang.z),req['ego']['steer_rad'],-ctrl.steer)
        shadow_data = shadow.submit(observation_frame,capture_wall_ns,tf,yaw_rad,vel,acc,wps) if shadow else None
        decision_rows.append({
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

        if capture_g17 and step in (20, 42, 65, 95) and latest_cam[0] is not None:
            img_path = G17_DIR / f"{agent_name}_step{step:03d}.png"
            latest_cam[0].save_to_disk(str(img_path))
            g17_trace.append({
                "step": step, "t_s": round(step * dt, 2), "image": str(img_path),
                "ego_x": round(tf.location.x, 3), "ego_y": round(tf.location.y, 3),
                "ego_yaw_rad": round(yaw_rad, 4), "ego_speed_mps": round(spd, 3),
                "m06_status": resp.get("m06_status"), "m13_source": resp.get("m13_source"),
                "m22_source": resp.get("m22_source"), "m05_class": resp.get("m05_class"),
                "throttle": round(ctrl.throttle, 3), "brake": round(ctrl.brake, 3),
                "actors": actors_payload,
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

    trace_sum = bridge.call({"op": "trace_summary"}) if is_taudrive else {"m17_ok": False, "m17_event_count": 0}
    m17_verified = int(bool(trace_sum.get("m17_ok", False)))
    for drow in decision_rows:
        drow["trace_available"] = m17_verified if is_taudrive else 0
        # Integrity is not a replay or a causal linkage measurement.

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
        **({"lane_frames":lane_invasions,"first_gear_launch":launch_first} if v2_inputs else {}),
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


def export_standard_csvs(episodes: list[dict], decisions: list[dict]) -> None:
    # 1. episodes.csv (06_Deney_Tasarimi schema + disambiguated safe_stop & route_completed)
    ep_fields = [
        "run_id", "platform", "protocol", "split", "log_id", "route_id", "scenario_id",
        "model", "profile", "train_seed", "traffic_seed", "triggered", "status",
        "distance_m", "safe_stop", "route_completed", "success", "score", "cost", "reason",
    ]
    with (OUT_CSV_DIR / "episodes.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=ep_fields)
        w.writeheader()
        for e in episodes:
            if e.get("status") not in ("completed", "ok"):
                continue
            dist_m = float(e.get("distance_m", e.get("traveled_m", 0.0)))
            comp_pct = float(e.get("route_completion_pct", 0.0))
            n_col = int(e.get("collisions", 0))
            n_li = int(e.get("lane_invasions", 0))
            s_stop, r_comp, d_succ, p_fail = classify_carla_outcome(
                scenario=str(e["scenario"]),
                progress_pct=comp_pct,
                distance_m=dist_m,
                n_col=n_col,
                n_li=n_li,
                min_clearance=e.get("min_clearance_m"),
            )
            split = "unseen_town" if e["town"] in ("Town06", "Town07") else "urban_eval"
            w.writerow({
                "run_id": e["run_id"], "platform": "CARLA_0.9.15", "protocol": "closed_loop_20Hz",
                "split": split, "log_id": e["town"], "route_id": e["route_id"],
                "scenario_id": e["scenario"], "model": e["agent"], "profile": "P2_full_M00_M23",
                "train_seed": int(e.get("train_seed", 0)), "traffic_seed": int(e.get("traffic_seed", 0)),
                "triggered": 1, "status": "completed",
                "distance_m": round(dist_m, 2),
                "safe_stop": e.get("safe_stop") if "collision_free" in e else None,
                "route_completed": r_comp,
                "success": d_succ,
                "score": e["driving_score"],
                "cost": round(n_col * 10.0 + n_li * 0.25, 3),
                "reason": "ok" if d_succ == 1 else p_fail,
            })

    # 2. E18_runs.csv (06_Deney_Tasarimi schema + disambiguated safe_stop & route_completed)
    e18_fields = [
        "run_id", "method", "protocol", "map", "route_id", "scenario_id", "weather",
        "traffic_seed", "train_seed", "triggered", "status", "distance_m", "collisions",
        "completion_pct", "driving_score", "safe_stop", "route_completed", "success", "primary_failure", "trace_uri",
    ]
    with (OUT_CSV_DIR / "E18_runs.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=e18_fields)
        w.writeheader()
        for e in episodes:
            if e.get("status") not in ("completed", "ok"):
                continue
            dist_m = float(e.get("distance_m", e.get("traveled_m", 0.0)))
            comp_pct = float(e.get("route_completion_pct", 0.0))
            n_col = int(e.get("collisions", 0))
            n_li = int(e.get("lane_invasions", 0))
            s_stop, r_comp, d_succ, p_fail = classify_carla_outcome(
                scenario=str(e["scenario"]),
                progress_pct=comp_pct,
                distance_m=dist_m,
                n_col=n_col,
                n_li=n_li,
                min_clearance=e.get("min_clearance_m"),
            )
            w.writerow({
                "run_id": e["run_id"], "method": e["agent"], "protocol": "CARLA_0.9.15_Full_M00_M23",
                "map": e["town"], "route_id": e["route_id"], "scenario_id": e["scenario"],
                "weather": e["weather"], "traffic_seed": int(e.get("traffic_seed", 0)),
                "train_seed": int(e.get("train_seed", 0)), "triggered": 1,
                "status": "completed", "distance_m": round(dist_m, 2), "collisions": n_col,
                "completion_pct": comp_pct, "driving_score": e["driving_score"],
                "safe_stop": e.get("safe_stop") if "collision_free" in e else None, "route_completed": r_comp, "success": d_succ,
                "primary_failure": p_fail,
                "trace_uri": f"m17://{e['run_id']}" if e.get("m17_ok") else "",
            })

    # 3. E18_decisions.csv
    dec_fields = ["run_id", "frame", "capture_ns", "command_ns", "speed_mps", "ax_mps2", "ay_mps2", "trace_available", "evidence_linked", "replay_ok"]
    dec_fields += ['m06_status', 'm13_accepted', 'm14_raw_status', 'm14_reason', 'm22_source', 'm15_accepted', 'target_speed_mps', 'clock', 'sim_ns', 'throttle', 'brake', 'steer']
    dec_fields += ["actuate_ns", "authority_ns", "write_ns", "authority_reason", "world_frame",
                   "command_origin", "brake_reason", "wall_ms", "jerk_mps3", "observation_frame"]
    with (OUT_CSV_DIR / "E18_decisions.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=dec_fields)
        w.writeheader()
        w.writerows(decisions)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--town", required=True)
    ap.add_argument("--routes", type=int, default=3)
    ap.add_argument("--steps", type=int, default=280)
    ap.add_argument("--include-specials", action="store_true")
    ap.add_argument("--reset-output", action="store_true")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    random.seed(args.seed)
    import numpy as _np
    _np.random.seed(args.seed)

    import carla

    client = carla.Client("127.0.0.1", 2000)
    client.set_timeout(120.0)
    print(f"=== Loading {args.town} (seed={args.seed}) ===", flush=True)
    world = client.load_world(args.town)
    orig_settings = world.get_settings()
    settings = world.get_settings()
    settings.synchronous_mode = True
    settings.fixed_delta_seconds = 0.05
    world.apply_settings(settings)
    try:
        tm = client.get_trafficmanager()
        tm.set_synchronous_mode(True)
        tm.set_random_device_seed(args.seed)
    except Exception as exc:
        _LOG.warning("TrafficManager seed setup warning: %s", exc)
    world.tick()

    bridge = TaudriveBridgeClient("127.0.0.1", 9105)
    ping = bridge.call({"op": "ping"})
    print(f"Bridge ping: {ping}", flush=True)

    # Load existing results if appending across towns
    if OUT_JSON.exists() and not args.reset_output:
        saved = json.loads(OUT_JSON.read_text(encoding="utf-8"))
        all_eps = saved.get("episodes", [])
        all_decs = saved.get("decisions", [])
    else:
        all_eps, all_decs = [], []

    agents = ["C0_BasicAgent", "C1_BehaviorAgent", "C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"]
    clean_routes = _select_clean_routes(world, n_routes=args.routes)
    print(f"Selected {len(clean_routes)} verified motion-clean routes in {args.town}: {[r[0] for r in clean_routes]}", flush=True)

    # 1. Matched Multi-Route Long-Horizon Urban Benchmark (Clear)
    for r_i, (s_idx, stf, dloc) in enumerate(clean_routes):
        rid = f"{args.town}_R{r_i}_sp{s_idx}"
        scen = "C24_UnseenTown" if args.town in ("Town06", "Town07") else "C01_UrbanRoute"
        for ag in agents:
            run_id = f"{rid}_{scen}_Clear_{ag}"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town=args.town, route_id=rid,
                scenario=scen, weather_name="Clear", agent_name=ag,
                spawn_tf=stf, dest_loc=dloc, steps=args.steps,
            )
            all_eps.append(ep)
            all_decs.extend(decs)

    # 2. Special Critical, Robustness, Weather, Low-Grip & Live M22 Fault-Injection Scenarios on Town04
    if args.include_specials and clean_routes:
        s0_idx, stf0, dloc0 = clean_routes[0]
        rid0 = f"{args.town}_R0_sp{s0_idx}"

        # Weather robustness across 2 routes (HeavyRain, Fog, Night)
        for r_w in range(min(2, len(clean_routes))):
            sw_idx, stfw, dlocw = clean_routes[r_w]
            ridw = f"{args.town}_R{r_w}_sp{sw_idx}"
            for w_name in ("HeavyRain", "Fog", "Night"):
                for ag in agents:
                    run_id = f"{ridw}_C18_Weather_{w_name}_{ag}"
                    ep, decs = run_episode(
                        world, bridge, run_id=run_id, town=args.town, route_id=ridw,
                        scenario="C18_Weather", weather_name=w_name, agent_name=ag,
                        spawn_tf=stfw, dest_loc=dlocw, steps=220,
                    )
                    all_eps.append(ep)
                    all_decs.extend(decs)

        # C04 Lead Brake at two gaps (15m and 25m)
        for gap_m in (15.0, 25.0):
            for ag in agents:
                run_id = f"{rid0}_C04_LeadBrake_{int(gap_m)}m_{ag}"
                ep, decs = run_episode(
                    world, bridge, run_id=run_id, town=args.town, route_id=rid0,
                    scenario=f"C04_LeadBrake_{int(gap_m)}m", weather_name="Clear", agent_name=ag,
                    spawn_tf=stf0, dest_loc=dloc0, steps=180, extra_setup="lead_brake", setup_param=gap_m,
                )
                all_eps.append(ep)
                all_decs.extend(decs)

        # C05 Sudden Cut-In
        for ag in agents:
            run_id = f"{rid0}_C05_SuddenCutIn_{ag}"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town=args.town, route_id=rid0,
                scenario="C05_SuddenCutIn", weather_name="Clear", agent_name=ag,
                spawn_tf=stf0, dest_loc=dloc0, steps=180, extra_setup="cut_in",
            )
            all_eps.append(ep)
            all_decs.extend(decs)

        # C07 Visible Pedestrian & C08 Occluded Pedestrian (real front RGB PNGs saved for G17!)
        for ag in agents:
            run_id = f"{rid0}_C07_VisiblePed_{ag}"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town=args.town, route_id=rid0,
                scenario="C07_VisiblePed", weather_name="Clear", agent_name=ag,
                spawn_tf=stf0, dest_loc=dloc0, steps=160, extra_setup="visible_ped",
            )
            all_eps.append(ep)
            all_decs.extend(decs)

            run_id = f"{rid0}_C08_OccludedPed_{ag}"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town=args.town, route_id=rid0,
                scenario="C08_OccludedPed", weather_name="Clear", agent_name=ag,
                spawn_tf=stf0, dest_loc=dloc0, steps=160, extra_setup="occluded_ped",
                capture_g17=(ag == "C8_tauDRIVE_Full"),
            )
            all_eps.append(ep)
            all_decs.extend(decs)

        # C10 Irrelevant Neighbor Traffic Light (C3 vs C6 vs C8)
        for ag in ("C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full"):
            run_id = f"{rid0}_C10_IrrelevantLight_{ag}"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town=args.town, route_id=rid0,
                scenario="C10_IrrelevantLight", weather_name="Clear", agent_name=ag,
                spawn_tf=stf0, dest_loc=dloc0, steps=160, extra_setup="irrelevant_light",
            )
            all_eps.append(ep)
            all_decs.extend(decs)

        # C19 Low Grip (reduced tire friction)
        for ag in ("C3_Classical_NMPC", "C8_tauDRIVE_Full"):
            run_id = f"{rid0}_C19_LowGrip_{ag}"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town=args.town, route_id=rid0,
                scenario="C19_LowGrip", weather_name="HeavyRain", agent_name=ag,
                spawn_tf=stf0, dest_loc=dloc0, steps=200, low_grip=True,
            )
            all_eps.append(ep)
            all_decs.extend(decs)

        # Live Fault Injections on Full M00-M23 C8_tauDRIVE_Full (C17, C21, C22, C23)
        fault_cases = [
            ("C17_CameraDropout", {"start_step": 40, "end_step": 70, "faults": {"drop_cameras": ["front_left"]}}),
            ("C21_LateSolve_30ms", {"start_step": 30, "end_step": 90, "faults": {"solver_delay_ms": 30.0}}),
            ("C21_LateSolve_60ms", {"start_step": 30, "end_step": 90, "faults": {"solver_delay_ms": 60.0}}),
            ("C21_LateSolve_100ms", {"start_step": 30, "end_step": 90, "faults": {"solver_delay_ms": 100.0}}),
            ("C22_WrongGen", {"start_step": 30, "end_step": 70, "faults": {"wrong_generation": True}}),
            ("C23_DropFlow", {"start_step": 30, "end_step": 90, "faults": {"drop_flow": True}}),
            ("C23_DropDiffusion", {"start_step": 30, "end_step": 90, "faults": {"drop_diffusion": True}}),
        ]
        for f_name, f_sched in fault_cases:
            run_id = f"{rid0}_{f_name}_C8_tauDRIVE_Full"
            ep, decs = run_episode(
                world, bridge, run_id=run_id, town=args.town, route_id=rid0,
                scenario=f_name, weather_name="Clear", agent_name="C8_tauDRIVE_Full",
                spawn_tf=stf0, dest_loc=dloc0, steps=160, faults_schedule=f_sched,
            )
            all_eps.append(ep)
            all_decs.extend(decs)

    try:
        bridge.close()
    finally:
        try:
            orig_settings.synchronous_mode = False
            orig_settings.fixed_delta_seconds = None
            world.apply_settings(orig_settings)
        except Exception as exc:
            _LOG.warning("Failed to restore CARLA synchronous_mode=False: %s", exc)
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
    print(f"SAVED {len(all_eps)} total extended CARLA episodes to {OUT_JSON} & {OUT_CSV_DIR}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
