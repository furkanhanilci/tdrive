"""Physical GPU assignment. Alternatives run serially in a new OS process."""
from contextlib import contextmanager
from dataclasses import dataclass
import fcntl, os, pathlib, subprocess, time

M03=frozenset(('internvl','gemma4-e2b','gemma4-e4b','qwen-drive'))
VISION=frozenset(('rtdetr','ssd','depth','dino','sam2','surround','m05'))
GPU1=VISION | {'fastsam','efficienttam','dit','world','carla'}
GPU0=M03 | {'flow'}
FULL=VISION | {'flow','dit','world','carla','internvl'}
CPU={'m11','m12','m13','m14','m15','m22','m25','m27','m28','m29','m31','m34','geo','mot','fusion'}
WORKERS={'carla':'simulator','dit':'diffusion','world':'perception','flow':'flow'}
DTYPES={'fp16','bf16'}

@dataclass(frozen=True)
class Profile:
    names:frozenset
    offline:bool=False
    dtype:str='bf16'
    def __post_init__(self):
        n=frozenset(self.names)
        object.__setattr__(self,'names',n)
        if not n or n-(GPU0|GPU1|CPU):raise ValueError('unknown or empty profile')
        if self.dtype not in DTYPES:raise ValueError('neural precision')
        if len(n&M03)>1:raise ValueError('simultaneous VLM')
        if len(n&{'sam2','fastsam','efficienttam'})>1:raise ValueError('mask alternatives')
        if self.offline==('carla' in n):raise ValueError('simulator scope')
        if self.offline and len(n & (GPU0|GPU1))>1:raise ValueError('offline isolation')
    def workers(self):
        plan={}
        for key in sorted(self.names):
            gpu=0 if key in GPU0 else (1 if key in GPU1 else None)
            role='control' if gpu is None else ('vlm' if key in M03 else WORKERS.get(key,'perception'))
            plan.setdefault((role,gpu),[]).append(key)
        return plan

def environment(gpu):
    return dict(os.environ,CUDA_VISIBLE_DEVICES='' if gpu is None else str(gpu),
                CUDA_DEVICE_ORDER='PCI_BUS_ID',HF_HUB_OFFLINE='1',
                PYTORCH_CUDA_ALLOC_CONF='expandable_segments:True',
                PYTORCH_ALLOC_CONF='expandable_segments:True',NVIDIA_TF32_OVERRIDE='0')

def inventory():
    listing=subprocess.check_output(['nvidia-smi','--query-compute-apps=pid,used_gpu_memory',
                                     '--format=csv,noheader,nounits'],text=True)
    active={}
    for l in listing.splitlines():
        pid,mem=l.split(', ')
        root=pathlib.Path('/proc')/pid
        try:
            name=(root/'comm').read_text().strip()
            if name in {'rustdesk','hoptodesk'}:continue
            active[int(pid)]=(name,int(mem))
        except FileNotFoundError:continue
    return active

@contextmanager
def exclusive(world=None):
    with open('.local/profile.lock','a') as fd:
        fcntl.flock(fd,fcntl.LOCK_EX|fcntl.LOCK_NB)
        live=inventory()
        if world is not None:
            if world not in live or b'-carla-rpc-port=28940' not in (pathlib.Path('/proc')/str(world)/'cmdline').read_bytes().split(b'\0'):
                raise RuntimeError('unexpected simulator')
            live.pop(world)
        if live:raise RuntimeError(f'foreign GPU processes: {live}')
        try:
            yield
        finally:
            for _ in range(100):
                if not set(inventory())-{world}:break
                time.sleep(.1)
            else:raise RuntimeError('GPU workers not fully released')
