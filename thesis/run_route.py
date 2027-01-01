"""One closed loop drive with traffic. The driver gets cameras, radar, its own motion and one sparse target.

usage: run_route.py WORLD OUT SPEC.json     everything the referee knows goes to referee.jsonl, never to a worker
"""
import argparse
import collections
import contextlib
import json
import math
import os
import random
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

from async_pipeline import drive
from continuous_runtime import workers
from continuous_smoke import Sparse, observe
from inertial import Inertial
from m15_bridge import Endpoint, mkz_blueprint
from route_judge import Progress
from sensors import Sensors, discard
from stream_audit import StreamAudit
from world_setup import carla, connect, prepare

TM_PORT = 28950
SKY = dict(dry=carla.WeatherParameters.ClearNoon, rain=carla.WeatherParameters.HardRainNoon,
           glare=carla.WeatherParameters.ClearSunset, dusk=carla.WeatherParameters.CloudySunset,
           night=carla.WeatherParameters.ClearNight)


def turn(a, b):
    return (b.transform.rotation.yaw-a.transform.rotation.yaw+180) % 360-180


def walk(p, metres, rng):
    """Lane centre every 5 m. At a fork the seed decides."""
    line = [p]
    while len(line)*5 < metres:
        n = sorted(line[-1].next(5.), key=lambda q: (q.road_id, q.lane_id, q.s))
        if not n:
            return None
        line.append(rng.choice(n))
    return line


def turned(yaw, junction, sign):
    inside = np.flatnonzero(junction)
    if not len(inside) or not 8 <= inside[0] <= 22:
        return False
    i = inside[0]
    return bool(abs(yaw[:i-1]).max() < 15 and 60 < sign*(yaw[min(i+8, len(yaw)-1)]-yaw[i-1]) < 120)


KINDS = dict(
    straight=lambda y, j: abs(y[:50]).max() < 5 and not j[:40].any(),
    left=lambda y, j: y[:30].min() < -35 and y[:30].max() < 8 and not j[:40].any(),
    right=lambda y, j: y[:30].max() > 35 and y[:30].min() > -8 and not j[:40].any(),
    junction=lambda y, j: abs(y[:40]).max() < 12 and j[8:25].any() and not j[:8].any(),
    # A quarter turn inside the first junction, 40 to 110 m after the start.
    turn_left=lambda y, j: turned(y, j, -1), turn_right=lambda y, j: turned(y, j, 1))


def find(m, kind, seed, metres=650):
    """Start of the wanted shape. Same seed, same place."""
    rng = random.Random(seed)
    spots = m.get_spawn_points()
    rng.shuffle(spots)
    for s in spots*8:
        p = m.get_waypoint(s.location)
        if p.is_junction or p.lane_width < 2.8:
            continue
        line = walk(p, metres, rng)
        if line is None:
            continue
        yaw = np.cumsum([0.]+[turn(a, b) for a, b in zip(line, line[1:])])
        if KINDS[kind](yaw, np.array([q.is_junction for q in line])):
            return line
    raise ValueError(('no such road', kind, seed))


class Passenger:
    """The teacher demonstrates. Plans of the system are recorded and never reach the car."""
    def __init__(self, ego, world, spec, rows):
        self.ego, self.world, self.log, self.spec, self.rows = ego, world, None, spec, rows
        self.route = Progress(spec['line'])
        import teacher                           # never loaded in a drive of the system
        self.teacher = teacher

    def send(self, n, decision, frame):
        now = self.rows[-1]
        plan = self.teacher.expert(now, self.spec['line'], self.spec['junction'], self.spec['target_kmh'], self.route.step(now['x'], now['y'])[0])
        gas, steer, brake = self.teacher.pedals(plan, now['kmh']/3.6)
        if self.spec.get('disturb'):
            gas, steer, brake = self.teacher.disturb(n, self.spec['seed'], now['kmh']/3.6, gas, steer, brake)
        self.ego.apply_control(carla.VehicleControl(throttle=gas, steer=steer, brake=brake))
        return dict(interface='EXPERT', next_frame=self.world.tick(), raw=[gas, steer, brake])

    def halt(self, why):
        return []


def actor_row(a):
    t, v, e = a.get_transform(), a.get_velocity(), a.bounding_box.extent
    return [a.id, a.type_id.split('.')[0], *(round(z, 3) for z in (t.location.x, t.location.y, math.radians(t.rotation.yaw),
                                                                    v.x, v.y, e.x, e.y))]


def main(world, out, spec):
    c = connect()
    w = prepare(c, spec['town'], 307, False)
    w.set_weather(SKY[spec['weather']])
    line = find(w.get_map(), spec['kind'], spec['seed'])
    xy = [(q.transform.location.x, q.transform.location.y) for q in line]
    lamps = list(w.get_actors().filter('traffic.traffic_light*')) if spec.get('green') else []
    for lamp in lamps:
        lamp.set_state(carla.TrafficLightState.Green)
        lamp.freeze(True)
    out.mkdir(parents=True)
    spec = dict(spec, line=xy, junction=[bool(q.is_junction) for q in line], arm=os.environ['ASTRA_ARM'], command=os.environ.get('THESIS_COMMAND', 'common'))
    (out/'spec.json').write_text(json.dumps(spec))
    rng = random.Random(spec['traffic_seed'])
    args = argparse.Namespace(world=world, out=out, case=spec['id'], ticks=spec['ticks'])
    tm = c.get_trafficmanager(TM_PORT)
    tm.set_synchronous_mode(True)
    tm.set_random_device_seed(spec['traffic_seed'])
    items, cars = [], []
    try:
        pose = line[0].transform
        pose.location.z += .6
        # Town12 streams its tiles around the hero. Without one, or with traffic on missing tiles, CARLA crashes.
        w.get_spectator().set_transform(carla.Transform(pose.location+carla.Location(z=30.), carla.Rotation(pitch=-90.)))
        body = mkz_blueprint(w)
        body.set_attribute('role_name', 'hero')
        ego = w.spawn_actor(body, pose)
        items.append(ego)
        for _ in range(20):
            w.tick()
        print('ego', flush=True)
        rig = Sensors(w, ego, items)
        rig.inertial = Inertial(w, ego, items)
        contacts = []
        col = w.spawn_actor(w.get_blueprint_library().find('sensor.other.collision'), carla.Transform(), attach_to=ego)
        items.append(col)
        col.listen(lambda e: contacts.append(e.frame))
        lib = [b for b in w.get_blueprint_library().filter('vehicle.*') if int(b.get_attribute('number_of_wheels')) == 4]
        lead = None
        if spec.get('lead_m'):
            p = line[int(spec['lead_m']//5)].transform
            p.location.z += .6
            lead = w.spawn_actor(w.get_blueprint_library().find('vehicle.audi.tt'), p)
            items.append(lead)
            cars.append(lead)
        # No other car on the first 60 m of the route, so that every arm starts with the same free road.
        free = [q.transform.location for q in line[:12]]
        for p in sorted(w.get_map().get_spawn_points(), key=lambda q: q.location.distance(pose.location))[:3*spec['traffic']]:
            if len(cars) >= spec['traffic']+(lead is not None) or min(p.location.distance(f) for f in free) < 9.:
                continue
            a = w.try_spawn_actor(rng.choice(lib), p)
            if a:
                items.append(a)
                cars.append(a)
        print('traffic', len(cars), flush=True)
        for _ in range(12):
            w.tick()
        for a in cars:
            a.set_autopilot(True, TM_PORT)
        w.tick()
        print('moving', flush=True)
        if lead:
            tm.vehicle_percentage_speed_difference(lead, 30.)
            tm.auto_lane_change(lead, False)
        expert, rows = spec.get('driver') == 'expert', []
        writer = Passenger(ego, w, spec, rows) if expert else Endpoint(ego, w, args.case)
        hist, clips = collections.deque(maxlen=31), collections.deque(maxlen=31)
        route, audit, seen = Sparse(xy), StreamAudit(), [0]
        ref = (out/'referee.jsonl').open('x')

        def see(k):
            n = seen[0]
            seen[0] += 1
            if lead and n == spec['brake_at']:
                lead.set_autopilot(False, TM_PORT)
                lead.apply_control(carla.VehicleControl(brake=.6))
            if lead and n == spec['brake_at']+100:
                lead.apply_control(carla.VehicleControl())
                lead.set_autopilot(True, TM_PORT)
            lamp = ego.get_traffic_light() if spec.get('green') else None
            if lamp is not None and lamp.get_state() != carla.TrafficLightState.Green:
                # Large maps load a light again with its tile. What was set at the start is then gone.
                if lamp.id not in {q.id for q in lamps}:
                    lamps.append(lamp)
                lamp.set_state(carla.TrafficLightState.Green)
                lamp.freeze(True)
            r = observe(ego, rig, k, audit, hist, route)
            t, v, l = ego.get_transform(), ego.get_velocity(), ego.get_traffic_light()
            rows.append(dict(
                frame=k, x=t.location.x, y=t.location.y, yaw=math.radians(t.rotation.yaw), kmh=3.6*math.hypot(v.x, v.y),
                contacts=contacts[:], light=None if l is None else str(ego.get_traffic_light_state()),
                actors=[actor_row(a) for a in cars if a.get_location().distance(t.location) < 80.]))
            print(json.dumps(rows[-1]), file=ref)
            return r
        for _ in range(31):
            snap, meta, health = see(w.tick())
            clips.append(snap)
        started = time.monotonic_ns()
        media = out/'defense_videos'
        media.mkdir()
        h, wide = snap['arr_0'].shape[:2]
        try:
            with contextlib.ExitStack() as files, workers(world, out) as proc, (out/'ticks.jsonl').open('x') as f:
                files.callback(ref.close)
                video = cv2.VideoWriter(str(media/'front.mp4'), cv2.VideoWriter_fourcc(*'mp4v'), 20, (wide, h))
                files.callback(video.release)
                root = Path(files.enter_context(tempfile.TemporaryDirectory(dir='/dev/shm')))
                drive(root, args, dict(target_kmh=spec['target_kmh']), proc, writer, clips, meta, health, see, contacts,
                      video, f, started, 'thesis')
        except RuntimeError as exc:
            # A contact ends the drive. It is a result of the driver, not a failure of the run.
            if str(exc) != 'collision':
                raise
    finally:
        for a in cars:
            if a.is_alive:
                a.set_autopilot(False, TM_PORT)
        tm.set_synchronous_mode(False)
        for lamp in lamps:
            if lamp.is_alive:
                lamp.freeze(False)
        discard(w, items)


if __name__ == '__main__':
    main(int(sys.argv[1]), Path(sys.argv[2]), json.loads(Path(sys.argv[3]).read_text()))
