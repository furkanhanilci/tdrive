"""Resolve source metadata, hash local weights, never copy the weights."""
from pathlib import Path
import json,hashlib,csv
from urllib.parse import quote
def digest(p):
    h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(4194304),b''):h.update(b)
    return h.hexdigest()
def collect():
    root=Path('.local/runtime')
    rows=[]
    def add(p,name,revision,url):
        rows.append(dict(model=name,revision=revision,source=url,path=str(p),bytes=p.stat().st_size,sha256=digest(p)))
    for name,z in json.load(open(root/'models/weights_manifest.json'))['models'].items():
        d=root/'models_store'/name
        for p in sorted(d.rglob('*')):
            if p.suffix in ['.pt','.pth','.safetensors','.ckpt','.onnx','.bin','.engine','.pkl'] and p.is_file():
                add(p,z['repo_id'],z['revision'],'https://huggingface.co/'+z['repo_id']+'/resolve/'+z['revision']+'/'+quote(str(p.relative_to(d))))
    for name,repo in [('depth','depth-anything/Depth-Anything-V2-Metric-Outdoor-Small-hf'),('rtdetr','PekingU/rtdetr_r18vd')]:
        for p in sorted((root/'outputs/v2/vision'/name).iterdir()):
            add(p,repo,'local sha256','https://huggingface.co/'+repo+'/resolve/main/'+p.name)
    add(root/'outputs/v2/vision/ssd.pth','SSDLite320','torchvision','https://download.pytorch.org/models/ssdlite320_mobilenet_v3_large_coco-a79551df.pth')
    for p in sorted((root/'outputs/checkpoints').glob('*.pt'),reverse=True):
        add(p,'Active local','local sha256','')
    with open('manifests/models.csv','w') as f:
        w=csv.DictWriter(f,fieldnames=rows[0],lineterminator='\n')
        w.writeheader();w.writerows(rows)
    print(len(rows),sum(z['bytes'] for z in rows))
if __name__=='__main__':collect()
