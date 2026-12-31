"""M07 BF16 fixed-input replay. No tracking truth or route geometry."""
from pathlib import Path
import sys
import torch
import numpy as np
import os

from PIL import Image
from astra_bench import measure,log,barrier,finish
root=Path('.local/runtime').resolve()
sys.path[:0]=[str(root/'vendor/Qwen-Drive-1.0/src')]
from qwen_drive import InferenceMode,QwenDriveForPlanning
from qwen_drive.scene import CAMERA_VIEWS,CameraFrame,DrivingScene

def scene(nav=None):
    clips=[np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/f'scene_occluded_ped_{t}.npz') for t in (30,20,10,0)]
    h=clips[-1]['hist']
    if not np.array_equal(np.diff([x['frame'] for x in clips]),[10]*3) or h.shape!=(16,7):raise ValueError('time')
    c,s=np.cos(h[-1,2]),np.sin(h[-1,2])
    rot=np.array([[c,s],[s,-c]])
    hist=np.c_[(h[:,:2]-h[-1,:2])@rot,np.unwrap(h[:,2])[-1]-np.unwrap(h[:,2])]
    v=h[:,3:5]@rot
    a=h[:,5:7]@rot
    views={key:[CameraFrame(Image.fromarray(x[f'arr_{i}'][:,:,2::-1].copy()),target_size=None if j==3 else (384,216))
                for j,x in enumerate(clips)] for i,key in enumerate(CAMERA_VIEWS)}
    cmd,idx=((0.,1.,0.,0.),0) if nav is None else nav[2:]
    return DrivingScene(views=views,history=hist,history_velocity=v,history_acceleration=a,
        ego_velocity=v[-1],ego_acceleration=a[-1],driving_command=cmd,nav_command=idx,
        token=str(int(clips[-1]['frame'])))

@torch.inference_mode()
def run(resident=None,nav=None):
    torch.manual_seed(42)
    model_dir=root/'models/qwen_drive_1_0_4b'
    if resident is not None and "model" in resident:
        model=resident["model"]
    else:
        model=QwenDriveForPlanning.from_pretrained(str(model_dir),planner=str(model_dir/'planner-rl'),
        dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda',torch.bfloat16).eval()
    if any(p.dtype!=torch.bfloat16 for p in model.parameters()):raise ValueError('dtype')
    if resident is not None:resident["model"]=model
    obs=scene(nav)
    barrier('flow')
    def forward():
        res=model.run(InferenceMode.DIRECT_PLANNING,scene=obs,num_samples=6)
        arr=np.asarray(res.trajectories)[:,4:40:5].copy()
        if arr.shape!=(6,8,3):raise ValueError(arr.shape)
        arr[:,:,1:]*=-1
        return torch.as_tensor(arr)
    with torch.autocast('cuda',dtype=torch.bfloat16,cache_enabled=False):
        pred=measure('M07',forward,6)
    log(frame=obs.token,flow=pred.tolist())
    finish('flow')
if __name__=='__main__':run()
