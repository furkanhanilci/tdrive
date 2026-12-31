"""Local RGB detector. No CARLA API, route, control or actor state access."""
import hashlib,json,os,socket,time
from pathlib import Path
import torch,torchvision
from torchvision.models.detection import ssdlite320_mobilenet_v3_large

root=Path('.local/runtime/outputs/v2/vision')
weights=root/'ssd.pth'
if hashlib.sha256(weights.read_bytes()).hexdigest()!='a79551df90c79834bcd3bb3845ef9d966b5449a3a9b2833ae8404778ca5d65d2':
    raise ValueError('SSDLite checkpoint mismatch')
device='cuda'
torch.set_num_threads(1)
model=ssdlite320_mobilenet_v3_large(weights=None,weights_backbone=None,score_thresh=.12,topk_candidates=100)
model.load_state_dict(torch.load(weights,map_location='cpu',weights_only=True))
model.eval().to(device)

graphs={}
class StaticSSD:
    def __init__(self,n):
        self.data=torch.zeros((n,216,384,4),device=device,dtype=torch.uint8)
        self.labels=torch.tensor([1,2,3,4,6,8],device=device)
        self.scale=torch.tensor([384/320,216/320,384/320,216/320],device=device)
        inputs,_=model.transform(list(self.prepare()),None)
        self.anchors=model.anchor_generator(inputs,list(model.backbone(inputs.tensors).values()))
        stream=torch.cuda.Stream()
        stream.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(stream):
            for _ in range(5):self.run()
        torch.cuda.current_stream().wait_stream(stream)
        self.graph=torch.cuda.CUDAGraph()
        with torch.cuda.graph(self.graph):
            self.output=self.run()

    def prepare(self):
        return self.data.permute(0,3,1,2)[:,:3].flip(1).float().div_(255)

    def run(self):
        inputs=torch.nn.functional.interpolate((self.prepare()-.5)/.5,size=(320,320),mode="bilinear",align_corners=False)
        heads=model.head(list(model.backbone(inputs).values()))
        probs=heads['cls_logits'].softmax(-1).index_select(-1,self.labels)
        results=[]
        for i,anchor in enumerate(self.anchors):
            conf,idx=probs[i].flatten().topk(100)
            ids=idx//6
            a=anchor[ids]
            wh=a[:,2:]-a[:,:2]
            delta=heads["bbox_regression"][i][ids]
            center=a[:,:2]+wh*(.5+delta[:,:2]/10.)
            half=wh*.5*torch.exp((delta[:,2:]/5.).clamp(max=model.box_coder.bbox_xform_clip))
            b=torch.cat([center-half,center+half],dim=1)
            b=b.clamp(0,320)*self.scale
            results.append(torch.cat([b,self.labels[idx%6][:,None],conf[:,None]],1))
        return torch.stack(results)

@torch.inference_mode()
def infer(data):
    im=torch.frombuffer(data,dtype=torch.uint8).reshape(-1,216,384,4)
    if len(im) not in graphs:graphs[len(im)]=StaticSSD(len(im))
    obj=graphs[len(im)]
    obj.data.copy_(im)
    obj.graph.replay()
    result=[]
    for det in obj.output.cpu():
        det=det[det[:,5]>.12]
        keep=torchvision.ops.batched_nms(det[:,:4],det[:,5],det[:,4].long(),model.nms_thresh)
        result.append(det[keep].tolist())
    return result

size=384*216*4
for n in [1,3,1,3]:infer(bytearray(n*size))
addr=os.getenv("RGB_SOCKET",str(root/"fast.sock"))
with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as srv:
    srv.bind(addr)
    os.chmod(addr,0o600)
    srv.listen(4)
    print('ready',flush=True)
    while True:
        conn,_=srv.accept()
        with conn:
            conn.settimeout(None)
            try:
                with conn.makefile('rb') as f:
                    while tag:=f.read(1):
                        n=tag[0]
                        if n not in (1,3):break
                        data=bytearray(n*size)
                        if f.readinto(data)!=len(data):break
                        t=time.monotonic_ns()
                        boxes=infer(data)
                        resp=dict(boxes=boxes,peak=torch.cuda.max_memory_allocated()/2**20,reserved=torch.cuda.max_memory_reserved()/2**20,gpu_ms=(time.monotonic_ns()-t)/1e6)
                        conn.sendall((json.dumps(resp,allow_nan=False)+'\n').encode())
            except (OSError,ValueError) as exc:
                print(str(exc),flush=True)
