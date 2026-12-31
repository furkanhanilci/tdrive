"""Separate GPU replay, all boxes in original image coordinates. No command path."""
from pathlib import Path
import json,sys,time
import numpy as np
from PIL import Image
import torch
from transformers import AutoImageProcessor,AutoModelForObjectDetection,AutoModelForDepthEstimation

root=Path('.local/runtime/outputs/v2')
group=Path('records')
files=[Path('.local/photos')/(f.stem+'.png') for f in sorted(Path('records/photos').glob('*.json'))]
assert files
torch.set_num_threads(1)
with torch.inference_mode():
    for label,cls in [('rtdetr',AutoModelForObjectDetection),('depth',AutoModelForDepthEstimation)]:
        src=root/'vision'/label
        proc=AutoImageProcessor.from_pretrained(src,local_files_only=True)
        model=cls.from_pretrained(src,local_files_only=True).to('cuda').eval()
        data={}
        for f in files:
            im=Image.open(f).convert("RGB")
            torch.cuda.reset_peak_memory_stats()
            start=time.perf_counter()
            result=model(**proc(images=im,return_tensors='pt').to('cuda'))
            if label=='rtdetr':
                b=proc.post_process_object_detection(result,target_sizes=[(216,384)],threshold=.3)[0]
                pred=[(model.config.id2label[int(k)],float(s),box.tolist()) for k,s,box in zip(b['labels'],b['scores'],b['boxes'])]
            else:
                d=torch.nn.functional.interpolate(result.predicted_depth[:,None],(216,384),mode='bilinear',align_corners=False)[0,0].cpu().numpy()
                assert np.isfinite(d).all()
                pred=[]
                for kind,score,box in boxes[str(f)]['pred']:
                    x,y,r,b=box
                    u,v=int((x+r)/2),int((y+b)/2)
                    if 0<=u<384 and 0<=v<216:
                        pred.append((kind,score,box,float(np.median(d[max(0,v-2):v+3,max(0,u-2):u+3]))))
            torch.cuda.synchronize()
            data[str(f)]=dict(ms=(time.perf_counter()-start)*1e3,pred=pred,peak=torch.cuda.max_memory_allocated()/2**20)
        if label=='rtdetr':boxes=data
        print(label,len(data),sum(bool(x['pred']) for x in data.values()),np.percentile([x['ms'] for x in list(data.values())[2:]],95))
        (group/(label+'.json')).write_text(json.dumps(data,allow_nan=False))
        del model
