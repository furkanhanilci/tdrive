"""Co-residency probe only, with a startup barrier before simultaneous inference."""
import time,sys,os,tempfile,subprocess,json
from pathlib import Path
from contextlib import ExitStack
from residency import Profile,environment,exclusive,inventory

def query(table,fields):
    output=subprocess.check_output(['nvidia-smi','--query-'+table+'='+fields,'--format=csv,noheader,nounits'],text=True)
    return [row.split(', ') for row in output.splitlines()]

def run(world,out):
    roles={'carla','flow','internvl','dit','ssd','rtdetr','depth','m05','sam2','dino','world','surround'}
    Profile(roles)
    out.mkdir()
    ids={uuid:int(i) for uuid,i in query('gpu','uuid,index')}
    with exclusive(world),tempfile.TemporaryDirectory(dir='.local') as tmp,ExitStack() as stack:
        barrier=Path(tmp).resolve()
        proc={}
        try:
            for role,env,gpu,cores,script in [('flow','qwen_drive',0,'0-3','flow'),('heads','recogdrive','0,1','4-7','intern'),('vision','recogdrive',1,'8-11','bench')]:
                proc[role]=subprocess.Popen(['taskset','-c',cores,f'.local/runtime/envs/{env}/bin/python','-u',f'scripts/astra_{script}.py',role],
                    env=dict(environment(gpu),ASTRA_BARRIER=str(barrier)),
                    stdout=stack.enter_context((out/(role+'.log')).open('x')),
                    stderr=stack.enter_context((barrier/(role+'.err')).open('x')))
            names={p.pid:k for k,p in proc.items()}
            names[world]='carla'
            stream=stack.enter_context((out/'monitor.jsonl').open('x'))
            deadline=time.monotonic()+300
            while any(p.poll() is None for p in proc.values()):
                if time.monotonic()>deadline:raise TimeoutError('worker')
                if any(p.poll() not in (0,None) for p in proc.values()):raise RuntimeError('worker failed')
                apps=[[ids[u],names[int(pid)],int(mem)] for u,pid,mem in query('compute-apps','gpu_uuid,pid,used_gpu_memory') if int(pid) in names]
                if [1,'carla'] not in [r[:2] for r in apps]:raise RuntimeError('wrong world')
                if any(i not in {'flow':{0},'heads':{0,1},'vision':{1},'carla':{1}}[name] for i,name,_ in apps):raise RuntimeError('placement')
                cards=[list(map(int,r)) for r in query('gpu','index,memory.used,memory.free,utilization.gpu')]
                if all((barrier/k).exists() for k in proc) and not (barrier/'run').exists():
                    if set(inventory())!=set(names):raise RuntimeError('worker set')
                    (barrier/'run').touch()
                print(json.dumps(dict(t=time.monotonic_ns(),gpu=cards,workers=apps,run=(barrier/'run').exists())),file=stream,flush=True)
                time.sleep(.08)
            if not (barrier/'run').exists() or any(p.returncode for p in proc.values()):raise RuntimeError('incomplete')
        finally:
            for k,p in proc.items():
                if p.poll() is None:p.terminate()
                p.wait()
                if p.returncode:
                    (out/(k+'.error')).write_text((barrier/(k+'.err')).read_text()[-1700:])
    (out/'finished.json').write_text(json.dumps(dict(released=True,roles=sorted(roles),full=False))+'\n')
if __name__=='__main__':run(int(sys.argv[1]),Path(sys.argv[2]))
