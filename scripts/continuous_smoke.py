"""Isolated CARLA short-prefix engineering probe, never scored as a complete run."""
import argparse
import collections
import hashlib
import json
import math
import os
import tempfile
import time
from pathlib import Path

import numpy as np
from benchmark_routes import pick_route
from continuous_runtime import workers, wait
from continuous_survey import LOCK
from control import Writer
from generation import publish, nav
from sensors import Sensors, discard
from inertial import Inertial
from stream_audit import StreamAudit
from world_setup import carla, connect, prepare


class Sparse:
    """Evaluator side. Only a single local target leaves this object."""
    def __init__(self, points):
        self.points=points[8::8]
        self.index=0

    def target(self, frame, pose):
        x,y,yaw=pose
        c,s=math.cos(yaw),math.sin(yaw)
        while self.index<len(self.points):
            gx,gy=self.points[self.index]
            dx,dy=gx-x,gy-y
            if math.hypot(dx,dy)<12:
                self.index+=1
                continue
            fwd,side=c*dx+s*dy,c*dy-s*dx
            angle=math.atan2(side,fwd)
            return dict(frame=frame,forward_m=fwd,right_m=side,
                        maneuver='left' if angle<-.35 else 'right' if angle>.35 else 'straight')
        raise ValueError('no sparse target')


def prepare_route(world,spec):
    path=Path(os.environ['CARLA'])/'CarlaUE4/Content/Carla/Maps/OpenDrive'/(spec['town']+'.xodr')
    raw=path.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=spec['map_sha256']:
        raise ValueError('map drift')
    m=carla.Map(spec['town'],raw.decode())
    starts=sorted(m.generate_waypoints(15.),key=lambda p:(p.road_id,p.lane_id,p.s))
    points=[]
    row=pick_route(m,starts,dict(spec,seed=spec['route_seed']),points=points)
    if row['route_sha256']!=spec['route_sha256'] or not points:
        raise ValueError('route drift')
    pose=world.get_map().get_waypoint_xodr(row['road'],row['lane'],row['s']).transform
    pose.location.z+=.6
    return pose,Sparse(points)


def observe(ego,rig,frame,audit,history,route):
    views,raw,_=rig.read(frame)
    capture=time.monotonic_ns()
    imu=rig.inertial.sample(frame)
    health=audit.observe(frame,views,raw)
    if max(health['runs'])>=5:
        raise ValueError('repeat_review')
    tf=ego.get_transform()
    yaw=math.radians(tf.rotation.yaw)
    pos=tf.location
    vel,acc=ego.get_velocity(),ego.get_acceleration()
    history.append([pos.x,pos.y,yaw,vel.x,vel.y,acc.x,acc.y])
    target=route.target(frame,history[-1][:3])
    c,s=math.cos(yaw),math.sin(yaw)
    ctrl=ego.get_control()
    snap=dict(frame=frame,hist=np.array(list(history)[-31::2]),command=nav(target,frame)[2],
              radar=np.frombuffer(raw,dtype=np.float32),a=acc.x*c+acc.y*s,
              r=math.radians(ego.get_angular_velocity().z),vy=vel.y*c-vel.x*s,
              pitch=tf.rotation.pitch,gear=ctrl.gear,last_u=ctrl.throttle-ctrl.brake,
              **{'arr_'+str(i):im for i,im in enumerate(views)})
    return snap,dict(frame=frame,inertial=imu,navigation=target,capture_ns=capture,previous_steer=ctrl.steer),health


def apply(client,world,ego,writer,seq,decision,frame):
    if decision['frame']!=frame or world.get_snapshot().frame!=frame:
        raise RuntimeError('STALE_DROP')
    if decision['emergency'] and decision['cmd'][2]!=.95:
        raise RuntimeError('invalid BRK')
    auth=writer.send(seq,decision['gate_start'],decision['cmd'],not decision['emergency'],
                     receipt=decision['reference'],gen_id=frame)
    if not auth['accepted'] or auth['ratio'] is not None:
        raise RuntimeError(auth)
    gas,steer,brake=auth['cmd']
    cmd=carla.VehicleControl(throttle=gas,steer=steer,brake=brake)
    reply=client.apply_batch_sync([carla.command.ApplyVehicleControl(ego.id,cmd)],False)
    sent=time.monotonic_ns()
    if len(reply)!=1 or reply[0].error:
        raise RuntimeError('CARLA rejected M15')
    nxt=world.tick()
    ctrl=ego.get_control()
    actual=[ctrl.throttle,ctrl.steer,ctrl.brake]
    if nxt!=frame+1 or not np.allclose(actual,auth['cmd'],atol=1e-5,rtol=0):
        raise RuntimeError(('readback',actual,auth))
    return dict(next_frame=nxt,writer=auth,readback=actual,m22_auth_ts=auth['issued'],
                m15_write_ts=auth['written'],apply_ts=sent,fast_ms=(sent-decision['gate_start'])/1e6)


def probe(args):
    raw=Path('scenarios_manifest.json').read_bytes()
    if os.environ['CARLA_PORT']!='28940' or hashlib.sha256(raw).hexdigest()!=LOCK:
        raise ValueError('isolation')
    spec=next(s for s in json.loads(raw)['scenarios'] if s['id']==args.case)
    if not spec['closed'] or not 1<=args.ticks<=spec['steps'] or spec['events'][0]['types']!=['clear']:
        raise ValueError('only clear prefix probes')
    out=args.out
    out.mkdir()
    client=connect()
    world=prepare(client,spec['town'],307,False)
    pose,route=prepare_route(world,spec)
    weather={'glare':carla.WeatherParameters.ClearSunset,'dry':carla.WeatherParameters.ClearNoon,
             'rain':carla.WeatherParameters.HardRainNoon}
    setting=weather[spec['weather']]
    if spec['weather']=='glare':
        setting.sun_azimuth_angle=pose.rotation.yaw%360
        setting.sun_altitude_angle=8.
    world.set_weather(setting)
    items=[]
    try:
        ego=world.spawn_actor(world.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),pose)
        items.append(ego)
        rig=Sensors(world,ego,items)
        rig.inertial=Inertial(world,ego,items)
        contacts=[]
        col=world.spawn_actor(world.get_blueprint_library().find('sensor.other.collision'),
                              carla.Transform(),attach_to=ego)
        items.append(col)
        col.listen(lambda e:contacts.append(e.frame))
        writer=Writer(args.case)
        history=collections.deque(maxlen=31)
        clips=collections.deque(maxlen=31)
        audit=StreamAudit()
        for _ in range(12):
            world.tick()
        for _ in range(31):
            frame=world.tick()
            snap,meta,health=observe(ego,rig,frame,audit,history,route)
            clips.append(snap)
        started=time.monotonic_ns()
        with workers(args.world,out) as proc, (out/'ticks.jsonl').open('x') as f:
            for n in range(args.ticks):
                deadline=time.monotonic()+240
                with tempfile.TemporaryDirectory(dir='/dev/shm') as directory:
                    folder=Path(directory)
                    for age in (0,10,20,30):
                        np.savez(folder/f'scene_occluded_ped_{age}.npz',**clips[-1-age])
                    publish(folder/'input.json',meta)
                    for p in proc.values():
                        print(json.dumps(directory),file=p.stdin,flush=True)
                    wait(proc,[folder/'decision.json'],deadline)
                    decision=json.loads((folder/'decision.json').read_bytes())
                    receipt=apply(client,world,ego,writer,n,decision,frame)
                    frame=receipt['next_frame']
                    past=snap
                    snap,next_meta,next_health=observe(ego,rig,frame,audit,history,route)
                    clips.append(snap)
                    wait(proc,[folder/(name+'.done') for name in proc],deadline)
                    packets={p.name:json.loads(p.read_bytes()) for p in folder.glob('*.done')}
                    if any(p['frame']!=decision['frame'] for p in packets.values()):
                        raise RuntimeError('worker generation mismatch')
                    wall=time.monotonic_ns()
                    record=dict(id=args.case,scope='prefix_only',manifest=LOCK,decision=decision,health=health,
                                input=meta,ax=snap['a'],gear=snap['gear'],jerk=(snap['a']-past['a'])/.05,
                                packets=packets,wall_ns=wall,contacts=contacts[:],**receipt)
                    print(json.dumps(record,allow_nan=False),file=f,flush=True)
                    os.fsync(f.fileno())
                    print(n,frame,receipt['fast_ms'],receipt['readback'],flush=True)
                    if contacts:
                        raise RuntimeError('collision')
                    meta,health=next_meta,next_health
            elapsed=(time.monotonic_ns()-started)/1e9
            publish(out/'prefix.json',dict(id=args.case,ticks=args.ticks,wall_s=elapsed,
                    rtf=args.ticks*.05/elapsed,scope='cold_start_prefix_without_dynamic_actors'))
    finally:
        discard(world,items)


if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('world',type=int)
    parser.add_argument('out',type=Path)
    parser.add_argument('case')
    parser.add_argument('--ticks',type=int,required=True)
    probe(parser.parse_args())
