"""Frozen CPU evaluation. No fitting, checkpoint selection or threshold tuning."""
from pathlib import Path
import json,pickle
import torch
import numpy as np
import pandas as pd
from scipy.special import expit, logit
from sklearn.metrics import f1_score
from experiments import e4_e5_real_navsim_semantics as m
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from PIL import Image
torch.set_num_threads(3)
out=Path("outputs/figures/audit_astra")
s=json.loads(Path('configs/split_manifest.json').read_text())['navsim_mini']['logs']
assert len(set(r['log'] for r in s))==len(s)
rows=[]
for r in sorted(s,key=lambda r:r['log']):
 if r['split']!='test': continue
 with (m.LOGS_DIR/(r['log']+'.pkl')).open('rb') as f: fs=pickle.load(f)
 for i in range(3,len(fs)-8,6):
  rows.append((*m._encode_causal_past_features(fs,i),[m._classify_frame(fs[i+2*h]) for h in range(5)]))
v,e,y=map(np.stack,zip(*rows))
ck=torch.load("outputs/checkpoints/m05_autoe2e_navsim.pt",weights_only=True,map_location="cpu")
head,_=m.build_upstream_horizon_head()
cls=torch.nn.Linear(ck['out_dim'],len(ck['class_names']))
head.load_state_dict(ck['head_state']);cls.load_state_dict(ck['cls_head_state'])
head.eval();cls.eval()
with torch.inference_mode():
 pred=cls(head((torch.tensor(v)-ck['vh_mean'])/ck['vh_std'],(torch.tensor(e)-ck['eg_mean'])/ck['eg_std']).horizon_tokens)
 raw=pred.softmax(-1).numpy()
correct=(raw.argmax(-1)==y).astype(int)
conf=raw.max(-1).astype(float)
cal=expit(ck['platt_coef']*logit(conf.clip(1e-6,1-1e-6))+ck['platt_intercept'])
fig,axs=plt.subplots(1,5,figsize=(13,3.3),sharey=True,layout="constrained")
records=[]
for h in [0,1,2,3,4,None]:
 ax=axs[h] if h is not None else None
 if ax:
  ax.set(xlim=(0,1),ylim=(0,1),title=f"{h} s",xlabel="Güven")
  ax.plot([0,1],[0,1],':',color='grey')
 for label,prob,color in [('Ham',conf,'#D55E00'),('Platt',cal,'#0072B2')]:
  p,c=(prob[:,h],correct[:,h]) if ax else (prob.ravel(),correct.ravel())
  brier=((p-c)**2).mean()
  pp=p.clip(1e-12,1-1e-12)
  nll=-(c*np.log(pp)+(1-c)*np.log1p(-pp)).mean()
  for b in [5,10,15,20,30]:
   ece,bins=m._compute_ece(p,c,b)
   ace=sum(abs((p[g]-c[g]).sum()) for g in np.array_split(p.argsort(kind='stable'),b))/len(c)
   f1=f1_score(y[:,h],raw.argmax(-1)[:,h],average='macro') if ax else None
   records.append(dict(series=label,h=h if ax else 'all',n=len(c),bins=b,ece=ece,ace=ace,nll=nll,brier=brier,f1=f1))
   if b==10 and ax: ax.plot([x[3] for x in bins],[x[4] for x in bins],'-o',color=color,label=label,ms=4)
axs[0].set_ylabel("Doğru tahmin oranı");axs[0].legend()
fig.suptitle("M05  •  12 test logu, 10 eşit genişlikli kutu  |  Boş kutular çizilmedi")
path=out/'atlas_calibration.png'
fig.savefig(path,dpi=300)
assert Image.open(path).info['dpi'][0]>299.9
df=pd.DataFrame(records);df.to_csv(out/'atlas_calibration.csv',index=False)
print(df.query("bins==10 or h=='all'").to_string(index=False))
