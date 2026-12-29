import numpy as np
SCALE=np.array([15,4,5,2,10**-1,5,7,2],dtype=np.float32)
K=32

import hashlib,json
from pathlib import Path
import torch

def fingerprint(frame,pools,tracks):
    h=hashlib.sha256(json.dumps([frame,tracks],sort_keys=True,allow_nan=False).encode())
    for name in ('flow','dit','geo'):
        paths=np.asarray(pools[name],dtype='<f8')
        if paths.shape!=(6,8,3) or not np.isfinite(paths).all():raise ValueError(name)
        h.update(paths.tobytes())
    return h.hexdigest()

class Response:
    """Non-parametric world model. FP32 physical state, no neural weights."""
    def __init__(self,device='cuda'):
        path=Path('.local/m26.npz')
        meta=json.loads(Path('reports/astra/world_fit.json').read_text())
        if hashlib.sha256(path.read_bytes()).hexdigest()!=meta['sha256']:raise ValueError('M26 artifact')
        with np.load(path) as f:
            self.gain=float(f['gain'])
            data=torch.as_tensor(f['memory'],device=device)
        self.scale=torch.as_tensor(SCALE,device=device)
        self.keys=(data[:,:8]/self.scale).contiguous()
        self.errors=data[:,8:].reshape(-1,8,2)
        self.t=torch.arange(1,9,device=device)*.5
        self.xy=torch.tensor([[4.9,2.1],[3.,1.35]],device=device)

    def prepare(self,pools,tracks,speed):
        dev=self.keys.device
        paths=torch.tensor(np.concatenate([pools[k] for k in ('flow','dit','geo')]),device=dev,dtype=torch.float32)
        actors=torch.tensor([[o['x'],o['y'],o['vx'],o['vy'],int(o['kind']=='pedestrian' or o.get('label')==2),speed]
                             for o in tracks],device=dev,dtype=torch.float32).reshape(-1,6)
        if not torch.isfinite(actors).all():raise ValueError('track')
        queries=torch.cat((actors[None].expand(18,-1,-1),paths[:,None,3,:2].expand(-1,len(actors),-1)),2)/self.scale
        nominal=actors[:,None,:2]+actors[:,None,2:4]*self.t[:,None]
        radius=self.xy[actors[:,4].long()]
        def run():
            risks=paths.new_zeros((18,8))
            for i in range(0,len(actors),4):
                sl=slice(i,i+4)
                distances=torch.cdist(queries[:,sl].flatten(0,1),self.keys,compute_mode='donot_use_mm_for_euclid_dist')
                indices=distances.topk(K,largest=False).indices.reshape(18,-1,K)
                predicted=nominal[None,sl,None]+self.gain*self.errors[indices]
                overlap=((predicted-paths[:,None,None,:,:2]).abs()<=radius[None,sl,None,None]).all(-1)
                risks=torch.maximum(risks,overlap.float().mean(2).amax(1))
            return risks
        return run

def validate_response(row,frame,pools,tracks):
    if row['fingerprint']!=fingerprint(frame,pools,tracks):raise ValueError('M26 evidence mismatch')
    risk=np.asarray(row['risk'],float)
    if risk.shape!=(18,8) or not np.isfinite(risk).all() or risk.min()<0 or risk.max()>1:raise ValueError('M26 risk')
    return {(name,j):risk[6*i+j] for i,name in enumerate(('flow','dit','geo')) for j in range(6)}
