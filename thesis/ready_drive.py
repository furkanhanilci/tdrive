"""Drives a route of ours with the released SimLingo model (Renz et al., CVPR 2025) and the authors' own agent code.

Only the connection is ours: sensors, the sparse route and the referee. Model, prompt, filter and controller are theirs.
The simulator waits for the model, as in the authors' evaluation.

usage: ready_drive.py main|pilot OUT ROUTE_ID|SPEC
       READY_GOAL=target_point|command  READY_COMMENT=0|1  READY_PICTURE=full|summary  READY_SAY='a sentence'
"""
import contextlib
import json
import math
import os
import queue
import sys
import time
from pathlib import Path

import numpy as np
import torch

CODE = Path(os.environ['READY_CODE'])
for p in ('Bench2Drive/leaderboard', 'Bench2Drive/scenario_runner', 'team_code', '.'):
    sys.path.insert(0, str(CODE/p))
import carla
import run_main
import run_route
import stop_lamp
from agents.navigation.local_planner import RoadOption
from ready_route import words
from ready_speech import speaker, summarise, wants_to_go

ROLL = 4.        # m/s
WRITE = 5        # a new sentence every quarter of a second, a new plan every step


class Sensors:
    """The one camera, GNSS and IMU the model was trained with."""
    def __init__(self, world, ego, items):
        self.world, self.ego, self.q = world, ego, {}
        lib = world.get_blueprint_library()
        for name, kind, at, conf in (('rgb', 'sensor.camera.rgb', (-1.5, 0., 2.), dict(image_size_x=1024, image_size_y=512, fov=110, lens_circle_multiplier=3., lens_circle_falloff=3.,
                                                                                                chromatic_aberration_intensity=.5, chromatic_aberration_offset=0)),
                                     ('gps', 'sensor.other.gnss', (0., 0., 0.), {}), ('imu', 'sensor.other.imu', (0., 0., 0.), {})):
            bp = lib.find(kind)
            for k, v in conf.items():
                bp.set_attribute(k, str(v))
            s = world.spawn_actor(bp, carla.Transform(carla.Location(*at)), attach_to=ego)
            items.append(s)
            self.q[name] = queue.Queue()
            s.listen(self.q[name].put)

    def read(self, frame):
        out = {}
        for name, q in self.q.items():
            while True:
                d = q.get(timeout=20.)
                if d.frame == frame:
                    break
                if d.frame > frame:
                    raise RuntimeError(('sensor frame', name, d.frame, frame))
            out[name] = d
        return out


def observe(ego, rig, frame, audit, hist, route):
    d = rig.read(frame)
    im = np.frombuffer(d['rgb'].raw_data, np.uint8).reshape(d['rgb'].height, d['rgb'].width, 4).copy()
    v, f, i = ego.get_velocity(), ego.get_transform().get_forward_vector(), d['imu']
    # The simulator leaves the compass undefined when the car points exactly south.
    north = math.pi if math.isnan(i.compass) else i.compass
    snap = dict(frame=frame, arr_0=im, a=i.accelerometer.x, r=i.gyroscope.z, speed=v.x*f.x+v.y*f.y+v.z*f.z,
                gps=np.array([d['gps'].latitude, d['gps'].longitude, d['gps'].altitude]), imu=np.array([north]))
    return snap, dict(frame=frame), {}


class Hands:
    def __init__(self, ego, world, name):
        self.ego, self.world = ego, world

    def halt(self, why):
        return []


def plan_of(world, spec):
    from leaderboard.utils.route_manipulation import _get_latlon_ref, location_route_to_gps
    m, out = world.get_map(), []
    for (x, y), word in zip(spec['line'], words(spec['line'], spec['junction'])):
        out.append((m.get_waypoint(carla.Location(x, y, out[-1][0].location.z if out else 0.)).transform, getattr(RoadOption, word)))
        out[-1][0].location.x, out[-1][0].location.y = x, y
    return location_route_to_gps(out, *_get_latlon_ref(world)), out


def driver(save):
    from agent_simlingo import LingoAgent
    agent = LingoAgent.__new__(LingoAgent)
    os.environ['SAVE_PATH'] = str(save)+'/'
    agent.setup(os.environ['READY_WEIGHTS']+'+agent')
    agent.config.eval_route_as = os.environ.get('READY_GOAL', 'target_point')
    agent.config.use_cot = os.environ.get('READY_COMMENT', '0') == '1'
    agent.config.inital_frames_delay = 0
    lm, eye = agent.model.language_model, agent.model.vision_model.image_encoder.model
    # The same model with its add-on weights added in, which halves the time of a step.
    lm.model = lm.model.float().merge_and_unload().to(torch.bfloat16)
    lm.greedy_sample = speaker(lm, agent.tokenizer, agent.device, lambda: agent.say, lambda: agent.step % WRITE == 0)
    agent.say = os.environ.get('READY_SAY') or None
    if os.environ.get('READY_PICTURE') == 'summary':
        seen = eye.extract_feature
        eye.extract_feature = lambda pixels: summarise(seen(pixels))
    heard = []
    agent.model.register_forward_hook(lambda m, x, y: heard.append([None if t is None else t[0].float().cpu().numpy().round(2).tolist() for t in y[:2]]+[y[2]]))
    return agent, heard


def drive(root, args, spec, proc, writer, clips, meta, health, see, contacts, video, f, started, manifest):
    agent, heard = driver(args.out)
    agent.hero_actor = writer.ego            # the authors log its motion, they do not drive with it
    agent.set_global_plan(*plan_of(writer.world, json.loads((args.out/'spec.json').read_text())))
    took, stops = [], stop_lamp.lines(writer.world)
    try:
        # Every arm starts rolling unless a red light is right ahead. A standing model reads its own speed of zero as a reason to stand.
        for _ in range(60):
            if clips[-1]['speed'] >= ROLL or stop_lamp.state(writer.ego, stops) in ('Red', 'Yellow'):
                break
            writer.ego.apply_control(carla.VehicleControl(throttle=.5))
            clips.append(see(writer.world.tick())[0])
        for n in range(args.ticks):
            s, t0 = clips[-1], time.monotonic()
            heard.clear()
            c = agent.run_step(dict(rgb_0=(s['frame'], s['arr_0']), gps=(s['frame'], s['gps']), imu=(s['frame'], s['imu']),
                                    speed=(s['frame'], dict(speed=s['speed']))), n*.05)
            took.append(time.monotonic()-t0)
            push = bool(heard and wants_to_go(agent.stuck_detector, heard[-1][0]))
            if push:
                agent.force_move = agent.config.creep_duration      # the authors' own push, from the next tick on
            c.manual_gear_shift = False
            writer.ego.apply_control(c)
            video.write(s['arr_0'][:, :, :3].copy())
            wps, path, said = heard[-1] if heard else (None, None, None)
            print(json.dumps(dict(decision=dict(frame=s['frame'], waypoints=wps, route=path), input=dict(frame=s['frame'], prompt=getattr(agent, 'prompt', None)),
                                  said=said, push=push, interface='READY', raw=[c.throttle, c.steer, c.brake], ms=1000*took[-1])), file=f, flush=True)
            clips.append(see(writer.world.tick())[0])
            if contacts:
                raise RuntimeError('collision')
    finally:
        print('ms per tick median', round(1000*float(np.median(took or [0])), 1), 'ticks', len(took), flush=True)
    (args.out/'prefix.json').write_text(json.dumps(dict(ticks=args.ticks)))


@contextlib.contextmanager
def nobody(world, out):
    yield {}


if __name__ == '__main__':
    kind, out, what = sys.argv[1], Path(sys.argv[2]).resolve(), sys.argv[3]
    for m in (run_main, run_route):
        m.Sensors, m.observe, m.Endpoint, m.workers, m.Inertial = Sensors, observe, Hands, nobody, lambda *a: None
    run_route.drive, run_main.loop_of = drive, lambda arm: drive
    run_route.TM_PORT = int(os.environ.get('READY_TM', run_route.TM_PORT))      # two drives side by side
    if kind == 'main':
        run_main.main(0, out, what)
    else:
        run_route.main(0, out, json.loads(Path(what).read_text()))
