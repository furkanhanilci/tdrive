"""Frame-aligned coverage and frozen image feature latency. GT is evaluation only."""
from devdata import *
import torch,cv2,numpy as np,time
from gtrs_local.vov import VoVNet
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
names=['CAM_F0','CAM_L0','CAM_R0','CAM_L1','CAM_R1','CAM_B0']
net=VoVNet(spec_name='V-99-eSE',out_features=['stage4','stage5'],norm_eval=True,with_cp=False,init_cfg={})
prefix='agent.model.teacher.model._backbone.image_encoder.'
sd=torch.load(ROOT/'upstream_v2/gtrs_aug_vov.ckpt',weights_only=True,map_location='cpu')['state_dict']
net.load_state_dict({k[len(prefix):]:v for k,v in sd.items() if k.startswith(prefix)},strict=True)
net.eval()
net=net.cuda().half()
cv2.setNumThreads(1)
def read(cam):
    img=cv2.imread(str(Path(cfg['sensor_blobs_root'])/'mini'/cam['data_path']))
    if img is None:raise ValueError(cam['data_path'])
    return img.shape[:2],cv2.cvtColor(cv2.resize(img,(640,352)),cv2.COLOR_BGR2RGB)
results=[]
with torch.inference_mode(), ThreadPoolExecutor(6) as workers:
 for lg,fs,meta in scenes():
    f=fs[-1]
    cameras=[f['cams'][name] for name in names]
    if len(set(c['data_path'] for c in cameras))!=6:raise ValueError(lg)
    boxes=np.asarray(f['anns']['gt_boxes']).reshape(-1,7)[:,:3]
    boxes=boxes[np.linalg.norm(boxes[:,:2],axis=1)<35]
    for n in ([3,6] if len(results)%4==0 else [6,3]):
        t=time.perf_counter()
        data=list(workers.map(read,cameras[:n]))
        x=torch.from_numpy(np.stack([img for _,img in data])).cuda().permute(0,3,1,2).half()/255
        torch.cuda.synchronize()
        t1=time.perf_counter()
        feature=net(x)[-1]
        torch.cuda.synchronize()
        t2=time.perf_counter()
        assert torch.isfinite(feature).all()
        hits=np.zeros(len(boxes),bool)
        for cam,((h,w),_) in zip(cameras,data):
            pts=(boxes-cam['sensor2lidar_translation'])@cam['sensor2lidar_rotation']
            uv=pts@cam['cam_intrinsic'].T
            u,v=(uv[:,:2]/np.maximum(uv[:,2:],1e-6)).T
            hits|=(pts[:,2]>.1)&(u>=0)&(u<w)&(v>=0)&(v<h)
        results.append(dict(log=lg,token=meta['token'],n=n,ms=(t2-t)*1000,encoder=(t2-t1)*1000,inside=int(hits.sum()),targets=len(hits)))
(D/'surround.json').write_text(json.dumps(results))
for n in (3,6):
 r=[v for v in results if v['n']==n]
 print(n,len(r),sum(v['inside'] for v in r),sum(v['targets'] for v in r),np.percentile([[v['ms'],v['encoder']] for v in r],[50,95],0))
