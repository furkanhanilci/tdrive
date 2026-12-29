"""Read-only evaluator. Rebuild each accepted road and verify the original route id."""
import carla
import csv, json, os, hashlib, itertools, statistics
from collections import Counter
from pathlib import Path
from benchmark_routes import pick_route
from generate_scenarios import FAMILIES,SCALES,TOWNS

def main(out):
    folder=Path(os.environ['CARLA'])/'CarlaUE4/Content/Carla/Maps/OpenDrive'
    specs={s['id']:s for s in json.loads(Path("scenarios_manifest.json").read_text())["scenarios"]}
    rows=list(csv.DictReader(open("reports/pre_antigravity/roads.csv")))
    types=['geometry_only','event_geometry','grade','repeated_road','repeated_road|event_geometry','repeated_road|grade']
    with (out/'allocation.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['package','scale','map','initial','final',*types,'duplicate_retries'])
        for pack,size,town in itertools.product(FAMILIES,SCALES,TOWNS):
            sub=[r for r in rows if r['id'].startswith(pack+'-'+size+'-')]
            old=[r for r in sub if r['initial']==town]
            count=Counter(r['original_status'] for r in old)
            w.writerow([pack,size,town,len(old),sum(r['town']==town for r in sub),*[count[t] for t in types],sum(int(r['duplicate_retries']) for r in old)])
    with (out/'overlap.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow(['map','routes','pairs','shared','mean_jaccard','max_jaccard','mean_smaller_covered','same_lane_pairs'])
        for town in TOWNS:
            data=(folder/(town+'.xodr')).read_bytes()
            m=carla.Map(town,data.decode())
            starts=sorted(m.generate_waypoints(15.),key=lambda p:(p.road_id,p.lane_id,p.s))
            sets=[]
            for row in rows:
                if row['town']!=town:continue
                s=specs[row['id']]
                trace=[]
                result=pick_route(m,starts,dict(s,seed=s['route_seed']),trace)
                if not trace or result['route_sha256']!=s['route_sha256'] or hashlib.sha256(data).hexdigest()!=s['map_sha256']:
                    raise ValueError(s['id'])
                sets.append((set(trace),set(k[:2] for k in trace)))
            J=[]; C=[]; L=0
            for (a,b),(c,d) in itertools.combinations(sets,2):
                shared=len(a&c)
                J.append(shared/(len(a)+len(c)-shared))
                C.append(shared/min(len(a),len(c)))
                L+=not b.isdisjoint(d)
            w.writerow([town,len(sets),len(J),sum(x>0 for x in J),statistics.mean(J),max(J),statistics.mean(C),L])
            f.flush()
if __name__=='__main__':main(Path(os.environ['R'])/'phase0')
