"""Build an empirical actor response model. Offline only. No map, image or point cloud."""
import json, hashlib, pickle
from pathlib import Path
import numpy as np
from scipy.spatial.transform import Rotation
from scipy.spatial import cKDTree

from future_world import SCALE,K

def examples(frames):
    rotations=np.array([f['ego2global_rotation'] for f in frames])
    rot=Rotation.from_quat(rotations[:,[1,2,3,0]]).as_matrix()[:,:2,:2]
    origin=np.array([f['ego2global_translation'][:2] for f in frames])
    anns=[f['anns'] for f in frames]
    actors=[dict(zip(a['track_tokens'],a['gt_boxes'][:,:2])) for a in anns]
    for i in range(0,len(frames)-8,4):
        js=range(i+1,i+9)
        dt=np.array([(frames[j]['timestamp']-frames[i]['timestamp'])*1e-6 for j in js])
        if max(abs(dt-np.arange(1,9)*.5))>.04:continue
        a=anns[i]
        valid=[k for k,(t,n,(x,y,*_)) in enumerate(zip(a['track_tokens'],a['gt_names'],a['gt_boxes']))
               if n in ('vehicle','pedestrian','bicycle') and -10<x<65 and abs(y)<18 and all(t in actors[j] for j in js)]
        if not valid:continue
        tokens=np.asarray(a['track_tokens'])[valid]
        yright=rot[i]*[1.,-1.]
        v=np.linalg.norm(frames[i]['ego_dynamic_state'][:2])
        ego=(origin[i+4]-origin[i])@yright
        pos=a['gt_boxes'][valid,:2]*[1,-1]
        vel=a['gt_velocity_3d'][valid,:2]*[1,-1]
        traj=np.stack([(np.array([actors[j][t] for t in tokens])@rot[j].T+origin[j]-origin[i])@yright for j in js],1)
        err=traj-pos[:,None]-vel[:,None]*dt[None,:,None]
        inp=np.c_[pos,vel,np.asarray(a['gt_names'])[valid]!='vehicle',np.tile([v,*ego],(len(pos),1))]
        ok=np.isfinite(inp).all(1)&(np.max(abs(err),axis=(1,2))<50)
        yield np.c_[inp[ok],err[ok].reshape(ok.sum(),16)]

def main():
    cfg=Path('.local/runtime/configs')
    root=Path(json.loads((cfg/'environment.json').read_text())['dataset_root'])/'navsim_logs/mini'
    index=json.loads((cfg/'split_manifest.json').read_text())['navsim_mini']['logs']
    from session_split import partition
    index, _ = partition(index)
    bank={}
    for split in ['train','calibration','validation']:
        rows=[]
        for m in index:
            if m['split']!=split:continue
            b=(root/(m['log']+'.pkl')).read_bytes()
            if hashlib.sha256(b).hexdigest()!=m['sha256']:raise ValueError('log hash')
            rows.extend(examples(pickle.loads(b)))
        bank[split]=np.vstack(rows).astype('f')
        print(split,len(bank[split]),flush=True)
    mem=bank['train']
    tree=cKDTree(mem[:,:8]/SCALE)
    report={'protocol':'session_v1','train':len(mem),'neighbors':K}
    for split in ['calibration','validation']:
        a=bank[split]
        near=tree.query(a[:,:8]/SCALE,k=K)[1]
        residual=mem[near,8:].reshape(len(a),K,8,2).mean(1)
        target=a[:,8:].reshape(-1,8,2)
        if split=='calibration':
            gain=min((0.,.25,.5,.75,1.),key=lambda g:np.linalg.norm(target-g*residual,axis=2).mean())
        def metrics(g):
            e=np.linalg.norm(target-g*residual,axis=2)
            return dict(ADE=float(e.mean()),FDE=float(e[:,-1].mean()),p95=float(np.percentile(e,95)))
        report[split]=dict(n=len(a),cv=metrics(0.),response=metrics(gain))
    path=Path('.local/m26.npz')
    np.savez(path,memory=mem,gain=gain)
    report.update(gain=gain,sha256=hashlib.sha256(path.read_bytes()).hexdigest())
    print(report)
    Path('reports/astra/world_fit.json').write_text(json.dumps(report,indent=2)+'\n')

if __name__=='__main__':main()
