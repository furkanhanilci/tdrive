"""One of the thirty locked main routes, closed loop, with its staged events.

usage: run_main.py WORLD OUT ROUTE_ID     ASTRA_ARM and THESIS_LAYER choose the driver, nothing else differs
"""
import argparse
import collections
import contextlib
import hashlib
import json
import math
import os
import sys
import tempfile
import time
from pathlib import Path

import cv2
import numpy as np

from benchmark_routes import pick_route
from continuous_runtime import workers
from continuous_smoke import Sparse, observe
from continuous_survey import LOCK
from events import NATURAL, Event
from inertial import Inertial
from m15_bridge import Endpoint, mkz_blueprint
from main_score import allowed, finish, stuck
from route_judge import Progress
from run_route import actor_row
import stop_lamp
from steady import loop_of
from sensors import Sensors, discard
from stream_audit import StreamAudit
from world_setup import carla, connect, prepare

BODY = dict(car='vehicle.audi.tt', van='vehicle.mercedes.sprinter', person='walker.pedestrian.0001',
            bike='vehicle.bh.crossbike', cone='static.prop.trafficcone01')
SKY = dict(dry=carla.WeatherParameters.ClearNoon, rain=carla.WeatherParameters.HardRainNoon,
           glare=carla.WeatherParameters.ClearSunset, dusk=carla.WeatherParameters.CloudySunset)
DONE = ('finished', 'stuck', 'collision')


class Stage:
    """Moves the event actors along the route. They are scripted bodies, the ego only ever gets vehicle commands."""
    def __init__(self, world, items, road):
        self.world, self.items, self.road, self.bodies = world, items, road, {}
        self.at = np.r_[0., np.cumsum([a.location.distance(b.location) for a, b in zip(road, road[1:])])]

    def place(self, s, y, lift=0.):
        i = int(np.clip(np.searchsorted(self.at, s, side='right')-1, 0, len(self.road)-2))
        u = float(np.clip((s-self.at[i])/max(self.at[i+1]-self.at[i], 1e-6), 0, 1))
        a, b = self.road[i], self.road[i+1]
        yaw = a.rotation.yaw+u*((b.rotation.yaw-a.rotation.yaw+180) % 360-180)
        pitch = a.rotation.pitch+u*((b.rotation.pitch-a.rotation.pitch+180) % 360-180)
        c, z = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        l = a.location+(b.location-a.location)*u
        return carla.Transform(carla.Location(l.x-z*y, l.y+c*y, l.z+lift), carla.Rotation(yaw=yaw, pitch=pitch))

    def show(self, actor):
        body = self.bodies.get(id(actor))
        if not actor.live:
            if body is not None and body.is_alive:
                body.destroy()
                self.items.remove(body)
            self.bodies[id(actor)] = None
            return
        if id(actor) not in self.bodies:
            bp = self.world.get_blueprint_library().find(BODY[actor.body])
            body = self.world.try_spawn_actor(bp, self.place(actor.s, actor.y, 1. if actor.body == 'person' else .3))
            self.bodies[id(actor)] = body
            if body is None:
                return
            body.set_simulate_physics(False)
            self.items.append(body)
            actor.lift, actor.was = (.95 if actor.body == 'person' else .02), actor.y
        if body is None:
            return
        t = self.place(actor.s, actor.y, actor.lift)
        side = (actor.y-actor.was)/.05
        actor.was = actor.y
        if actor.body == 'person':
            t.rotation.yaw += -90 if side < 0 else 90
        body.set_transform(t)
        f, r = self.place(actor.s, 0.).get_forward_vector(), self.place(actor.s, 0.).get_right_vector()
        body.set_target_velocity(carla.Vector3D(f.x*actor.v+r.x*side, f.y*actor.v+r.y*side, 0.))


PATIENCE = 60.        # seconds on a free road. The model's own way out of a standstill starts after 40


def route_of(world, spec):
    """The locked route with its lane centre, checked against the map and the route of the manifest."""
    raw = (Path(os.environ['CARLA'])/'CarlaUE4/Content/Carla/Maps/OpenDrive'/(spec['town']+'.xodr')).read_bytes()
    if hashlib.sha256(raw).hexdigest() != spec['map_sha256']:
        raise ValueError('map drift')
    m = carla.Map(spec['town'], raw.decode())
    starts = sorted(m.generate_waypoints(15.), key=lambda p: (p.road_id, p.lane_id, p.s))
    points, trace = [], []
    row = pick_route(m, starts, dict(spec, seed=spec['route_seed']), trace=trace, points=points)
    if row['route_sha256'] != spec['route_sha256'] or not points:
        raise ValueError('route drift')
    road, junction = [], []
    for (x, y), (rid, lane, s5) in zip(points, trace):
        w = m.get_waypoint_xodr(rid, lane, s5*5+.01) or m.get_waypoint(carla.Location(x, y, road[-1].location.z if road else 0.))
        near = m.get_waypoint(carla.Location(x, y, w.transform.location.z))
        t = near.transform if near.road_id == rid and near.lane_id == lane else w.transform
        t.location.x, t.location.y = x, y
        road.append(t)
        junction.append(bool(w.is_junction))
    return road, junction, points


def main(world, out, route_id):
    raw = Path('scenarios_manifest.json').read_bytes()
    if int(os.environ['CARLA_PORT']) not in stop_lamp.PORTS or hashlib.sha256(raw).hexdigest() != LOCK:
        raise ValueError('isolation')
    spec = next(s for s in json.loads(raw)['scenarios'] if s['id'] == route_id)
    os.environ['THESIS_ROUTE'] = route_id
    c = connect()
    w = prepare(c, spec['town'], 307, False)
    sky = SKY[spec['weather']]
    road, junction, xy = route_of(w, spec)
    if spec['weather'] == 'glare':
        sky.sun_azimuth_angle, sky.sun_altitude_angle = road[0].rotation.yaw % 360, 8.
    w.set_weather(sky)
    out.mkdir(parents=True)
    layer = os.environ.get('THESIS_LAYER')
    (out/'spec.json').write_text(json.dumps(dict(spec, line=xy, junction=junction, arm=os.environ['ASTRA_ARM'],
        command=os.environ.get('THESIS_COMMAND'), say=os.environ.get('THESIS_SAY') or None,
        layer=Path(layer).stem if layer else None, layer_sha256=hashlib.sha256(Path(layer).read_bytes()).hexdigest() if layer else None)))
    items, contacts, why = [], [], 'time'
    drive = loop_of(os.environ['ASTRA_ARM'])
    args = argparse.Namespace(world=world, out=out, case=route_id, ticks=allowed(spec['steps']))
    events = [Event(k, e['at_m'], spec['target_kmh']/3.6) for e in spec['events'] for k in e['types']]
    try:
        pose = carla.Transform(road[0].location+carla.Location(z=.6), road[0].rotation)
        ego = w.spawn_actor(mkz_blueprint(w), pose)
        items.append(ego)
        rig = Sensors(w, ego, items)
        rig.inertial = Inertial(w, ego, items)
        col = w.spawn_actor(w.get_blueprint_library().find('sensor.other.collision'), carla.Transform(), attach_to=ego)
        items.append(col)
        kind = lambda a: 'walker' if a.type_id.startswith('walker') else 'vehicle' if a.type_id.startswith('vehicle') else 'static'
        col.listen(lambda e: contacts.append([e.frame, kind(e.other_actor)]))
        if spec['friction_pct'] < 100:
            physics = ego.get_physics_control()
            wheels = physics.wheels
            for q in wheels:
                q.tire_friction *= spec['friction_pct']/100
            physics.wheels = wheels
            ego.apply_physics_control(physics)
        for _ in range(12):
            w.tick()
        writer, route, audit = Endpoint(ego, w, route_id), Sparse(xy), StreamAudit()
        stage, progress, rows, end = Stage(w, items, road), Progress(xy), [], finish(xy, spec['length_m'])
        hist, clips = collections.deque(maxlen=31), collections.deque(maxlen=31)
        ref, stops = (out/'referee.jsonl').open('x'), stop_lamp.lines(w)

        def see(k):
            r = observe(ego, rig, k, audit, hist, route)
            snap = r[0]
            t, v = ego.get_transform(), ego.get_velocity()
            speed = math.hypot(v.x, v.y)
            station, _ = progress.step(t.location.x, t.location.y)
            for e in events:
                e.step(station, speed)
                for a in e.actors:
                    stage.show(a)
                if e.kind == 'dropout' and e.started and e.at-5 < station < e.at+5:
                    snap['arr_0'] = np.zeros_like(snap['arr_0'])
                if e.kind == 'rain_exit' and e.started and not e.clock:
                    e.clock = 1.
                    w.set_weather(SKY['dry'])
            near = [actor_row(b) for b in stage.bodies.values() if b is not None and b.is_alive and b.get_location().distance(t.location) < 80.]
            rows.append(dict(frame=k, s=station, x=t.location.x, y=t.location.y, yaw=math.radians(t.rotation.yaw), kmh=3.6*speed, contacts=contacts[:],
                             light=stop_lamp.state(ego, stops), ax=float(snap['a']),
                             ay=float(snap['r']*speed), actors=near))
            print(json.dumps(rows[-1]), file=ref)
            if station >= end:
                raise RuntimeError('finished')
            if len(rows) % 100 == 0 and stuck(rows[-1300:], xy, PATIENCE):
                raise RuntimeError('stuck')
            return r
        for _ in range(31):
            snap, meta, health = see(w.tick())
            clips.append(snap)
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
                      video, f, time.monotonic_ns(), LOCK)
        except RuntimeError as exc:
            if str(exc) not in DONE:
                raise
            why = str(exc)
        except ValueError as exc:
            # Too far from the route for any sparse target. The driver left it, the drive ends there.
            if str(exc) not in ('NAV target', 'no sparse target'):
                raise
            why = 'left the route'
        staged = [dict(kind=e.kind, started=e.started, how=NATURAL.get(e.kind, 'actors'),
                       missing=sum(stage.bodies.get(id(a), 0) is None and a.live for a in e.actors)) for e in events]
        (out/'end.json').write_text(json.dumps(dict(why=why, events=staged)))
    finally:
        discard(w, items)


if __name__ == '__main__':
    main(int(sys.argv[1]), Path(sys.argv[2]), sys.argv[3])
