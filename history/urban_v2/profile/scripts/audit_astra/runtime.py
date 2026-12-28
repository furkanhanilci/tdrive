import sys,time,threading,csv,json,collections,os
from pathlib import Path
import numpy as np, matplotlib.pyplot as plt
from taudrive.runtime.pipeline import PipelineConfig,run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures
from scripts.audit_astra.control import car,request
out=Path('outputs/figures/audit_astra')
edges=collections.Counter()
def profile(f,event,arg):
 if event!='call' or not f.f_back:return
 def label(frame):
  c=frame.f_code
  return c.co_filename.replace(str(Path.cwd())+'/','')+':'+str(c.co_firstlineno)+' '+c.co_name
 if '/taudrive/' in f.f_code.co_filename or '/workers/' in f.f_code.co_filename:
  edges[mode,label(f.f_back),label(f)]+=1
def record(on):
 sys.setprofile(profile if on else None);threading.setprofile(profile if on else None)
eng=car.FullArchitectureCarlaEngine()
eng.reset('authority')
mode='C8'
record(True);eng.decide(request(1));record(False)
a=[]
for j in range(2,102):
 r=eng.decide(request(j,v=0,d=5 if j<52 else None))
 a.append((r['m13_accepted'],r['m22_source'],r['m15_accepted'],r['throttle']))
print(collections.Counter(a),flush=True)
assert all(not t[0] and t[1]=='m22_none' and not t[2] for t in a[:50])
fixtures=build_fixtures()
fig,ax=plt.subplots(figsize=(7,4),layout='constrained')
with (out/'runtime.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['profile','fixture','i','elapsed_ms','m16_wait_ms','m22','m15','k','idx','cost'])
 for mode in ['P0','P1','P2','P3']:
  elapsed=[]
  for i in range(-1,100):
   fx=fixtures[['straight','curve','occluded_crosswalk','irrelevant_traffic_light'][i%4]]
   if i<0:record(True)
   t=time.perf_counter()
   r=run_cycle_on_fixture(fx,PipelineConfig(profile=mode,solver_backend='shooting'))
   dt=(time.perf_counter()-t)*1000
   if i<0:record(False);continue
   s=r['summary'];assert s['m17_ok']
   elapsed.append(dt)
   w.writerow([mode,fx.name,i,dt,s['m16_wait_wall_s']*1000,s['m22_source'],s['m15_accepted'],s['m09_actual_k'],s['m11_selected_index'],s['m14_cost']])
  print(mode,np.percentile(elapsed,[50,95,99,100]),sum(t>50 for t in elapsed),flush=True)
  ax.step(sorted(elapsed),np.arange(1,101)/100,label=mode)
ax.axvline(50,color='k',ls='--',label='50 ms');ax.legend();ax.set(xlabel='Cycle time (ms)',ylabel='Empirical CDF',title='Fixture replay · shooting · 100 independent cycles per profile')
fig.savefig(out/'runtime.png',dpi=300)
with (out/'edges.csv').open('w') as f:
 w=csv.writer(f);w.writerow(['path','caller','callee','calls'])
 for k,v in edges.items():w.writerow([*k,v])
