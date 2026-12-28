"""Local observation-only worker. No sockets or actuator authority."""
import json,os,time
from pathlib import Path
import numpy as np
from PIL import Image
import torch
from experiments import e2_navsim_real_camera_qwen_drive as q

root=Path(os.environ['SHADOW_DIR'])
model=q.QwenDriveForPlanning.from_pretrained(str(q.MODEL_DIR),planner=str(q.MODEL_DIR/'planner-rl'),
    dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda').eval()
assert model.config.num_history_points==16
torch.manual_seed(42)
last=-1
(root/'ready').touch()
print('ready',flush=True)
deadline=time.monotonic()+480
while time.monotonic()<deadline:
    if not (root/'latest.npz').exists():
        time.sleep(.05)
        continue
    with np.load(root/'latest.npz',allow_pickle=False) as data:
        frame=int(data['frame'])
        if frame<=last:
            if (root/'done').exists():break
            time.sleep(.05)
            continue
        last=frame
        ts=int(data['ts'])
        h=data['history']
        rgb=data['rgb']
    start=time.monotonic_ns()
    yaw=h[-1,2]
    c,s=np.cos(yaw),np.sin(yaw)
    rot=np.array([[c,-s],[s,c]])
    xy=(h[:,:2]-h[-1,:2])@rot
    v=h[:,3:5]@rot
    a=h[:,5:7]@rot
    poses=np.c_[xy,np.unwrap(h[:,2])-np.unwrap(h[:,2])[-1]]
    views={key:[q.CameraFrame(Image.fromarray(im),target_size=None if i==3 else (384,216))
                for i,im in enumerate(seq)] for key,seq in zip(q.CAMERA_VIEWS,rgb,strict=True)}
    scene=q.DrivingScene(views=views,history=poses,history_velocity=v,history_acceleration=a,
        ego_velocity=tuple(v[-1]),ego_acceleration=tuple(a[-1]),driving_command=(0.,1.,0.,0.),
        nav_command=0,token=f'carla_{frame}')
    with torch.inference_mode():
        out=model.run(q.InferenceMode.DIRECT_PLANNING,scene=scene,num_samples=6)
    torch.cuda.synchronize()
    end=time.monotonic_ns()
    pred=np.asarray(out.trajectories)[:,4:40:5]
    assert pred.shape==(6,8,3) and np.isfinite(pred).all()
    row=dict(frame=frame,ms=(end-start)/1e6,age_ms=(end-ts)/1e6,stale=end-ts>500000000,
             authority=False,pred=pred.tolist())
    with (root/'predictions.jsonl').open('a') as f:
        print(json.dumps(row,allow_nan=False),file=f)
    print(frame,row['ms'],row['age_ms'],flush=True)
