"""Descriptive audit only. Reads the 16 development episodes, no controller writes."""
import csv
import json
import math
from pathlib import Path
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / "outputs/v2"


def audit(group, path):
    episode, rows = json.loads(path.read_text())
    assert len(rows) == episode["steps_executed"]
    assert all(b["observation_frame"] == a["observation_frame"] + 1 for a,b in zip(rows,rows[1:]))
    dt = .05
    def count(test):
        return sum(bool(test(x)) for x in rows)
    def gap(x):
        a = x['actors'][0]
        return math.dist(x['pose_xy'], (a['x'], a['y']))
    def above(start, threshold):
        return next((round(i*dt,2) for i in range(len(rows)-start-4)
                     if all(x['speed_mps'] > threshold for x in rows[start+i:start+i+5])),None)
    def conflict(x):
        return (x['rgb']['fresh'] and x['rgb']['hold'] and x['rgb']['cap']==0
                and x['command_origin']=='m15' and x['v2'].get('goal',0)>0
                and x['v2'].get('target')==0 and x['v2'].get('behavior')=='RELEASE')
    # Ego motion in simulator world. The first actor can be a van or pedestrian.
    last=rows[-1]
    actor=last['actors'][0] if last['actors'] else None
    jerk=np.array([abs(x['jerk_mps3']) for x in rows[1:]])
    peak=np.argmax(jerk)+1
    return dict(group=group,run=path.stem,n=len(rows),goal=episode['goal_within_5m'],
        pct=episode['route_completion_pct'],slow=count(lambda x:x['speed_mps']<.1),
        latch=count(lambda x:x['rgb']['hold']),release_zero=count(conflict),
        slow_release_zero=count(lambda x:conflict(x) and x['speed_mps']<.1),
        end_behavior=last['v2'].get('behavior'),end_speed=round(last['speed_mps'],3),
        end_goal=round(last['v2'].get('goal',0),3),end_cap=round(last['rgb']['cap'],3),
        end_actor=actor and actor['kind'],end_actor_speed=actor and round(math.hypot(actor['vx'],actor['vy']),3),
        end_centers=actor and round(gap(last),2),
        resume_05_s=above(340,.5) if 'lead_resume' in path.name else None,
        jerk95=round(np.percentile(jerk,95),2),peak_step=int(peak),peak=round(max(jerk),2),
        peak_prev_reason=rows[peak-1]['m14_reason'],peak_prev_brake=rows[peak-1]['brake'],
        peak_speed=round(rows[peak]['speed_mps'],3))


if __name__ == '__main__':
    results=[audit(group,p) for group in ('extra_rgb','traced_rgb','filtered_rgb')
             for p in sorted((ROOT/group).glob('*_v2.json'))]
    assert len(results)==16 and sum(r['n'] for r in results)==9599
    with (ROOT/'vision/planning_audit.csv').open('w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)

    # Associate command at t with acceleration change observed at t+1.
    from collections import Counter
    command = Counter()
    high = Counter()
    reasons = Counter()
    nav = {}
    for s in results:
        rows=json.loads((ROOT/s['group']/(s['run']+'.json')).read_text())[1]
        for prev,x in zip(rows,rows[1:]):
            origin=prev['command_origin']
            command[origin]+=1
            if abs(x['jerk_mps3'])>100:
                high[origin]+=1
            if prev['m14_reason']=='initial_constraint':
                reasons['n']+=1
                if not -6.5<=prev['ax_mps2']<=3.5:
                    reasons['outside_a']+=1
        if s['run']=='lead_resume_1_v2':
            start=340
            free=next(i for i,x in enumerate(rows) if i>=start and x['rgb']['fresh']
                      and not x['rgb']['hold'] and x['rgb']['cap']>0)
            end=start+round(s['resume_05_s']/.05)
            launch=dict(first_free=free,stable_motion=end,
                        rejected=[i for i in range(free,end) if rows[i]['command_origin']!='m15'])
    with (ROOT/'nav.csv').open() as f:
        dev=list(csv.DictReader(f))
    assert {r['role'] for r in dev} <= {'train','calibration','validation'}
    for suite in sorted({r['suite'] for r in dev}):
        for role in ['all','train','calibration','validation']:
            subset=[r for r in dev if r['suite']==suite and role in ('all',r['role'])]
            assert len(subset)==len(set(r['log'] for r in subset))
            a,b,o=np.array([[float(r[k]) for k in ('N8','GTRS','oracle')] for r in subset]).T
            gated=np.where([float(r['speed'])>=.1 for r in subset],b,a)
            delta=gated-a
            boot=np.random.default_rng(42).choice(delta,(10000,len(delta))).mean(axis=1)
            nav[suite+'_'+role]=dict(n=len(subset),n8=a.mean(),gtrs=b.mean(),gated=gated.mean(),
                 oracle=o.mean(),delta=delta.mean(),ci=np.percentile(boot,[2.5,97.5]).tolist(),
                 better=int(sum(delta>1e-6)),worse=int(sum(delta< -1e-6)),without_largest_gain=float(np.mean(np.sort(delta)[:-1])))
    analysis=dict(transitions=command,jerk_above_100=high,initial_constraint=reasons,
                  launch=launch,post_hoc_nav=nav)
    (ROOT/'vision/planning_analysis.json').write_text(json.dumps(analysis,indent=2,allow_nan=False))

    import os
    import xml.etree.ElementTree as ET
    maps=Path(os.environ.get('CARLA_MAPS',str(Path.home()/'research/vlm-driving-thesis/third_party/CARLA_0.9.15/CarlaUE4/Content/Carla/Maps')))
    files=ROOT.parents[1]/'vendor/Bench2Drive/leaderboard/data'
    inventory=ROOT/'vision/route_inventory.csv'
    with inventory.open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['set','route_id','town','scenario','local_umap'])
        for name in ('drivetransformer_bench2drive_dev10','bench2drive220'):
            routes=ET.parse(files/(name+'.xml')).getroot()
            for route in routes:
                town=route.attrib['town']
                writer.writerow([name,route.attrib['id'],town,
                                 '|'.join(s.attrib['type'] for s in route.iter('scenario')),
                                 (maps/(town+'.umap')).is_file() if maps.is_dir() else 'unknown'])
