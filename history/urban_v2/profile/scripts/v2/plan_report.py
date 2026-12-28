"""Compare CARLA profiles without pooling scenario-dependent success labels."""
import csv,json,sys
from pathlib import Path
from collections import Counter
import numpy as np

root=Path('outputs/v2')
groups=sys.argv[1:] or ['control_base','plan_qp','plan_multi','plan_data','plan_six','plan_final','resume_control','resume_check']
results=[]
for name in groups:
    folder=root/name
    if not (folder/'complete').exists(): continue
    frames=[]
    for path in sorted(folder.glob('*_v2.json')):
        ep,rows=json.loads(path.read_text())
        assert ep['m17_ok'] and not ep['m22_wrong_accept'] and len(rows)==ep['steps_executed']
        for x in rows:
            z=x['rgb']
            if not z['fresh']:assert z['cap']==0 and x['throttle']==0
            if x['command_origin']=='m15':
                assert x['m13_accepted'] and x['m15_accepted'] and x['m22_source']=='primary_v2'
                assert x['v2']['joint'] and 0<=x['v2']['rho']<=1
                assert x['v2']['target']<=z['cap']+1e-6
                assert not (x['throttle'] and x['brake'])
                assert x['capture_ns']<=x['authority_ns']<=x['write_ns']<=x['command_ns']
            if z.get('radar_matches'):assert z['frame']==z['radar_frame']
        frames.extend(rows)
        lag=None
        if ep['scenario']=='lead_resume':
            lag=next((round((i-340)*.05,2) for i in range(340,len(rows)-4)
                      if all(x['speed_mps']>.5 for x in rows[i:i+5])),None)
        results.append(dict(group=name,scenario=ep['scenario'],route=ep['route_id'],n=len(rows),
            contacts=ep['collisions'],lanes=ep['lane_invasions'],goal=ep['goal_within_5m'],pct=ep['route_completion_pct'],
            resume=lag,initial=sum(x['m14_reason']=='initial_constraint' for x in rows),
            late=sum(x['wall_ms']>50 for x in rows),standstill=sum(x['speed_mps']<.1 for x in rows),
            radar=sum(bool(x['rgb'].get('radar_matches')) for x in rows),
            drop=sum(bool(x['rgb'].get('injected_dropout')) for x in rows),
            max_tracks=max(len(x['rgb']['injected']) for x in rows),
            jerk=round(float(np.percentile([abs(x['jerk_mps3']) for x in rows[1:]],95)),2)))
    assert frames
    print(name,len(frames),'p95 wall/cycle/jerk',*[round(float(np.percentile([abs(x[k]) for x in frames if x[k]!=None],95)),2) for k in ('wall_ms','cycle_ms','jerk_mps3')],
          'late',sum(x['wall_ms']>50 for x in frames),'emergency',sum(x['command_origin']!='m15' for x in frames),
          'init',sum(x['m14_reason']=='initial_constraint' for x in frames),
          'radar',sum(bool(x['rgb'].get('radar_matches')) for x in frames))
if results:
    with open(root/'vision/plan.csv','w',newline='') as f:
        writer=csv.DictWriter(f,fieldnames=list(results[0]))
        writer.writeheader()
        writer.writerows(results)
