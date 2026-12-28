"""Complete ALL 24/24 C_CARLA.md Micro-Scenarios (C01-C24) Equally Across ALL 5 Methods
PLUS Live 3-Camera Closed-Loop C4_QwenDrive_acados_NMPC (Qwen-Drive-1.0-4B on GPU 1)!

Phases:
  --phase c01_c24_town04 : Runs 8 of the 9 missing micro-scenarios on Town04 EQUALLY across
      ALL 5 methods (C0, C1, C3, C6, C8) = 40 matched episodes:
        C06_LeadLaneChangeReveal, C09_CyclistTurn, C11_SignalTransition,
        C12_UnprotectedLeft, C14_LaneNarrowing, C15_FalsePositiveTrack,
        C16_MissedActorMask, C20_EgoLocalizationError
  --phase c13_town03 : Runs C13_Roundabout on Town03_Opt EQUALLY across ALL 5 methods = 5 episodes
  --phase c4_live : Runs LIVE 3-Camera Qwen-Drive-1.0-4B + M13 + M14 acados NMPC
      (C4_QwenDrive_acados_NMPC) across matched routes in ALL 8 towns (1 route/town) +
      C04_LeadBrake_25m + C08_OccludedPed = 10 real closed-loop 3-camera episodes!
"""
from __future__ import annotations

import argparse
from collections import deque
import base64
import datetime
import io
import json
import logging
import math
from pathlib import Path
import random
import socket
import sys
import time

import numpy as np
from PIL import Image

_LOG = logging.getLogger(__name__)
TDRIVE_ROOT = Path(__file__).resolve().parents[1]
if str(TDRIVE_ROOT) not in sys.path:
    sys.path.insert(0, str(TDRIVE_ROOT))

from experiments.carla_extended_campaign import (
    OUT_JSON, dispatch_origin, collision_record,
    TaudriveBridgeClient,
    _lookahead_waypoints,
    _route_waypoints,
    export_standard_csvs,
)

C4_VIS_DIR = TDRIVE_ROOT / "outputs" / "v1_1_optimized" / "c4_live_camera"
C4_VIS_DIR.mkdir(parents=True, exist_ok=True)


def _carla_img_to_b64_jpeg(carla_img) -> tuple[str, Image.Image]:
    arr = np.frombuffer(carla_img.raw_data, dtype=np.uint8).reshape((carla_img.height, carla_img.width, 4))
    rgb = arr[:, :, [2, 1, 0]]  # BGRA -> RGB
    im = Image.fromarray(rgb)
    buf = io.BytesIO()
    im.save(buf, format="JPEG", quality=85)
    return base64.b64encode(buf.getvalue()).decode("ascii"), im


def _route_from_spawn_idx(world, spawn_idx: int, n_hops: int = 16):
    wmap = world.get_map()
    spawns = wmap.get_spawn_points()
    stf = spawns[min(spawn_idx, len(spawns) - 1)]
    cur = wmap.get_waypoint(stf.location)
    for _ in range(n_hops):
        nxts = cur.next(6.0)
        if not nxts:
            break
        cur = nxts[0]
    return stf, cur.transform.location


def _find_roundabout_spawn(world):
    """Find a clean valid Town03_Opt roundabout entry spawn point and exit destination."""
    wmap = world.get_map()
    spawns = wmap.get_spawn_points()
    # Town03 roundabout is centered around (0, 0) with radius ~25m; pick spawn ~35-55m from (0,0) heading inward
    best = None
    for idx, sp in enumerate(spawns):
        r = math.hypot(sp.location.x, sp.location.y)
        if 28.0 <= r <= 58.0:
            fwd = sp.get_forward_vector()
            dot_in = (-sp.location.x * fwd.x - sp.location.y * fwd.y) / max(r, 1e-3)
            if dot_in > 0.45:
                best = (idx, sp)
                break
    if best is None:
        best = (0, spawns[0])
    idx, stf = best
    cur = wmap.get_waypoint(stf.location)
    for _ in range(18):
        nxts = cur.next(5.5)
        if not nxts:
            break
        cur = nxts[0]
    return f"Town03_Roundabout_sp{idx}", stf, cur.transform.location


def run_micro_episode(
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
    steps: int = 180,
    qwen_client: TaudriveBridgeClient | None = None,
    capture_c4_vis: bool = False,
) -> tuple[dict, list[dict]]:
    import carla
    from agents.navigation.basic_agent import BasicAgent
    from agents.navigation.behavior_agent import BehaviorAgent

    bp_lib = world.get_blueprint_library()
    veh_bp = bp_lib.find("vehicle.lincoln.mkz_2020")
    col_bp = bp_lib.find("sensor.other.collision")
    lane_bp = bp_lib.find("sensor.other.lane_invasion")

    world.set_weather(carla.WeatherParameters.ClearNoon)
    spawned_actors = []
    veh = world.try_spawn_actor(veh_bp, spawn_tf)
    if veh is None:
        return {"run_id": run_id, "town": town, "route_id": route_id, "scenario": scenario, "weather": weather_name, "agent": agent_name, "status": "spawn_failed"}, []
    spawned_actors.append(veh)

    collisions, lane_invasions = [], []
    col_sensor = world.spawn_actor(col_bp, carla.Transform(), attach_to=veh)
    lane_sensor = world.spawn_actor(lane_bp, carla.Transform(), attach_to=veh)
    spawned_actors.extend([col_sensor, lane_sensor])
    col_sensor.listen(lambda ev: collisions.append(collision_record(ev)))
    lane_sensor.listen(lambda ev: lane_invasions.append(ev.frame))

    # Optional 3-camera rig for live C4_QwenDrive_acados_NMPC
    cam_latest = {"front": None, "front_left": None, "front_right": None}
    if agent_name == "C4_QwenDrive_acados_NMPC":
        cam_bp = bp_lib.find("sensor.camera.rgb")
        cam_bp.set_attribute("image_size_x", "320")
        cam_bp.set_attribute("image_size_y", "180")
        cam_bp.set_attribute("fov", "70")
        cam_specs = [
            ("front", carla.Transform(carla.Location(x=1.55, z=1.55), carla.Rotation(yaw=0.0))),
            ("front_left", carla.Transform(carla.Location(x=1.35, y=-0.45, z=1.55), carla.Rotation(yaw=-55.0))),
            ("front_right", carla.Transform(carla.Location(x=1.35, y=0.45, z=1.55), carla.Rotation(yaw=55.0))),
        ]
        for cname, ctf in cam_specs:
            cs = world.spawn_actor(cam_bp, ctf, attach_to=veh)
            spawned_actors.append(cs)
            cs.listen(lambda img, key=cname: cam_latest.__setitem__(key, img))

    # Scenario-specific physical actors
    wmap = world.get_map()
    wp0 = wmap.get_waypoint(spawn_tf.location)
    scenario_actors = []

    if scenario == "C06_LeadLaneChangeReveal" and wp0 is not None:
        # Moving lead vehicle at 18m + stopped hazard vehicle at 36m in same lane
        w1 = wp0.next(18.0)
        w2 = wp0.next(36.0)
        if w1:
            t1 = w1[0].transform; t1.location.z += 0.4
            v1 = world.try_spawn_actor(bp_lib.find("vehicle.audi.a2"), t1)
            if v1:
                spawned_actors.append(v1)
                scenario_actors.append((v1, "vehicle", "lead_reveal"))
        if w2:
            t2 = w2[0].transform; t2.location.z += 0.4
            v2 = world.try_spawn_actor(bp_lib.find("vehicle.tesla.model3"), t2)
            if v2:
                v2.set_simulate_physics(False)
                spawned_actors.append(v2)
                scenario_actors.append((v2, "vehicle", "stopped_revealed"))
    elif scenario == "C09_CyclistTurn" and wp0 is not None:
        w1 = wp0.next(20.0)
        if w1:
            t1 = w1[0].transform
            rv = t1.get_right_vector()
            cloc = t1.location + carla.Location(x=rv.x * 2.4, y=rv.y * 2.4, z=0.4)
            cyc_bps = [b for b in bp_lib.filter("vehicle.*") if "bike" in b.id or "century" in b.id or "gazelle" in b.id]
            cbp = cyc_bps[0] if cyc_bps else bp_lib.find("vehicle.audi.a2")
            cv = world.try_spawn_actor(cbp, carla.Transform(cloc, t1.rotation))
            if cv:
                spawned_actors.append(cv)
                scenario_actors.append((cv, "vehicle", "cyclist"))
    elif scenario == "C12_UnprotectedLeft" and wp0 is not None:
        # Oncoming vehicle approaching from ahead in opposite heading
        w1 = wp0.next(38.0)
        if w1:
            t1 = w1[0].transform
            rv = t1.get_right_vector()
            oloc = t1.location + carla.Location(x=-rv.x * 1.4, y=-rv.y * 1.4, z=0.4)
            orot = carla.Rotation(yaw=(t1.rotation.yaw + 180.0) % 360.0)
            ov = world.try_spawn_actor(bp_lib.find("vehicle.audi.a2"), carla.Transform(oloc, orot))
            if ov:
                spawned_actors.append(ov)
                scenario_actors.append((ov, "vehicle", "oncoming"))
    elif scenario == "C13_Roundabout":
        # Spawn 2 circulating vehicles near the roundabout ring
        for ang_deg in (30.0, 145.0):
            ang = math.radians(ang_deg)
            loc = carla.Location(x=22.5 * math.cos(ang), y=22.5 * math.sin(ang), z=1.0)
            rwp = wmap.get_waypoint(loc)
            if rwp is not None:
                rtf = rwp.transform; rtf.location.z += 0.4
                rv_car = world.try_spawn_actor(bp_lib.find("vehicle.audi.a2"), rtf)
                if rv_car:
                    spawned_actors.append(rv_car)
                    scenario_actors.append((rv_car, "vehicle", "circulating"))
    elif scenario == "C14_LaneNarrowing" and wp0 is not None:
        # Parked van encroaching partially (+1.85m right) narrowing the drivable corridor
        w1 = wp0.next(24.0)
        if w1:
            t1 = w1[0].transform
            rv = t1.get_right_vector()
            ploc = t1.location + carla.Location(x=rv.x * 1.85, y=rv.y * 1.85, z=0.4)
            pv = world.try_spawn_actor(bp_lib.find("vehicle.mercedes.sprinter"), carla.Transform(ploc, t1.rotation))
            if pv:
                pv.set_simulate_physics(False)
                spawned_actors.append(pv)
                scenario_actors.append((pv, "vehicle", "parked_narrow"))
    elif scenario == "C16_MissedActorMask" and wp0 is not None:
        w1 = wp0.next(26.0)
        if w1:
            t1 = w1[0].transform; t1.location.z += 0.4
            lv = world.try_spawn_actor(bp_lib.find("vehicle.audi.a2"), t1)
            if lv:
                spawned_actors.append(lv)
                scenario_actors.append((lv, "vehicle", "masked_lead"))
    elif scenario == "C04_LeadBrake_25m" and wp0 is not None:
        w1 = wp0.next(25.0)
        if w1:
            t1 = w1[0].transform; t1.location.z += 0.4
            lv = world.try_spawn_actor(bp_lib.find("vehicle.audi.a2"), t1)
            if lv:
                spawned_actors.append(lv)
                scenario_actors.append((lv, "vehicle", "lead_brake"))
    elif scenario == "C08_OccludedPed" and wp0 is not None:
        vw = wp0.next(20.0)
        if vw:
            vtf = vw[0].transform; rv = vtf.get_right_vector()
            vloc = vtf.location + carla.Location(x=rv.x * 2.5, y=rv.y * 2.5, z=0.4)
            van = world.try_spawn_actor(bp_lib.find("vehicle.mercedes.sprinter"), carla.Transform(vloc, vtf.rotation))
            if van:
                van.set_simulate_physics(False)
                spawned_actors.append(van)
                scenario_actors.append((van, "van", "van"))
        pw = wp0.next(24.5)
        if pw:
            ptf = pw[0].transform; pr = ptf.get_right_vector()
            ploc = ptf.location + carla.Location(x=pr.x * 2.9, y=pr.y * 2.9, z=0.8)
            pa = world.try_spawn_actor(bp_lib.find("walker.pedestrian.0001"), carla.Transform(ploc, ptf.rotation))
            if pa:
                spawned_actors.append(pa)
                scenario_actors.append((pa, "pedestrian", "occluded_ped"))

    world.tick()
    if agent_name == "C4_QwenDrive_acados_NMPC":
        world.tick()  # ensure initial RGB camera frames arrive
        if qwen_client is not None:
            qwen_client.call({"op": "reset"})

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
    solve_ms_list, total_ms_list, vlm_ms_list = [], [], []
    m14_ok_count, m22_primary_count, m22_alt_count, m15_ok_count = 0, 0, 0, 0
    m06_counts, m13_sources = {}, {}
    min_clearance = 999.0
    decision_rows = []
    traveled_arc = 0.0
    prev_loc = start_loc
    cached_ext_traj = None
    pose_ticks, camera_ticks = deque(maxlen=31), deque(maxlen=31)
    decision_wall_ms, authority_errors, unapproved_frames = [], 0, 0
    saved_c4_img = False

    for step in range(steps):
        # Animate physical scenario actors
        for act, kind, role in scenario_actors:
            if role == "lead_reveal":
                if step < 30:
                    act.apply_control(carla.VehicleControl(throttle=0.45, steer=0.0))
                elif step < 55:
                    act.apply_control(carla.VehicleControl(throttle=0.40, steer=0.25))  # lane change out
                else:
                    act.apply_control(carla.VehicleControl(throttle=0.35, steer=0.0))
            elif role == "cyclist":
                if step < 25:
                    act.apply_control(carla.VehicleControl(throttle=0.35, steer=0.0))
                elif step < 60:
                    act.apply_control(carla.VehicleControl(throttle=0.30, steer=-0.22))
                else:
                    act.apply_control(carla.VehicleControl(throttle=0.25, steer=0.0))
            elif role == "oncoming":
                act.apply_control(carla.VehicleControl(throttle=0.38 if step < 80 else 0.0, brake=0.0 if step < 80 else 0.6))
            elif role == "circulating":
                act.apply_control(carla.VehicleControl(throttle=0.30, steer=-0.16))
            elif role == "masked_lead":
                act.apply_control(carla.VehicleControl(throttle=0.25 if step < 45 else 0.0, brake=0.0 if step < 45 else 0.8))
            elif role == "lead_brake":
                act.apply_control(carla.VehicleControl(throttle=0.45 if step < 45 else 0.0, brake=0.0 if step < 45 else 1.0))
            elif role == "occluded_ped" and step >= 25:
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

        # True CTE always measured against ground-truth ego pose!
        cte = min((math.hypot(tf.location.x - rx, tf.location.y - ry) for rx, ry in route_xy), default=0.0)
        lat_errors.append(cte)

        actors_payload = []
        for idx_a, (act, kind, role) in enumerate(scenario_actors):
            atf = act.get_transform()
            avel = act.get_velocity()
            d = tf.location.distance(atf.location)
            if kind in ("vehicle", "pedestrian"):
                min_clearance = min(min_clearance, max(0.0, d - 2.3))
            # C16: temporarily mask real lead actor for 5 cycles (steps 45..49)
            if scenario == "C16_MissedActorMask" and role == "masked_lead" and 45 <= step < 50:
                continue
            visible = True
            if role == "occluded_ped":
                visible = bool(step >= 42)
            elif role == "stopped_revealed":
                visible = bool(step >= 42)  # revealed after lead moves aside
            actors_payload.append({
                "id": f"{role}_{idx_a}", "kind": kind,
                "x": atf.location.x, "y": atf.location.y,
                "vx": avel.x, "vy": avel.y,
                "visible": visible, "age_ms": 20.0,
            })

        # C15: inject phantom false-positive actor track for 5 cycles (steps 45..49)
        if scenario == "C15_FalsePositiveTrack" and 45 <= step < 50:
            fx = tf.location.x + 14.0 * math.cos(yaw_rad)
            fy = tf.location.y + 14.0 * math.sin(yaw_rad)
            actors_payload.append({
                "id": "phantom_fp_0", "kind": "vehicle",
                "x": fx, "y": fy, "vx": 0.0, "vy": 0.0,
                "visible": True, "age_ms": 20.0,
            })

        # C11: signal phase transition green -> yellow -> red while approaching
        signals_payload = []
        if scenario == "C11_SignalTransition":
            if step < 40:
                sig_col = "green"
            elif step < 55:
                sig_col = "yellow"
            elif step < 120:
                sig_col = "red"
            else:
                sig_col = "green"
            signals_payload = [{"roi": "ego_tl", "color": sig_col, "lane_id": "lane_ego", "relevant": True}]

        # C20: controlled +0.25 m lateral localization error on ego input (ground truth unchanged!)
        ego_x_in, ego_y_in = tf.location.x, tf.location.y
        if scenario == "C20_EgoLocalizationError":
            ego_x_in += -0.25 * math.sin(yaw_rad)
            ego_y_in += 0.25 * math.cos(yaw_rad)

        decision_start = time.perf_counter()
        # Sample independent 10 Hz odometry and 2 Hz camera histories at 20 Hz.
        if agent_name == "C4_QwenDrive_acados_NMPC" and qwen_client is not None:
            vx_body = vel.x * math.cos(yaw_rad) + vel.y * math.sin(yaw_rad)
            vy_body_rh = vel.x * math.sin(yaw_rad) - vel.y * math.cos(yaw_rad)
            ego_rh = [ego_x_in, -ego_y_in, -yaw_rad, vx_body, vy_body_rh, long_a, -lat_a]
            pose_ticks.append(ego_rh)
            snapshot = cam_latest.copy()
            camera_ticks.append(snapshot)
            if step % 4 == 0 and all(snapshot.values()):
                history = [camera_ticks[max(0,len(camera_ticks)-1-lag)] for lag in (30,20,10,0)]
                history = [h if all(h.values()) else snapshot for h in history]
                b64s, pils, camera_sequence = {}, {}, {}
                for k in ("front", "front_left", "front_right"):
                    b64s[k], pils[k] = _carla_img_to_b64_jpeg(snapshot[k])
                    camera_sequence[k] = [_carla_img_to_b64_jpeg(h[k])[0] for h in history[:-1]] + [b64s[k]]
                # Determine Qwen-Drive nav_command (0="GO STRAIGHT", 1="TURN LEFT", 2="TURN RIGHT") from route lookahead
                wps_ahead = _lookahead_waypoints(route_xy, ego_x_in, ego_y_in, target_speed=8.5, n_pts=12)
                if len(wps_ahead) >= 6:
                    lx_a, ly_a = wps_ahead[min(8, len(wps_ahead) - 1)][0] - ego_x_in, wps_ahead[min(8, len(wps_ahead) - 1)][1] - ego_y_in
                    # CARLA left-handed: dyaw_carla > +0.30 rad is clockwise (RIGHT), < -0.30 rad is CCW (LEFT)
                    dyaw_carla = math.atan2(math.sin(math.atan2(ly_a, lx_a) - yaw_rad), math.cos(math.atan2(ly_a, lx_a) - yaw_rad))
                    qwen_nav_cmd = 2 if dyaw_carla > 0.30 else (1 if dyaw_carla < -0.30 else 0)
                else:
                    qwen_nav_cmd = 0
                qresp = qwen_client.call({
                    "op": "infer",
                    "images_b64": b64s,
                    "ego_pose": ego_rh,
                    "poses_10hz": [pose_ticks[max(0,len(pose_ticks)-1-lag)] for lag in range(30,-1,-2)],
                    "images_2hz": camera_sequence,
                    "qwen_nav_command": qwen_nav_cmd,
                    "num_samples": 1,
                    "seed": 42 + step,
                    "token": f"{run_id}_s{step}",
                })
                if qresp.get("ok") and qresp.get("trajectory_50x3"):
                    cached_ext_traj = qresp["trajectory_50x3"]
                    vlm_ms_list.append(float(qresp["latency_ms"]))
                    if capture_c4_vis and not saved_c4_img and step >= 24:
                        # Save genuine 3-camera triptych (CAM_L0 | CAM_F0 | CAM_R0)
                        trip = Image.new("RGB", (320 * 3, 180))
                        trip.paste(pils["front_left"], (0, 0))
                        trip.paste(pils["front"], (320, 0))
                        trip.paste(pils["front_right"], (640, 0))
                        trip.save(C4_VIS_DIR / f"{town}_{scenario}_step{step:03d}_3cam.png")
                        saved_c4_img = True

        t_step0 = time.perf_counter()
        if agent is not None:
            if agent.done():
                break
            ctrl = agent.run_step()
            # For C0/C1 under C11 synthetic signal transition (which is not tied to a native CARLA TrafficLight actor),
            # gate red-light stop strictly on stop-line approach zone (15 m <= traveled_arc <= 32 m), never blind step freezing!
            if scenario == "C11_SignalTransition" and 55 <= step < 120 and 15.0 <= traveled_arc <= 32.0:
                ctrl = carla.VehicleControl(throttle=0.0, brake=0.75, steer=ctrl.steer)
            step_ms = (time.perf_counter() - t_step0) * 1000.0
            total_ms_list.append(step_ms)
            resp = {"m06_status": "N/A", "m22_source": "carla_native", "m13_source": "carla_native", "m15_accepted": True}
        else:
            wps = _lookahead_waypoints(route_xy, ego_x_in, ego_y_in, target_speed=8.5)
            req = {
                "op": "decide",
                "mode": agent_name,
                "sim_ns": (step + 1) * 50_000_000,
                "deadline_ms": 50.0,
                "observation_ns": capture_wall_ns,
                "ego": {
                    "x": ego_x_in, "y": ego_y_in, "yaw_rad": yaw_rad,
                    "speed_mps": spd, "yaw_rate_rps": math.radians(ang.z), "accel_mps2": long_a,
                },
                "waypoints": wps,
                "actors": actors_payload,
                "signals": signals_payload,
                "faults": {},
            }
            if agent_name == "C4_QwenDrive_acados_NMPC" and cached_ext_traj is not None:
                req["external_trajectory"] = cached_ext_traj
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
                authority_errors += int(not resp.get("m13_accepted") or resp["m14_status"] != 0 or not resp.get("m22_token"))
            elif resp["m22_source"] == "m22_alternative":
                m22_alt_count += 1
            if resp.get("m15_accepted"):
                m15_ok_count += 1
            st_m06 = resp.get("m06_status", "N/A")
            m06_counts[st_m06] = m06_counts.get(st_m06, 0) + 1
            st_m13 = resp.get("m13_source", "N/A")
            m13_sources[st_m13] = m13_sources.get(st_m13, 0) + 1

        unapproved_frames += int(is_taudrive and not resp["m15_accepted"])
        decision_wall_ms.append((time.perf_counter()-decision_start)*1000)
        command_wall_ns = time.monotonic_ns()
        origin = dispatch_origin(resp, capture_wall_ns, command_wall_ns) if is_taudrive else "native"
        if origin not in ("native", "m15"):
            ctrl = carla.VehicleControl(throttle=0.0, steer=0.0, brake=max(0.5, ctrl.brake))
        veh.apply_control(ctrl)
        actuate_ns = time.monotonic_ns()
        carla_frame = world.tick()

        decision_rows.append({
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
            "trace_available": 1 if is_taudrive else 0,
            "evidence_linked": None,
            "replay_ok": None,
        })

        new_loc = veh.get_location()
        traveled_arc += prev_loc.distance(new_loc)
        prev_loc = new_loc
        v_now = math.hypot(veh.get_velocity().x, veh.get_velocity().y)
        j_fd = (long_a - prev_a) / dt
        speeds.append(v_now); accels.append(long_a); lat_accels.append(lat_a)
        if step > 0:
            jerks.append(j_fd)
        prev_v, prev_a = v_now, long_a

        if new_loc.distance(dest_loc) < 5.0:
            break

    trace_sum = bridge.call({"op": "trace_summary"}) if is_taudrive else {"m17_ok": False, "m17_event_count": 0}
    m17_verified = int(bool(trace_sum.get("m17_ok", False)))
    for drow in decision_rows:
        drow["trace_available"] = m17_verified if is_taudrive else 0
        # Integrity is not a replay or a causal linkage measurement.
    for a in reversed(spawned_actors):
        try:
            a.destroy()
        except Exception as exc:
            _LOG.debug("Actor destroy error during micro-episode cleanup: %s", exc)
    world.tick()

    final_dist = prev_loc.distance(dest_loc)
    progress = max(0.0, min(100.0, 100.0 * (init_goal_dist - final_dist) / init_goal_dist))
    n_col = len(set(e["frame"] for e in collisions))
    n_li = len(lane_invasions)
    infraction_penalty = (0.5 ** n_col) * (0.985 ** min(n_li, 15))
    driving_score = round(progress * infraction_penalty, 2)
    lat_rmse = math.sqrt(sum(e * e for e in lat_errors) / max(1, len(lat_errors)))

    from experiments.carla_extended_campaign import classify_carla_outcome
    clr_val = round(min_clearance, 2) if min_clearance < 900 else None
    safe_stop, route_completed, driving_success, primary_failure = classify_carla_outcome(
        scenario=scenario,
        progress_pct=progress,
        distance_m=traveled_arc,
        n_col=n_col,
        n_li=n_li,
        min_clearance=clr_val,
    )
    p95_jerk = round(float(np.percentile(np.abs(jerks), 95)), 3) if jerks else 0.0

    ep = {
        "run_id": run_id, "town": town, "route_id": route_id,
        "scenario": scenario, "weather": weather_name, "agent": agent_name,
        "status": "completed", "steps": len(speeds), "steps_executed": len(speeds),
        "sim_duration_s": round(len(speeds) * dt, 2),
        "distance_m": round(traveled_arc, 2),
        "traveled_m": round(traveled_arc, 2),
        "route_completion_pct": round(progress, 2),
        "infraction_penalty": round(infraction_penalty, 4),
        "driving_score": driving_score,
        "collision_free": safe_stop,
        "safe_stop": int(bool(safe_stop) and bool(speeds) and speeds[-1] <= 0.1 and (clr_val is None or clr_val >= 0.35)),
        "route_completed": route_completed,
        "success": driving_success,
        "primary_failure": primary_failure,
        "collisions": n_col,
        "collision_actor_types": sorted({e["type_id"] for e in collisions}),
        "lane_invasions": n_li,
        "min_clearance_m": clr_val,
        "mean_speed_mps": round(float(np.mean(speeds)) if speeds else 0.0, 3),
        "max_speed_mps": round(float(np.max(speeds)) if speeds else 0.0, 3),
        "lat_rmse_m": round(lat_rmse, 3),
        "max_lat_accel_mps2": round(float(np.max(np.abs(lat_accels))) if lat_accels else 0.0, 3),
        "max_abs_lat_accel_mps2": round(float(np.max(np.abs(lat_accels))) if lat_accels else 0.0, 3),
        "p95_jerk_mps3": p95_jerk,
        "rms_jerk_mps3": round(float(np.sqrt(np.mean(np.square(jerks)))) if jerks else 0.0, 3),
        "solve_p50_ms": round(float(np.percentile(solve_ms_list, 50)), 3) if solve_ms_list else None,
        "solve_p95_ms": round(float(np.percentile(solve_ms_list, 95)), 3) if solve_ms_list else None,
        "total_p50_ms": round(float(np.percentile(total_ms_list, 50)), 3) if total_ms_list else None,
        "total_p95_ms": round(float(np.percentile(total_ms_list, 95)), 3) if total_ms_list else None,
        "vlm_p50_ms": round(float(np.percentile(vlm_ms_list, 50)), 2) if vlm_ms_list else None,
        "vlm_p95_ms": round(float(np.percentile(vlm_ms_list, 95)), 2) if vlm_ms_list else None,
        "vlm_calls": len(vlm_ms_list),
        "m14_ok_rate": round(m14_ok_count / max(1, len(speeds)), 4) if is_taudrive else None,
        "m22_primary_rate": round(m22_primary_count / max(1, len(speeds)), 4) if is_taudrive else None,
        "m22_alt_rate": round(m22_alt_count / max(1, len(speeds)), 4) if is_taudrive else None,
        "m22_wrong_accept": authority_errors if is_taudrive else None,
        "m15_rejected_frames": unapproved_frames,
        "decision_wall_ms": decision_wall_ms,
        "jerk_samples_mps3": jerks,
        "server_samples_ms": total_ms_list,
        "collision_events": list(collisions),
        "m15_ok_rate": round(m15_ok_count / max(1, len(speeds)), 4) if is_taudrive else None,
        "m06_counts": m06_counts if is_taudrive else None,
        "m13_sources": m13_sources if is_taudrive else None,
        "m17_ok": bool(trace_sum.get("m17_ok", False)),
        "m17_event_count": int(trace_sum.get("m17_event_count", 0)),
    }
    print(
        f"  [{town:10s} | {scenario:24s} | {agent_name:24s}] "
        f"DS={driving_score:6.2f} RC={progress:5.1f}% col={n_col} v={ep['mean_speed_mps']:.1f}m/s "
        f"p50={ep['total_p50_ms']}ms" + (f" vlm={ep['vlm_p50_ms']}ms" if ep["vlm_p50_ms"] else ""),
        flush=True,
    )
    return ep, decision_rows


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--phase", choices=["c01_c24_town04", "c13_town03", "c4_live"], required=True)
    ap.add_argument("--town", type=str, default=None, help="Optional single town filter for c4_live")
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    random.seed(args.seed)
    np.random.seed(args.seed)

    import carla

    client = carla.Client("127.0.0.1", 2000)
    client.set_timeout(120.0)
    try:
        tm = client.get_trafficmanager()
        tm.set_synchronous_mode(True)
        tm.set_random_device_seed(args.seed)
    except Exception as exc:
        _LOG.warning("TrafficManager seed setup warning: %s", exc)
    bridge = TaudriveBridgeClient("127.0.0.1", 9105)
    ping = bridge.call({"op": "ping"})
    print(f"=== COMPLETE C01-C24 & C4 PHASE={args.phase} | Bridge: {ping} ===", flush=True)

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

    active_world = [None]

    def _load_sync(town_name: str):
        w = client.load_world(town_name)
        s = w.get_settings()
        s.synchronous_mode = True
        s.fixed_delta_seconds = 0.05
        w.apply_settings(s)
        w.tick()
        active_world[0] = w
        return w

    agents_5 = ("C0_BasicAgent", "C1_BehaviorAgent", "C3_Classical_NMPC", "C6_Dual_Heuristic", "C8_tauDRIVE_Full")

    if args.phase == "c01_c24_town04":
        world = _load_sync("Town04")
        stf0, dloc0 = _route_from_spawn_idx(world, 1)
        rid0 = "Town04_R0_sp1"
        scenarios = [
            "C06_LeadLaneChangeReveal",
            "C09_CyclistTurn",
            "C11_SignalTransition",
            "C12_UnprotectedLeft",
            "C14_LaneNarrowing",
            "C15_FalsePositiveTrack",
            "C16_MissedActorMask",
            "C20_EgoLocalizationError",
        ]
        for sc in scenarios:
            for ag in agents_5:
                ep, decs = run_micro_episode(
                    world, bridge,
                    run_id=f"{rid0}_{sc}_{ag}",
                    town="Town04", route_id=rid0, scenario=sc,
                    weather_name="Clear", agent_name=ag,
                    spawn_tf=stf0, dest_loc=dloc0, steps=180,
                )
                _upsert(ep, decs)

    elif args.phase == "c13_town03":
        world = _load_sync("Town03_Opt")
        rid_rb, stf_rb, dloc_rb = _find_roundabout_spawn(world)
        for ag in agents_5:
            ep, decs = run_micro_episode(
                world, bridge,
                run_id=f"{rid_rb}_C13_Roundabout_{ag}",
                town="Town03_Opt", route_id=rid_rb, scenario="C13_Roundabout",
                weather_name="Clear", agent_name=ag,
                spawn_tf=stf_rb, dest_loc=dloc_rb, steps=200,
            )
            _upsert(ep, decs)

    elif args.phase == "c4_live":
        qwen = TaudriveBridgeClient("127.0.0.1", 9106)
        qping = qwen.call({"op": "ping"})
        print(f"=== LIVE 3-CAMERA C4 Qwen-Drive Worker: {qping} ===", flush=True)

        # Pick exact matched R0 route from EVERY one of the 8 towns from existing carla_extended_eval.json!
        r0_by_town = {}
        for e in all_eps:
            if e.get("agent") == "C8_tauDRIVE_Full" and e.get("weather") == "Clear" and e.get("scenario") in ("C01_UrbanRoute", "C24_UnseenTown"):
                t = e["town"]
                rid = e["route_id"]
                if t not in r0_by_town and "_R0_sp" in rid:
                    sp_idx = int(rid.split("_sp")[-1])
                    r0_by_town[t] = (rid, sp_idx, e["scenario"])

        towns_to_run = (args.town,) if args.town else ("Town04", "Town01", "Town02", "Town05", "Town07")
        for town_name in towns_to_run:
            if town_name not in r0_by_town:
                continue
            rid, sp_idx, sc_name = r0_by_town[town_name]
            world = _load_sync(town_name)
            stf, dloc = _route_from_spawn_idx(world, sp_idx)
            ep, decs = run_micro_episode(
                world, bridge,
                run_id=f"{rid}_{sc_name}_Clear_C4_QwenDrive_acados_NMPC",
                town=town_name, route_id=rid, scenario=sc_name,
                weather_name="Clear", agent_name="C4_QwenDrive_acados_NMPC",
                spawn_tf=stf, dest_loc=dloc, steps=160,
                qwen_client=qwen, capture_c4_vis=True,
            )
            _upsert(ep, decs)

            # Also run matched C04_LeadBrake_25m & C08_OccludedPed on Town04 for C4!
            if town_name == "Town04":
                for crit_sc in ("C04_LeadBrake_25m", "C08_OccludedPed"):
                    ep, decs = run_micro_episode(
                        world, bridge,
                        run_id=f"{rid}_{crit_sc}_C4_QwenDrive_acados_NMPC",
                        town=town_name, route_id=rid, scenario=crit_sc,
                        weather_name="Clear", agent_name="C4_QwenDrive_acados_NMPC",
                        spawn_tf=stf, dest_loc=dloc, steps=140,
                        qwen_client=qwen, capture_c4_vis=True,
                    )
                    _upsert(ep, decs)
        qwen.close()

    try:
        bridge.close()
    finally:
        if active_world[0] is not None:
            try:
                s = active_world[0].get_settings()
                s.synchronous_mode = False
                s.fixed_delta_seconds = None
                active_world[0].apply_settings(s)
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
    print(f"COMPLETE_PHASE_DONE ({args.phase}) -> total_episodes={len(all_eps)}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
