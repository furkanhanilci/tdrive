"""Read-only replay of three policy states, without model selection."""
import torch, numpy as np, pandas as pd
from experiments import e6_real_navsim_cvar_ppo as m
torch.set_num_threads(2)
ck=torch.load('outputs/checkpoints/m11_cvar_ppo_navsim.pt',map_location='cpu',weights_only=True)
print(list(ck),flush=True)
pol=m.HybridRiskPolicy(m.HybridPPOConfig(**ck['cfg'])).eval()
ep=m.build_real_navsim_episodes(('test',))
records=[]
with torch.inference_mode():
 for seed,sd in enumerate(ck['seed_state_dicts']):
  pol.load_state_dict(sd)
  r=m.rollout_policy(pol,ep,device='cpu',deterministic=True,seed=999)
  records.append(pd.DataFrame(dict(seed=seed,cost=r['ep_costs'],prog=r['ep_progs'],coll=r['ep_colls'])))
f=pd.concat(records);f.to_csv('outputs/figures/audit_astra/atlas_tail.csv',index_label='episode')
for seed,x in list(f.groupby('seed'))+[('pool',f)]:
 a=x.cost.to_numpy();q,cv,n=m._cvar(a,.9)
 print(seed,len(a),q,cv,n,a[a>=q].mean(),x.prog.mean(),x.coll.mean())
rng=np.random.default_rng(51)
a=f.cost.to_numpy().reshape(3,-1)
b=np.array([m._cvar(a[:,rng.integers(0,a.shape[1],a.shape[1])].ravel(),.9)[1] for _ in range(2000)])
print('paired episode bootstrap ignoring within log dependence',b.mean(),b.std(),np.quantile(b,[.025,.975]))
print('checkpoint seed metadata',ck.get('best_seed_idx'),ck.get('seed_cvar_90'),ck.get('selection_split'))
