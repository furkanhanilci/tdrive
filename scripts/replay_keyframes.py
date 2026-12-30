"""CPU-only, writer-free decision probes. Reproduce each M11 receipt before comparisons."""
import csv
import json
import os
from pathlib import Path
import sys
import tempfile
import numpy as np
import torch
import continuous_policy as policy
from experiment_arms import ARMS
from future_world import Response, fingerprint
from mask_link import corridor_support
from generation import publish


def run(folder):
    if os.environ.get('CUDA_VISIBLE_DEVICES')!='':
        raise RuntimeError('CPU only')
    os.environ['ASTRA_PIPELINE']='1'
    torch.set_num_threads(1)
    model=Response('cpu')
    original=policy.receive
    root=folder/'replay'
    frames=sorted(int(p.name) for p in root.iterdir() if p.is_dir())
    if not frames:raise ValueError('no replay data')
    records={}
    for arm in (*ARMS[:9],'flow_shift','dit_shift'):
        os.environ['ASTRA_ARM']=arm if arm in ARMS else 'full'
        agent=policy.Episode()
        for frame in frames:
            ref=json.loads((folder/f'{frame}.json').read_bytes())
            source=root/str(frame)
            def resolve(path,deadline):
                if path.name!='world.json':
                    return original(path,deadline)
                req=json.loads((path.parent/'forecast.json').read_bytes())
                pools,tracks=req['pools'],req['tracks']
                bev=np.load(source/'bev.npy')
                paths=np.concatenate([pools[k] for k in ('flow','dit','geo')])
                packet=ref['world'].copy()
                new=dict(risk=None if arm=='no_m26' else model.prepare(pools,tracks,req['speed'])().tolist(),
                         fingerprint=fingerprint(frame,pools,tracks),bev=corridor_support(*bev,paths))
                if arm=='full' and any(not np.allclose(new[k],packet['world'][k]) for k in ('risk','bev')):
                    raise RuntimeError('reconstruction error')
                return dict(packet,world=new)
            with tempfile.TemporaryDirectory(dir='/dev/shm') as d:
                tmp=Path(d)
                for f in source.glob('*.npz'):
                    (tmp/f.name).symlink_to(f.resolve())
                for key in ('input','tracks','flow','dit','scores','horizons'):
                    packet=ref[key].copy()
                    if arm==key+'_shift':
                        path=np.array(packet[key])
                        path[:,:,1]+=np.linspace(.025,.2,8)
                        packet[key]=path.tolist()
                    publish(tmp/(key+'.json'),packet)
                policy.receive=resolve
                try:
                    agent.decide(tmp)
                finally:
                    policy.receive=original
                got=json.loads((tmp/'decision.json').read_bytes())
            base=ref['decision']
            cmd=np.array([got['vcu'][k]-base['vcu'][k] for k in ('speed','acceleration','steer')])
            if arm=='full' and (max(abs(cmd))>1e-6 or got['reference']!=base['reference']):
                raise RuntimeError(('M11 or request drift',frame,cmd))
            a,b=got['attempts'][-1],base['attempts'][-1]
            records[arm,frame]=[frame,arm,base['speed'],int((a['source'],a['index'])!=(b['source'],b['index'])),*cmd]
    out=csv.writer(sys.stdout,lineterminator='\n')
    out.writerow(['frame','intervention','speed_mps','changed_choice','delta_v_req_mps','delta_a_req_mps2','delta_steer_rad'])
    out.writerows(records.values())


if __name__=='__main__':
    run(Path(sys.argv[1]))
