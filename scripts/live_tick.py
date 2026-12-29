"""One sensor-to-actuator integration intervention in an isolated, synchronous CARLA world."""
import json,math,os,subprocess,sys,time,tempfile,fcntl
import numpy as np
from pathlib import Path
from stimulus import road,Traffic
from sensors import Sensors,discard
from world_setup import connect,prepare,carla
from control import Writer
from release import identify_pedal

def intervention(client,w,items,world,out):
    spawn,route=road(w,107,156)
    ego=w.spawn_actor(w.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),spawn)
    items.append(ego)
    traffic=Traffic(w,items,"queue",route,307)
    rig=Sensors(w,ego,items)
    writer=Writer('astra-intervention')
    for _ in range(12):frame=w.tick()
    snapshots=[]
    history=[]
    u=0.
    bench=out.with_suffix('.approach.csv')
    bench.write_text('n,frame,v,a,gear,actual_pedal\n')
    for n in range(240):
        traffic.tick(n,ego)
        imgs,raw,_=rig.read(frame)
        pos=ego.get_location()
        rot=ego.get_transform().rotation
        yaw=math.radians(rot.yaw)
        vel=ego.get_velocity()
        acc=ego.get_acceleration()
        v=math.hypot(vel.x,vel.y)
        history.append([pos.x,pos.y,yaw,vel.x,vel.y,acc.x,acc.y])
        a=acc.x*math.cos(yaw)+acc.y*math.sin(yaw)
        u=ego.get_control().throttle-ego.get_control().brake
        with bench.open('a') as f:
            print(n,frame,v,a,ego.get_control().gear,u,sep=',',file=f)
        snapshots.append(dict(frame=frame,radar=np.frombuffer(raw,dtype=np.float32),hist=np.array(history[-31::2]),
                         last_u=u,a=a,pitch=rot.pitch,gear=ego.get_control().gear,r=math.radians(ego.get_angular_velocity().z),
                         vy=vel.y*math.cos(yaw)-vel.x*math.sin(yaw),**{f'arr_{k}':im for k,im in enumerate(imgs)}))
        if len(snapshots)>31:snapshots.pop(0)
        if n>=60 and 11.8<=v<=50/3.6:
            break
        # Bench stimulus only. All physical approach samples are reported.
        u=identify_pedal(v,a,ego.get_control().gear,u)
        auth=writer.send(n,time.monotonic_ns(),(max(0.,u),0.,max(0.,-u)),True)
        if not auth['accepted']:raise RuntimeError(auth)
        reply=client.apply_batch_sync([carla.command.ApplyVehicleControl(ego.id,carla.VehicleControl(throttle=auth['cmd'][0],brake=auth['cmd'][2]))],False)
        if reply[0].error:raise RuntimeError(reply[0].error)
        frame=w.tick()
    else:raise RuntimeError('speed precondition')
    print('initialized',frame,n,v,'automatic gear',ego.get_control().gear,flush=True)
    if '--approach-only' in sys.argv:return
    with tempfile.TemporaryDirectory(dir='.local') as tmp:
        for i in (30,20,10,0):np.savez(Path(tmp)/f'scene_occluded_ped_{i}.npz',**snapshots[-1-i])
        env=dict(os.environ,ASTRA_INPUT_DIR=str(Path(tmp).resolve()),CUDA_VISIBLE_DEVICES='')
        start=time.monotonic_ns()
        subprocess.run([env['PY'],'scripts/resident_probe.py',world,out],env=env,check=True)
        with subprocess.Popen(['taskset','-c','12-15',env['PY'],'-u','scripts/policy_replay.py',out,'--live','--audit'],env=env,stdout=subprocess.PIPE) as policy:
            result=policy.stdout.readline()
            if not result:raise RuntimeError(('no authorized command',policy.wait()))
            val=json.loads(result)
            if w.get_snapshot().frame!=frame or val['frame']!=frame:raise RuntimeError('STALE_DROP')
            # M22/M15 runs on the simulator client. Preserve separate clocks for IPC and worker exit.
            opened=time.monotonic_ns()
            auth=writer.send(n,opened,val['cmd'],not val['emergency'],receipt=val['reference'],gen_id=frame)
            if not auth['accepted'] or auth['ratio'] is not None:raise RuntimeError(auth)
            gas,steer,brake=auth['cmd']
            cmd=carla.VehicleControl(throttle=gas,steer=steer,brake=brake)
            reply=client.apply_batch_sync([carla.command.ApplyVehicleControl(ego.id,cmd)],False)
            if reply[0].error:raise RuntimeError(reply[0].error)
            sent=time.monotonic_ns()
            nxt=w.tick()
            rig.read(nxt)
            if policy.wait()!=0:raise RuntimeError('controller exit')
    actual=ego.get_control()
    matched=nxt==frame+1 and np.allclose([actual.throttle,actual.steer,actual.brake],auth['cmd'],atol=1e-5,rtol=0)
    print('CARLA readback',nxt,frame,auth['cmd'],actual.throttle,actual.steer,actual.brake,flush=True)
    post=ego.get_acceleration()
    realized=post.x*math.cos(yaw)+post.y*math.sin(yaw)
    result=dict(stimulus="queue",ax_after=realized,jerk=(realized-a)/.05,decision=val,writer=auth,frame_after=nxt,actual=[actual.throttle,actual.steer,actual.brake],
                speed_after=ego.get_velocity().length(),writer_apply_ms=(sent-opened)/1e6,
                controller_to_apply_ms=(sent-val['gate_start'])/1e6,wall_ms=(sent-start)/1e6)
    (out/'intervention.json').write_text(json.dumps(result,allow_nan=False,indent=2))
    if not matched:raise RuntimeError('actuator mismatch')
    print('matched',auth['source'],nxt,auth['cmd'])

if __name__=='__main__':
    if os.getenv('ASTRA_GEAR')=='pilot3' or os.getenv('CARLA_PORT')!='28940':raise RuntimeError('isolation')
    if Path(sys.argv[2]).exists() or Path(sys.argv[2]).with_suffix('.approach.csv').exists():raise FileExistsError(sys.argv[2])
    with open('.local/tick.lock','a') as lock:
        fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
        client=connect()
        w=prepare(client,'Town04',307,False)
        items=[]
        try:intervention(client,w,items,sys.argv[1],Path(sys.argv[2]))
        finally:
            discard(w,items)
            items.clear()
            time.sleep(.4)
