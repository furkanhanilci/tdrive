import csv,numpy as np,glob
r=[x for g in glob.glob('../tables/main?.csv') for x in csv.DictReader(open(g))]
for a in ('classic','core','full','v1'):
 z=[x for x in r if x['arm']==a]
 print(a,len(z),'finish',sum(x['goal']=='True' for x in z),'invalid',sum(x['valid']=='False' for x in z),'v,peak,pg,still,j95,latency,initial',np.round([np.mean([float(x[k]) for x in z]) for k in ('avg_kmh','peak_kmh','progress','still_pct','jerk95','ms95','initial')],2),'col,late',sum(int(x['collisions'])for x in z),sum(int(x['late'])for x in z))
for x in r:
 if x['arm']=='full' and (x['scenario']=='lead_resume' or x['goal']=='False' or int(x['late']) or float(x['ms95'])>25 or x['valid']=='False'):
  print(x['id'],*(x[k] for k in ('n','avg_kmh','peak_kmh','progress','event_status','restart_s','ms95','late','initial')))
