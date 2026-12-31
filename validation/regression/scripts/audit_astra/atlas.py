"""Recompute from recorded episode summaries and matched tokens only."""
import json,pickle
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from PIL import Image
from scipy.stats import trim_mean, wilcoxon
from experiments.carla_extended_campaign import classify_carla_outcome
out=Path('outputs/figures/audit_astra')
rng=np.random.default_rng(798)
tests=[]
def get(p): return json.loads((Path('outputs')/p).read_text())
def save(fig,name):
 p=out/('atlas_'+name+'.png')
 fig.savefig(p,dpi=300,bbox_inches='tight')
 plt.close(fig)
 with Image.open(p) as im: assert min(im.info['dpi'])>=299.9
def compare(name,x,y,group):
 x,y=np.asarray(x),np.asarray(y)
 d=x-y
 assert np.isfinite(d).all()
 groups=[np.flatnonzero(np.asarray(group)==k) for k in sorted(set(group))]
 idx=np.column_stack([rng.choice(g,(20000,len(g))) for g in groups])
 boot=d[idx].mean(1)
 pv=((abs((d*rng.choice([-1,1],size=(50000,len(d)))).sum(1))>=abs(d.sum())-1e-10).sum()+1)/50001
 tests.append(dict(test=name,n=len(d),mean=x.mean(),baseline=y.mean(),iqm=trim_mean(x,.25),diff=d.mean(),
  lo=np.percentile(boot,2.5),hi=np.percentile(boot,97.5),dz=d.mean()/d.std(ddof=1),
  win=(d>0).sum(),tie=(d==0).sum(),loss=(d<0).sum(),paired_PI=((d>0)+0.5*(d==0)).mean(),
  p_perm=pv,p_wilcoxon=wilcoxon(d).pvalue))
nav=[]
fig,axs=plt.subplots(1,2,figsize=(10,4),layout='constrained')
for ax,v in zip(axs,['1.1','2.1.2']):
 rows=get('navsim_n1_navsim_v'+v+'/results.json')['rows']
 base={r['token']:r for r in rows}
 scenes=get('navsim_hetero_dual_navsim_v'+v+'/results.json')['scenes']
 assert len(base)==len(rows)==len(scenes)==len({r['token'] for r in scenes})
 for r in scenes:
  tok=r['token']; b=base[tok]; assert b['log']==r['log']
  info={k.split('_')[0]:r[k]['score'] for k in r if k.startswith(('N8_','N3_','N5_','Oracle_'))}
  info['N4']=r['N4_ReCogDrive_2B_RL_s0']['score']
  nav.append(dict(v=v,token=tok,split=b['split'],tags=b['tags'],N1=b['score'],**info,gap=info['Oracle']-info['N8'],speed=r['ego_speed_mps'],**r['diversity']))
 n=pd.DataFrame(nav).query('v==@v')
 for k in ['N1','N3','N4','N5']: compare('NAV'+v+' N8-'+k,n.N8,n[k],n.split)
 print(v,n.groupby('split')[['N1','N8','Oracle','gap']].agg(['size','mean']).to_string(),n[n.gap>.2][['token','tags','gap']].to_string(),n.mean(numeric_only=True).to_dict())
 ax.scatter(n.hetero_k12_sep_m,n.gap,s=34,color='#0072B2',alpha=.55)
 ax.axhline(.2,ls=':',color='#D55E00');ax.set(title='NAVSIM mini v'+v,xlabel='K=12 aday ayrımı (m)',ylabel='Oracle − N8 (0–1)',ylim=(-.04,1.04))
save(fig,'oracle')
pd.DataFrame(nav).to_csv(out/'atlas_nav.csv',index=False)
data=get('carla_extended_eval.json')
aa=data['episodes']
assert all(r['status'] in ('ok','completed') for r in aa)
for r in aa:
 r['collision_free'],r['route_completed'],r['new_success'],r['failure']=classify_carla_outcome(scenario=r['scenario'],progress_pct=r['route_completion_pct'],distance_m=r.get('distance_m',r.get('traveled_m')),n_col=r['collisions'],n_li=r['lane_invasions'],min_clearance=r.get('min_clearance_m'))
 r['id']=r['agent'].split('_')[0]
 r['actor_known']=bool(r.get('collision_actor_types'))
d=pd.DataFrame(aa)
keys=['town','route_id','scenario','weather']
assert not d.duplicated(keys+['id']).any()
d['matched']=d.id.ne('C4') & d.id.ne('C4').groupby([d[x] for x in keys]).transform('sum').eq(5)
d['urban']=d.scenario.str.startswith(('C01_','C24_'))
d.to_csv(out/'atlas_carla.csv',index=False)
matched=d[d.matched]
stats=matched.groupby('id').failure.value_counts().unstack(fill_value=0)
print(stats.to_string())
print('RMS = P95',d.rms_jerk_mps3.notna().sum(),d.rms_jerk_mps3.eq(d.p95_jerk_mps3).sum(),'actors',d.actor_known.sum())
print('counts',len(d),d.town.nunique(),d.scenario.nunique(),d.scenario.str[:3].nunique())
print('C4',d[d.id=='C4'].mean_speed_mps.mean())
c=matched[matched.id=='C8']
for x in [c,c[c.urban],d[d.id=='C8']]:
 print(len(x),x[['driving_score','new_success','route_completion_pct','total_p95_ms','solve_p50_ms','m14_ok_rate','p95_jerk_mps3','mean_speed_mps']].mean().to_dict(),x.collisions.sum(),x.max_lat_accel_mps2.max(),x.m22_wrong_accept.sum(),(x.route_completion_pct>=99).sum(),(x.total_p95_ms>50).sum())
print('C19',d[d.scenario.str.startswith('C19')][['id','m14_ok_rate']].to_string())
print('T02',d[d.route_id=='Town02_R2_sp9'][['id','collisions']].to_string())
print('frame spacing',pd.DataFrame(data['decisions']).groupby('run_id').frame.diff().value_counts().head())
u=matched[matched.urban].pivot(index=keys,columns='id',values='driving_score')
for k in ['C0','C1','C3','C6']: compare('Urban C8-'+k,u.C8,u[k],u.index.get_level_values('town'))
t=pd.DataFrame(tests)
for col in ['p_perm','p_wilcoxon']:
 order=np.argsort(t[col].values); t.loc[order,col+'_holm']=np.minimum(1,np.maximum.accumulate(t[col].values[order]*np.arange(len(t),0,-1)))
print(t.round(5).to_string(index=False));t.to_csv(out/'atlas_stats.csv',index=False)
fig,ax=plt.subplots(figsize=(11,4),layout='constrained')
stats.drop(columns=['none']).plot.barh(stacked=True,ax=ax,color=['#D55E00','#0072B2','#E69F00','#CC79A7','#009E73','#222222'])
ax.legend(loc='center left',bbox_to_anchor=(1,0.5));ax.set(xlabel='Başarısız bölüm / 46 ortak koşul',ylabel='Yöntem',title='CARLA  •  Başarısızlık etiketleri')
save(fig,'failure')
fig,axs=plt.subplots(1,2,figsize=(11,4),layout='constrained')
for k in ['C3','C6','C8']:
 vals=np.sort(matched[matched.id==k].total_p95_ms)
 axs[0].step(vals,np.arange(1,len(vals)+1)/len(vals),label=k)
axs[0].axvline(50,ls=':',color='black');axs[0].legend();axs[0].set(xlabel='Bölüm içi döngü P95 (ms)',ylabel='Birikimli bölüm payı',title='CARLA  •  46 ortak koşul')
p=pd.read_csv('outputs/figures/G23.csv')
for q,s in [(50,'o'),(95,'s'),(99,'x')]: axs[1].scatter(p.profile,p[f'e2e_p{q}_ms'],marker=s,label=f'P{q}')
axs[1].axhline(50,color='black',ls=':');axs[1].set(yscale='log',ylabel='Gecikme (ms, log)',title='G23  •  8 / 8 / 24 / 24 çevrim');axs[1].legend()
save(fig,'runtime')
f=pd.read_csv('outputs/tables/T08_risk.csv').sort_values('progress_pct')
fig,ax=plt.subplots(figsize=(8,4),layout='constrained')
ax.scatter(f.progress_pct,f.cvar_90,c='#0072B2',s=80)
for j,r in enumerate(f.itertuples()): ax.annotate(r.method,(r.progress_pct,r.cvar_90),xytext=(5, 8 if j!=3 else -17),textcoords='offset points',ha='right' if j>=2 else 'left')
ax.set(xlim=(75,98),ylim=(83,202),title='T08  •  3 tohum, yöntem başına 2391 bölüm',xlabel='İlerleme (%) →',ylabel='CVaR 90 maliyeti (düşük daha iyi)')
save(fig,'risk')
g=pd.read_csv('outputs/figures/G17.csv')
fig,axs=plt.subplots(1,4,figsize=(14,3),layout='constrained')
for ax,r in zip(axs,g.itertuples()):
 ax.imshow(plt.imread(Path('outputs/carla_g17_frames')/Path(r.image).name));ax.axis('off')
 ax.set_title(f'{r.t_s:g} s  •  {r.m06_status}\n{r.ego_speed_mps:.2f} m/s  |  fren {r.brake:.2f}',fontsize=10)
fig.suptitle('CARLA  •  G17 kaydında M06 ve uygulanan fren')
save(fig,'g17')
lg=get('navsim_real_camera_qwen_drive_proposals.json')
b=get('navsim_real_camera_recogdrive_proposals.json')['scenes']
r=max(get('navsim_hetero_dual_navsim_v1.1/results.json')['scenes'],key=lambda x:x['N8_tauDRIVE_Hetero_RiskSelect']['score']-x['N3_QwenDrive_RL_s0']['score'])
tok=r['token']
with (Path('../').resolve().parent/'ResearchLab/researchlab/.state/dataset/navsim_logs/mini'/(r['log']+'.pkl')).open('rb') as fh:
 frame=next(f for f in pickle.load(fh) if f['token']==tok)
fig,axs=plt.subplots(1,4,figsize=(15,3.9),layout='constrained')
for ax,cam in zip(axs,['CAM_L0','CAM_F0','CAM_R0']):
 ax.imshow(plt.imread(Path(lg['camera_source'])/frame['cams'][cam]['data_path']));ax.axis('off');ax.set_title(cam)
traj=np.array(lg['scenes'][tok]['planners']['planner-rl']['trajectories_8x3']+b[tok]['trajectories_8x3'])
assert traj.shape==(12,8,3)
ax=axs[-1]
for j,q in enumerate(traj): ax.plot(-q[:,1],q[:,0],color='#0072B2' if j<6 else '#D55E00',label={0:'Flow A',6:'Diffusion B'}.get(j))
q=traj[r['N8_tauDRIVE_Hetero_RiskSelect']['idx']]
ax.plot(-q[:,1],q[:,0],'k--',label='N8');ax.legend(fontsize=7);ax.set(xlabel='Sağ (m)',ylabel='İleri (m)',title='BEV  •  K=12')
ax.set_aspect('equal',adjustable='datalim')
fig.suptitle(f"NAVSIM mini v1.1  •  {tok}  |  Flow A₀ {r['N3_QwenDrive_RL_s0']['score']:.2f}  →  N8 {r['N8_tauDRIVE_Hetero_RiskSelect']['score']:.2f}")
save(fig,'nav_bev')
