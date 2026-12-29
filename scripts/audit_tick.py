"""Read-only verification of a single synchronous intervention. No release certification."""
from pathlib import Path
import sys,json,math
from policy_replay import extract

def verify(path):
    meta=json.loads((path/'finished.json').read_text())
    assert meta['released'] and not meta['full']
    data=json.loads((path/'intervention.json').read_text())
    d,w=data['decision'],data['writer']
    frame=d['frame']
    for field in ('flow','dit','scores','horizons','tracks','bev','grounding'):
        r=extract(path,field)
        assert int(r['frame'])==frame
        if field in ('flow','dit'):
            assert len(r[field])==6 and all(len(pts)==8 for pts in r[field])
        if field=='horizons':assert len(r[field])==5
        if field=='bev':assert len(r[field]['views'])==6 and min(r[field]['views'].values())>0
    assert d['attempts'][0]['remaining']<=18 and d['attempts'][-1]['accepted']
    assert d['attempts'][-1]['receipt']==d['reference']
    assert w['accepted'] and w['ratio'] is None and w['cmd']==d['cmd']
    assert data['frame_after']==frame+1 and w['cmd'][0]*w['cmd'][2]==0
    assert all(math.isclose(x,y,rel_tol=0,abs_tol=1e-5) for x,y in zip(data['actual'],w['cmd'],strict=True))
    assert 40<=d['v']*3.6<=50
    return dict(frame=frame,m11=d['attempts'][-1]['source'],writer=w['source'],readback=True)
if __name__=='__main__':print(json.dumps(verify(Path(sys.argv[1]))))
