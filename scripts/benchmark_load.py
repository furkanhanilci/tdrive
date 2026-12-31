"""Independent load test. No changes to the driver, models or placement. No ego actuation."""
import json, os, subprocess, sys, tempfile, time
from pathlib import Path


def publish(**fields):
    print(json.dumps(dict(t=time.monotonic_ns(),**fields),allow_nan=False),flush=True)


def wait_for(path):
    end=time.monotonic()+210
    while not path.exists():
        if time.monotonic()>end:
            raise TimeoutError(path.name)
        time.sleep(.01)


def sensor_load(barrier):
    import numpy as np
    from world_setup import connect,prepare
    from stimulus import road
    from sensors import Sensors,discard
    world=prepare(connect(),'Town04',307,True)
    items=[]
    try:
        start,route=road(world,107,156)
        car=world.spawn_actor(world.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),start)
        items.append(car)
        lead=route[18]
        lead.location.z+=.5
        items.append(world.spawn_actor(world.get_blueprint_library().find('vehicle.lincoln.mkz_2020'),lead))
        rig=Sensors(world,car,items)
        for _ in range(12):
            f=world.tick()
        begin=time.monotonic()
        while not (barrier/'stop').exists():
            if time.monotonic()-begin>240:
                raise TimeoutError('sensor load')
            imgs,radar,_=rig.read(f)
            if len(imgs)!=6 or any(np.ptp(im[:,:,:3])==0 for im in imgs):
                raise ValueError('missing or empty view')
            publish(frame=f,bytes_rgb=sum(x.nbytes for x in imgs),radar_bytes=len(radar))
            if len(rig.frames)==10:
                (barrier/'sensors').touch()
            f=world.tick()
    finally:
        discard(world,items)


def control_load(barrier):
    import numpy as np
    from control import Writer
    from longitudinal import Longitudinal
    from dynamics import Lateral,local_path
    from release import Transfer
    if os.environ['CUDA_VISIBLE_DEVICES'] or 'ASTRA_GEAR' in os.environ:
        raise ValueError('CPU isolation')
    item=json.loads(Path('reports/astra/live19/intervention.json').read_text())['decision']
    v,a=item['v'],item['ax_measured']
    path=np.array(item['path'])
    lane=local_path(np.vstack(([0.,0.],path[:,:2])),[0.,0.,0.])
    controller,lateral,writer=Longitudinal(),Lateral(),Writer('cpu-probe')
    (barrier/'control').touch()
    wait_for(barrier/'run')
    due=time.monotonic_ns()
    for n in range(3600):
        if (barrier/'stop').exists():
            return
        time.sleep(max(0,(due-time.monotonic_ns())*1e-9))
        start=time.monotonic_ns()
        # Independent replay of the same accepted trajectory with a fixed test state.
        want,margin=controller.track(path,v,a,46.,0.)
        steer,delta=lateral.command(lane,v,0.,0.,0.,want,False)
        ay=v*v*np.tan(delta)/2.86
        if (ay/3.2)**2+(want/(3.5 if want>=0 else 6.5))**2>1 or margin<.25:
            raise ValueError('control envelope')
        servo=Transfer()
        servo.u=.71563637
        pedal=servo.handoff(v,a,3,want,0.,False)
        reply=writer.send(n,start,(max(pedal,0),steer,max(-pedal,0)),True,
                          receipt=item['reference'],gen_id=n)
        done=time.monotonic_ns()
        if not reply['accepted']:
            raise ValueError('return-only writer')
        publish(n=n,start=start,end=done,ms=(done-start)/1e6,with_wait_ms=(done-due)/1e6)
        due+=50000000
    raise TimeoutError('control load')


def copy_load(barrier):
    import torch
    for a in (0,1):
        if not torch.cuda.can_device_access_peer(a,1-a):
            raise RuntimeError('P2P unavailable')
    sizes=((6,8,3),(int(os.environ.get('PROBE_TOKENS',1263)),1536),(6,3,540,960))
    entries=[]
    for shape in sizes:
        host=torch.empty(shape,dtype=torch.bfloat16,pin_memory=True)
        for a in (0,1):
            src=torch.ones(shape,dtype=torch.bfloat16,device=f'cuda:{a}')
            dst=torch.zeros_like(src,device=f'cuda:{1-a}')
            entries.append((a,src,dst,host))
    def sync():
        for k in (0,1):
            torch.cuda.synchronize(k)
    def copy(entry,host_route):
        a,src,dst,host=entry
        if host_route:
            host.copy_(src,non_blocking=True)
            torch.cuda.synchronize(a)
            dst.copy_(host,non_blocking=True)
        else:
            dst.copy_(src,non_blocking=True)
        sync()
    for entry in entries:
        for stage in [False,True]:
            copy(entry,stage)
            if not torch.equal(entry[2],torch.ones_like(entry[2])):
                raise ValueError('copy mismatch')
    (barrier/'copy').touch()
    wait_for(barrier/'run')
    for repeat in range(5000):
        for entry in (entries if repeat%2 else reversed(entries)):
            for stage in (bool(repeat%2),not repeat%2):
                if (barrier/'stop').exists():
                    return
                start=time.monotonic_ns()
                copy(entry,stage)
                end=time.monotonic_ns()
                publish(start=start,end=end,src=entry[0],size=entry[1].numel()*2,host=stage,ms=(end-start)/1e6)
    raise TimeoutError('copy load')


def run(world,out):
    from contextlib import ExitStack
    from residency import environment,exclusive,inventory,FULL,Profile
    from resident_probe import query
    Profile(FULL)
    out.mkdir()
    ids={uuid:int(i) for uuid,i in query('gpu','uuid,index')}
    py=os.environ['PY']
    with exclusive(world),tempfile.TemporaryDirectory(dir='.local') as tmp,ExitStack() as stack:
        barrier=Path(tmp).resolve()
        processes={}
        def start(name,python,gpu,cores,args):
            processes[name]=subprocess.Popen(['taskset','-c',cores,python,'-u',*args],
                env=dict(environment(gpu),ASTRA_BARRIER=str(barrier)),
                stdout=stack.enter_context((out/(name+'.jsonl')).open('x')),
                stderr=stack.enter_context((out/(name+'.err')).open('x')))
        try:
            start('sensors',os.environ['CPY'],None,'16-19',[__file__,'sensors'])
            wait_for(barrier/'sensors')
            start('copy',py,'0,1','20-21',[__file__,'copy'])
            start('control',py,None,'12-15',[__file__,'control'])
            for role,env,gpu,cores,script in [('flow','qwen_drive',0,'0-3','flow'),
                     ('heads','recogdrive','0,1','4-7','intern'),('vision','recogdrive',1,'8-11','bench')]:
                start(role,f'.local/runtime/envs/{env}/bin/python',gpu,cores,[f'scripts/astra_{script}.py',role])
            names={v.pid:k for k,v in processes.items()}
            names[world]='carla'
            allowed={'carla':{1},'flow':{0},'heads':{0,1},'vision':{1},'copy':{0,1}}
            deadline=time.monotonic()+210
            while time.monotonic()<deadline:
                for key,p in processes.items():
                    if p.poll() not in (None,0):
                        raise RuntimeError((key,p.returncode))
                apps=[[ids[u],names[int(pid)],int(mem)] for u,pid,mem in query('compute-apps','gpu_uuid,pid,used_gpu_memory') if int(pid) in names]
                if any(i not in allowed[name] for i,name,_ in apps):
                    raise RuntimeError('placement')
                cards=query('gpu','index,memory.used,memory.free,utilization.gpu,pcie.link.gen.current,pcie.link.width.current')
                if not (barrier/'run').exists() and all((barrier/x).exists() for x in processes):
                    if set(inventory())!={p for p,n in names.items() if n in allowed}:
                        raise ValueError('worker inventory')
                    (barrier/'run').touch()
                done=sorted(p.stem for p in barrier.glob('*.done'))
                publish(gpu=cards,workers=apps,started=(barrier/'run').exists(),done=done)
                if done:
                    # End concurrent period at first completed model, before idle residency.
                    (barrier/'stop').touch()
                if len(done)==3:
                    break
                time.sleep(.05)
            else:
                raise TimeoutError('load')
            for proc in processes.values():
                if proc.wait(timeout=30)!=0:
                    raise RuntimeError('exit status')
        finally:
            (barrier/'stop').touch()
            for key,proc in processes.items():
                if key=='sensors':
                    try:proc.wait(timeout=12)
                    except subprocess.TimeoutExpired:pass
                if proc.poll() is None:proc.terminate()
                try:proc.wait(timeout=8)
                except subprocess.TimeoutExpired:
                    proc.kill()
                    proc.wait()


if __name__=='__main__':
    if 'ASTRA_BARRIER' in os.environ:
        {'copy':copy_load,'sensors':sensor_load,'control':control_load}[sys.argv[1]](Path(os.environ['ASTRA_BARRIER']))
    else:
        run(int(sys.argv[1]),Path(sys.argv[2]))
