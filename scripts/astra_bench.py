"""Fixed-shape sensor load test. Detector boxes here are SAM prompts for memory tests only."""
import os,sys,json,time
from pathlib import Path
import numpy as np
import torch
from PIL import Image

base=Path('.local/runtime/outputs/v2/vision')
def build(tag,imgs,dtype,prompts=None,resident=None):
    cached=resident is not None and tag in resident
    if cached:model,proc=resident[tag]
    else:proc=None
    if tag.startswith('ssd'):
        import torchvision
        if not cached:
            model=torchvision.models.detection.ssdlite320_mobilenet_v3_large(weights=None,weights_backbone=None,score_thresh=.12,topk_candidates=100)
            model.load_state_dict(torch.load(base/'ssd.pth',map_location='cpu',weights_only=True))
        # A resident detector is only called through .detect on captured frames.
        data=None if cached else torch.stack([torchvision.transforms.functional.to_tensor(imgs[0].crop(b).resize((320,320))) for b in ((0,0,960,540),(160,90,800,450),(320,180,640,360))])
        def forward(x):
            out=model(list(x['pixel_values']))
            return torch.stack([a['scores'].sum() for a in out])
        inputs={} if cached else {'pixel_values':data}
    elif tag=='sam2':
        from transformers import Sam2Model, Sam2Processor
        if not cached:
            model=Sam2Model.from_pretrained('.local/sam',dtype=dtype)
            proc=Sam2Processor.from_pretrained('.local/sam')
        inputs=proc(images=imgs,input_boxes=prompts,return_tensors='pt')
        inputs={k:v for k,v in inputs.items() if k in ('pixel_values','input_boxes')}
        def forward(x):return model(**x,multimask_output=False).pred_masks
    elif tag=='dino':
        from transformers import AutoProcessor,AutoModelForZeroShotObjectDetection
        if not cached:
            model=AutoModelForZeroShotObjectDetection.from_pretrained('.local/dino',dtype=dtype)
            proc=AutoProcessor.from_pretrained('.local/dino')
        inputs=proc(images=imgs,text=['a pedestrian. a vehicle. a traffic light.']*len(imgs),return_tensors='pt')
        def forward(x):return model(**x).logits[...,:6]
    else:
        from transformers import AutoImageProcessor,AutoModelForObjectDetection,AutoModelForDepthEstimation
        if not cached:
            model=(AutoModelForObjectDetection if tag=='rtdetr' else AutoModelForDepthEstimation).from_pretrained(base/tag,dtype=dtype)
            proc=AutoImageProcessor.from_pretrained(base/tag)
        if tag=='depth':imgs=[im.resize((960,540)) for im in imgs]
        inputs={} if cached and tag=='rtdetr' else proc(images=imgs,return_tensors='pt')
        def forward(x):
            out=model(**x)
            return out.logits if tag=='rtdetr' else out.predicted_depth
    if not cached:
        model.eval().to('cuda',dtype)
    if any(p.dtype!=dtype for p in model.parameters()):raise ValueError('precision')
    if resident is not None:resident[tag]=(model,proc)
    x={k:v.pin_memory().to(device='cuda',dtype=dtype if v.is_floating_point() else v.dtype,non_blocking=True) for k,v in inputs.items()}
    def evaluate(prompts=None):
        if prompts is not None:
            b=proc(images=imgs,input_boxes=prompts,return_tensors='pt')['input_boxes'].to('cuda',dtype)
            return forward(dict(x,input_boxes=b))
        return forward(x)
    if tag.startswith('ssd'):
        def auxiliary(img):
            from torchvision.transforms.functional import to_tensor
            im=Image.fromarray(img[:,:,2::-1].copy())
            rects=((0,0,960,540),(160,90,800,450),(320,180,640,360))
            batch=torch.stack([to_tensor(im.crop(b).resize((320,320))) for b in rects]).to('cuda',dtype)
            results=[]
            for rect,out in zip(rects,model(list(batch))):
                left,top,right,bottom=rect
                for box,k,score in zip(out['boxes'].tolist(),out['labels'].tolist(),out['scores'].tolist()):
                    if k not in (1,2,3,4,6,8) or score<.45:continue
                    b=np.array(box)*np.tile([(right-left)/320,(bottom-top)/320],2)
                    results.append([*((b+[left,top,left,top])*.4).tolist(),k,score])
            return results
        evaluate.detect=auxiliary
    if tag=='sam2':
        def segment(img,boxes):
            im=Image.fromarray(img[:,:,2::-1].copy())
            if not boxes:return np.zeros((0,256,256),dtype=bool)
            args=proc(images=[im],input_boxes=[boxes],return_tensors='pt')
            return (forward({k:args[k].to('cuda',dtype) for k in ('pixel_values','input_boxes')})[0,:,0]>0).cpu().numpy()
        evaluate.segment=segment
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
        def lamps(img):
            # Whole view and a 2x central view. Distant heads are a few pixels wide.
            rects=((0,0,960,540),(320,120,640,300))
            im=Image.fromarray(img[:,:,2::-1].copy())
            z=proc(images=[im.crop(r) for r in rects],return_tensors='pt').to('cuda',dtype)
            out=proc.post_process_object_detection(model(**z),target_sizes=[(b-t,r-l) for l,t,r,b in rects],threshold=.2)
            return [[float(x)+o for x,o in zip(b,(l,t,l,t))]+[float(s)] for (l,t,_,_),q in zip(rects,out)
                    for b,s,k in zip(q['boxes'].tolist(),q['scores'].tolist(),q['labels'].tolist())
                    if model.config.id2label[int(k)]=='traffic light']
        evaluate.lamps=lamps
    return evaluate

def semantic(dtype,stack,resident=None):
    if resident is not None and 'm05' in resident:
        head,cls,ck=resident['m05']
    else:
        sys.path.insert(0,str(Path('.local/runtime').resolve()))
        from workers.auto_e2e_bridge import build_upstream_horizon_head
        ck=torch.load('.local/runtime/outputs/checkpoints/m05_autoe2e_navsim.pt',map_location='cpu',weights_only=True)
        head,_=build_upstream_horizon_head()
        cls=torch.nn.Linear(ck['out_dim'],len(ck['class_names']))
        head.load_state_dict(ck['head_state'])
        cls.load_state_dict(ck['cls_head_state'])
        head.eval().to('cuda',dtype)
        cls.eval().to('cuda',dtype)
        if resident is not None:resident['m05']=(head,cls,ck)
    from evidence import from_capture,FrameCache
    cache=resident.setdefault("evidence_cache",FrameCache()) if resident is not None else FrameCache()
    with torch.autocast('cuda',dtype=dtype,cache_enabled=False):
        (v,e),tracks,links=from_capture(stack['rtdetr'].detect,stack['ssd'].detect,stack['sam2'].segment,navigation=resident is not None,cache=cache)
    a,b=[((torch.from_numpy(x)-ck[k+'_mean'])/ck[k+'_std']).to('cuda',dtype) for x,k in ((v,'vh'),(e,'eg'))]
    with np.load(Path(os.getenv('ASTRA_INPUT_DIR','.local'))/'scene_occluded_ped_0.npz') as now:
        frame,lamps=int(now['frame']),stack['rtdetr'].lamps(now['arr_0'])
    log(cache_hits=cache.hits,cache_misses=cache.misses,tracks=tracks,lamps=lamps,mask_history=links,frame=frame)
    return lambda:cls(head(a,b).horizon_tokens)

def log(**info):
    if 'ASTRA_TICK' in os.environ:
        from generation import publish
        if 'frame' in info:
            frame=int(info['frame'])
            if frame!=int(os.environ['ASTRA_TICK']):raise ValueError('STALE_DROP')
            info.update(frame=frame,gen_id=frame,source_ms=frame*50,ttl_ms=50,
                        capture_ns=int(os.environ['ASTRA_CAPTURE']),ready_ns=time.monotonic_ns())
            for key in ('flow','dit','scores','tracks','horizons','world'):
                if key in info:publish(Path(os.environ['ASTRA_INPUT_DIR'])/(key+'.json'),info)
        # One write per record: the track thread logs beside the keyframe models.
        sys.stdout.write(json.dumps(dict(pid=os.getpid(),**info),allow_nan=False)+'\n')
        sys.stdout.flush()
        return
    if 'frame' in info:
        frame=int(info['frame'])
        info.update(frame=frame,gen_id=frame,source_ms=frame*50,ttl_ms=50,ready_ns=time.monotonic_ns())
        if 'ASTRA_BARRIER' in os.environ:
            for key in ('flow','dit','scores','tracks','horizons'):
                if key in info:
                    path=Path(os.environ['ASTRA_BARRIER'])/(key+'.json')
                    tmp=path.with_suffix('.partial')
                    tmp.write_text(json.dumps(info,allow_nan=False))
                    tmp.replace(path)
    print(json.dumps(dict(pid=os.getpid(),**info),allow_nan=False),flush=True)

def measure(tag,fn,iterations=12,device=0):
    torch.cuda.current_stream(device).synchronize()
    if 'ASTRA_TICK' in os.environ:
        t=time.monotonic_ns()
        out=fn()
        torch.cuda.synchronize(device)
        end=time.monotonic_ns()
        if not torch.isfinite(out).all():raise ValueError(tag+' nonfinite')
        log(module=tag,frame=int(os.environ['ASTRA_TICK']),start_ns=t,infer_end_ns=end,ms=(end-t)/1e6)
        return out
    torch.cuda.reset_peak_memory_stats(device)
    times=[]
    for i in range(iterations+2):
        t=time.perf_counter_ns()
        out=fn()
        torch.cuda.current_stream(device).synchronize()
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
            stack[tag]=semantic(dtype,stack) if tag=='m05' else build(tag,imgs,dtype,prompts)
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
        from concurrent.futures import ThreadPoolExecutor
        from future_world import Response
        from response_probe import collect
        model=Response()
        slow=torch.cuda.Stream()
        torch.cuda.synchronize()
        # Release unused warm-up temporaries before the keyframe stream allocates.
        torch.cuda.empty_cache()
        log(warmup_reserved_mib=torch.cuda.memory_reserved()/2**20)
        barrier('vision')
        @torch.inference_mode()
        def keyframe():
            with torch.cuda.stream(slow),torch.autocast('cuda',dtype=torch.bfloat16,cache_enabled=False):
                t=time.monotonic_ns()
                prompts,labels=stack['dino'].boxes()
                slow.synchronize()
                middle=time.monotonic_ns()
                masks=stack['sam2'](prompts)
                slow.synchronize()
                log(frame=int(data['frame']),keyframe_ms=[(middle-t)/1e6,(time.monotonic_ns()-middle)/1e6],trigger='first_frame')
                return labels,masks[:,:,0].float().cpu().numpy()
        with ThreadPoolExecutor(max_workers=1) as worker:
            future=worker.submit(keyframe)
            with torch.autocast('cuda',dtype=torch.bfloat16,cache_enabled=False):
                for tag in ('rtdetr','depth','ssd','m05'):
                    out=measure(tag,stack[tag])
                    if tag=='depth':depths=out.float().cpu().numpy()
            labels,masks=future.result()
            valid={name:(masks[i,:len(labels[i])]>0).any(0) for i,name in enumerate(MOUNTS)}
            support,inst,stats=fuse(dict(zip(MOUNTS,depths)),valid,cal['scale'] or 1.)
            log(frame=int(data['frame']),keyframe_bev=stats)
        collect(data,model,measure,log,support,inst)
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
