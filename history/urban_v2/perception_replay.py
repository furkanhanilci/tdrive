"""Offline paired one-decision perturbation on recorded CARLA observations.
The reference alone updates controller memory. No simulator state is written.
"""
import time,copy,sys,gzip,json,os
from pathlib import Path
from bridge import Controller,Writer
from policy import Learned
from metrics import table,BASE
from vision import Tracker
OFF=['radar','mot']
def make_request(m,r):
    pos=r['pose']
    w=m['path']
    i=min(range(len(w)),key=lambda i:(pos[0]-w[i][0])**2+(pos[1]-w[i][1])**2)
    return dict(wps=w[max(0,i-1):i+27],kmh=m['job']['k'],red=r['info']['red'],
                **{k:r[k] for k in ['n','pose','state','tracks','age','wall_age']})
def run(paths,tag):
    claims=[json.loads(p.read_text()) for p in sorted((BASE.parent/'tdrive/outputs/v2/plan_data/van_only_1_v2').glob('*.vqa'))]
    assert len(claims)==8 and all(x['visibility']=='OPEN' for x in claims)
    net=Learned()
    ctl=Controller(net)
    probe=Controller(net)
    outputs=[]
    for j,p in enumerate(paths):
        m,rows=json.load(gzip.open(p))
        ctl.reset(m['id'],'full',[])
        cam=Tracker()
        hist={x['frame']:x for x in rows}
        start=len(outputs)
        for r in rows:
            q=make_request(m,r)
            if r['camera']>=0:
                old_frame=hist[r['camera']]
                cam.step(r['camera'],old_frame['pose'],old_frame['state'][0],r['boxes'],[],False)
            camera_only=cam.predict(r['frame'],r['pose'])
            # Nearest current output is the single-track counterfactual.
            # The independent live MOT ablation also discards history at every step.
            single=sorted(r['tracks'],key=lambda t:t['x']**2+t['y']**2)[:1]
            # Predetermined one-in-five sample, counterbalanced across episodes.
            if (j+r['n'])%5==0:
                old=(net.m05_bev_hist.copy(),net.m05_ego_hist.copy(),net.h)
                for off in OFF:
                    net.m05_bev_hist,net.m05_ego_hist,net.h=old[0].copy(),old[1].copy(),old[2]
                    probe.arm='full'
                    probe.off={off} if off!='OPEN' else set()
                    probe.writer=Writer('replay')
                    probe.act=copy.copy(ctl.act)
                    probe.prev=ctl.prev
                    extra=dict(tracks=camera_only if off=='radar' else single)
                    # Isolated writer for a single cycle. n is only a serial number.
                    a=probe.decide(dict(q,n=0,ts=time.monotonic_ns(),**extra))
                    diff=max(abs(i-k) for i,k in zip(a['cmd'],r['cmd'])) if a['accepted'] else None
                    outputs.append(dict(id=m['id'],frame=r['n'],off=off,accepted=a['accepted'],difference=diff,
                       changed=(diff>1e-6 if diff is not None else None),claim=None,
                       intent_changed=abs(a['info']['want']-r['info']['want'])>1e-6,age=r['age']))
                net.m05_bev_hist,net.m05_ego_hist,net.h=old
            actual=ctl.decide(dict(q,ts=time.monotonic_ns()))
            if (j+r['n'])%5==0:
                error=max(abs(i-k) for i,k in zip(actual['cmd'],r['cmd'])) if actual['accepted'] else None
                for x in outputs[-len(OFF):]:
                    x.update(baseline_error=error,matched=actual['accepted'] and error<1e-6 and r['source']!='failsafe')
        print(p.name,len(rows),len(outputs)-start,sum(not x['matched'] for x in outputs[start:]),flush=True)
    table('04_vision'+tag+'.csv',outputs)
if __name__=='__main__':
    tag=sys.argv[1]
    run(sorted((BASE/'records'/('main'+tag)).glob('*_full.json.gz')),tag)
