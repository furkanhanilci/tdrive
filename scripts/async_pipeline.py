"""Single-flight inference, nonblocking trajectory handoff, independent CPU safety."""
import json
from concurrent.futures import ThreadPoolExecutor
import os
from pathlib import Path
import shutil
import time

import cv2
import numpy as np

from continuous_runtime import wait
from generation import publish


class StaleDelivery(RuntimeError):
    """A finished plan older than the delivery limit. It is archived and never followed."""


def submit(root,proc,clips,meta,archive):
    folder=root/str(meta['frame'])
    folder.mkdir()
    paths=[folder/(name+'.done') for name in proc if name!='follow']
    images=[clips[-1-age] for age in (0,10,20,30)]
    archive(dispatch,folder,images,meta,proc)
    return folder,paths,clips[-1]


def dispatch(folder,images,meta,proc):
    for age,image in zip((0,10,20,30),images):
        np.savez(folder/f'scene_occluded_ped_{age}.npz',**image)
    publish(folder/'input.json',meta)
    for name,p in proc.items():
        if name!='follow':
            print(json.dumps(str(folder)),file=p.stdin,flush=True)


def collect(job,frame,out,media,archive):
    folder,paths,src=job
    packets={p.name:json.loads(p.read_bytes()) for p in paths}
    evidence={p.stem:json.loads(p.read_bytes()) for p in folder.glob('*.json')}
    decision=evidence['decision']
    fid=decision['frame']
    if fid!=src['frame'] or any(p['frame']!=fid for p in packets.values()):
        raise RuntimeError('worker generation mismatch')
    age=frame-fid
    evidence['delivery']=dict(age_ticks=age,received_ns=time.monotonic_ns(),packets=packets)
    archive(archive_frame,out,media,folder,src,fid,evidence)
    if not 0<=age<=24:
        raise StaleDelivery(('STALE_DROP delivery',age))
    return dict(decision=decision,origin=src['hist'][-1,:3].tolist(),
                tracks=evidence['forecast'].get('tracks',[]),lamp=evidence['forecast'].get('lamp')),packets


def archive_frame(out,media,folder,src,fid,evidence):
    publish(out/(str(fid)+'.json'),evidence)
    img=np.load(folder/'bev.npy')
    if os.environ.get('ASTRA_REPLAY')=='1':
        local=out/'replay'/str(fid)
        local.mkdir(parents=True)
        shutil.copyfile(folder/'bev.npy',local/'bev.npy')
        for age in (0,10,20,30):
            name=f'scene_occluded_ped_{age}.npz'
            with np.load(folder/name) as a:
                keys=['arr_0','hist'] if age else ['arr_0','hist','a','gear','pitch','vy','r','radar','frame']
                np.savez(local/name,**{k:a[k] for k in keys})
    bev=(np.maximum((img[0]>0)*96,(img[1]>0)*255)).astype(np.uint8)[::-1]
    for label,data in [('front',src['arr_0']),('bev',bev)]:
        if not cv2.imwrite(str(media/(str(fid)+'-'+label+'.png')),data):
            raise IOError(label)
    shutil.rmtree(folder)


def drive(*args):
    with ThreadPoolExecutor(max_workers=1) as pool:
        pending=[]
        def archive(fn,*a):
            while pending and pending[0].done():
                pending.pop(0).result()
            if len(pending)>=16:
                raise RuntimeError('archive backlog')
            pending.append(pool.submit(fn,*a))
        run(*args,archive)
        for future in pending:
            future.result()


def run(root,args,spec,proc,writer,clips,meta,health,observe,contacts,video,f,started,manifest,archive):
    out=args.out
    media=out/'defense_videos'
    arm=os.environ.get('ASTRA_ARM','full')
    if arm.startswith('rb'):
        raise ValueError('reference requires synchronous policy')
    log=dict(stale_drops=[],lost=[],mrc_ticks=0,brk_ticks=0)
    try:
        loop(root,args,spec,proc,writer,clips,meta,health,observe,contacts,video,f,started,manifest,archive,out,media,arm,log)
    except Exception as exc:
        # The runner itself failed. Brake to rest through M15, keep the original cause.
        try:
            publish(out/'halt.json',dict(cause=repr(exc),**log,log=writer.halt(repr(exc))))
        except Exception as second:
            exc.add_note('halt failed: '+repr(second)) if hasattr(exc,'add_note') else None
        raise


def loop(root,args,spec,proc,writer,clips,meta,health,observe,contacts,video,f,started,manifest,archive,out,media,arm,log):
    pending=None
    planners={k:p for k,p in proc.items() if k!='follow'}
    follower={'follow':proc['follow']}
    for n in range(args.ticks):
        tick_start=time.monotonic_ns()
        past=clips[-1]
        frame=past['frame']
        meta.update(arm=arm,target_kmh=spec['target_kmh'],ceiling_kmh=spec.get('ceiling_kmh',spec['target_kmh']))
        if not n:
            pending=submit(root,proc,clips,meta,archive)
            wait(proc,pending[1],time.monotonic()+240)
        if pending and all(p.exists() for p in pending[1]):
            try:
                plan,packets=collect(pending,frame,out,media,archive)
            except StaleDelivery as exc:
                log['stale_drops'].append(dict(frame=pending[2]['frame'],age_ticks=exc.args[0][1],tick=n))
            pending=None
        if not n:
            warm=time.monotonic_ns()
            down=[]
        else:
            down=[k for k,p in planners.items() if p.poll() is not None]
        if down:
            # No new plans can arrive. The current one may only be used until it expires.
            log['lost']=down
            if np.linalg.norm(past['hist'][-1,3:5])<.1:
                raise RuntimeError(('worker exited',*down))
        elif n and not pending:
            pending=submit(root,proc,clips,meta,archive)
        folder=root/('tick-'+str(n))
        folder.mkdir()
        past['arr_0'].tofile(folder/'front.bgra')
        past['radar'].tofile(folder/'radar.f32')
        state=dict(hist=past['hist'][-1].tolist(),**{k:past[k] for k in ('frame','a','vy','r')})
        publish(folder/'input.json',dict(meta,state=state,plan=plan,gate_ns=time.monotonic_ns()))
        print(json.dumps(str(folder)),file=proc['follow'].stdin,flush=True)
        wait(follower,[folder/'follow.json'],time.monotonic()+1)
        d=json.loads((folder/'follow.json').read_bytes())
        try:
            receipt=writer.send(n,d,frame)
        except Exception:
            publish(out/'write_failure.json',dict(decision=d,elapsed_ms=(time.monotonic_ns()-d['gate_start'])/1e6))
            raise
        tick_end=time.monotonic_ns()
        log['mrc_ticks']+=receipt['interface']=='MRC'
        log['brk_ticks']+=receipt['interface']=='BRK'
        snap,next_meta,next_health=observe(receipt['next_frame'])
        clips.append(snap)
        wall=time.monotonic_ns()
        archive(video.write,cv2.cvtColor(past['arr_0'],cv2.COLOR_BGRA2BGR))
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
    if log['lost']:raise RuntimeError(('worker exited',*log['lost']))
    if pending:
        wait(proc,pending[1],time.monotonic()+30)
    elapsed=(time.monotonic_ns()-started)/1e9
    publish(out/'prefix.json',dict(id=args.case,ticks=args.ticks,wall_s=elapsed,rtf=args.ticks*.05/elapsed,
                warm_rtf=args.ticks*.05e9/(end-warm),tail_inflight=bool(pending),**log,
                scope='async_prefix_without_dynamic_actors'))
