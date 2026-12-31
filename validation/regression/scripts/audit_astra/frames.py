import json,numpy as np,pandas as pd
from pathlib import Path
import matplotlib.pyplot as plt
d=Path('scripts/audit_astra/live_frames')
out=Path('outputs/figures/audit_astra')
fig,axes=plt.subplots(3,3,figsize=(13,8),layout='constrained')
for ax,name in zip(axes,['C13a','C13b','C4']):
 z=json.load(open(d/(name+'.json')));a=pd.DataFrame(z['rows']);ep=z['ep'];t=a.sim_ns/1e9
 assert np.allclose(t.diff()[1:],.05) and len(t)==ep['steps']
 primary=a.m22_source.eq('primary_acados');dt=(a.command_ns-a.capture_ns)/1e6
 assert not (primary & (~a.m13_accepted | (a.m14_raw_status!=0))).any()
 j=np.diff(a.ax_mps2)/.05
 trans=a.m22_source.to_numpy()[1:]!=a.m22_source.to_numpy()[:-1]
 print(name,'n',len(a),'DS',ep['driving_score'],'speed',ep['mean_speed_mps'],'vlm',ep['vlm_calls'],'M15-rejected',sum(~a.m15_accepted),'source',a.m22_source.value_counts().to_dict(),'M14',a.m14_reason.value_counts().to_dict())
 print('ms p50/95/99/max',np.percentile(dt,[50,95,99,100]),'late',sum(dt>50),'primary beyond 50ms',sum(primary & (dt>50)),'target quantiles',np.percentile(a.target_speed_mps,[0,50,100]),'max throttle',a.throttle.max())
 print('abs jerk 95, switches and non-switches',np.percentile(abs(j),95),[(int(sum(k)),np.percentile(abs(j[k]),95) if k.any() else None) for k in [trans,~trans]])
 ax[0].plot(t,a.speed_mps,label='ego');ax[0].plot(t,a.target_speed_mps,label='target',color='#D55E00');ax[0].set_ylabel(name+'  ·  m/s')
 ax[1].plot(t[1:],j,lw=.9);ax[1].scatter(t[1:][trans],j[trans],color='#D55E00',s=16,label='source switch')
 ax[2].plot(t,dt);ax[2].axhline(50,ls='--',color='#D55E00');ax[2].set_yscale('log')
 for x in ax:x.set_xlabel('Simulation time (s)')
 a.assign(wall_ms=dt).to_csv(out/(name+'.csv'),index=False)
for x,title in zip(axes[0],['Longitudinal speed','Jerk (m/s³)','Host duration (ms, log)']):x.set_title(title)
axes[0,0].legend();axes[0,1].legend()
fig.savefig(out/'frames.png',dpi=300)
