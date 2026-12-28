"""Score track ambiguity, stale output, event geometry and raw acceleration failures."""
from metrics import *
from itertools import combinations
from pathlib import Path
from collections import Counter
def check(m,r):
    j=m['job']
    counts=Counter()
    for i,x in enumerate(r):
        ts=x['tracks']
        counts['tracked']+=bool(ts)
        counts['radar']+=any(t['radial'] is not None for t in ts)
        counts['multi']+=len(ts)>1
        counts['near_conflict']+=any({a['kind'],b['kind']}=={'vehicle','pedestrian'} and abs(a['x']-b['x'])<1.45 and abs(a['y']-b['y'])<.55 for a,b in combinations(ts,2))
        counts['same_id']+=len(ts)!=len({t['id'] for t in ts})
        counts['age_violation']+=any(t['age_ms']>300 or t['age_ms']<0 for t in ts)
        counts['sensor_stamp']+=x['camera']>=0 and x['age']!=50*(x['frame']-x['camera'])
        counts['red']+=x['info'].get('red',False)
        counts['red_without_brake']+=x['info'].get('red',False) and not x['cmd'][2]
        counts['stale_without_brake']+=x['info']['stale'] and not x['cmd'][2]
    return dict(id=m['id'],arm=j['arm'],sc=j['sc'],target=j['k'],n=len(r),**counts)
def faults(m,r):
    for i,x in enumerate(r):
        v,a,y,vy,w,g,pitch=x['state']
        if -6.5<=a<=3.5 and abs(y)<=4:continue
        prev=r[i-1] if i else None
        shifting=any(k['state'][5]!=g for k in r[max(0,i-3):i+4])
        phase='brake' if prev and prev['cmd'][2]>0 else 'gear' if shifting else 'other'
        yield dict(id=m['id'],frame=i,speed=v,a=a,ay=y,gear=g,phase=phase,near_shift=shifting,
          preceding=prev['info']['reason'] if prev else '',prev_cmd=prev['cmd'] if prev else '',
          prev_ax=prev['state'][1] if prev else '',reason=x['info']['reason'],output=x['cmd'])
def bench():
    out=[]
    for key in ['shift','launch','match','substep10','substep5','spool0','spool1','spool2']:
        choices,trials=json.load(gzip.open(BASE/'records/bench'/(key+'.json.gz')))
        for setting,r in zip(choices,trials):
            n,g,v,a,u=np.array(r).T
            engaged=first(g>0)
            out.append(dict(test=key,setting=setting,engaged=engaged,peak_first34=max(a[:34]),peak=max(a),peak_speed=max(v),
                     high=sum(a>3.5),low=sum(a< -6.5),jerk95=np.percentile(abs(np.diff(a))*20,95)))
    table('02_clutch.csv',out)
if __name__=='__main__':
    tracks=[]
    errors=[]
    for p in sorted((BASE/'records').glob('main?/*.json.gz')):
        if '_v1.' in p.name:continue
        m,r=unpack(p)
        tracks.append(check(m,r))
        if m['job']['arm']=='full':errors.extend(faults(m,r))
    table('04_tracks.csv',tracks)
    table('06_force.csv',errors)
    bench()
    print('initial',len(errors),Counter(x['phase'] for x in errors))
    print('full tracking', {k:sum(x[k] for x in tracks if x['arm']=='full') for k in list(tracks[0])[4:]})
