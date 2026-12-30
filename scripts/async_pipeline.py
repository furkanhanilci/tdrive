"""Single-flight inference, nonblocking trajectory handoff, independent CPU safety."""
import json
import os
from pathlib import Path
import shutil
import time

import cv2
import numpy as np

from continuous_runtime import wait
from generation import publish


def submit(root,proc,clips,meta):
    folder=root/str(meta['frame'])
    folder.mkdir()
    for age in (0,10,20,30):
        np.savez(folder/f'scene_occluded_ped_{age}.npz',**clips[-1-age])
    publish(folder/'input.json',meta)
    paths=[]
    for name,p in proc.items():
        if name!='follow':
            print(json.dumps(str(folder)),file=p.stdin,flush=True)
            paths.append(folder/(name+'.done'))
    return folder,paths,clips[-1]


def collect(job,frame,out,media):
    folder,paths,src=job
    packets={p.name:json.loads(p.read_bytes()) for p in paths}
    evidence={p.stem:json.loads(p.read_bytes()) for p in folder.glob('*.json')}
    decision=evidence['decision']
    fid=decision['frame']
    if fid!=src['frame'] or any(p['frame']!=fid for p in packets.values()):
        raise RuntimeError('worker generation mismatch')
    age=frame-fid
    evidence['delivery']=dict(age_ticks=age,received_ns=time.monotonic_ns(),packets=packets)
    publish(out/(str(fid)+'.json'),evidence)
    img=np.load(folder/'bev.npy')
    bev=(np.maximum((img[0]>0)*96,(img[1]>0)*255)).astype(np.uint8)[::-1]
    for label,data in [('front',src['arr_0']),('bev',bev)]:
        if not cv2.imwrite(str(media/(str(fid)+'-'+label+'.png')),data):
            raise IOError(label)
    shutil.rmtree(folder)
    if not 0<=age<=24:
        raise RuntimeError(('STALE_DROP delivery',age))
    return dict(decision=decision,origin=src['hist'][-1,:3].tolist(),
                tracks=evidence['forecast'].get('tracks',[])),packets


def drive(root,args,spec,proc,writer,clips,meta,health,observe,contacts,video,f,started,manifest):
    out=args.out
    media=out/'defense_videos'
    arm=os.environ.get('ASTRA_ARM','full')
    if arm.startswith('rb'):
        raise ValueError('reference requires synchronous policy')
    pending=None
    for n in range(args.ticks):
        tick_start=time.monotonic_ns()
        past=clips[-1]
        frame=past['frame']
        meta.update(arm=arm,target_kmh=spec['target_kmh'])
        if not n:
            pending=submit(root,proc,clips,meta)
            wait(proc,pending[1],time.monotonic()+240)
        if pending and all(p.exists() for p in pending[1]):
            plan,packets=collect(pending,frame,out,media)
            pending=None
        if not n:
            warm=time.monotonic_ns()
        elif not pending:
            pending=submit(root,proc,clips,meta)
        folder=root/('tick-'+str(n))
        folder.mkdir()
        np.savez(folder/'fast.npz',**{k:past[k] for k in ('frame','hist','radar','a','vy','r','arr_0')})
        publish(folder/'input.json',dict(meta,plan=plan,gate_ns=time.monotonic_ns()))
        print(json.dumps(str(folder)),file=proc['follow'].stdin,flush=True)
        wait(proc,[folder/'follow.json'],time.monotonic()+1)
        d=json.loads((folder/'follow.json').read_bytes())
        try:
            receipt=writer.send(n,d,frame)
        except Exception:
            publish(out/'write_failure.json',dict(decision=d,elapsed_ms=(time.monotonic_ns()-d['gate_start'])/1e6))
            raise
        tick_end=time.monotonic_ns()
        snap,next_meta,next_health=observe(receipt['next_frame'])
        clips.append(snap)
        wall=time.monotonic_ns()
        video.write(cv2.cvtColor(past['arr_0'],cv2.COLOR_BGRA2BGR))
        shutil.rmtree(folder)
        record=dict(id=args.case,scope='async_prefix_only',manifest=manifest,decision=d,health=health,
                    input=meta,tick_start=tick_start,tick_end=tick_end,archive_ns=time.monotonic_ns()-wall,speed=float(np.linalg.norm(snap['hist'][-1,3:5])),
                    ax=snap['a'],gear=snap['gear'],jerk=(snap['a']-past['a'])/.05,
                    step_m=float(np.linalg.norm(snap['hist'][-1,:2]-past['hist'][-1,:2])),
                    packets=packets,wall_ns=wall,contacts=contacts[:],**receipt)
        print(json.dumps(record,allow_nan=False),file=f,flush=True)
        if (n+1)%20==0 or n+1==args.ticks:os.fsync(f.fileno())
        if contacts:raise RuntimeError('collision')
        meta,health=next_meta,next_health
    end=time.monotonic_ns()
    if pending:
        wait(proc,pending[1],time.monotonic()+30)
    elapsed=(time.monotonic_ns()-started)/1e9
    publish(out/'prefix.json',dict(id=args.case,ticks=args.ticks,wall_s=elapsed,rtf=args.ticks*.05/elapsed,
                warm_rtf=args.ticks*.05e9/(end-warm),tail_inflight=bool(pending),
                scope='async_prefix_without_dynamic_actors'))
