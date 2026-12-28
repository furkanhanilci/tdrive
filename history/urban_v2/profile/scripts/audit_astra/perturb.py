import pandas as pd,numpy as np
from scripts.audit_astra.control import car,request,OUT
eng=car.FullArchitectureCarlaEngine()
rows=[]
for i in range(20):
 for variant in ['clean','noise','age','hidden','miss','compound','noA','noB','noAB','C6','C3','wired']:
  eng.reset(f'case{i}')
  d=8+0.4*i
  r=request(1,d=d)
  a=r['actors'][0]
  if variant=='noise':
   a['x']+=np.random.default_rng(i).normal(0,1)
  if variant=='age':a['age_ms']=800
  if variant=='hidden':a['visible']=False
  if variant=='miss':r['actors']=[]
  if variant=='compound':
   a.update(visible=False,age_ms=800)
   r['faults'].update(solver_delay_ms=85,drop_cameras=['front','front_left','front_right'])
  if variant.startswith('no'):r['faults'].update(drop_flow='A' in variant,drop_diffusion='B' in variant)
  if variant.startswith('C'):r['mode']={'C6':'C6_Dual_Heuristic','C3':'C3_Classical_NMPC'}[variant]
  if variant=='wired':r['track_accepted_ref']=True
  z=eng.decide(r)
  rows.append(dict(i=i,d=d,variant=variant,**{k:z[k] for k in ['m09_actual_k','m13_accepted','m15_accepted','m06_status','selected_candidate','m22_source','brake','throttle','target_speed_mps']}))
df=pd.DataFrame(rows)
df.to_csv(OUT/'perturb.csv',index=False)
print(df.assign(primary=df.m22_source=='primary_acados',support=df.m06_status=='SUPPORTED').groupby('variant').mean(numeric_only=True).round(3).to_string())
