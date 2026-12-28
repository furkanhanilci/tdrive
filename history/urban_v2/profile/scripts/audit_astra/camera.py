import sys,json,pickle,hashlib,time
from pathlib import Path
sys.path.insert(0,str(Path.cwd()))
import torch,numpy as np
from experiments import e2_navsim_real_camera_qwen_drive as e, e11_t12_qwendrive_vlm as t, g2_proposer_eval as g
from PIL import Image
logs={r['log'] for r in json.load(open('configs/split_manifest.json'))['navsim_mini']['logs'] if r['split']=='validation'}
for i in range(3):
 s=g._make_scene('test',16,3,i)
 assert np.argmax(s.driving_command)==[1,0,2][i] and s.nav_command==i
def ids(scene):
 return [hashlib.sha256(scene.views[v][-1].image.tobytes()).hexdigest()[:10] for v in e.CAMERA_VIEWS]
items=[]
for r in json.load(open('outputs/navsim_multi_navsim_v1.1/results.json'))['rows']:
 lg=r['log']
 if lg not in logs:continue
 with open(e.LOGS_DIR/(lg+'.pkl'),'rb') as f:frames=pickle.load(f)
 i=next(i for i,f in enumerate(frames) if f['token']==r['token'])
 a=e._build_real_scene(frames,i,lg,r['token']);b=t._build_scene(frames,i,lg)
 print(lg,i,ids(a),ids(b),a.nav_command,flush=True)
 assert len(set(ids(a)))==3 and ids(a)==ids(b)
 items.append(a)
assert len(items)==7
if '--gpu' in sys.argv:
 assert torch.cuda.device_count()==1
 m=e.QwenDriveForPlanning.from_pretrained(str(e.MODEL_DIR),planner=str(e.MODEL_DIR/'planner-rl'),dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda:0').eval()
 results={}
 for a in items:
  import copy
  ab=copy.copy(a);ab.views={v:a.views[e.CAMERA_VIEWS[0]] for v in e.CAMERA_VIEWS}
  pair=[]
  for x in [ab,a]:
   torch.manual_seed(42);start=time.perf_counter()
   with torch.no_grad():out=m.run(e.InferenceMode.DIRECT_PLANNING,scene=x,num_samples=6)
   z=np.asarray(out.trajectories,dtype=float)
   assert z.shape==(6,50,3) and np.isfinite(z).all()
   pair.append(z);print(a.token,z.shape,time.perf_counter()-start,torch.cuda.max_memory_allocated()/2**20,flush=True)
  results[a.token.split('__')[-1]]=[np.round(q[:,4:40:5],5).tolist() for q in pair]
  Path('scripts/audit_astra/candidates.json').write_text(json.dumps(results))
  print('4s mean paired endpoint change m',np.linalg.norm((pair[0]-pair[1])[:,39,:2],axis=1).mean(),flush=True)
