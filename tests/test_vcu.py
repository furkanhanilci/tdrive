import numpy as np
import pytest
from longitudinal import Longitudinal
from vcu import request,plan_request
from run_antigravity import plan,tier,ARMS


def test_stop_viability_and_jerk():
    q=Longitudinal()
    ref=np.zeros((8,3))
    assert abs(q.track(ref,0,-1.5,100,0)[0])<1e-6
    ref[:,0]=[0,0,0,1,2,4,6,9]
    assert 0<q.track(ref,0,0,100,0)[0]<.201
    q.track(ref,.7,10.,100,0,radius=.96)
    assert max(q.prev)<=.96*3.5+1e-6


def test_payload():
    assert plan_request(5.,np.ones(20),-.15,10.)==request(6.,1.,-.15)
    assert plan_request(5.,-np.ones(20),.15,10.)==request(4.,-1.,.15)
    with pytest.raises(ValueError):
        request(5.,float('nan'),0.)
    with pytest.raises(ValueError):
        plan_request(5.,[1.]*19,0.,10.)


def test_schedule():
    from experiment_arms import ARMS as live
    p=plan()
    assert len(set(p['subsets']['A']))==84 and p['subsets']['A'][:42]==p['subsets']['B']
    assert tier(p,.03)=='NO_GO' and ARMS==live


def test_only_vcu_and_raw_brake():
    from pathlib import Path
    import ast
    for f in ('scripts/continuous_policy.py','scripts/continuous_smoke.py','scripts/experiment_arms.py','scripts/m15_bridge.py'):
        calls=[n.func.attr for n in ast.walk(ast.parse(Path(f).read_text()))
               if isinstance(n,ast.Call) and isinstance(n.func,ast.Attribute)]
        assert not set(calls)&{'set_target_velocity','set_velocity','set_transform','apply_batch_sync'}
        assert calls.count('apply_control')==calls.count('apply_ackermann_control')==int(f=='scripts/m15_bridge.py')
@pytest.mark.parametrize('arm',ARMS[:9])
def test_hook_shapes(arm):
    import torch
    from astra_policy import Selector
    from experiment_arms import configure
    s=Selector(True)
    configure(s,arm)
    x=torch.zeros((1,1,s.net.gru.input_size))
    out,state=s.net.gru(x)
    assert torch.isfinite(out).all()
    if arm=='no_gru':
        assert not torch.any(state)


def test_history_is_frame_and_content_bound():
    from evidence import FrameCache
    c=FrameCache()
    img=np.zeros((4,4,4),np.uint8)
    def detect(x):return [[0,0,1,1,1,.75]]
    def segment(x,b):return np.ones((len(b),1,1),bool)
    boxes,masks=c.infer(1,img,detect,detect,segment)
    boxes.clear()
    masks[:]=False
    b,m=c.infer(1,img,detect,detect,segment)
    assert len(b)==2 and m.all() and c.hits==1
    with pytest.raises(ValueError):c.infer(1,img+1,detect,detect,segment)
    for i in range(2,50):c.infer(i,img,detect,detect,segment)
    assert len(c.items)==31 and min(c.items)==19
