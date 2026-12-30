"""Post-flight integrity, physical telemetry and keyframe provenance. Never drives."""
from pathlib import Path
import csv
import json
import hashlib
import sys

import cv2
import numpy as np
from smoke_evidence import read,report,windows,percentiles


def require(ok,reason):
    if not ok:
        raise ValueError(reason)


def video_frames(path):
    obj=cv2.VideoCapture(str(path))
    n=0
    try:
        while True:
            valid,im=obj.read()
            if not valid:break
            require(im.shape[:2]==(540,960),'frame size')
            n+=1
        return n
    finally:
        obj.release()


def check(folder):
    proof=json.loads((folder/'complete.json').read_bytes())
    raw=folder/'ticks.jsonl'
    rows=read(raw)
    require(hashlib.sha256(raw.read_bytes()).hexdigest()==proof['sha256'],'trajectory hash')
    require(len(rows)==proof['key']['ticks'],'ticks')
    a=report(folder)
    media=folder/'defense_videos'
    n=video_frames(media/'front.mp4')
    require(n==len(rows),'video')
    with (folder/'commands.csv').open() as f:
        commands=list(csv.DictReader(f))
    require(len(commands)==n,'csv size')
    frames={}
    for r,c in zip(rows,commands):
        d=r['decision']
        frame=d['frame']
        fid=d.get('plan_frame',frame)
        for k in ('fast_ms','ax','jerk'):
            require(float(c[k])==r[k],'csv value')
        require(c['id']==r['id'] and c['arm']==proof['key']['arm'] and int(c['frame'])==frame,'csv identity')
        require(0<=frame-fid<48 and d.get('age_ms',0)==50*(frame-fid),'plan expiry')
        if fid not in frames:
            frame_data=json.loads((folder/f'{fid}.json').read_bytes())
            require(frame-fid<=24 and frame_data['input']['frame']==fid,'delivery')
            for k in ('front','bev'):
                require(cv2.imread(str(media/f'{fid}-{k}.png')) is not None,'EK-B')
            score=frame_data.get('scores',{})
            text=score.get('semantic_json')
            if not c['arm'].startswith('rb'):
                require(set(json.loads(text))=={'event','lead','pedestrian','signal','intent','risk'},'M03')
            world=frame_data.get('world',{}).get('world',{})
            if c['arm']=='no_m26':
                require(world.get('risk','missing') is None and 'bev' in world,'M26 isolation')
            plan=frame_data['decision']
            frames[fid]=dict(frame=fid,first_apply=frame,semantic_json=text,state=plan.get('state'),
                             receipt=plan['reference'],actors=world.get('actors'),
                             source=plan['attempts'][-1]['source'] if plan.get('attempts') else None)
        require(d['emergency'] or d['reference']==frames[fid]['receipt'],'plan receipt')
    prefix=json.loads((folder/'prefix.json').read_bytes())
    a.update(proof=proof,video_frames=n,frames=list(frames.values()),prefix=prefix)
    if 'tick_end' in rows[0] and n>1:
        spans=dict(dispatch=[r['decision']['gate_start']-r['tick_start'] for r in rows[1:]],
                   gate=[r['apply_ts']-r['decision']['gate_start'] for r in rows[1:]],
                   physics_rpc=[r['tick_end']-r['apply_ts'] for r in rows[1:]],
                   sensors=[s['input']['capture_ns']-r['tick_end'] for r,s in zip(rows[1:],rows[2:])],
                   audit=[r['wall_ns']-s['input']['capture_ns'] for r,s in zip(rows[1:],rows[2:])],
                   archive=[s['tick_start']-r['wall_ns'] for r,s in zip(rows[1:],rows[2:])])
        a['timing_ms']={k:percentiles(np.asarray(v)*1e-6) for k,v in spans.items()}
    return a


def bench(path):
    rows=read(path)
    a=np.array([r['ax'] for r in rows])
    j=np.diff(a,prepend=0)/.05
    v=[r['v'] for r in rows]
    gears=[r['gear'] for r in rows]
    b=[.95 if r['decision']['emergency'] else 0 for r in rows]
    require(len(rows)==100 and all(r['writer']['accepted'] for r in rows),'bench')
    require(all(not brk or abs(r['readback'][2]-.95)<1e-6 and r['readback'][0]==0
                for brk,r in zip(b,rows)),'brake')
    shifts=[]
    prev=0
    for i,g in enumerate(gears):
        if g>prev:
            lo,hi=max(i-3,0),i+4
            shifts.append(dict(step=i+1,change=[prev,g],ax_max=float(max(a[lo:hi])),
                               jerk_peak=float(max(abs(j[lo:hi]))),jerk_p95=float(np.percentile(abs(j[lo:hi]),95))))
        if g:prev=g
    return dict(speed_peak=3.6*max(v),windows=windows(a,j,v,gears,b),gains=rows[0]['gains'],
                changes=shifts,interrupts={i:r['readback'] for i,r in enumerate(rows) if b[i] or (i and b[i-1])})


if __name__=='__main__':
    print(json.dumps({Path(x).name:bench(Path(x)) if x.endswith('.jsonl') else check(Path(x))
                      for x in sys.argv[1:]},allow_nan=False,indent=2))
