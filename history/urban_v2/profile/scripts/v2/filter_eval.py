"""Actor truth used for scoring only. Compare velocities at measurement time."""
from taudrive.v2.track_filter import MotionFilter
import numpy as np,json
from pathlib import Path
import sys
live = '--live' in sys.argv
d=Path('outputs/v2') / ('filtered_rgb' if live else 'traced_rgb')
out={}
for f in d.glob('*_v2.json'):
    ep,rows=json.loads(f.read_text())
    truth={x['observation_frame']:x['actors'] for x in rows}
    est=MotionFilter()
    errors=[]
    for x in rows:
        actors=x['rgb']['injected']
        if not actors:continue
        a=actors[0]
        frame=x['observation_frame']-round(a['age_ms']/50)
        if frame==est.frame:continue
        if live:
            a,b=x['rgb']['unfiltered'],a
        replay=est.update(frame,a)
        if live:
            assert all(abs(replay[k]-b[k])<1e-6 for k in ('x','y','vx','vy'))
        else:
            b=replay
        obs=truth[frame]
        if len(obs)!=1 or a['kind']!=obs[0]['kind']:continue
        errors.append([np.hypot(t['vx']-obs[0]['vx'],t['vy']-obs[0]['vy']) for t in [a,b]])
    if errors:
        out[f.stem]=dict(n=len(errors),mean=np.mean(errors,axis=0).tolist(),p95=np.percentile(errors,95,axis=0).tolist())
print(out)
(d/'motion.json').write_text(json.dumps(out,indent=2))
