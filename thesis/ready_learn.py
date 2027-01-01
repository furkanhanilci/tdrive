"""Third question: how should the ready model be taught further? One pass, disturbed copies, its own drives (DAgger), or both.

All arms start from the released weights and get 20 drives and the same number of steps. The seeing part is frozen,
so every picture goes through it once. Language weights (LoRA) and the driving heads learn, on the silent prompt.

usage: ready_learn.py drive OUT SPEC [WEIGHTS|expert]       one recorded drive in the training town, CARLA running
       ready_learn.py train ARM SEED ROUND OUT BEFORE|- DRIVE,DRIVE... DRIVE,...    one round, newest group of drives last
"""
import json
import math
import os
import sys
from pathlib import Path

import numpy as np

from collect import specs
from teacher import expert, project

ARMS = dict(T1=(False, False), T2=(True, False), T3=(False, True), T4=(True, True))      # disturbed copies, own drives
STEPS, BATCH, RATE, EVERY = 600, 8, 3e-5, 5
ROUNDS = 3


def labels(state, line, junction, kmh, start):
    """What the teacher would do from here, in the two forms the model speaks: 20 points a metre apart, 10 points .25 s apart."""
    plan = expert(state, line, junction, kmh, start)
    t = .25*np.arange(1, 11)
    pace = np.c_[[np.interp(t, np.r_[0., .5*np.arange(1, 9)], np.r_[0., plan[:, i]]) for i in (0, 1)]].T
    line = np.asarray(line, float)
    at = np.r_[0., np.cumsum(np.hypot(*np.diff(line, axis=0).T))]
    first = max(0, int(np.searchsorted(at, start-15.))-1)
    line, at = line[first:first+60], at[first:first+60]-at[first]
    s, side = project(line, at, state['x'], state['y'])
    yaw, middle = np.unwrap(np.arctan2(*np.diff(line, axis=0).T[::-1])), .5*(at[1:]+at[:-1])
    far = np.arange(20.)
    u = np.clip(far/max(8., 2.*state['kmh']/3.6), 0, 1)
    off, h = side*(1-u*u*(3-2*u)), np.interp(s+far, middle, yaw)
    dx = np.interp(s+far, at, line[:, 0])-off*np.sin(h)-state['x']
    dy = np.interp(s+far, at, line[:, 1])+off*np.cos(h)-state['y']
    c, z = math.cos(state['yaw']), math.sin(state['yaw'])
    return np.c_[c*dx+z*dy, c*dy-z*dx], pace


def schedule(arm, seed):
    """Drives and steps of every round. Own drives replace expert drives, they are not extra."""
    every, own = list(specs('expert')), ARMS[arm][1]
    if not own:
        return [dict(expert=every, own=[], steps=STEPS)]
    out = [dict(expert=every[:8], own=[], steps=STEPS*2//5)]
    for r in range(1, ROUNDS+1):
        mine = [dict(s, id=s['id'].replace('E2', arm)) for s in specs('round', 'E2', seed, r)]
        out.append(dict(expert=[], own=mine, steps=STEPS//5))
    return out


def record(out, n, snap, agent, row):
    """Everything the model was given at this step, and the referee state for the teacher."""
    import cv2
    cv2.imwrite(str(out/'seen'/f'{n:04d}.jpg'), snap['arr_0'][:, :, :3], [cv2.IMWRITE_JPEG_QUALITY, 95])
    return dict(n=n, speed=round(float(snap['speed']), 1), goals=np.asarray(agent.target_points).round(3).tolist(), state=row)


def drive_recorded(who):
    """The loop of ready_drive with recording. The teacher or the model with the given weights holds the wheel."""
    def drive(root, args, spec, proc, writer, clips, meta, health, see, contacts, video, f, started, manifest):
        import carla
        import ready_drive as rd
        import stop_lamp
        from route_judge import Progress
        from run_route import actor_row
        from teacher import pedals
        agent, _ = rd.driver(args.out)
        agent.hero_actor = writer.ego
        full = json.loads((args.out/'spec.json').read_text())
        agent.set_global_plan(*rd.plan_of(writer.world, full))
        (args.out/'seen').mkdir()
        route, stops, world = Progress(full['line']), stop_lamp.lines(writer.world), writer.world
        with (args.out/'seen.jsonl').open('x') as g:
            for n in range(args.ticks):
                s, t, v = clips[-1], writer.ego.get_transform(), writer.ego.get_velocity()
                near = [actor_row(a) for a in world.get_actors().filter('vehicle.*') if a.id != writer.ego.id and a.get_location().distance(t.location) < 80.]
                row = dict(x=t.location.x, y=t.location.y, yaw=math.radians(t.rotation.yaw), kmh=3.6*math.hypot(v.x, v.y),
                           light=stop_lamp.state(writer.ego, stops), actors=near)
                row['driven'] = route.step(row['x'], row['y'])[0]
                data = dict(rgb_0=(s['frame'], s['arr_0']), gps=(s['frame'], s['gps']), imu=(s['frame'], s['imu']), speed=(s['frame'], dict(speed=s['speed'])))
                if who == 'expert':
                    agent.step += 1
                    if not agent.initialized:
                        agent._init()
                        agent.control = carla.VehicleControl(brake=1.)
                    agent.tick(data)
                    gas, steer, brake = pedals(expert(row, full['line'], full['junction'], full['target_kmh'], row['driven']), row['kmh']/3.6)
                    c = agent.control = carla.VehicleControl(throttle=gas, steer=steer, brake=brake)
                elif n < 60 and s['speed'] < rd.ROLL and not route.best > 12. and row['light'] not in ('Red', 'Yellow') and not agent.initialized:
                    c = carla.VehicleControl(throttle=.5)
                else:
                    c = agent.run_step(data, n*.05)
                c.manual_gear_shift = False
                if n % EVERY == 0 and agent.initialized:
                    print(json.dumps(record(args.out, n, s, agent, row)), file=g, flush=True)
                writer.ego.apply_control(c)
                clips.append(see(world.tick())[0])
                if contacts:
                    raise RuntimeError('collision')
        (args.out/'prefix.json').write_text(json.dumps(dict(ticks=args.ticks)))
    return drive


def with_weights(path):
    """Loads the taught weights over the released ones, before ready_drive adds the LoRA part in."""
    import torch
    from agent_simlingo import LingoAgent
    setup = LingoAgent.setup

    def more(self, *a, **k):
        setup(self, *a, **k)
        taught = torch.load(path, map_location='cpu')['taught']
        missing = set(taught)-set(self.model.state_dict())
        if missing:
            raise ValueError(('weights of another model', sorted(missing)[:3]))
        self.model.load_state_dict(taught, strict=False)
    LingoAgent.setup = more


if __name__ == '__main__':
    if sys.argv[1] == 'drive':
        import ready_drive as rd
        import run_route
        who = sys.argv[4] if len(sys.argv) > 4 else 'expert'
        if who != 'expert':
            with_weights(who)
        run_route.Sensors, run_route.observe, run_route.Endpoint = rd.Sensors, rd.observe, rd.Hands
        run_route.workers, run_route.Inertial, run_route.drive = rd.nobody, lambda *a: None, drive_recorded(who)
        run_route.TM_PORT = int(os.environ.get('READY_TM', run_route.TM_PORT))
        spec = {k: v for k, v in json.loads(Path(sys.argv[3]).read_text()).items() if k != 'driver'}
        run_route.main(0, Path(sys.argv[2]).resolve(), spec)
    else:
        from ready_train import train
        groups = [[Path(f) for f in g.split(',')] for g in sys.argv[7:]]
        train(sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), Path(sys.argv[5]), groups, None if sys.argv[6] == '-' else sys.argv[6])
