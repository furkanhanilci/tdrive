from devdata import *
from experiments import e2_navsim_real_camera_qwen_drive as q
import torch,numpy as np,time
device='cuda:0'
for planner in ['planner-rl']:
 model=q.QwenDriveForPlanning.from_pretrained(str(q.MODEL_DIR),planner=str(q.MODEL_DIR/planner),dtype=torch.bfloat16,attn_implementation='sdpa').to(device).eval()
 n=model.config.num_history_points
 print('history',n,flush=True)
 if n>16:raise ValueError('history not observed')
 for lg,fs,meta in scenes():
    scene=q._build_real_scene(fs,3,lg,meta['token'],n_hist=n)
    for seed in [42,43,44]:
        path=D/'pool'/f"{planner}_{seed}_{meta['token']}.json"
        if path.exists():continue
        torch.manual_seed(seed)
        torch.cuda.synchronize(device);start=time.perf_counter()
        with torch.inference_mode():out=model.run(q.InferenceMode.DIRECT_PLANNING,scene=scene,num_samples=6)
        torch.cuda.synchronize(device);ms=(time.perf_counter()-start)*1000
        pred=np.asarray(out.trajectories)[:,4:40:5]
        assert pred.shape==(6,8,3)
        with path.open('x') as f:json.dump(dict(meta,planner=planner,seed=seed,ms=ms,pred=pred.tolist()),f,allow_nan=False)
        print(path.name,ms,flush=True)
 del model
 torch.cuda.empty_cache()
