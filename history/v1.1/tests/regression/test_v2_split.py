import math
import numpy as np
import pytest
from taudrive.v2.control import Control, longitudinal, speed_profile, behavior
from taudrive.v2.rollout import roll
from taudrive.v2.route import positions
from taudrive.planning.features import _route_position
from workers.taudrive_carla_server import _rollout_along_polyline

@pytest.mark.parametrize('v',[0.,.5,4.,9.])
def test_native_matches(v):
    pts=[(x,3*math.sin(x*.2)) for x in range(24)]
    for ts in [tuple(i*.1 for i in range(1,51)),tuple(i*.5 for i in range(1,9))]:
        args=(pts,v,7.5,.2,ts)
        assert np.allclose(roll(*args),_rollout_along_polyline(*args),atol=1e-9,rtol=0)

def test_batch():
    route=[((0.,0.),(2.,0.),0.,2.),((2.,0.),(2.,2.),2.,2.)]
    poses=np.random.default_rng(42).normal(size=(240,3))
    np.testing.assert_allclose(positions(poses,route),[_route_position(p,route) for p in poses],atol=1e-12)

def test_behavior():
    assert behavior('CRUISE',0,4,[],True,False)[1]==0
    assert behavior('CRUISE',0,4,[],False,True)[1]==0
    assert behavior('HOLD',3,0,[],False,False)[1]==0
    assert behavior('HOLD',4,0,[],False,False)[0]=='RELEASE'
    actor=dict(x=8,y=0,age_ms=501,visible=True)
    assert behavior('CRUISE',0,4,[actor],False,False)[1]==0
    actor.update(age_ms=1,kind='vehicle',vx=0,envelope_m=.2)
    assert behavior('CRUISE',0,6,[actor],False,False)[1]==0

def test_jerk_and_joint_limit():
    vel,acc,pos=longitudinal(4.,0.,7.,0.)
    assert max(abs(np.diff(np.r_[0,acc])))/.05<=6.00001
    assert np.all(np.diff(pos)>0)
    with pytest.raises(ValueError,match='force_budget'):
        longitudinal(4.,0.,7.,4.5)

def test_speed_plan():
    road=[(i,0) for i in range(25)]
    assert speed_profile(road,6.,0.,0.)==0
    with pytest.raises(ValueError):speed_profile([(0.,0.),(math.nan,1.)],1.,0.,8.)
    assert speed_profile([(4*math.sin(t),4-4*math.cos(t)) for t in np.arange(0.,3.,.1)],6.,0.,8.)<5

def test_reset():
    c=Control()
    c.pedal=.25
    c.state='CRUISE'
    c.reset()
    assert c.pedal==0 and c.state=='HOLD'

def test_fast_clearance():
    from taudrive.v2.rollout import clearance
    from taudrive.planning.features import _rectangle,_clearance
    rng=np.random.default_rng(17)
    for _ in range(1024):
        a,b=[_rectangle(rng.normal(size=3)*3,4.3,1.8) for i in range(2)]
        assert abs(clearance(a,b)-_clearance(a,b))<1e-10

def test_joint_rejects_stale_and_unapproved():
    from types import SimpleNamespace as NS
    c=Control()
    with pytest.raises(ValueError,match='no_reference'):
        c.solve(NS(accepted=False),None,0,0,0,0,0,0)
    with pytest.raises(ValueError,match='short_reference'):
        c.solve(NS(accepted=True,source='original',path=NS(samples=[(0,0,0,0),(1000000000,1,0,0)])),NS(decision_ns=10),0,0,0,0,0,0)
    with pytest.raises(ValueError,match='initial_constraint'):
        c.solve(NS(accepted=True,source='original'),None,0,0,0,0,3.7,0)

@pytest.mark.parametrize('red,missing',[(True,False),(False,True)])
def test_no_motion_authority(red,missing):
    c=Control()
    assert c.plan([(0,0),(10,0)],4.,1.,[],red,missing)==0
    for _ in range(4):
        assert c.plan([(0,0),(10,0)],0.,0.,[],False,False)==0
