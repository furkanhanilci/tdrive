"""Asynchronous classification of new CARLA events, without control authority."""
import os,json,time
from pathlib import Path
from PIL import Image
import torch,numpy as np
from experiments import e2_navsim_real_camera_qwen_drive as q
base=Path('outputs/v2')
model=q.QwenDriveForPlanning.from_pretrained(str(q.MODEL_DIR),planner=str(q.MODEL_DIR/'planner-rl'),
    dtype=torch.bfloat16,attn_implementation='sdpa').to('cuda').eval()
question=('Classify the nearest visible road user ahead in our driving corridor. '
          'Answer with only one word: VEHICLE, PEDESTRIAN, CLEAR or UNSURE.')
groups=os.environ['EVENT_GROUPS'].split(',')
deadline=time.monotonic()+int(os.getenv('EVENT_WINDOW','180'))
print('ready',flush=True)
while True:
    pending=[f for g in groups for f in (base/g).glob('*_v2/*.npz') if not f.with_suffix('.vqa').exists()]
    if not pending:
        if time.monotonic()>deadline or (os.getenv("EVENT_DONE") and Path(os.environ["EVENT_DONE"]).exists()):break
        time.sleep(.1)
        continue
    path=max(pending,key=lambda f:f.stat().st_mtime_ns)
    with np.load(path,allow_pickle=False) as data:
        frame=int(data['frame'])
        image=Image.fromarray(data['rgb'])
        ts=int(data['ts'])
        track=bool(data['risk'])
    start=time.monotonic_ns()
    with torch.inference_mode():
        ans=model.generate_text([q.CameraFrame(image,target_size=(384,216))],question,max_new_tokens=8,seed=42)
        context=None
        if os.getenv('VQA_CONTEXT')=='1' and track:
            answer=model.generate_text([q.CameraFrame(image,target_size=(384,216))],
                'What is the main visibility issue in the driving corridor? Respond with one word: BLOCKED, CROSSING, OPEN, or UNSURE.',
                max_new_tokens=8,seed=42)
            context=answer.text.strip().strip('.').upper()
            if context not in ('BLOCKED','CROSSING','OPEN','UNSURE'):context='UNPARSED'
    torch.cuda.synchronize()
    end=time.monotonic_ns()
    label=ans.text.strip().strip('.').upper()
    if label not in ('VEHICLE','PEDESTRIAN','CLEAR','UNSURE'):label='UNPARSED'
    row=dict(frame=frame,visibility=context,label=label,track=track,age_ms=(end-ts)/1e6,ms=(end-start)/1e6,authority=False,
             review=(label in ('UNPARSED','UNSURE') or (label=='CLEAR')==track))
    tmp=path.with_suffix('.partial')
    tmp.write_text(json.dumps(row))
    tmp.replace(path.with_suffix('.vqa'))
    print(path,label,row['ms'],flush=True)
