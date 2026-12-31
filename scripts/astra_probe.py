"""One profile per invocation. No reuse of neural workers across trials."""
import json,os,subprocess,sys,time
from pathlib import Path
from residency import Profile,exclusive,environment
def probe(name,world=None):
    options={'vision':('recogdrive',1,'astra_bench.py',{'rtdetr','depth','ssd','sam2','dino','m05'}),
             'flow':('qwen_drive',0,'astra_flow.py',{'flow'}),
             'internvl':('recogdrive',0,'astra_intern.py',{'internvl'}),
             'heads':('recogdrive','0,1','astra_intern.py',{'internvl','dit'})}
    env,gpu,script,roles=options[name]
    if world is not None:roles=roles|{'carla'}
    # One integrated perception benchmark or conditioned planner probe.
    if world is None and name in ('vision','heads'):raise ValueError('requires V4 simulation profile')
    profile=Profile(roles,offline=world is None)
    print(json.dumps(dict(profile=name,roles=sorted(roles),dtype=profile.dtype)),flush=True)
    with exclusive(world):
        with subprocess.Popen([f'.local/runtime/envs/{env}/bin/python','-u','scripts/'+script,name],
                              env=environment(gpu)) as p:
            try:
                while p.poll() is None:
                    lines=subprocess.check_output(['nvidia-smi','--query-gpu=index,memory.used,memory.free,utilization.gpu',
                                    '--format=csv,noheader,nounits'],text=True)
                    mem=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_gpu_memory',
                                    '--format=csv,noheader,nounits'],text=True)
                    print(json.dumps(dict(t_ns=time.monotonic_ns(),gpus=lines.splitlines(),
                                     proc=[r for r in mem.splitlines() if r.split(',')[0] in (str(p.pid),str(world))])),file=sys.stderr)
                    time.sleep(.12)
            finally:
                if p.poll() is None:p.terminate()
                p.wait()
        if p.returncode:raise SystemExit(p.returncode)
    print('released',flush=True)
if __name__=='__main__':probe(sys.argv[1],int(sys.argv[2]) if len(sys.argv)>2 else None)
