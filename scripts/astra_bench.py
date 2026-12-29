"""Fixed-shape sensor load test. Detector boxes here are SAM prompts for memory tests only."""
import os,sys,json,time
from pathlib import Path
import numpy as np
import torch
from PIL import Image

base=Path('../tdrive/outputs/v2/vision')
def build(tag,imgs,dtype,prompts=None):
    if tag.startswith('ssd'):
        import torchvision
        model=torchvision.models.detection.ssdlite320_mobilenet_v3_large(weights=None,weights_backbone=None,score_thresh=.12,topk_candidates=100)
        model.load_state_dict(torch.load(base/'ssd.pth',map_location='cpu',weights_only=True))
        data=torch.stack([torchvision.transforms.functional.to_tensor(imgs[0].crop(b).resize((320,320))) for b in ((0,0,960,540),(160,90,800,450),(320,180,640,360))])
        def forward(x):
            out=model(list(x['pixel_values']))
            return torch.stack([a['scores'].sum() for a in out])
        inputs={'pixel_values':data}
    elif tag=='sam2':
        from transformers import Sam2Model, Sam2Processor
        model=Sam2Model.from_pretrained('.local/sam',dtype=dtype)
        proc=Sam2Processor.from_pretrained('.local/sam')
        inputs=proc(images=imgs,input_boxes=prompts,return_tensors='pt')
        inputs={k:v for k,v in inputs.items() if k in ('pixel_values','input_boxes')}
        def forward(x):return model(**x,multimask_output=False).pred_masks
    elif tag=='dino':
        from transformers import AutoProcessor,AutoModelForZeroShotObjectDetection
        model=AutoModelForZeroShotObjectDetection.from_pretrained('.local/dino',dtype=dtype)
        proc=AutoProcessor.from_pretrained('.local/dino')
        inputs=proc(images=imgs,text=['a pedestrian. a vehicle. a traffic light.']*len(imgs),return_tensors='pt')
        def forward(x):return model(**x).logits[...,:6]
    else:
        from transformers import AutoImageProcessor,AutoModelForObjectDetection,AutoModelForDepthEstimation
        model=(AutoModelForObjectDetection if tag=='rtdetr' else AutoModelForDepthEstimation).from_pretrained(base/tag,dtype=dtype)
        proc=AutoImageProcessor.from_pretrained(base/tag)
        if tag=='depth':imgs=[im.resize((960,540)) for im in imgs]
        inputs=proc(images=imgs,return_tensors='pt')
        def forward(x):
            out=model(**x)
            return out.logits if tag=='rtdetr' else out.predicted_depth
    model.eval().to('cuda',dtype)
    if any(p.dtype!=dtype for p in model.parameters()):raise ValueError('precision')
    x={k:v.pin_memory().to(device='cuda',dtype=dtype if v.is_floating_point() else v.dtype,non_blocking=True) for k,v in inputs.items()}
    def evaluate():
        return forward(x)
    if tag=='dino':
        def boxes():
            output=model(**x)
            results=proc.post_process_grounded_object_detection(output,x['input_ids'],threshold=.25,text_threshold=.2,
                target_sizes=[(img.height,img.width) for img in imgs])
            prompts=[]
            labels=[]
            for result,im in zip(results,imgs):
                order=result['scores'].argsort(descending=True)[:4].tolist()
                b=[result['boxes'][i].float().tolist() for i in order]
                labels.append([result['text_labels'][i] for i in order])
                # Padding is excluded before any semantic projection.
                b.extend([[0.,0.,1.,1.] for _ in range(4-len(order))])
                prompts.append(b)
            return prompts,labels
        evaluate.boxes=boxes
    if tag=='rtdetr':
        def detect(img):
            im=Image.fromarray(img[:,:,2::-1].copy())
            z=proc(images=im,return_tensors='pt').to('cuda',dtype)
            boxes=proc.post_process_object_detection(model(**z),target_sizes=[(216,384)],threshold=.3)[0]
            labels={'person':1,'bicycle':2,'car':3,'motorcycle':4,'bus':6,'truck':8}
            return [[*b.tolist(),labels[name],float(s)] for b,s,k in zip(boxes['boxes'],boxes['scores'],boxes['labels'])
                    if (name:=model.config.id2label[int(k)]) in labels]
        evaluate.detect=detect
    return evaluate

def semantic(dtype,detector):
    sys.path.insert(0,str(Path('../tdrive').resolve()))
    from workers.auto_e2e_bridge import build_upstream_horizon_head
    ck=torch.load('../tdrive/outputs/checkpoints/m05_autoe2e_navsim.pt',map_location='cpu',weights_only=True)
    head,_=build_upstream_horizon_head()
    cls=torch.nn.Linear(ck['out_dim'],len(ck['class_names']))
    head.load_state_dict(ck['head_state'])
    cls.load_state_dict(ck['cls_head_state'])
    head.eval().to('cuda',dtype)
    cls.eval().to('cuda',dtype)
    from evidence import from_capture
    with torch.autocast('cuda',dtype=dtype,cache_enabled=False):
        (v,e),tracks=from_capture(detector)
    a,b=[((torch.from_numpy(x)-ck[k+'_mean'])/ck[k+'_std']).to('cuda',dtype) for x,k in ((v,'vh'),(e,'eg'))]
    log(tracks=tracks,frame=int(np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/'scene_occluded_ped_0.npz')['frame']))
    return lambda:cls(head(a,b).horizon_tokens)

def log(**info):
    print(json.dumps(dict(pid=os.getpid(),**info),allow_nan=False),flush=True)

def measure(tag,fn,iterations=12,device=0):
    torch.cuda.synchronize(device)
    torch.cuda.reset_peak_memory_stats(device)
    times=[]
    for i in range(iterations+2):
        t=time.perf_counter_ns()
        out=fn()
        torch.cuda.synchronize(device)
        if i>=2:times.append((time.perf_counter_ns()-t)/1e6)
    if not torch.isfinite(out).all():raise ValueError(tag+' nonfinite')
    log(module=tag,ms=np.percentile(times,[50,95,99,100]).tolist(),n=len(times),shape=list(out.shape),
        allocated_peak_mib=torch.cuda.max_memory_allocated(device)/2**20,
        reserved_peak_mib=torch.cuda.max_memory_reserved(device)/2**20)
    return out

@torch.inference_mode()
def vision():
    if os.environ['CUDA_VISIBLE_DEVICES']!='1':raise RuntimeError('GPU1 required')
    data=np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/'scene_occluded_ped_0.npz')
    imgs=[Image.fromarray(data[f'arr_{i}'][:,:,2::-1].copy()) for i in range(6)]
    stack={}
    failed=[]
    torch.set_num_threads(2)
    for tag in ('rtdetr','depth','ssd','dino','sam2','m05'):
        dtype=torch.bfloat16
        try:
            prompts=None
            if tag=='sam2':
                with torch.autocast('cuda',dtype=dtype,cache_enabled=False):
                    prompts,labels=stack['dino'].boxes()
                log(frame=int(data['frame']),grounding=labels)
            stack[tag]=semantic(dtype,stack["rtdetr"].detect) if tag=='m05' else build(tag,imgs,dtype,prompts)
            with torch.autocast('cuda',dtype=dtype,cache_enabled=False):
                res=measure(tag,stack[tag])
                if tag=='depth':depths=res.float().cpu().numpy()
                if tag=='sam2':
                    from surround import MOUNTS,align,fuse
                    masks=res[:,:,0].float().cpu().numpy()
                    valid={name:(masks[i,:len(labels[i])]>0).any(0) for i,name in enumerate(MOUNTS)}
                    cal=align(depths[0],data['radar'].tobytes())
                    support,inst,stats=fuse(dict(zip(MOUNTS,depths)),valid,cal['scale'] or 1.)
                    log(frame=int(data['frame']),bev=stats,calibration=cal)
                if tag=='m05':log(frame=int(data['frame']),horizons=res[0].float().softmax(-1).tolist())
        except Exception as exc:
            import traceback
            traceback.print_exc()
            log(module=tag,error=str(exc)[:350])
            failed.append(tag)
    if failed:raise RuntimeError(failed)
    if 'ASTRA_BARRIER' in os.environ:
        barrier('vision')
        with torch.autocast('cuda',dtype=torch.bfloat16,cache_enabled=False):
            for tag,fn in stack.items():measure(tag,fn)
    finish('vision')
    return stack



def barrier(name):
    if 'ASTRA_BARRIER' not in os.environ:return
    path=Path(os.environ['ASTRA_BARRIER'])
    (path/name).touch(exist_ok=False)
    deadline=time.monotonic()+180
    while not (path/'run').exists():
        if time.monotonic()>deadline:raise TimeoutError(name)
        time.sleep(.02)

def finish(name):
    if 'ASTRA_BARRIER' not in os.environ:return
    path=Path(os.environ['ASTRA_BARRIER'])
    (path/(name+'.done')).touch()
    deadline=time.monotonic()+180
    while len(list(path.glob('*.done')))<3:
        if time.monotonic()>deadline:raise TimeoutError(name)
        time.sleep(.03)

if __name__=='__main__':vision()
