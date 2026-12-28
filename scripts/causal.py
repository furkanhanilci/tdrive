"""Local intervention on exactly the pre-command controller state. No CARLA target is written."""
from score import *
from decision import Decision
from planner import verify
from copy import copy
import os
from itertools import chain
# Compare applied control, not internal logits or proposal indices.
def different(a,b):return max(abs(float(x)-float(y)) for x,y in zip(a['cmd'],b['cmd']))
def one(f):
    m,rows=read(f)
    if m.get('error') or m['job']['arm']!='full' or m['job']['off']:return []
    modules='vlm epistemic dit selector branch risk bev lane signal context lateral tactical adapt smooth'.split()
    if 'boxes' in rows[0]['info']:
        modules.extend(('radar','mot'))
        from vision import Tracker
        trackers={k:Tracker() for k in ('radar','mot')}
    c=Decision('replay','full',[])
    trial={k:Decision(k,'full',[k]) for k in modules}
    diffs=defaultdict(list)
    decisions=Counter()
    actions=Counter()
    intent=Counter()
    aligned=[]
    for i,r in enumerate(rows):
        z=r['info']
        t=z['tracks']
        road=np.array(z['road'])
        occ=z['occ']
        light=z['red']
        scores=z['scores']
        ep=tuple(z['ep'])
        v=r['state'][0]
        for k,d in trial.items():
            d.prev=c.prev;d.delta=c.delta;d.act=copy(c.act)
            objects=t;path=road;block=occ;red=light;check=ep
            if k=='signal':red=None
            if k=='bev':block=dict(blind=1000.,shadow=0,occupied=0)
            if k=='lane':
                if 'aim' not in z:continue
                x,y=z['aim']
                path=np.c_[road[:,0],road[:,0]*y/x]
            if k in ('radar','mot'):
                tr=trackers[k]
                tr.step(z['frame'],z['pose'],v,z['boxes'],np.asarray(z['radar']).reshape(-1,3),k!='radar',k!='mot')
                objects=tr.predict(z['frame'],z['pose'])
                if k=='radar':block=dict(blind=1000.,shadow=0,occupied=0)
            if k in ('vlm','signal','radar','mot','bev'):
                check=verify(None if k=='vlm' else scores,objects,block,red is not None)
            if k=='epistemic':check=('DISABLED','UNKNOWN',0.)
            proposals=[] if k=='dit' else z['generated']
            b=d.step(i,r['state'],m['job']['k'],objects,path,block,red,check,proposals)
            diffs[k].append(different(b,z))
            intent[k]+=int(check[:2]!=ep[:2])
            actions[k]+=int(b['action']!=z['action'])
            decisions[k]+=int(b['mode']!=z['mode'] or b['reason']!=z['reason'])
        a=c.step(i,r['state'],m['job']['k'],t,road,occ,light,ep,z['generated'])
        aligned.append(different(a,z))
    if max(aligned)>1e-6:raise RuntimeError((f,'reproduction mismatch',max(aligned)))
    return [dict(id=m['id'],profile=f.parent.name,module=k,n=len(x),factual_max_abs=max(aligned),
        changed=int((np.array(x)>1e-6).sum()),pct=100*np.mean(np.array(x)>1e-6),
        practical=int((np.array(x)>.01).sum()),practical_pct=100*np.mean(np.array(x)>.01),max_abs=max(x),
        intent=intent[k],actions=actions[k],mode_or_safety=decisions[k]) for k,x in diffs.items()]
if __name__=='__main__':
    data=[]
    for directory in sys.argv[2:]:
        for f in sorted(Path('records',directory).glob('*.json.gz')):
            data.extend(one(f))
            table('reports/ablations/'+sys.argv[1]+'.csv',data)
            print(f,len(data),flush=True)
