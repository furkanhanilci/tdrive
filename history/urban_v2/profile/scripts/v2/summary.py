from pathlib import Path
import numpy as np,json,csv,collections,sys
D=Path('outputs/v2')
def summarize(group,arm):
    files=sorted((D/group).glob('*_'+arm+'.json'))
    if not files:return
    pairs=[json.loads(f.read_text()) for f in files]
    eps=[e for e,_ in pairs]
    rows=[r for _,rr in pairs for r in rr]
    def pct(k,p):return round(float(np.percentile([abs(x[k]) for x in rows if x[k]!=None],p)),3)
    def total(k):return sum(x[k] for x in eps)
    result=dict(group=group,arm=arm,episodes=len(files),frames=len(rows),distance=round(total('distance_m'),2),
        rc=round(total('route_completion_pct')/len(files),3),ds=round(total('driving_score')/len(files),3),
        near=total('goal_within_5m'),contact=total('collisions'),lanes=total('lane_invasions'),
        ay=pct('ay_mps2',100),jerk=pct('jerk_mps3',95),peak_jerk=pct('jerk_mps3',100),
        wall=pct('wall_ms',95),control=pct('m14_ms',95),late=sum(x['wall_ms']>50 for x in rows),
        other=sum(x['command_origin']!='m15' for x in rows),m17=total('m17_ok'),wrong=total('m22_wrong_accept'))
    print(result)
    if arm=='v2':
        for x in rows:
            if x['command_origin']=='m15':
                assert x['m13_accepted'] and x['v2']['joint'] and x['v2']['rho']<=1 and x['m22_source']=='primary_v2'
                assert x['capture_ns']<=x['authority_ns']<=x['write_ns']<=x['command_ns']
                assert not (x['throttle'] and x['brake'])
    return result
rows=[r for g in sys.argv[1:] for a in ['base','v2'] if (r:=summarize(g,a))]
with open(D/'campaign.csv','w') as f:
 w=csv.DictWriter(f,fieldnames=rows[0].keys())
 w.writeheader()
 w.writerows(rows)
