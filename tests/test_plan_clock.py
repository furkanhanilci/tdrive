import hashlib
import math

import pytest
import numpy as np
from vcu import project_path
from stream_audit import StreamAudit


def test_projection_and_expiry():
    knots=np.c_[np.arange(1.,9.),np.zeros((8,2))]
    for heading in [0,math.pi/2,-math.pi/2]:
        origin=[4,7,heading]
        pose=[4+math.cos(heading),7+math.sin(heading),heading]
        p,t=project_path(knots,origin,pose,.5)
        np.testing.assert_allclose(p[:,0],2*t)
        np.testing.assert_allclose(p[:,1:],0,atol=1e-12)
    for age in (-.01,2.4,float('nan')):
        with pytest.raises(ValueError):project_path(knots,origin,pose,age)


def test_hash_and_std_are_pixel_equivalent():
    rng=np.random.default_rng(307)
    views=[rng.integers(0,256,s,dtype=np.uint8) for s in [(540,960,4)]+[(216,384,4)]*5]
    out=StreamAudit().observe(1,views,b'')
    for i,im in enumerate(views):
        assert out['std'][i]==pytest.approx(im[:,:,:3].std(),abs=1e-10)
        assert out['hashes'][i]==hashlib.blake2b(im[:,:,:3].tobytes(),digest_size=16).hexdigest()


def test_qp_rejects_missing_and_non_monotonic_horizon():
    from longitudinal import Longitudinal
    m=Longitudinal()
    for t in [np.arange(1,8),np.ones(8),np.arange(1,9)*.1]:
        with pytest.raises(ValueError):
            m.track(np.zeros((8,3)),0.,0.,100.,0.,times=t)


def test_passed_waypoints_not_counted_twice():
    from longitudinal import projected_arc
    assert np.allclose(projected_arc(np.c_[np.arange(-2,6),np.zeros((8,2))]),[0,0,0,1,2,3,4,5])


def test_degenerate_candidate_is_rejected_before_lateral_solver():
    from continuous_policy import usable_segments
    p=np.zeros((8,3))
    assert not usable_segments(p)
    p[:,0]=.05*np.arange(1,9)/2
    assert not usable_segments(p)
    p[-1,0]=1.
    assert usable_segments(p)
