"""Conservative active-window summary. Numbers exclude post-inference idle residency."""
import json,sys,math
from pathlib import Path
import numpy as np

def read(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.startswith('{')]

def stats(x):
    if not x or not np.isfinite(x).all():
        raise ValueError('no finite sample')
    return dict(n=len(x),ms=np.percentile(x,[50,95,99,100]).round(6).tolist())

def summarize(d):
    monitors=read(d.with_suffix('.monitor.jsonl'))
    runs=[r for r in monitors if r['started'] and not r['done']]
    if not runs or len(monitors[-1]['done'])!=3:
        raise ValueError('incomplete inference')
    start,end=runs[0]['t'],runs[-1]['t']
    def window(k):
        return [r for r in read(d/(k+'.jsonl')) if r['start']>=start and r['end']<=end]
    sensors=[r for r in read(d/'sensors.jsonl') if start<=r['t']<=end]
    if not sensors or any(a['frame']+1!=b['frame'] for a,b in zip(sensors,sensors[1:])):
        raise ValueError('stream continuity')
    cards=[]
    for i in (0,1):
        g=[r['gpu'][i] for r in runs]
        cards.append(dict(index=i,peak_mib=max(int(r['gpu'][i][1]) for r in monitors),
                    bus=sorted({x[4]+'x'+x[5] for x in g}),
                    utilization_p50=float(np.median([int(x[3]) for x in g])),
                    min_free_mib=min(int(x[2]) for x in g)))
    control=window('control')
    copies=window('copy')
    by_size=[]
    for size in sorted({r["size"] for r in copies}):
        for src in (0,1):
            for host in (False,True):
                times=[r['ms'] for r in copies if (size,src,host)==(r['size'],r['src'],r['host'])]
                by_size.append(dict(src=src,size=size,host=host,**stats(times)))
    return dict(scope='parallel sensor IO, snapshot inference and CPU replay only',
        duration_s=(end-start)/1e9,frames=len(sensors),radar_bytes=sum(r['radar_bytes'] for r in sensors),
        cards=cards,control=stats([r['ms'] for r in control]),
        dispatch=stats([r['with_wait_ms'] for r in control]),
        intersect=sum(any(a['start']<b['end'] and b['start']<a['end'] for b in copies) for a in control),
        transfers=by_size)
if __name__=='__main__':
    print(json.dumps(summarize(Path(sys.argv[1])),indent=2))
