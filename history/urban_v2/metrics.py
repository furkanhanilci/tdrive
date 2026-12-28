"""Episode metrics, including invalid stimuli. No oracle values from this file enter the bridge."""
from pathlib import Path
import math,sys,json,csv,gzip
from collections import Counter,defaultdict
import numpy as np
from vision import to_body,to_world
BASE=Path(__file__).resolve().parent
def table(name,rows):
    if not rows:return
    with (BASE/'tables'/name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        for r in rows:w.writerow({k:round(float(v),5) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})
def first(mask,n=1,start=0):
    return next((i for i in range(start,len(mask)-n+1) if all(mask[i:i+n])),None)
def obscured(src,van,ped):
    # Ray versus oriented van footprint, slab test on the camera-to-pedestrian segment.
    a=np.array(to_body(van[1:4],*to_world(src,.8,0)))
    b=np.array(to_body(van[1:4],*ped[1:3]))
    lo,hi=0.,1.
    for p,d,r in zip(a,b-a,van[4:6]):
        if abs(d)<1e-8:
            if abs(p)>r:return False
        else:
            l,u=sorted(((-r-p)/d,(r-p)/d))
            lo=max(lo,l)
            hi=min(hi,u)
    return lo<hi
def validate(sc,rows,path,v):
    valid=True
    reason=''
    event=resume=latency=None
    truth=[x['truth'] for x in rows]
    hidden=0
    count={'clear':0,'low_grip':0,'occluded_ped':2}.get(sc,1)
    if any(len(x)!=count for x in truth):
        valid=False
        reason='missing_actor'
    elif count:
        coords=np.array([x[-1][1:3] for x in truth])
        path=np.asarray(path)[:,:2]
        d=np.diff(path,axis=0)
        d=d/np.maximum(.0001,np.linalg.norm(d,axis=1)[:,None])
        rel=coords[:,None]-path[:-1]
        z=np.clip((rel*d).sum(axis=-1),0,np.linalg.norm(np.diff(path,axis=0),axis=1))
        dist=np.linalg.norm(rel-z[:,:,None]*d,axis=2)
        lateral=np.min(dist,axis=1)
        speeds=np.r_[0.,np.linalg.norm(np.diff(coords,axis=0),axis=1)/.05]
        if sc in ('cut_in','visible_ped','occluded_ped'):
            event=first(lateral<1.,2)
            if lateral[0]<2. or event is None:valid=False;reason='no_entry'
            if sc=='occluded_ped':
                hide=[obscured(r['pose'],*r['truth']) for r in rows]
                hidden=sum(hide[:event])
                if hidden==0 or all(hide):valid=False;reason='no_occlusion_or_reveal'
            if event is not None and to_body(rows[event]['pose'],*coords[event])[0]<-2.5:valid=False;reason='entry_after_pass'
        if sc.startswith('lead'):
            moved=first(speeds>.5,3)
            event=first(speeds<.1,5,(moved or 0)+3)
            if event is None or moved is None:valid=False;reason='lead_not_braked'
            if sc=='lead_resume':
                resume=first(speeds>.5,3,(event or 0)+5)
                if resume is None:valid=False;reason='lead_not_resumed'
                elif not any(v[max(0,resume-30):resume]<.1):reason='ego_not_stopped'
                else:
                    start=first(v>.5,5,resume)
                    if start is None:reason='no_restart'
                    else:latency=.05*(start-resume)
    return dict(valid=valid,event_status=reason or 'observed',event_frame=event,hidden=hidden,lead_move=resume,restart_s=latency)
def unpack(p):
    m,r=json.load(gzip.open(p))
    job=m['job']
    if job['arm']=='naked':
        for x in r:
            x.update(state=[x['speed_mps'],x['ax_mps2'],x['ay_mps2'],x['vy'],x['yaw_rate'],x['gear']],wall=x['wall_ms'],
              pose=[*x['pose_xy'],x['yaw']],source='primary' if x['command_origin']=='m15' and x['m22_source']=='primary_v2' else 'other',
              truth=[[z['kind'],z['x'],z['y'],z['yaw'],*z['extent']] for z in x['actors']],
              info=dict(reason=x['m14_reason'],initial_constraint=x['m14_reason']=='initial_constraint',stale=not x['rgb']['fresh']))
        m.update(progress=m['route_completion_pct'],path=m['route'],goal=m['goal_within_5m'],lanes=m['lane_frames'],
                 collisions=m['collision_events'],id=m['run_id'])
        job.update(k=job['kmh'],sc=job['scenario'])
    return m,r
def score(m,r):
    j=m['job']
    n=len(r)
    assert 0<n<=620
    v,a,y=np.array([x['state'][:3] for x in r]).T
    jerk=np.abs(np.diff(a))*20.
    moving=jerk[v[1:]>=.1]
    wall=np.array([x['wall'] for x in r])
    pct=np.percentile(wall,[50,95,99])
    return dict(id=m['id'],town=j['town'],idx=j['index'],seed=j['seed'],arm=j['arm'],off='+'.join(j.get('off',[])),scenario=j['sc'],target=j['k'],
        n=n,avg_kmh=v.mean()*3.6,peak_kmh=max(v)*3.6,band40_50_pct=100*np.mean((v*3.6>=40)&(v*3.6<=50)),
        at_target_pct=100*np.mean(np.abs(v*3.6-j['k'])<=1.),progress=m['progress'],goal=m['goal'],sim_s=n*.05,
        still_pct=100*np.mean(v<.1),**validate(j['sc'],r,m['path'],v),
        collisions=len(set(x['frame'] for x in m['collisions'])),lanes=len(set(m['lanes'])),
        jerk95=np.percentile(jerk,95),jerk_peak=max(jerk),moving_jerk95=np.percentile(moving,95) if len(moving) else None,
        ay_peak=max(abs(y)),ax_min=min(a),ax_max=max(a),out_of_bounds=sum((a< -6.5)|(a>3.5)|(abs(y)>4)),
        initial=sum(bool(x['info']['initial_constraint']) for x in r),primary_pct=sum(x['source']=='primary' for x in r)*100/n,
        stale=sum(bool(x['info']['stale']) for x in r),ms50=pct[0],ms95=pct[1],ms99=pct[2],ms_max=max(wall),
        late=int(sum(wall>50)),rtf=n*.05/m['wall_s'],failure_counts=dict(Counter(x['info']['reason'] for x in r)))
def report(group):
    results=[score(*unpack(p)) for p in sorted((BASE/'records'/group).glob('*.json.gz'))]
    table(group+'.csv',results)
    for key in sorted({(x['arm'],x['target']) for x in results}):
        p=[x for x in results if (x['arm'],x['target'])==key]
        print(key,'n',len(p),'goal',sum(x['goal'] for x in p),'peak',round(max(x['peak_kmh'] for x in p),1),
            'col',sum(x['collisions'] for x in p),'late',sum(x['late'] for x in p),'invalid',sum(not x['valid'] for x in p))
if __name__=='__main__':
    for group in sys.argv[1:]:report(group)

