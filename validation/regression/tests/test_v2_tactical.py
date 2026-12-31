import numpy as np
import pytest
from taudrive.v2.multi import Multi, Clearance
from taudrive.v2.tactical import SpeedQP, Tactical


def test_qp_jerk_and_obstacle():
    qp=SpeedQP()
    bound=np.full(15,3.)
    v=qp.solve(0.,0.,4.,bound)
    assert v is not None and min(v)>=-1e-6
    j=np.linalg.solve(qp.V,v)
    assert np.max(abs(j))<=6.0001 and max(qp.S@j)<=3.0001
    assert qp.solve(4.,0.,4.,np.zeros(15)) is None


def test_two_pass_tracks_expire():
    m=Multi()
    pose=(0,0,0,0)
    v=(10,1,3,.72)
    p=(8,-1,1,.7)
    m.update(1,pose,[v,p,v,(8,-3,1,.22)])
    a=m.actors(1)
    assert len(a)==2 and a[0]['y']==1 and a[1]['y']==-1
    m.update(2,pose,[(10,1,3,.22)],[(10,1,.5)]*3)
    assert m.matches[0]['n']==3 and m.actors(2)[0]['id']==a[0]['id']
    assert len(m.actors(8))==1 and not m.actors(9)
    with pytest.raises(ValueError):m.update(0,pose,[])


def test_side_requires_distinct_images():
    latch=Clearance()
    def check(frame,cap,kind=3,fresh=True):
        return latch.update(frame,fresh,cap,0.,(12,3,kind,.9),8,0.)
    assert check(0,0.)==0
    for i in range(1,10):assert check(i,1.8,1)==0
    for i in range(10,17):assert check(i,1.8)==0
    assert check(16,1.8)==0
    assert check(17,1.8,fresh=False)==0
    for i in range(18,25):assert check(i,1.8)==0
    assert check(25,1.8)==1.8
    assert check(26,0.)==0


def test_tactical_limits():
    c=Tactical()
    c.reset()
    pts=[(i,0.,1.) for i in range(1,21)]
    assert c.plan(pts,1.,0.,[],True,False)==0
    assert c.plan(pts,1.,0.,[],False,True)==0
    for i in range(8):
        assert c.plan(pts,1.,0.,[],False,False)<=1.
    assert c.info['option']=='CRUISE'


def test_radar_startup_artifact():
    from taudrive.v2.multi import radial_fusion
    assert radial_fusion(.1,4409.7)==(.1,False)
    assert radial_fusion(.1,float('nan'))==(.1,False)
    assert radial_fusion(1.,0.)==(.3,True)
