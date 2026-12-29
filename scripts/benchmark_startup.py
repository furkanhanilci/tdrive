"""Real benchmark input capture. No vehicle actuator writes. Queue startup diagnostic only."""
import csv
import hashlib
import math
import os
from pathlib import Path
import json
import sys

import carla
import numpy as np
from sensors import Sensors, discard
from world_setup import connect, prepare
from run_benchmark_suite import ROOT, LOCK, manifest


def capture(dest):
    if os.environ["CARLA_PORT"]!="28940":
        raise ValueError("isolation")
    case = next(s for s in manifest() if s["id"]=="cognition-small-25")
    route = next(r for r in csv.DictReader((ROOT/"roads.csv").read_text().splitlines())
                 if r["id"]==case["id"])
    dest.mkdir()
    world=prepare(connect(),case["town"],case["seed"],True)
    road=world.get_map()
    point=road.get_waypoint_xodr(int(route["road"]),int(route["lane"]),float(route["s"]))
    origin=point.transform
    origin.location.z+=.6
    weather=carla.WeatherParameters.ClearSunset
    weather.sun_azimuth_angle=origin.rotation.yaw%360
    weather.sun_altitude_angle=8.
    world.set_weather(weather)
    items=[]
    try:
        blueprints=world.get_blueprint_library()
        ego=world.spawn_actor(blueprints.find("vehicle.lincoln.mkz_2020"),origin)
        items.append(ego)
        for k in range(case["actors"]):
            distance=case["spawn_gap_m"]+k*7.
            pts=point.next(distance)
            if len(pts)!=1:
                raise ValueError("ambiguous queue location")
            pose=pts[0].transform
            pose.location.z+=.3
            other=world.spawn_actor(blueprints.find("vehicle.audi.a2"),pose)
            items.append(other)
            other.apply_control(carla.VehicleControl(hand_brake=True,brake=1.))
        queue=items[1:].copy()
        rig=Sensors(world,ego,items)
        for _ in range(12):
            frame=world.tick()
        history=[]
        hashes={}
        for step in range(31):
            frame=world.tick()
            views,radar,_=rig.read(frame)
            if len(views)!=6 or not radar or any(x[:,:,:3].std()<1 for x in views):
                raise ValueError("stream missing")
            tf=ego.get_transform()
            yaw=math.radians(tf.rotation.yaw)
            v,a=ego.get_velocity(),ego.get_acceleration()
            history.append([tf.location.x,tf.location.y,yaw,v.x,v.y,a.x,a.y])
            if step%10:
                continue
            u=ego.get_control()
            file=dest/("scene_occluded_ped_%d.npz"%(30-step))
            # Legacy sensor adapter filenames are fixed. No intent is passed to the model.
            np.savez(file,frame=frame,radar=np.frombuffer(radar,dtype=np.float32),
                     hist=np.array(history[-31::2]),last_u=u.throttle-u.brake,
                     a=a.x*math.cos(yaw)+a.y*math.sin(yaw),pitch=tf.rotation.pitch,gear=u.gear,
                     vy=v.y*math.cos(yaw)-v.x*math.sin(yaw),
                     r=math.radians(ego.get_angular_velocity().z),
                     **{"arr_%d"%k:im for k,im in enumerate(views)})
            hashes[file.name]=hashlib.sha256(file.read_bytes()).hexdigest()
        distances=[ego.get_location().distance(n.get_location()) for n in queue]
        print(json.dumps(dict(id=case["id"],frame=frame,manifest=LOCK,
            route_sha256=case["route_sha256"],scope="static startup only",
            queue_m=distances,ego_speed=v.length(),weather=case["weather"],files=hashes,
            ego_writes=0),allow_nan=False))
    finally:
        discard(world,items)


if __name__=="__main__":
    capture(Path(sys.argv[1]))
