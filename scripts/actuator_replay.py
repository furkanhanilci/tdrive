"""Plant-only CARLA identification. Fixed replay of steering, demand and BRK; no traffic score."""
from stimulus import Traffic
import csv, gzip, json, math, os, sys, time
from pathlib import Path
import numpy as np
from sensors import Sensors, discard
from stimulus import road
from world_setup import connect, prepare, carla
from control import Writer
from release import Transfer

def trial(w,items,sc,arm,output):
    source=Path('../thesis_v3/records/trial2')/f'Town04_107_307_156_50_{sc}_full.json.gz'
    with gzip.open(source) as f:_,samples=json.load(f)
    brk=[i for i,r in enumerate(samples) if r['info']['emergency']]
    start=road(w,107,156)[0]
    ego=w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),start)
    items.append(ego)
    traffic=Traffic(w,items,sc,road(w,107,156)[1],307)
    contacts=[]
    sensor=w.spawn_actor(w.get_blueprint_library().find("sensor.other.collision"),carla.Transform(),attach_to=ego)
    items.append(sensor)
    sensor.listen(lambda msg: contacts.append(msg.frame))
    hist=[]
    rig=Sensors(w,ego,items)
    for _ in range(12):frame=w.tick()
    driver=Writer('plant-'+sc+'-'+arm)
    servo=Transfer()
    engaged=False
    with output.open('x') as f:
        log=csv.writer(f)
        log.writerow('n,frame,v,a,gear,gas,brake,brk,want,ref,needed_jerk,us'.split(','))
        for n,sample in enumerate(samples[:max(brk)+51]):
            traffic.tick(n,ego)
            imgs,raw,_=rig.read(frame)
            vel=ego.get_velocity()
            acc=ego.get_acceleration()
            rot=ego.get_transform().rotation
            h=math.radians(rot.yaw)
            v=math.hypot(vel.x,vel.y)
            a=acc.x*math.cos(h)+acc.y*math.sin(h)
            pos=ego.get_location()
            hist.append([pos.x,pos.y,h,vel.x,vel.y,acc.x,acc.y])
            if n-min(brk) in (-30,-20,-10,0) and arm=='recorded' and os.getenv('ASTRA_CAPTURE')=='1':
                np.savez(f'.local/scene_{sc}_{min(brk)-n}.npz',*imgs,radar=np.frombuffer(raw,dtype=np.float32),hist=np.array(hist[-31::2]),frame=frame)
            gear=ego.get_control().gear
            info=sample['info']
            gas,steer,brake=info['cmd']
            emergency=info['emergency']
            t=time.monotonic_ns()
            if arm=='slew' and not engaged and (emergency or (v<1. and info['want']<-.4 and n>0)):
                engaged=True
                prev=ego.get_control()
                servo.u=prev.throttle-prev.brake
                servo.ref=a
                print(sc,'engagement',n,v,a,servo.u,flush=True)
            if (arm=='transfer' and n>=min(brk)) or (arm=='slew' and engaged):
                u=servo.step(v,a,gear,info['want'],rot.pitch,emergency,info['reason']=='shield' and not emergency)
                gas,brake=max(u,0.),max(-u,0.)
            if emergency and (gas or brake!=.95):raise RuntimeError('BRK')
            r=driver.send(n,t,(gas,steer,brake),info['reason']=='primary')
            if not r['accepted'] or r['seq']!=n or r['ratio']!=info['ratio']:raise RuntimeError('writer mismatch')
            us=(time.monotonic_ns()-t)/1000
            gas,steer,brake=r['cmd']
            ego.apply_control(carla.VehicleControl(throttle=gas,steer=steer,brake=brake,
                              manual_gear_shift=r['ratio'] is not None,gear=r['ratio'] or 0))
            log.writerow((n,frame,v,a,gear,gas,brake,int(emergency),info['want'],servo.ref,
                          servo.diag.get('needed_jerk',''),us))
            frame=w.tick()
    print(output,len(rig.frames),'contacts',contacts,flush=True)

if __name__=='__main__':
    assert os.environ['CARLA_PORT']=='28940' and os.environ.get('ASTRA_GEAR')=='pilot3'
    for sc in ['occluded_ped','lead_resume']:
        for arm in (sys.argv[2:] or ('recorded','transfer')):
            if arm not in ('slew','recorded','transfer'):raise ValueError(arm)
            dst=Path('reports/astra')/f'{sys.argv[1]}_{sc}_{arm}.csv'
            if dst.exists():raise FileExistsError(dst)
            w=prepare(connect(),'Town04',307,False)
            items=[]
            try:trial(w,items,sc,arm,dst)
            finally:discard(w,items)
