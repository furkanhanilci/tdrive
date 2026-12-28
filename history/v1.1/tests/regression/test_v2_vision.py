"""Regression cases for CARLA-only, bounded camera observations."""
import math
import pytest
from scripts.v2.visual import Track,project
from taudrive.v2.observer import Observer

def test_projection_and_validity():
    box=[166,100,218,150,3,.8]
    x,y,k,score=project(box,0)
    assert 10<x<12 and y==0 and k==3
    assert project(box,3)[0]<0
    assert project([0,0,380,150,3,.9],0) is None
    assert project([1,2,10,float('nan'),1,.9],0) is None
    assert project([1,2,10,80,3,.9],0) is None

def test_weak_detection_continuation_and_expiry():
    tr=Track()
    box=[166,100,218,150,3,.25]
    tr.update(5,[[box]],[0])
    assert tr.state is None
    tr.update(6,[[box[:-1]+[.9]]],[0])
    tr.update(7,[[box]],[0])
    assert tr.hits==2 and tr.limit(7,4)<4.8
    occ=tr.occupancy(7)
    assert len(occ)==4 and occ[0][3]<occ[-1][3]
    assert not tr.occupancy(16)
    tr.update(17,[[]],[0])
    assert not tr.state

@pytest.mark.parametrize('v',[0.,2.,4.,7.,10.])
def test_adaptation_bounded(v):
    est=Observer(.24)
    for _ in range(80):
        z=est.update(v,.9,.11,.1)
        assert abs(z['adapted']-z['raw'])<.00801
        assert abs(z['yaw_est']-z['yaw_raw'])<.04001
    with pytest.raises(ValueError):
        est.update(v,0,math.nan,.1)
    assert est.last is None

def test_visual_hold_distinct_frames_and_stale():
    from scripts.v2.visual import StopLatch
    latch=StopLatch()
    assert latch.update(1,True,.4,.5)==0
    for i in range(10):
        assert latch.update(2,True,4.8,0)==0
    assert latch.update(3,False,4.8,0)==0
    for frame in range(4,8):
        assert latch.update(frame,True,4.8,0)==0
    assert latch.update(8,True,4.8,0)==4.8

def test_queue_oscillation_cannot_release():
    from scripts.v2.visual import StopLatch
    latch=StopLatch()
    assert latch.update(1,True,.3,.4)==0.
    for frame in range(2,20):
        assert latch.update(frame,True,1.4,0.)==0.

def test_projected_evidence_uses_pose_at_acquisition(monkeypatch):
    monkeypatch.setenv("RGB_VELOCITY","raw")
    from types import SimpleNamespace as NS
    from scripts.v2.visual import RGB
    sensor=RGB.__new__(RGB)
    sensor.poses={}
    sensor.track=Track()
    tf=NS(location=NS(x=2.,y=3.),rotation=NS(yaw=90.))
    assert sensor.evidence(17,tf,3.,dict(fresh=False))==(None,[])
    sensor.track.state=(10.,1.,3,.9)
    sensor.track.seen=17
    sensor.track.closing=1.
    sensor.result=17
    tf.location.x=9
    meta,actors=sensor.evidence(20,tf,0.,dict(fresh=True,sensor={}))
    assert meta==dict(image=17,now=20)
    assert actors[0]['age_ms']==150
    assert actors[0]['x']==pytest.approx(1.)
    assert actors[0]['y']==pytest.approx(13.)
    assert actors[0]['vy']==pytest.approx(2.)
    sensor.result=24
    assert not sensor.evidence(25,tf,0.,dict(fresh=True,sensor={}))[1]

from taudrive.v2.track_filter import MotionFilter

def test_motion_filter_time_and_reset():
    f = MotionFilter()
    a = dict(kind="vehicle", x=0., y=0., std_m=.2, age_ms=0)
    f.update(1, a)
    b = f.update(2, dict(a, x=.2))
    assert b["vx"] > 0
    assert f.update(2, dict(a, age_ms=50)) == dict(b, age_ms=50)
    with pytest.raises(ValueError):
        f.update(1, a)
    assert f.update(11, a)["vx"] == 0
    assert f.update(12, dict(a, x=8.))["x"] == 8.
    assert f.update(13, dict(a, x=8.1, kind="pedestrian"))["vx"] == 0

def test_motion_filter_stationary_noise():
    f = MotionFilter()
    for i in range(100):
        b = f.update(i, dict(kind="vehicle", x=10+.1*(-1)**i, y=0., std_m=.3, age_ms=0))
    assert abs(b["vx"]) < .1 and b["std_m"] >= .3
    with pytest.raises(ValueError):
        f.update(101, dict(b, std_m=float('nan')))
