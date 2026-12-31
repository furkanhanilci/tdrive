import time
from types import SimpleNamespace as NS
import pytest
from experiments import carla_extended_campaign as campaign
from experiments import carla_complete_c01_c24_and_c4 as complete
from scripts.audit_astra.control import request,car,e

def test_outputs_are_isolated():
    for path in [campaign.OUT_JSON,campaign.OUT_CSV_DIR,campaign.G17_DIR,complete.C4_VIS_DIR]:
        assert path.is_relative_to(campaign.TDRIVE_ROOT/'outputs'/'v1_1_optimized')

def test_actor_identity():
    ev=NS(frame=15,other_actor=NS(id=11,type_id='vehicle'),normal_impulse=NS(x=1,y=2,z=3))
    assert campaign.collision_record(ev)==dict(frame=15,actor_id=11,type_id='vehicle',impulse=[1,2,3])

@pytest.mark.parametrize('patch,elapsed,expected',[
    ({},50000000,'m15'),({},50000001,'expired_in_transit'),
    ({'write_ns':11},30,'clock_mismatch'),({'observation_ns':9},30,'clock_mismatch'),
    ({'m15_accepted':False},30,'emergency_brake'),({'m13_accepted':False},30,'invalid_authority'),
    ({'m22_token':None},30,'invalid_authority')])
def test_dispatch(patch,elapsed,expected):
    r=dict(observation_ns=10,authority_ns=12,write_ns=13,m15_accepted=True,m13_accepted=True,m22_token='t')
    assert campaign.dispatch_origin({**r,**patch},10,10+elapsed)==expected

def test_live_expiry_before_solver(tmp_path,monkeypatch):
    monkeypatch.setattr(car,'AcadosNMPCBackend',lambda **kw:e.AcadosNMPCBackend(code_export_dir=str(tmp_path)))
    eng=car.FullArchitectureCarlaEngine()
    eng.reset('late')
    req=dict(request(1),observation_ns=time.monotonic_ns()-100000000)
    r=eng.decide(req)
    assert r['authority_reason']=='expired' and not r['m15_accepted']
    assert not eng.dispatched_controls and r['brake']>0 and not r['throttle']
    assert r['observation_ns'] < r['authority_ns'] <= r['write_ns']
    for override in [{},{'deadline_ms':51},{'observation_ns':time.monotonic_ns()+10**10}]:
        with pytest.raises(ValueError):eng.decide({**req,**override})
    assert eng.cycle_num==1

def test_no_rounding_after_authorization(tmp_path,monkeypatch):
    monkeypatch.setattr(car,'AcadosNMPCBackend',lambda **kw:e.AcadosNMPCBackend(code_export_dir=str(tmp_path)))
    eng=car.FullArchitectureCarlaEngine()
    eng.reset('precision')
    r=eng.decide(dict(request(1,v=5.12345),deadline_ms=500.))
    assert r['m15_accepted']
    assert len(eng.dispatched_controls)==1
    sent=eng.dispatched_controls[0]
    assert (r['throttle'],r['steer'],r['brake'])==(sent.throttle,sent.steer,sent.brake)
