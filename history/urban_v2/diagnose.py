from pathlib import Path
import sys,json,gzip
from collections import Counter
import numpy as np
from vision import to_body
base=Path(__file__).resolve().parent
for arg in sys.argv[1:]:
 for p in sorted((base/'records').glob(arg+'*.json.gz')):
    m,r=json.load(gzip.open(p))
    v,a,y,vy,yaw,g,pitch=np.array([x['state'] for x in r]).T
    j=np.abs(np.diff(a))/.05
    wall=[x['wall'] for x in r]
    print(p.name,len(r),round(m['progress']),len(m['collisions']),len(m['lanes']),'v',np.round([v.mean()*3.6,v.max()*3.6],1),'a',np.round([min(a),max(a),max(abs(y))],2),'j',np.round([np.percentile(j,95),max(j)],1),'ms',np.round(np.percentile(wall,[50,95,100]),1),sum(t>50 for t in wall),'sources',dict(Counter(x['info']['reason'] for x in r)),dict(Counter(x['info'].get('mode') for x in r)))
    if '--detail' in sys.argv:
        for i,x in enumerate(r):
            if i%15==0 or abs(a[i])>3.5 or x['info']['emergency'] and (not i or not r[i-1]['info']['emergency']):
                print(i,*np.round([v[i],a[i],g[i],x['cmd'][0],x['cmd'][2],x['info']['want'],x['info']['gap']],2),x['info']['reason'],x['age'],[(o['kind'][0],*np.round([o['x'],o['y'],o['vx']],1)) for o in x['tracks'][:2]])
