"""Split-isolated, CPU-only diagnostic fine-tune over the historical 3x6 pool."""
from pathlib import Path
import json, pickle, hashlib
import numpy as np
import torch
from torch.nn import functional as F
from scipy.spatial.transform import Rotation
from astra_policy import Selector,features,geometry
from options_head import Options

def examples():
    cfg=Path('.local/runtime/configs')
    root=Path(json.loads((cfg/'environment.json').read_text())['dataset_root'])/'navsim_logs/mini'
    index=json.loads((cfg/'split_manifest.json').read_text())['navsim_mini']['logs']
    from session_split import partition
    index, _ = partition(index)
    pool=Path('.local/runtime/outputs/v2/pool')
    for m in index:
        if m['split']=='test':continue
        b=(root/(m['log']+'.pkl')).read_bytes()
        if hashlib.sha256(b).hexdigest()!=m['sha256']:raise ValueError('log hash')
        frames=pickle.loads(b)[:12]
        obs=frames[3]
        rot=Rotation.from_quat(np.roll(obs['ego2global_rotation'],-1)).as_matrix()[:2,:2]*[1,-1]
        truth=(np.array([f['ego2global_translation'][:2] for f in frames[4:]])-obs['ego2global_translation'][:2])@rot
        v=np.linalg.norm(obs['ego_dynamic_state'][:2])
        a=obs['anns']
        cars=[dict(x=p[0],y=-p[1],kind='pedestrian' if n=='pedestrian' else 'vehicle',label=2 if n=='bicycle' else 3)
              for p,n in zip(a['gt_boxes'],a['gt_names']) if n in ('vehicle','pedestrian','bicycle')]
        for seed in [42,43,44]:
            paths=[]
            for tag in ('planner-rl','ddim2'):
                row=json.loads((pool/f"{tag}_{seed}_{obs['token']}.json").read_text())
                if (row['role'],row['log'],row['ts'],row['token'],row['seed'])!=(m['split'],m['log'],[f['timestamp'] for f in frames[:4]],obs['token'],seed):raise ValueError('split or association')
                paths.extend(np.array(row['pred'])*[1,-1,-1])
            # Straight causal nominal family. No reference poses in any feature.
            paths.extend(geometry(v,np.array([[0.,0.],[60.,0.]]),0.))
            x,c=features(paths,v,cars,0)
            errors=np.linalg.norm(np.array(paths)[:,:,:2]-truth,axis=-1).mean(1)
            avg=truth[3,0]/2
            label=0 if avg<.4 else (1 if avg<v-.5 else 2)
            yield m['split'],x,c,errors,label

def fit():
    torch.manual_seed(307)
    torch.set_num_threads(1)
    rows=list(examples())
    x,c=[torch.cat([r[i] for r in rows]) for i in (1,2)]
    roles=np.array([r[0] for r in rows])
    ade=torch.tensor(np.stack([r[3] for r in rows]),dtype=torch.float32)
    labels=torch.tensor([r[4] for r in rows])
    fam=torch.arange(3).repeat_interleave(6).expand(len(rows),-1)
    net=Selector().net
    with torch.no_grad():
        joint,_,_=net.encode(x,torch.ones_like(fam,dtype=torch.bool),c,torch.zeros(len(rows),2))
        base=net.logit_head(joint).squeeze(-1)
    adapter=Options(joint.size(-1)//2)
    optim=torch.optim.AdamW(adapter.parameters(),lr=.003,weight_decay=.02)
    train=roles=='train'
    calib=roles=='calibration'
    train_t=torch.from_numpy(train)
    target=(-ade).softmax(-1)
    route=(-ade.reshape(-1,3,6).amin(-1)).softmax(-1)
    best=float('inf')
    def loss(z,t):return -(F.log_softmax(z,-1)*t).sum(1).mean()
    for epoch in range(1,81):
        logits,opt,trust=adapter(joint[train],fam[train])
        logits=logits+base[train]
        l=loss(logits,target[train_t])+.25*F.nll_loss(opt.log(),labels[train])-.15*(trust.log()*route[train]).sum(1).mean()
        optim.zero_grad()
        l.backward()
        torch.nn.utils.clip_grad_norm_(adapter.parameters(),1.)
        optim.step()
        if epoch%5==0:
            with torch.no_grad():
                val=loss(base[calib]+adapter(joint[calib],fam[calib])[0],target[calib]).item()
            if val<best:
                best=val
                saved={k:v.detach().clone() for k,v in adapter.state_dict().items()}
                chosen=epoch
    adapter.load_state_dict(saved)
    dst=Path('.local/options.pt')
    torch.save(saved,dst)
    report=dict(protocol='session_v1',epoch=chosen,sha256=hashlib.sha256(dst.read_bytes()).hexdigest(),parameters=sum(p.numel() for p in adapter.parameters()),splits={})
    with torch.no_grad():
        for role in ['train','calibration','validation']:
            m=roles==role
            stats=dict(logs=int(m.sum()/3))
            for name in ['base','full','manager','router','interaction']:
                adjust,_,_=adapter(joint,fam,name)
                logits=base if name=='base' else base+adjust
                idx=logits.argmax(1)
                err=ade.gather(1,idx[:,None])[m].reshape(-1,3).mean(1)
                if name=='full':selected=idx
                stats[name]=dict(ade=err.mean().item(),p90=err.quantile(.90).item(),family=torch.bincount(idx[m]//6,minlength=3).tolist(),
                    changes=int((idx[m]!=base[m].argmax(1)).sum() if name in ('base','full') else (idx[m]!=selected[m]).sum()))
            report['splits'][role]=stats
    Path('reports/astra/options_fit.json').write_text(json.dumps(report,indent=2)+'\n')
    print(report['splits']['validation'])
if __name__=='__main__':fit()
