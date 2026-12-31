"""GPU 1 standalone worker, same sensor contract as the static evaluation."""
import os,socketserver,json,time
from pathlib import Path
import numpy as np
import torch
from PIL import Image
from transformers import AutoImageProcessor,AutoModelForObjectDetection

torch.set_num_threads(1)
path=Path('.local/runtime/outputs/v2/vision/rtdetr')
proc=AutoImageProcessor.from_pretrained(path,local_files_only=True)
model=AutoModelForObjectDetection.from_pretrained(path,local_files_only=True).to('cuda').eval()
labels={'person':1,'bicycle':2,'car':3,'motorcycle':4,'bus':6,'truck':8,'traffic light':10}

@torch.inference_mode()
def run(img):
    torch.cuda.reset_peak_memory_stats()
    t=time.perf_counter()
    im=Image.fromarray(img[:,:,2::-1].copy())
    r=model(**proc(images=im,return_tensors='pt').to('cuda'))
    b=proc.post_process_object_detection(r,target_sizes=[(216,384)],threshold=.3)[0]
    boxes=[]
    for k,s,z in zip(b['labels'],b['scores'],b['boxes']):
        name=model.config.id2label[int(k)]
        if name in labels:boxes.append([*z.tolist(),labels[name],float(s)])
    torch.cuda.synchronize()
    return dict(boxes=boxes,profile=[1000*(time.perf_counter()-t),torch.cuda.max_memory_allocated()/2**20,torch.cuda.max_memory_reserved()/2**20])

class Handler(socketserver.StreamRequestHandler):
    def handle(self):
        while True:
            data=self.rfile.read(960*540*4)
            if not data:return
            r=run(np.frombuffer(data,np.uint8).reshape(540,960,4))
            self.wfile.write(json.dumps(r,allow_nan=False).encode()+b'\n')
for _ in range(3):print(run(np.zeros((540,960,4),np.uint8))['profile'])
addr='.local/detr.sock'
with socketserver.UnixStreamServer(addr,Handler) as s:
    os.chmod(addr,0o600)
    print('ready')
    s.serve_forever()
