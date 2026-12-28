import numpy as np
import pytest
from taudrive.contracts.frames import CARLAPose,carla_to_ego_pose,ego_to_carla_pose,wrap_angle
from taudrive.contracts.env_config import build_repro_metadata
from scripts.audit_astra.control import car,request
from taudrive.runtime.pipeline import PipelineConfig,run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures
from taudrive.trace.events import first_difference

@pytest.mark.parametrize('deg',[-540,-180,-179.999,0,179.999,180,540])
def test_mirror(deg):
    p=CARLAPose(5,2,deg)
    e=carla_to_ego_pose(p)
    assert e.y==-2
    assert wrap_angle(np.radians(ego_to_carla_pose(e).yaw_deg-deg))==pytest.approx(0)

def test_m13_reject_cannot_be_promoted():
    engine=car.FullArchitectureCarlaEngine()
    engine.reset('rejection')
    r=engine.decide(request(1,v=0.,d=5.))
    assert not r['m13_accepted'] and r['m13_failure']=='M22_NO_FEASIBLE_REFERENCE'
    assert r['m14_reason']=='unaccepted_reference'
    assert not r['m22_token'] and not r['m15_accepted'] and not engine.dispatched_controls

def test_repro_pins():
    assert 'Qwen-Drive-1.0' in build_repro_metadata(7)['git_commits']

@pytest.mark.parametrize('profile',['P0','P1','P2','P3'])
def test_golden(profile):
    fx=build_fixtures()['straight']
    def run(**kw):
        return run_cycle_on_fixture(fx,PipelineConfig(profile=profile,solver_backend='shooting',**kw))
    a,b=run(),run()
    assert first_difference(a['trace'].events,b['trace'].events) is None
    assert a['summary']['m15_sent']==b['summary']['m15_sent']
    c=run(inject_wrong_generation=True,injected_solver_delay_ms=90)
    assert c['summary']['m22_source']!='primary'

def test_xai_export():
    import csv
    from experiments.g5_runtime_xai_benchmark import run_g25_counterfactual_xai
    rows,d=run_g25_counterfactual_xai()
    assert max(d['null_control'])==0 and len(d['remove_causal_claim'])==30
    for name in ['outputs/tables/T09_xai.csv','outputs/figures/G25.csv']:
        with open(name) as f:
            assert list(csv.DictReader(f))==[{k:str(v) for k,v in r.items()} for r in rows]

@pytest.mark.parametrize('pct',[0,35,60,99,100])
def test_completion(pct):
    from experiments.carla_extended_campaign import classify_carla_outcome
    _,complete,success,_=classify_carla_outcome(scenario='C01_UrbanRoute',progress_pct=pct,distance_m=pct,n_col=0,n_li=0)
    assert complete==(pct==100)
    assert success==(pct>=60)

def test_stalled_queue():
    from concurrent.futures import Future
    from taudrive.runtime.scheduler import Scheduler,Profile,Observation,Service
    class Blocked:
        def submit(self,name,fn):
            f=Future()
            f.set_running_or_notify_cancel()
            return f
    s=Scheduler(Blocked(),{'a':lambda r:None},run_id='load',split='validation',source_version='1',tolerances={})
    p=Profile('P1',(Service('a',depth=2,period=0,max_age=.1),))
    for i in range(500):
        r=s.schedule(Observation(i*.05),p)
        assert r.pending['a']<=2
        assert r.results['a'].missing
    assert s.dropped
    with pytest.raises(ValueError):s.schedule(Observation(0.),p)

def test_session_disjoint():
    from taudrive.contracts.env_config import require_session_disjoint
    a={'log':'a_veh-42_0_5','split':'test'}
    require_session_disjoint([a,dict(a,log='a_veh-42_6_8')])
    with pytest.raises(ValueError):
        require_session_disjoint([a,dict(a,log='a_veh-42_6_8',split='train')])

def test_locked_protocol_cannot_be_recreated():
    from experiments import faz0_lock_protocol as f
    with pytest.raises(FileExistsError):
        f.main()

def test_teacher_shared_error_falls_back():
    from tests.test_m03 import TeacherTests,describe
    case=TeacherTests()
    case.setUp()
    try:
        def unavailable(scene):
            raise RuntimeError('synthetic missing embedding')
        case.teacher.shared=unavailable
        describe(case.scene,'p1','m1')
        assert len(case.requests)==1
    finally:case.doCleanups()


def test_lazy_schema_exports():
    from taudrive.contracts import PacketHeader,SceneEnvelopePacket
    from taudrive.contracts import schema
    assert (PacketHeader,SceneEnvelopePacket)==(schema.PacketHeader,schema.SceneEnvelopePacket)
