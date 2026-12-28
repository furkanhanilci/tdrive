from heads import *
from mapfree import Lamps
from pathlib import Path
from score import table
road=np.array([[0.,0.],[35.,0.]])
rows=[]
for fold in ['signals','photos']:
    for p in sorted(Path('.local',fold).glob('*.png')):
        if any(s in p.stem for s in ('_ins','_left','_right','_rear')):continue
        parts=p.stem.split('_')
        truth=parts[-1].lower() if fold=='signals' else 'unknown'
        im=cv2.imread(str(p))
        if im.shape[:2]!=(540,960):continue
        loc=aspects(im,road)
        clamp=LampTracker()
        d,col=clamp.step(im,road,0.)
        d,col=clamp.step(im,road,0.)
        old=Lamps().step(im,road,0.)[1]
        rows.append(dict(frame=p.stem,fold=fold,truth=truth,baseline=old,rgb=col,ok=int(col==truth),old_ok=int(old==truth),distance=d,pixel=str(loc[0][3:]) if loc else None))
        if truth!='unknown' or col!='unknown':print(p.stem,old,col,round(d or 0),loc[:1])
    a=[r for r in rows if r['fold']==fold]
    print(fold,len(a),sum(r['old_ok'] for r in a),sum(r['ok'] for r in a))
table('reports/benchmarks/aspects.csv',rows)
