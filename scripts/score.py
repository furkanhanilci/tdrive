"""Evaluate raw untrimmed traces, one row per attempt. No score mixing across campaigns."""
import csv,gzip,json,sys,glob,math
from pathlib import Path
from collections import Counter,defaultdict
from scipy.signal import savgol_filter
from stimulus_metrics import validate
import numpy as np
ROOT=Path('reports/benchmarks')
def table(name,rows):
    if not rows:return
    with Path(name).open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(dict.fromkeys(k for r in rows for k in r)))
        w.writeheader()
        for r in rows:w.writerow({k:round(float(v),6) if isinstance(v,(float,np.floating)) else v for k,v in r.items()})
def pct(vals,q=95):
    return float(np.percentile(vals,q)) if len(vals) else None
def comfort(state):
    v,a,y,_,yaw,g=state[:,:6].T
    jerk=np.abs(np.diff(a))*20.
    moving=v>.5
    m=jerk[moving[1:]&moving[:-1]]
    sg=lambda z,d=0:savgol_filter(z,11,3,deriv=d,delta=.05)
    ax,ay,r=sg(a),sg(y),sg(yaw)
    j,jy,jr=sg(a,1),sg(y,1),sg(yaw,1)
    ok=(ax>=-4.05)&(ax<=2.4)&(abs(ay)<=4.89)&(abs(r)<=.95)&(abs(jr)<=1.93)&(abs(j)<=4.13)&(np.hypot(j,jy)<=8.37)
    # Only complete 1s windows made up of moving frames. No concatenation across stops.
    chunks=[]
    start=0
    for end in np.r_[np.flatnonzero(~moving),len(v)]:
        chunks.extend(bool(ok[t:t+20].all()) for t in range(start,end-19,20))
        start=end+1
    return dict(raw95=pct(jerk),moving95=pct(m),raw_peak=max(jerk),sg95=pct(abs(j)),sg_moving95=pct(abs(j[moving])),
                active_segments=len(chunks),active_pct=np.mean(chunks)*100 if chunks else None,ax_min=a.min(),ax_max=a.max(),ay_peak=max(abs(y)),
                bounds=int(((a>3.5)|(a< -6.5)).sum()))
def times(x):
    return dict(p50=pct(x,50),p95=pct(x),p99=pct(x,99),max=max(x))
def measure(m,rows,group,viol,profiles):
    j=m['job']
    sc=j['sc']
    key=dict(group=group,id=m['id'],town=j['town'],idx=j['index'],seed=j['seed'],event=sc,arm=j['arm'],off='+'.join(j['off']),target=j['k'])
    key.update(length_m=j['length'],version=m.get('controller') or {'pilot1':'be26abe','pilot2':'be26abe','loo1':'be26abe','trial2':'ed2dd5b'}.get(group,'unknown'),error=m.get('error',''))
    if m.get('error') and len(rows)<11:return dict(key,frames=len(rows),valid=False,event_status='interrupted')
    n=len(rows)
    s=np.asarray([x['state'] for x in rows])
    v=s[:,0]
    a=s[:,1]
    gear=s[:,5]
    q=[x['info'] for x in rows]
    assert 11<=n<=620
    if sc in ('lead_brake','lead_resume','cut_in','occluded_ped','visible_ped','van_only','low_grip','clear'):
        validity=validate('lead_resume' if sc=='low_grip' and rows[0]['truth'] else sc,rows,m['path'],v)
    else:validity=dict(valid=False,event_status='unchecked')
    if sc in ('lead_resume','low_grip') and validity['restart_s'] is None:validity['valid']=False
    if sc=='occluded_ped':
        event=validity['event_frame'] or n
        hidden=sum(row['ped_px']==0 and row['van_px']>400 and math.dist(row['pose'][:2],row['truth'][-1][1:3])<40 for row in rows[:event])
        reveal=sum(row['ped_px']>20 for row in rows)
        validity.update(hidden_pixels_frames=hidden,reveal_frames=reveal)
        if not (hidden and reveal):validity.update(valid=False,event_status='pixel_failed')
    if sc=='signal':
        validity.update(valid=bool(m.get('signal_valid')),event_status='signal' if m.get('signal_valid') else 'missing_signal')
    if sc in ('parked','queue'):validity.update(valid=bool(rows[0]['truth']),event_status='actor')
    if m.get('error'):
        validity.update(valid=False,event_status='interrupted')
    ages=[x['age'] for x in q if x.get('age') is not None]
    validity.update(age50=pct(ages,50),age95=pct(ages),age_max=max(ages,default=None),
        light_red_frames=sum(x.get('red') is not None for x in q),
        lane_fit_pct=100*np.mean([x['lane_fit'] for x in q]) if 'lane_fit' in q[0] else None,
        target_contact_frames=sum(1 for x in rows if x.get('truth') and x['info']['frame'] in m['contacts']),
        cte_max=max(x['cte'] for x in rows),start_bounds=int(((a[:21]>3.5)|(a[:21]< -6.5)).sum()),
        gear_changes=int((np.diff(gear)!=0).sum()),extreme_braking=int((a < -15).sum()))
    wall=np.array([r['wall'] for r in rows])
    h=defaultdict(list)
    for r in q:
        for k,w in r['times'].items():h[k].append(w)
        h['core'].append([r['core_ms']])
    for k,x in h.items():
        profiles.append(dict(key,component=k,calls=len(x),**times([b[0] for b in x]),
             peak_allocated_MiB=max(b[1] for b in x) if len(x[0])>1 else None,
             peak_reserved_MiB=max(b[2] for b in x) if len(x[0])>2 else None))
    for i in np.flatnonzero((a>3.5)|(a<-6.5)):
        u=q[i-1]['cmd'] if i else [0,0,0]
        phase='gear' if np.ptp(gear[max(0,i-3):i+4]) else ('brake' if u[2]>0 else 'other')
        viol.append(dict(key,frame=i,phase=phase,speed=v[i],a=a[i],gear=gear[i],preceding=q[i-1]['reason'] if i else None,cmd=u,jerk=(a[i]-a[i-1])*20 if i else None))
    return dict(key,frames=n,finish=int(m['finish']),progress=m['progress'],avg=v.mean()*3.6,peak=v.max()*3.6,
        band_pct=np.mean((v*3.6>=40)&(v*3.6<=50))*100,at_target_pct=np.mean(abs(v*3.6-j['k'])<=1)*100,
        sim_s=n*.05,still_pct=np.mean(v<.1)*100,contacts=len(set(m['contacts'])),contact_run=int(bool(m['contacts'])),
        lanes=len(set(m['lanes'])),red_line=m.get('red_line'),initial=sum(r['reason']=='initial_constraint' for r in q),
        primary_pct=100*np.mean([r['source'] in ('primary','primary_acados') for r in q]),shield=sum(r['emergency'] for r in q),
        duplicates=n-len(set(r['token'] for r in q)),simultaneous=sum(r['cmd'][0]*r['cmd'][2]>0 for r in q),
        order=sum(r['seq']!=i or r['frame']!=q[0]['frame']+i for i,r in enumerate(q)),
        rtf=.05*n/m['elapsed'] if m.get('elapsed') else None,core95=pct([r['core_ms'] for r in q]),wall_over50=int((wall>50).sum()),
        dit=sum(r['action']=='dit' for r in q),contingency=sum(r['action']=='contingency' for r in q),
        conflict=sum(r['ep'][0]=='CONFLICT' for r in q),**times(wall),**comfort(s),**validity)
def read(f):
    with gzip.open(f) as fp:return json.load(fp)
def main():
    viol,profiles,episodes=[],[],[]
    for f in sorted(Path('records').glob('*/*.json.gz')):
        if f.parent.name=='bench':continue
        try:m,z=read(f)
        except (EOFError,gzip.BadGzipFile) as exc:
            episodes.append(dict(group=f.parent.name,id=f.name[:-8],error=repr(exc),valid=False,event_status='unreadable'))
            continue
        episodes.append(measure(m,z,f.parent.name,viol,profiles))
    for k,rows in [('episodes',episodes),('06_force',viol),('profile',profiles)]:
        table(ROOT/(k+'.csv'),rows)
    fail=[x for x in episodes if x.get('error') or not x['valid'] or not x.get('finish') or x.get('lanes') or x.get('contacts') or x.get('bounds') or x.get('red_line')]
    table(ROOT/'exceptions.csv',fail)
    print('attempts, violations, timings',len(episodes),len(viol),len(profiles))
if __name__=='__main__':main()
