"""Lifecycle and NVML monitoring for one isolated CARLA experiment."""
import ctypes as ct
import os
import time
import json
import signal
import threading
import subprocess
import contextlib
from pathlib import Path
from generation import publish
from residency import environment, exclusive


class Memory(ct.Structure):
    # NVML v2 separates driver reservations from live usage, matching nvidia-smi.
    _fields_=[('version',ct.c_uint)]+[(k,ct.c_ulonglong) for k in ('total','reserved','free','used')]


class Process(ct.Structure):
    _fields_=[('pid',ct.c_uint),('used',ct.c_ulonglong),
              ('gpu_instance',ct.c_uint),('compute_instance',ct.c_uint)]


class Monitor:
    def __init__(self, out):
        self.lib=ct.CDLL('libnvidia-ml.so.1')
        self.call('nvmlInit_v2')
        self.devices=[]
        for i in range(2):
            h=ct.c_void_p()
            self.call('nvmlDeviceGetHandleByIndex_v2',i,ct.byref(h))
            self.devices.append(h)
        self.out=out
        self.stop=threading.Event()
        self.error=None

    def call(self, name, *args):
        status=getattr(self.lib,name)(*args)
        if status:
            raise RuntimeError((name,status))

    def memory(self):
        vals=[]
        for h in self.devices:
            mem=Memory(version=ct.sizeof(Memory) | 2<<24)
            self.call('nvmlDeviceGetMemoryInfo_v2',h,ct.byref(mem))
            vals.append(mem.used/2**20)
        return vals

    def processes(self,pids):
        names={pid:k for k,pid in pids.items()}
        result=[]
        for h in self.devices:
            entries=(Process*128)()
            count=ct.c_uint(len(entries))
            self.call('nvmlDeviceGetComputeRunningProcesses_v3',h,ct.byref(count),entries)
            result.append({names[p.pid]:p.used/2**20 if p.used!=2**64-1 else None
                           for p in entries[:count.value] if p.pid in names})
        return result

    def stream(self,pids):
        try:
            with (self.out/'nvml.jsonl').open('x') as f:
                while not self.stop.is_set():
                    rss={}
                    for name,pid in pids.items():
                        try:
                            rss[name]=int(Path('/proc',str(pid),'statm').read_text().split()[1])*os.sysconf('SC_PAGE_SIZE')/2**20
                        except (FileNotFoundError, ProcessLookupError):
                            continue
                    print(json.dumps(dict(t=time.monotonic_ns(),mib=self.memory(),process_mib=self.processes(pids),rss_mib=rss)),file=f,flush=True)
                    self.stop.wait(.05)
        except Exception as exc:
            self.error=exc


def leaked(before,after,own_before,own_after):
    """Memory left on each card, without what the simulator itself took meanwhile, such as city textures.

    A simulator that shrinks hides nothing: the difference goes both ways. Unknown usage is not subtracted.
    """
    grown=[(b.get('world') or 0.)-(a.get('world') or 0.) if a.get('world') and b.get('world') else 0. for a,b in zip(own_before,own_after)]
    return [b-a-g for a,b,g in zip(before,after,grown)]


@contextlib.contextmanager
def workers(world, out):
    specs=[('flow','qwen_drive',0,'0-3'),('heads','recogdrive','0,1','4-7'),
           ('vision','recogdrive',1,'8-11'),('cpu',None,None,'12-15')]
    if os.environ.get('ASTRA_ARM','').startswith('rb'):
        specs=specs[2:]
    if os.environ.get('ASTRA_PIPELINE')=='1':
        specs.append(('follow',None,None,'16-19'))
    proc={}
    with exclusive(world), contextlib.ExitStack() as stack:
        monitor=Monitor(out)
        before,own=monitor.memory(),monitor.processes(dict(world=world))
        t=None
        try:
            for name,env,gpu,cores in specs:
                cmd=[f'.local/runtime/envs/{env}/bin/python','-u','scripts/continuous_worker.py',name] if env else [
                    os.environ['PY'],'-u','scripts/trajectory_tracker.py' if name=='follow' else 'scripts/continuous_policy.py']
                child=environment(gpu)
                for key in ('ASTRA_BARRIER','ASTRA_GEAR','ASTRA_INPUT_DIR','R','CARLA_PORT','CARLA'):
                    child.pop(key,None)
                child['PYTHONPATH']=os.pathsep.join(str(Path(d).resolve()) for d in ['scripts','src','thesis'])
                proc[name]=subprocess.Popen(['taskset','-c',cores]+cmd,env=child,text=True,
                    stdin=subprocess.PIPE,stdout=stack.enter_context((out/(name+'.log')).open('x')),
                    stderr=stack.enter_context((out/(name+'.err')).open('x')),start_new_session=True)
            pids={name:p.pid for name,p in proc.items()}
            t=threading.Thread(target=monitor.stream,args=(dict(pids,world=world),),daemon=True)
            t.start()
            yield proc
        finally:
            for p in proc.values():
                with contextlib.suppress(BrokenPipeError):
                    p.stdin.close()
            limit=time.monotonic()+15
            for p in proc.values():
                with contextlib.suppress(subprocess.TimeoutExpired):
                    p.wait(max(0,limit-time.monotonic()))
            for sig in [signal.SIGTERM,signal.SIGKILL]:
                for p in proc.values():
                    with contextlib.suppress(ProcessLookupError):
                        os.killpg(p.pid,sig)
                for p in proc.values():
                    with contextlib.suppress(subprocess.TimeoutExpired):
                        p.wait(3)
            if t:
                monitor.stop.set()
                t.join(3)
            after=monitor.memory()
            delta=leaked(before,after,own,monitor.processes(dict(world=world)))
            codes={n:p.poll() for n,p in proc.items()}
            publish(out/'release.json',dict(initial_mib=before,final_mib=after,delta_mib=delta,total_delta_mib=[a-b for a,b in zip(after,before)],codes=codes))
            monitor.call('nvmlShutdown')
            if monitor.error:
                raise monitor.error
            if max(delta)>64 or any(v!=0 for v in codes.values()):
                raise RuntimeError(('worker release',delta,codes))


def wait(proc, paths, deadline):
    while time.monotonic()<deadline:
        if all(p.exists() for p in paths):
            return
        for name,p in proc.items():
            if p.poll() is not None:
                raise RuntimeError(('worker exited',name,p.returncode))
        time.sleep(.0005)
    raise TimeoutError([p.name for p in paths if not p.exists()])
