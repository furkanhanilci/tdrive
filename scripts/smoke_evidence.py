"""Read-only analysis of physical CARLA returns. Empty windows are missing evidence."""
from collections import defaultdict
import csv
import json
from pathlib import Path
import sys
import numpy as np
from scipy.signal import savgol_filter
from phase1_evidence import read,summarize_probe


def percentiles(values):
    return np.percentile(values,[50,95,99,100]).tolist() if len(values) else None


def windows(a,j,v,gear,brake):
    a,j,v,gear,brake=map(np.asarray,(a,j,v,gear,brake))
    if (not len(a) or len({x.shape for x in (a,j,v,gear,brake)})!=1
            or not np.isfinite([a,j,v,gear,brake]).all()):
        raise ValueError('physical samples')
    brk=np.isclose(brake,.95,atol=1e-6,rtol=0)
    release=np.zeros(len(j),bool)
    shift=release.copy()
    prev=None
    changes=[]
    for i,g in enumerate(gear):
        if i and brk[i-1] and not brk[i]:release[i:i+20]=True
        if (g==2 and prev==1) or (i and g==1 and prev is None and gear[i-1]==0):
            changes.append([i+1,int(g)])
            shift[max(i-3,0):i+4]=True
        if g>0:prev=g
    release &= ~brk
    shift &= ~(release|brk)
    moving=(v>.5)&~(brk|release|shift)
    def stats(x,y):
        return dict(n=len(x),ax_min=float(min(y)) if len(y) else None,ax_max=float(max(y)) if len(y) else None,abs_p95=float(np.percentile(abs(x),95)) if len(x) else None,
                    peak=float(max(abs(x))) if len(x) else None)
    empty=np.array([])
    groups=dict(brk=brk,release=release,shift=shift,cruising=moving,other=~(moving|brk|release|shift))
    return dict(raw=stats(j,a),sg5=stats(savgol_filter(a,5,2,1,delta=.05) if len(a)>=5 else empty,
                savgol_filter(a,5,2) if len(a)>=5 else empty),shifts=changes,
                ax_violation=int(((a>3.5)|(a< -6.5)).sum()),
                **{k:stats(j[m],a[m]) for k,m in groups.items()})


def report(folder):
    summary=summarize_probe(folder)
    rows=read(folder/'ticks.jsonl')
    if not rows:return summary
    vals=lambda key:[r[key] for r in rows]
    v=vals('speed')
    usage=[r['process_mib'] for r in read(folder/'nvml.jsonl') if 'process_mib' in r]
    summary['process_mib']=[{k:max(d[i][k] for d in usage if d[i].get(k)!=None)
                             for k in set(k for d in usage for k,vv in d[i].items() if vv!=None)}
                            for i in range(2)]
    summary['m15_brk']=sum(r['decision']['emergency'] for r in rows)
    summary['steer_peak']=max(abs(r['readback'][1]) for r in rows)
    summary['imu_frames']=sum('inertial' in r['input'] for r in rows)
    summary.update(physical=windows(vals('ax'),vals('jerk'),v,vals('gear'),[.95 if r['decision']['emergency'] else 0. for r in rows]),
                   measured_kmh=max(v)*3.6,at40_kmh=v[39]*3.6 if len(rows)>=40 else None,
                   final_kmh=v[-1]*3.6,moving20=sum(s*3.6>=20 for s in v))
    summary['profile_kmh']={str(i+1):v[i]*3.6 for i in [0,19,39,59,79,99] if i<len(v)}
    summary['distance_m']=sum(vals('step_m')) if 'step_m' in rows[0] else None
    summary['odometric_m']=sum((r['decision']['speed']+r['speed'])*.025 for r in rows)
    signals=defaultdict(set)
    visited=set()
    selected=[]
    summary['plan_age_ms']=percentiles([r['decision']['age_ms'] for r in rows if 'age_ms' in r['decision']])
    stages=defaultdict(list)
    for row in rows:
        frame=row['decision'].get('plan_frame',row['input']['frame'])
        if frame in visited:continue
        visited.add(frame)
        packet=json.loads((folder/(str(frame)+'.json')).read_bytes())
        start=packet['input']['capture_ns']
        if 'delivery' in packet:
            selected.append((packet['delivery']['packets']['cpu.done']['end_ns']-packet['decision']['gate_start'])/1e6)
        for key in ('tracks','horizons','scores','flow','dit','world'):
            if key in packet:
                data=packet[key]
                if data['frame']!=frame or data['capture_ns']!=start:
                    raise ValueError('generation')
                signals[key].add(json.dumps(data[key],allow_nan=False))
                stages[key].append((data['ready_ns']-start)/1e6)
    summary['planning_keyframes']=len(visited)
    summary['m11_guard_ms']=percentiles(selected)
    summary['unique_payloads']={k:len(v) for k,v in signals.items()}
    summary['capture_ready_ms']={k:percentiles(v) for k,v in stages.items()}
    return summary


if __name__=='__main__':
    print(json.dumps([report(Path(folder)) for folder in sys.argv[1:]],allow_nan=False,indent=2))
