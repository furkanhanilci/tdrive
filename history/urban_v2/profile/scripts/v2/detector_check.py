"""Same-input check against torchvision baseline on stored event images."""
from pathlib import Path
import socket,json,numpy as np,cv2
root=Path('outputs/v2')
def client(name):
    s=socket.socket(socket.AF_UNIX,socket.SOCK_STREAM)
    s.settimeout(5.)
    s.connect(str(root/'vision'/name))
    stream=s.makefile('rb')
    def infer(data):
        s.sendall(bytes([3])+data)
        return json.loads(stream.readline())
    return infer
slow,fast=client('detector.sock'),client('fast.sock')
records=[];errors=[]
for f in sorted((root/'only_rgb').glob('*/*.npz')):
    a=np.load(f)['rgb']
    ims=[a[68:148,120:264],a,a[48:168,84:300]]
    data=b''.join(cv2.cvtColor(cv2.resize(i,(384,216)),cv2.COLOR_RGB2BGRA).tobytes() for i in ims)
    p,q=slow(data),fast(data)
    for x,y in zip(p['boxes'],q['boxes']):
        if x or y:
            assert x and y and x[0][4]==y[0][4]
            errors.append(np.abs(np.array(x[0])-np.array(y[0])))
    records.append([p['gpu_ms'],q['gpu_ms'],sum(bool(x) for x in p['boxes'])])
assert len(records)>10
print(np.max(errors,axis=0));print(len(records),sum(x[2] for x in records),np.percentile(records,[50,95],axis=0))
(root/'vision'/'parity.json').write_text(json.dumps(dict(records=records,max_errors=np.max(errors,axis=0).tolist())))
