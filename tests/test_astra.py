from pathlib import Path
from unittest.mock import patch
import numpy as np
import pytest,torch
from astra_policy import Selector, Evidence, geometry, semantic_risk, refine
from evidence import encode
from release import Transfer
from control import Writer
from frame_bus import FrameBus, SHAPES
from residency import Profile, FULL, CPU, environment, exclusive
from release_metrics import metrics

def test_assign():
    plan=Profile(FULL|CPU).workers()
    assert plan['vlm',0]==['internvl'] and plan['flow',0]==['flow']
    assert plan['diffusion',1]==['dit'] and len(plan['perception',1])==8
    assert set(plan['control',None])==CPU and not environment(None)['CUDA_VISIBLE_DEVICES']
    assert environment(1)['PYTORCH_CUDA_ALLOC_CONF']=='expandable_segments:True'

@pytest.mark.parametrize('extra',['gemma4-e2b','gemma4-e4b','qwen-drive','fastsam','efficienttam'])
def test_no_comparison_overlap(extra):
    with pytest.raises(ValueError):Profile(FULL|{extra})

@pytest.mark.parametrize('dtype',['int4','int8','fp8','awq','gptq','fp32'])
def test_precision(dtype):
    with pytest.raises(ValueError):Profile(FULL,dtype=dtype)

def test_single():
    assert Profile({'dit'},True).workers()=={('diffusion',1):['dit']}
    with pytest.raises(ValueError):Profile({'carla','flow'},True)
    with pytest.raises(ValueError):Profile({'flow','dit'},True)

def test_process_cleanup(monkeypatch,tmp_path):
    monkeypatch.chdir(tmp_path)
    (tmp_path/".local").mkdir()
    with patch('residency.inventory',side_effect=[{}, {42:'vlm'},{}]) as inv:
        with pytest.raises(ValueError):
            with exclusive():raise ValueError('failed')
        assert inv.call_count==3

def test_bus(tmp_path):
    p=tmp_path/'mem'
    a=FrameBus(p,True)
    b=FrameBus(p,False)
    imgs=[np.full(s,i,np.uint8) for i,s in enumerate(SHAPES)]
    a.publish(8,imgs,bytes(16))
    with pytest.raises(ValueError):b.consume(7,16)
    ims,radar=b.consume(8,16)
    assert [x[0,0,0] for x in ims]==list(range(6))
    assert not ims[0].flags.writeable and radar.readonly
    del radar,ims
    with pytest.raises(ValueError):b.consume(8,16)
    b.close()
    a.close()

def test_tracking_and_instant_brake():
    servo=Transfer()
    servo.u=1.
    for v in (14.,6.,2.,.5,0.):
        assert servo.step(v,-5.,3,3.,0.,True)==-.95
        u=servo.step(v,-5.,3,3.,0.)
        assert servo.diag['measured']==-5. and -1<=u<-.85
    assert servo.step(2.,-3.,2,0.,0.,True)==-.95

def test_token():
    w=Writer('v4-integration')
    assert w.send(0,0,(0.,0.,.95),False)['accepted']
    with pytest.raises(ValueError):w.send(0,0,(1.,0.,0.),True)

def test_ttl():
    e=Evidence(12,100,50)
    e.check(12,149)
    for gen,now in [(11,100),(12,99),(12,150),(12,3100)]:
        with pytest.raises(ValueError,match='STALE_DROP'):e.check(gen,now)

def test_semantics():
    scores=np.eye(6)[1]
    h=np.eye(6)[[0]*5]
    assert semantic_risk(np.eye(6)[0],h,True,[])[0]=='CONFLICT'
    for i in range(5):
        perturbed=h.copy()
        perturbed[i]=np.eye(6)[5]
        assert semantic_risk(scores,perturbed,True,[])[1]>semantic_risk(scores,h,True,[])[1]
    with pytest.raises(ValueError):semantic_risk(scores,h[:3],True,[])

def test_alignment():
    history=[(i*10,[1.,0,0,0],[0,1,0,0],[dict(kind='pedestrian',x=3,y=-4,vx=3,vy=-4)]) for i in range(4)]
    v,e=encode(history)
    assert v.reshape(4,14,8,2)[0,4,5].tolist()==[2.,.5]
    assert e.shape==(256,)
    with pytest.raises(ValueError):encode(history[::-1])

def call(s,gate=lambda p,a:True,valid=lambda p:True):
    pool=geometry(5.,np.array([[0.,0.],[50.,0.]]),.5)
    return s.select({tag:(Evidence(8,100,50),pool) for tag in ['dit','flow','geo']},8,120,5.,[],[0.,0.],valid,gate)

def test_veto_same_memory():
    s=Selector()
    s.hidden=torch.zeros(1,1,64)
    old=s.hidden
    calls=[]
    def gate(p,a):
        assert not p.flags.writeable and s.hidden is old
        calls.append(p)
        return len(calls)==3
    p,ev=call(s,gate)
    assert len(ev)==2 and ev[0]['remaining']==18 and ev[1]['remaining']==17
    assert s.step==1 and p.shape==(8,3)
    with pytest.raises(ValueError):call(s)
    with pytest.raises(TypeError):refine(p)

def test_raw_recheck():
    p,ev=call(Selector(),lambda raw,after:raw is after)
    assert p is not None and len(ev)==1 and ev[0]['raw_rechecked'] and not ev[0]['refined']

def test_no_selection():
    s=Selector()
    assert call(s,valid=lambda p:False)==(None,[])
    assert s.hidden is None
    s=Selector()
    p,ev=call(s,gate=lambda p,a:False)
    assert p is None and len(ev)==18 and s.hidden is None and s.step==0

def test_regimes():
    d={'brk':np.r_[1,0,1,np.zeros(24)],'a':np.arange(27)*.05,'v':np.ones(27)}
    overall,nominal,brk,release=list(metrics(d))
    assert brk[1]==2 and release[1]==21 and overall[1]==26 and nominal[1]==3
    assert overall[2]==1.

def test_surround_axes():
    from surround import backproject
    # optical centre and right displacement
    x,y,z=backproject('rear',192,108,10,216,384)
    assert np.allclose([x,y,z],[-12.,0,1.6])
    assert backproject('front_left',192,108,10,216,384)[1]<0
    assert backproject('front_right',192,108,10,216,384)[1]>0
    assert backproject('front',250,120,10,216,384)[1]>0

def test_six_view():
    from surround import MOUNTS,fuse
    inputs={name:np.ones((54,96))*5. for name in MOUNTS}
    masks={name:np.full((54,96),name=='rear') for name in MOUNTS}
    support,ground,stats=fuse(inputs,masks)
    assert all(stats['views'].values()) and ground.any()
    assert set(np.unique(ground))=={0,8}
    del inputs['rear']
    with pytest.raises(ValueError):fuse(inputs,masks)

def test_depth_scale():
    from surround import align
    d=np.full((216,384),5.)
    raw=np.array([[0,0,0,8.4]]*8,dtype='f').tobytes()
    result=align(d,raw)
    assert abs(result['scale']-2)<1e-5 and result['aligned_mae']<1e-5
    assert align(d,b'')['scale'] is None

def test_m15_receipt(monkeypatch):
    import time
    monkeypatch.delenv('ASTRA_GEAR',raising=False)
    w=Writer('audit')
    sent=w.send(0,time.monotonic_ns(),(.1,0.,0.),True,receipt='candidate',gen_id=1234)
    auth=w.g.get_decision(0)
    assert sent['accepted'] and auth.generation==1234 and auth.reference.endswith(':candidate')
    assert sent['ratio'] is None

def test_adversarial_mask():
    agent=Selector()
    def reject(*_):return False
    _,events=call(agent,gate=reject)
    assert len({row['receipt'] for row in events})==18 and all(row['raw_rechecked'] for row in events)
    assert agent.step==0

def test_identified_pedal_handoff():
    for a in (1.,2.5,3.):
        s=Transfer()
        s.u=.55
        assert 0<s.handoff(12.,a,3,-4.,0.,False)<.55
        assert s.handoff(12.,a,3,3.,0.,True)==-.95

def test_observed_actuator_chain(tmp_path):
    import json,shutil
    from audit_tick import verify
    archive=Path('reports/astra/live3')
    shutil.copytree(archive,tmp_path/'copy')
    assert verify(tmp_path/'copy')['readback']
    file=tmp_path/'copy'/'intervention.json'
    r=json.loads(file.read_text())
    r['actual'][0]=.55
    file.write_text(json.dumps(r))
    with pytest.raises(AssertionError):verify(tmp_path/'copy')

def test_sensor_module_cannot_import_carla():
    import ast
    for stem in ('evidence','surround','astra_policy','release','frame_bus'):
        tree=ast.parse(Path('src',stem+'.py').read_text())
        for node in ast.walk(tree):
            if isinstance(node,ast.Import):
                assert all(x.name.split('.')[0]!='carla' for x in node.names)
            if isinstance(node,ast.ImportFrom):
                assert (node.module or '').split('.')[0]!='carla'
            if isinstance(node,ast.Attribute):
                assert node.attr not in {'get_map','get_waypoint','get_traffic_light','get_traffic_light_state','get_actors'}

def test_world_binding_and_no_geometry_bypass():
    from future_world import validate_response,fingerprint
    pool=geometry(5.,np.array([[0.,0.],[50.,0.]]),.5)
    pools=dict.fromkeys(('geo','flow','dit'),pool)
    row=dict(fingerprint=fingerprint(8,pools,[]),risk=np.ones((18,8)))
    with pytest.raises(ValueError):validate_response(row,9,pools,[])
    risk=validate_response(row,8,pools,[])
    agent=Selector()
    replay={tag:(Evidence(8,100,50),pool) for tag in pools}
    assert agent.select(replay,8,100,5.,[],[0.,0.],lambda p:True,lambda p,q:True,risk)==(None,[])
    assert agent.hidden is None and len(agent.world_veto)==18
    pool[0][0,0]+=.00001
    with pytest.raises(ValueError):validate_response(row,8,pools,[])

def test_eight_knot_scoring():
    from scoring import evaluate
    from astra_policy import Selection
    raw=np.c_[np.arange(1,9)*5,np.zeros((8,2))].astype('<f8')
    for j in range(8):
        r=Selection(7,'flow',3,raw.tobytes(),tuple(.25 if i==j else 0. for i in range(8)))
        result=evaluate(r,refine)
        assert result['all_mse']>0 and result['removed_delta'][j]>0
        if j:assert result['first_only_mse']==0

def test_profile_scale_and_audit():
    from astra_policy import features
    v=10.
    paths=[np.c_[np.arange(1,9)*5*r,np.zeros((8,2))] for r in [1.25,1.1,1.,.75,.55,.2]]
    x,_=features(paths,v,[],0)
    assert np.allclose(x[0,:,4],[0.,0.,0.,.2,.4,.8])
    s=Selector()
    p,ev=call(s)
    assert ev[-1]['delta_mse']>0 and ev[-1]['dy_max']<=.35+1e-8
