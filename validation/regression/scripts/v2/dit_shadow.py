"""Read-only CARLA ReCogDrive-2B-RL DDIM worker for straight Town04 shadow route."""
import math,os,time,json
from pathlib import Path
import numpy as np
from PIL import Image
import diffusion as dd

root=Path(os.environ['SHADOW_DIR']).resolve()
(root/'pool').mkdir(exist_ok=True)
dd.D=root
dd.SENSOR_ROOT=root

def scenes():
    last=-1
    deadline=time.monotonic()+480
    (root/'ready').touch()
    while time.monotonic()<deadline:
        if not (root/'latest.npz').is_file():
            if (root/'done').exists():break
            time.sleep(.05)
            continue
        with np.load(root/'latest.npz',allow_pickle=False) as z:
            frame=int(z['frame'])
            if frame<=last:
                if (root/'done').exists():break
                time.sleep(.02)
                continue
            h=z['history']
            rgb=z['rgb']
            ts=int(z['ts'])
        assert h.shape==(16,7) and rgb.shape==(3,4,216,384,3) and np.isfinite(h).all()
        last=frame
        frames=[]
        for row in h[::5]:
            x,y,yaw,vx,vy,ax,ay=row
            c,s=math.cos(yaw),math.sin(yaw)
            frames.append(dict(ego2global_translation=[x,y,0],
                ego2global_rotation=[math.cos(yaw/2),0,0,math.sin(yaw/2)],
                ego_dynamic_state=[c*vx+s*vy,c*vy-s*vx,c*ax+s*ay,c*ay-s*ax],
                driving_command=[0.,1.,0.,0.]))
        cameras={}
        for i,k in enumerate(('CAM_F0','CAM_L0','CAM_R0')):
            file=f'{k}_{frame}.png'
            Image.fromarray(rgb[i,-1]).save(root/file)
            cameras[k]=dict(data_path=file)
        frames[-1]['cams']=cameras
        yield 'CARLA',frames,dict(token=f'carla_{frame}',ts=ts,frame=frame,authority=False)

def record(meta,pred,ms):
    assert np.isfinite(pred).all()
    with (root/'predictions.jsonl').open('a') as f:
        f.write(json.dumps(dict(meta,head_ms=ms,age_ms=(time.monotonic_ns()-meta['ts'])/1e6,
                                candidates=len(pred),steps=2))+'\n')

dd.scenes=scenes
dd.main(step_counts=(2,),seeds=(42,),on_result=record)
