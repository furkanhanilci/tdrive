"""Reconstruct frozen sensor evidence. No CARLA or command writer."""
import os, sys, subprocess, time
from pathlib import Path
import numpy as np
from residency import exclusive, environment

def memory():
    return np.array(subprocess.check_output(['nvidia-smi','--query-gpu=memory.used','--format=csv,noheader,nounits'],text=True).split(),int)

if __name__=='__main__':
    root=Path(os.environ['R'])
    if '--child' in sys.argv:
        import surround, astra_bench
        fuse=surround.fuse
        def capture(*args):
            support,instances,stats=fuse(*args)
            np.savez(root/'phase0/bev.npz',support=support,instances=instances)
            return support,instances,stats
        surround.fuse=capture
        astra_bench.vision()
    else:
        with exclusive():
            before=memory()
            print('initial MiB',before,flush=True)
            env=environment(1)
            env['ASTRA_INPUT_DIR']=str(root.parent/'queue_start')
            env.pop('ASTRA_BARRIER',None)
            try:
                subprocess.run(['.local/runtime/envs/recogdrive/bin/python',__file__,'--child'],env=env,check=True,timeout=300)
            finally:
                time.sleep(3)
                after=memory()
                print('final MiB',after,flush=True)
                if (after-before>64).any():raise RuntimeError('memory residue')
