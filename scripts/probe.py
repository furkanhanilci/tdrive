from pathlib import Path
from semantic import *
from vision import *
import sys,time
root=Path('.local/photos')
cam=Camera()
print(infer({}))
for f in sorted(root.glob('*.json')):
    dest=Path('records/photos')/f.name
    if dest.exists():continue
    dest.parent.mkdir(exist_ok=True)
    z=json.loads(f.read_text())
    images=[cv2.imread(str(root/(f.stem+s+'.png')),-1) for s in ['','_left','_right']]
    mask=cv2.imread(str(root/(f.stem+'_ins.png')))[:,:,2]
    frame=z['frame']
    b,ms=cam.infer(images)
    out=infer(request(images,frame,[(z['pose'],[0.]*7)],1,[0,1],True))
    pixels={str(i):int((mask==i).sum()) for i in [7,12,15]}
    print(f.stem,pixels,[LABELS[np.argmax(sc)] for sc in out['scores']],len(b),np.array(out['pred'])[:,0,0].round(2),flush=True)
    dest.write_text(json.dumps(dict(out,boxes=b,single=cam.single,ssd=cam.profile,pixels=pixels)))
cam.close()
