"""Read-only score reconstruction. No calibration, model selection or training."""
import hashlib, json, collections, pickle
from pathlib import Path
import numpy as np
import pandas as pd
import torch
from scipy.special import expit, logit
from sklearn.metrics import f1_score
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from experiments import e4_e5_real_navsim_semantics as m, e6_real_navsim_cvar_ppo as rl

O=Path('outputs/figures/audit_astra')
D=Path('configs/split_manifest.json').read_bytes()
assert hashlib.sha256(D).hexdigest()==json.load(open('configs/protocol_lock.json'))['split_manifest_sha256']
L=json.loads(D)['navsim_mini']['logs']
assert len(L)==len({r['log'] for r in L})==len({r['sha256'] for r in L})==62
sessions=collections.defaultdict(set)
tokens=collections.defaultdict(set)
data=[]
for r in L:
    sessions[r['log'].rsplit('_',2)[0]].add(r['split'])
    b=(m.LOGS_DIR/(r['log']+'.pkl')).read_bytes()
    assert hashlib.sha256(b).hexdigest()==r['sha256']
    fs=pickle.loads(b)
    assert len(fs)==r['frames']
    for f in fs:
        tokens[f['token']].add(r['split'])
    if r['split']=='test':
        for i in range(3,len(fs)-8,6):
            data.append((*m._encode_causal_past_features(fs,i),[m._classify_frame(fs[i+2*h]) for h in range(5)]))
print('logs',collections.Counter(r['split'] for r in L),'tokens',len(tokens),'overlap',sum(len(v)>1 for v in tokens.values()),'sessions spanning splits',{k:sorted(v) for k,v in sessions.items() if len(v)>1})
C=Path('outputs/checkpoints')
def read(name):
    file=C/name
    print(name,hashlib.sha256(file.read_bytes()).hexdigest())
    return torch.load(file,map_location='cpu',weights_only=True)
ck=read('m05_autoe2e_navsim.pt')
vh,eg,y=map(np.stack,zip(*data))
head,_=m.build_upstream_horizon_head()
cls=torch.nn.Linear(ck['out_dim'],6)
head.load_state_dict(ck['head_state'])
cls.load_state_dict(ck['cls_head_state'])
with torch.inference_mode():
    x=(torch.tensor(vh)-ck['vh_mean'])/ck['vh_std']
    z=(torch.tensor(eg)-ck['eg_mean'])/ck['eg_std']
    p=cls.eval()(head.eval()(x,z).horizon_tokens).softmax(-1).numpy()
pred=p.argmax(-1)
correct=(pred==y).astype(int)
raw=p.max(-1)
cal=expit(ck['platt_coef']*logit(raw.clip(1e-6,1-1e-6)).astype(float)+ck['platt_intercept'])
print('F1 by horizon', [f1_score(y[:,i],pred[:,i],average='macro') for i in range(5)])
print('F1 horizon-only swap', [f1_score(y[:,i],pred[:,(i+2)%5],average='macro') for i in range(5)])
print('M06',m.eval_m06_on_real_test_scenes(y[:,0],pred[:,0]))
rows=[]
fig,axs=plt.subplots(1,5,figsize=(14,3.6),layout='constrained',sharey=True)
for h in [0,1,2,3,4,None]:
    for variant,P,col in [('Raw',raw,'#a84d00'),('Platt',cal,'#006492')]:
        s=P[:,h].ravel()
        yy=correct[:,h].ravel()
        ace=sum(abs(np.sum(s[i]-yy[i])) for i in np.array_split(np.argsort(s),10))/len(s)
        q=np.where(yy,s,1-s)
        rows.append(dict(horizon=h if h!=None else 'all',variant=variant,n=len(s),accuracy=yy.mean(),
                     brier=np.mean((s-yy)**2),nll=-np.log(q.clip(1e-15)).mean(),ace10=ace,
                     **{f'ece{k}':m._compute_ece(s,yy,k)[0] for k in (5,10,15,30)}))
        if h is None:continue
        ax=axs[h]
        bins=m._compute_ece(s,yy)[1]
        ax.plot([b[3] for b in bins],[b[4] for b in bins],marker='o' if variant=='Raw' else 's',ms=4,label=variant,c=col)
        ax.set(xlim=(0,1),ylim=(0,1),xlabel='Top confidence',title=f'{h} s')
    if h is not None:ax.plot([0,1],[0,1],c='grey',ls='--',lw=1)
axs[0].set_ylabel('Observed accuracy')
axs[0].legend()
fig.suptitle('M05  /  NAVSIM mini  ·  12 held-out logs, 1,610 scenes per horizon, 10 bins')
fig.savefig(O/'rl_calibration.png',dpi=300)
df=pd.DataFrame(rows)
print(df.to_string(index=False));df.to_csv(O/'rl_calibration.csv',index=False)
ck=read('m11_cvar_ppo_navsim.pt')
print('Checkpoint metadata', {k:v for k,v in ck.items() if 'state_dict' not in k})
eps=rl.build_real_navsim_episodes(('test',))
print('n episodes',len(eps))
# Diagnostic fixed-weight replay. No search, no selection. Preserve historical feedback only for reconstruction.
@torch.inference_mode()
def replay(policy,delay):
    costs=[]
    col=torch.zeros(len(eps))
    hidden=None
    totals=np.zeros(len(eps))
    prog=np.zeros(len(eps))
    coll=np.zeros(len(eps))
    for t in range(12):
        def get(k):return torch.from_numpy(np.stack([e[t][k] for e in eps]))
        fb=torch.stack([torch.clamp(costs[t-delay]/5,max=1) if t>=delay else torch.zeros_like(col),col],1)
        a=policy.act(get('cands'),torch.ones(len(eps),6,dtype=torch.bool),get('claims'),fb,hidden,deterministic=True)
        hidden=a['next_hidden']
        def sel(k):return get(k)[torch.arange(len(eps)),a['j']]
        c=sel('costs')*(1-0.25*torch.clamp(-a['action'][:,0],min=0))
        costs.append(c)
        totals+=c.numpy()
        col=sel('collisions')
        coll+=col.numpy()
        prog+=sel('progress').numpy()
    return totals,prog*100/12,coll>0
def cvar(x):
    q=np.quantile(x,.9,method='inverted_cdf')
    return q+np.maximum(x-q,0).mean()*10
rows=[]
for delay in (1,4):
    for i,sd in enumerate(ck['seed_state_dicts']):
        pol=rl.HybridRiskPolicy(rl.HybridPPOConfig(**ck['cfg']))
        pol.load_state_dict(sd)
        cost,progress,collision=replay(pol.eval(),delay)
        print('feedback delay',delay,'seed index',i,'CVaR90',cvar(cost),'progress',progress.mean(),'collision',collision.mean())
        rows.append(pd.DataFrame(dict(delay=delay,seed=i,episode=np.arange(len(eps)),cost=cost,progress=progress,collision=collision)))
    d=pd.concat(rows[-3:])
    print('pooled',delay,cvar(d.cost.to_numpy()),d.progress.mean(),d.collision.mean())
pd.concat(rows).to_csv(O/'rl_replay.csv',index=False)
rng=np.random.default_rng(902)
for n in (48,797,2391):
    x=rng.exponential(size=(1000,n))
    q=np.quantile(x,.9,method='inverted_cdf',axis=1)
    cv=q+np.maximum(x-q[:,None],0).mean(axis=1)*10
    print('exponential CVaR n',n,'bias',cv.mean()-(1+np.log(10)),'sd',cv.std())
