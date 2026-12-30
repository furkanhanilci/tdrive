"""Persistent GPU roles. Inputs are sensor snapshots and sparse navigation only."""
import os
import sys
import json
import time
from pathlib import Path
import numpy as np
import torch
from generation import publish, receive, nav
from astra_bench import build, semantic, measure, log


@torch.inference_mode()
def perception(resident, folder, meta):
    from PIL import Image
    from surround import MOUNTS, align, fuse
    from mask_link import corridor_support
    from future_world import Response, fingerprint
    with np.load(folder/'scene_occluded_ped_0.npz') as data:
        frame=int(data['frame'])
        if frame!=meta['frame']:
            raise ValueError('STALE_DROP')
        imgs=[Image.fromarray(data[f'arr_{i}'][:,:,2::-1].copy()) for i in range(6)]
        radar=data['radar'].tobytes()
    dtype=torch.bfloat16
    stack={}
    with torch.autocast('cuda',dtype=dtype,cache_enabled=False):
        for tag in ('rtdetr','ssd','depth','dino'):
            stack[tag]=build(tag,imgs,dtype,resident=resident)
        if 'stream' not in resident:
            resident['stream']=torch.cuda.Stream()
            if os.environ.get('ASTRA_ARM','full') not in ('rb1','rb2','no_m26'):
                resident['world']=Response()
        slow=resident['stream']
        slow.wait_stream(torch.cuda.current_stream())
        with torch.cuda.stream(slow):
            start=time.monotonic_ns()
            prompts,labels=stack['dino'].boxes()
            log(frame=frame,module='dino',grounding=labels,start_ns=start,infer_end_ns=time.monotonic_ns())
            stack['sam2']=build('sam2',imgs,dtype,prompts,resident)
            masks=measure('sam2',stack['sam2'])
        torch.cuda.current_stream().wait_stream(slow)
        stack['m05']=semantic(dtype,stack,resident)
        horizons=measure('m05',stack['m05'])[0].float().softmax(-1)
        log(frame=frame,horizons=horizons.tolist())
        depths=measure('depth',stack['depth']).float().cpu().numpy()
    masks=masks[:,:,0].float().cpu().numpy()
    valid={name:(masks[i,:len(labels[i])]>0).any(0) for i,name in enumerate(MOUNTS)}
    cal=align(depths[0],radar)
    support,inst,stats=fuse(dict(zip(MOUNTS,depths)),valid,cal['scale'] or 1.)
    np.save(folder/"bev.npy",np.stack([support,inst]))
    log(frame=frame,keyframe_bev=stats,calibration=cal)
    req=receive(folder/'forecast.json',time.monotonic()+120)
    if req['frame']!=frame:
        raise ValueError('STALE_DROP')
    if req.get('brk') or req.get('reference') in ('rb1','rb2'):
        return
    pools=req['pools']
    tracks=req['tracks']
    ablated=os.environ.get('ASTRA_ARM')=='no_m26'
    if ablated and 'world' in resident:
        raise RuntimeError('unexpected M26 worker')
    risk=None if ablated else measure('M26',resident['world'].prepare(pools,tracks,req['speed'])).tolist()
    paths=np.concatenate([pools[k] for k in ('flow','dit','geo')])
    bev=corridor_support(support,inst,paths)
    log(frame=frame,world=dict(risk=risk,bev=bev,actors=len(tracks),
                               fingerprint=fingerprint(frame,pools,tracks)))


def main(role):
    if role=='heads':
        from astra_intern import run
    elif role=='flow':
        from astra_flow import run
    elif role!='vision':
        raise ValueError(role)
    torch.set_num_threads(2)
    resident={}
    last=None
    for line in sys.stdin:
        folder=Path(json.loads(line))
        meta=json.loads((folder/'input.json').read_bytes())
        frame=meta['frame']
        if type(frame) is not int or last is not None and frame<=last or last is not None and os.environ.get('ASTRA_PIPELINE')!='1' and frame!=last+1:
            raise ValueError('STALE_DROP')
        last=frame
        ctx=nav(meta['navigation'],frame)
        os.environ.update(ASTRA_INPUT_DIR=str(folder),ASTRA_TICK=str(frame),
                          ASTRA_CAPTURE=str(meta['capture_ns']))
        if role=='heads':
            run(True,resident,ctx)
        elif role=='flow':
            run(resident,ctx)
        else:
            perception(resident,folder,meta)
        peaks=[]
        for device in range(torch.cuda.device_count()):
            torch.cuda.synchronize(device)
            peaks.append(dict(allocated_mib=torch.cuda.max_memory_allocated(device)/2**20,
                              reserved_mib=torch.cuda.max_memory_reserved(device)/2**20))
        publish(folder/(role+'.done'),dict(frame=frame,peak=peaks,end_ns=time.monotonic_ns()))


if __name__=='__main__':
    main(sys.argv[1])
