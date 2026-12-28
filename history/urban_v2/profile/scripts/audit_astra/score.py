import sys,json,os,subprocess,time
from pathlib import Path
d=Path('scripts/audit_astra')
if len(sys.argv)==1:
 for i in range(180):
  try:
   if len(json.load(open(d/'candidates.json')))==7:break
  except (FileNotFoundError,ValueError):pass
  time.sleep(1)
 else:raise TimeoutError()
 for v,exe in json.load(open('configs/environment.json'))['benchmark_envs'].items():
  if v.startswith('navsim'):
   subprocess.run([exe,__file__,v],check=True,env=dict(os.environ,PYTHONPATH='.:src',OPENBLAS_NUM_THREADS='1',PYTHONDONTWRITEBYTECODE='1'))
else:
 from experiments import e2_score_navsim_hetero_dual as e
 import numpy as np
 os.environ['NAVSIM_EXP_ROOT']=str(d.resolve())
 e._init_worker()
 old=json.load(open(e.QWEN_JSON))['scenes'];r=json.load(open(e.RECOG_JSON))['scenes']
 new=json.load(open(d/'candidates.json'))
 result=[]
 for tok,pair in new.items():
  for arm,poses in enumerate(pair):
   q=old[tok].copy()
   diff=float(np.max(np.abs(np.array(q['planners']['planner-rl']['trajectories_8x3'])-poses)))
   q['planners']={'planner-rl':{'trajectories_8x3':poses,'latency_s':None}}
   row=e._score_one((tok,q,r[tok]))
   result.append(dict(row,variant=['repeat_front','three_views'][arm],old_max_diff=diff))
 path=d/(sys.argv[1]+'.json')
 path.write_text(json.dumps(result,indent=2,default=float))
 for arm in [0,1]:
  rows=result[arm::2]
  print(sys.argv[1],arm,[x['old_max_diff'] for x in rows],{k:np.mean([x[k]['score'] for x in rows]) for k in rows[0] if k.startswith(('N3','N8','Oracle'))},flush=True)
