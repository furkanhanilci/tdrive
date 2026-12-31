"""Guardrails for the optional calibrated simulation profile."""
from types import SimpleNamespace as NS
import json
import numpy as np
import pytest
from taudrive.v2.preview import Calibrated,envelope
from taudrive.v2.control import ROOT

def test_inverse_heldout_lock():
    c=Calibrated()
    sweep=json.loads((ROOT/'outputs/v2/steer_sweep.json').read_text())
    errors=[abs(c.inverse(angle,speed)-u) for sign,speed,u,j,angle,_ in sweep
            if sign==-1 and abs(angle)<.5]
    assert len(errors)>150 and np.percentile(errors,95)<.01
    for speed in (2.,3.,5.):
        seq=[c.inverse(x,speed) for x in np.linspace(-.5,.5,51)]
        assert np.all(np.diff(seq)<0)
        np.testing.assert_allclose(seq,-np.array(seq[::-1]),atol=1e-12)

@pytest.mark.parametrize("invalid",[float('nan'),float('inf'),.6])
def test_invalid_lock(invalid):
    with pytest.raises(ValueError):
        Calibrated().inverse(invalid,2.)

def test_profile_hold_and_preview():
    c=Calibrated()
    pts=[(0.,0.),(2.,0.),(2.,0.),(4.,1.),(6.,3.),(8.,6.)]
    assert 0<envelope(pts)<4.8
    assert c.plan(pts,3,0,[],True,False)==0
    for i in range(4):
        assert c.plan(pts,0,0,[],False,False)==0
    prev=c.cap
    assert c.plan([(0,0),(15,0)],3,0,[],False,False)<=prev+.025
    assert c.plan(pts,2,0,[],False,True)==0
    c.reset()
    assert c.cap==4.8 and c.pedal==0

def test_profile_keeps_reference_and_acceleration_checks():
    c=Calibrated()
    with pytest.raises(ValueError,match='no_reference'):
        c.solve(NS(accepted=False),None,0,0,0,0,0,0)
    with pytest.raises(ValueError,match='initial_constraint'):
        c.solve(NS(accepted=True,source='original'),None,0,0,0,0,3.7,0)

def test_stationary_queue_requires_clear_frames():
    c=Calibrated()
    pts=[(0,0),(10,0),(20,0)]
    car=dict(x=9.,y=0.,vx=.04,envelope_m=2.,kind='vehicle',visible=True,age_ms=20)
    for _ in range(5):
        c.plan(pts,0,0,[],False,False)
    assert c.plan(pts,.65,0,[car],False,False)==0 and c.queue_hold
    car['x']=10.5
    for _ in range(12):
        assert c.plan(pts,0,0,[car],False,False)==0
    car['vx']=2.
    assert c.plan(pts,0,0,[car],True,False)==0
    assert not c.queue_hold
    for _ in range(4):
        assert c.plan(pts,0,0,[],False,False)==0
    assert c.plan(pts,0,0,[],False,False)>0
