"""Read-only verification of a single synchronous intervention. No release certification."""
from pathlib import Path
import sys,json,math
from policy_replay import extract
from astra_policy import Evidence
from intent_json import parse
import numpy as np

def check(condition,reason):
    if not condition:
        raise ValueError(reason)

def clock(packet,frame):
    Evidence(packet['gen_id'],packet['source_ms'],packet['ttl_ms']).check(frame,frame*50)
    check(packet['frame']==frame and packet['source_ms']==frame*50 and packet['ttl_ms']==50,'M23 clock')
    check(packet['ready_ns']>0,'worker timestamp')


def verify(path,*,strict=True):
    meta=json.loads((path/'finished.json').read_text())
    check(meta['released'] and not meta['full'], 'invalid intervention record')
    data=json.loads((path/'intervention.json').read_text())
    d,w=data['decision'],data['writer']
    frame=d['frame']
    packets={}
    for field in ('flow','dit','scores','horizons','tracks','bev','grounding'):
        r=extract(path,field)
        # Before frame normalization M07 stored the NAVSIM token as decimal text.
        if field=='flow' and r['frame']==str(frame):r['frame']=frame
        packets[field]=r
        check(r['frame']==frame,'evidence frame')
        if 'world' in meta['roles']:clock(r,frame)
        if field in ('flow','dit'):
            check(np.shape(r[field])==(6,8,3) and np.isfinite(r[field]).all(),'plan shape or nonfinite')

        if field=='horizons':check(len(r[field])==5, 'invalid intervention record')
        if field=='bev':check(len(r[field]['views'])==6 and min(r[field]['views'].values())>0, 'invalid intervention record')
    if strict:
        check(set(meta['roles'])=={'carla','depth','dino','dit','flow','internvl','m05','rtdetr','sam2','ssd','surround','world'}, 'worker set')
        check('semantic_json' in packets['scores'],'missing semantic output')
    if 'world' in meta['roles']:
        row=extract(path,'world')
        clock(row,frame)
        world=row['world']
        check(world['actors']==len(packets['tracks']['tracks']),'M26 actor count')
        for key in ('risk','bev'):
            if key=='bev' and 'semantic_json' not in packets['scores']:continue
            a=np.asarray(world[key],dtype=float)
            check(a.shape==(18,8) and np.isfinite(a).all() and 0<=a.min()<=a.max()<=1,'M26 '+key)
    if 'semantic_json' in packets['scores']:
        parse(packets['scores']['semantic_json'])
        check(all(p['ready_ns']<=d['gate_start'] for p in (*packets.values(),row)),'future evidence')
        masks=packets['tracks']['mask_history']
        check([r['frame'] for r in masks]==list(range(frame-30,frame+1,10)),'mask chronology')
        for prev,current in zip(masks,masks[1:]):
            check(set(current['continued']) <= (prev['instances'].keys() & current['instances'].keys()),'mask continuity')
        active=json.loads((path/'audit.json').read_text())['active']
        check(len(active['candidates'])==18 and {(v['source'],v['index']) for v in active['candidates']}==
              {(src,i) for src in ('flow','dit','geo') for i in range(6)},'pool')
        check(active['attempts'][-1]['receipt']==d['reference'],'M11 receipt')
    check(len(w['cmd'])==3 and all(math.isfinite(x) for x in w['cmd']),'command shape')
    check(w['issued']<=w['written'] and len(w['token'])==64,'M15 write receipt')
    check(d['attempts'][0]['remaining']<=18 and d['attempts'][-1]['accepted'], 'invalid intervention record')
    check(d['attempts'][-1]['receipt']==d['reference'], 'invalid intervention record')
    check(w['accepted'] and w['ratio'] is None and w['cmd']==d['cmd'], 'invalid intervention record')
    check(data['frame_after']==frame+1 and w['cmd'][0]*w['cmd'][2]==0, 'invalid intervention record')
    check(all(math.isclose(x,y,rel_tol=0,abs_tol=1e-5) for x,y in zip(data['actual'],w['cmd'],strict=True)), 'invalid intervention record')
    check(40<=d['v']*3.6<=50, 'invalid intervention record')
    return dict(frame=frame,m11=d['attempts'][-1]['source'],writer=w['source'],readback=True)
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1]))))
