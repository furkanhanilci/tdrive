"""Estimate radial errors against the change of the actual center range. Offline only."""
from pathlib import Path
import json,math
import numpy as np

import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[2]/"src"))
from taudrive.v2.multi import radial_fusion
base=Path('outputs/v2')
out={}
for group in ['plan_multi','plan_data','plan_six']:
    for p in sorted((base/group).glob('*_v2.json')):
        ep,rows=json.loads(p.read_text())
        errors=[]
        rejected=0
        obs={x['observation_frame']:x for x in rows}
        seen=set()
        for x in rows:
            z=x['rgb']
            frame=z['frame']
            if frame in seen or not z['fresh'] or frame-1 not in obs:continue
            if frame!=z.get('radar_frame') or len(z.get('radar_matches',[]))!=1 or len(z['injected'])!=1:continue
            a=z['injected'][0]
            if a['age_ms']!=50*(x['observation_frame']-frame):continue
            b=obs[frame]
            if len(b['actors'])!=1 or b['actors'][0]['kind']!='vehicle' or a['kind']!='vehicle':continue
            match=z['radar_matches'][0]
            if match['id']!=a['id']:continue
            seen.add(frame)
            def dist(r):
                lead=r['actors'][0]
                return math.dist(r['pose_xy'],(lead['x'],lead['y']))
            radial=(dist(b)-dist(obs[frame-1]))/.05
            vis=match['visual']
            radar=match['radial']
            fused,accepted=radial_fusion(vis,radar)
            rejected+=int(not accepted)
            errors.append(np.abs(np.array([vis,radar,fused])-radial))
        if errors:
            out[group+'/'+p.stem]=dict(n=len(errors),rejected=rejected,mae=np.mean(errors,axis=0).tolist(),p95=np.percentile(errors,95,axis=0).tolist())
            print(group,p.stem,len(errors),np.round(np.mean(errors,axis=0),3))
(base/'vision/radar_eval.json').write_text(json.dumps(out,indent=2))
