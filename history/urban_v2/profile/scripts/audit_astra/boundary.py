from scripts.audit_astra.control import car,request,OUT
import pandas as pd
from itertools import product
engine=car.FullArchitectureCarlaEngine()
rows=[]
for age,d in product([0,499,500,501,800],[6.4,7.2,7.999,8,8.001,8.8,9.6]):
    engine.reset('boundary')
    r=request(40,d=d)
    r['actors'][0]['age_ms']=age
    z=engine.decide(r)
    rows.append(dict(age=age,d=d,**{k:z[k] for k in ['m06_status','m13_accepted','m14_reason','m22_source','m15_accepted','target_speed_mps','brake','min_front_dist_m']}))
q=pd.DataFrame(rows)
q.to_csv(OUT/'boundary.csv',index=False)
print(q.groupby(['age','m06_status','m14_reason','m22_source','brake']).size())
