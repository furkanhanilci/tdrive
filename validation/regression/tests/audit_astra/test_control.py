"""Real solver regression, independent geometry and authority boundary checks."""
import math
import pytest
from taudrive.control import nmpc as m14, supervisor as m13
from workers.solver import AcadosNMPCBackend
from experiments.e8_control_benchmark import run_closed_loop
from workers import taudrive_carla_server as car
from scripts.audit_astra.control import request


def test_second_acados_call_uses_real_shifted_seed(tmp_path, monkeypatch):
    solves = []
    original = m14.Controller.solve
    def traced(self,*args):
        result = original(self,*args)
        solves.append(result)
        return result
    monkeypatch.setattr(m14.Controller,'solve',traced)
    run_closed_loop('C02_scurve','acados',AcadosNMPCBackend(code_export_dir=str(tmp_path)),sim_steps=3)
    assert solves[0].eligible
    assert solves[1].warm_used
    assert solves[1].eligible, solves[1].reason
    assert all(s.status>=0 for s in solves)


@pytest.mark.parametrize('angle',[0.,math.pi/4,math.pi/2,-math.pi])
@pytest.mark.parametrize('delta',[-.05,0.,.05])
def test_obb_gap_rotation(angle,delta):
    size=(4.5,1.85)
    separation=1.85+delta
    ref=(1.,-2.,angle)
    other=(1.-math.sin(angle)*separation,-2.+math.cos(angle)*separation,angle)
    assert m13._gap(ref,size,other,size)==pytest.approx(delta,abs=1e-10)
    assert m13._gap(other,size,ref,size)==pytest.approx(delta,abs=1e-10)


@pytest.mark.parametrize('status',[1,2,3,4,-1])
def test_nonzero_solver_status_blocks_even_plausible_controls(status):
    ref=m13.AcceptedReference(True,'id',m13.Path('r',tuple((i*100_000_000,i*.5,0.,0.) for i in range(15))),'original',(),('test','val','v1'))
    ctrl=m14.Controller(backend=lambda p:m14.Candidate(status,(m14.Input(),)*p.settings.stages),clock=lambda:1)
    res=ctrl.solve(ref,m14.State(0.,0.,0.,5.),m14.Limits(decision_ns=0,deadline_ns=50_000_000,run_id='t',split='val',source_version='v1',episode='e'),None)
    assert res.status==status and res.reason=='solver_failure'
    assert not res.eligible and res.command is None and res.warm_start is None


def test_sensor_loss_and_late_solution_do_not_issue_primary(monkeypatch,tmp_path):
    monkeypatch.setattr(car,'AcadosNMPCBackend',lambda **kw:AcadosNMPCBackend(code_export_dir=str(tmp_path)))
    eng=car.FullArchitectureCarlaEngine()
    eng.reset('compound')
    f=dict(drop_cameras=['front','front_left','front_right'],solver_delay_ms=90.)
    r=eng.decide(request(1,faults=f))
    assert r['m22_source']=='m22_alternative' and r['m15_accepted']
    assert r['m06_status']=='UNKNOWN' and r['brake']>0 and r['throttle']==0
    r=eng.decide(request(2,faults={'solver_delay_ms':300.}))
    assert r['m22_token'] is None and not r['m15_accepted'] and r['m22_reason']=='expired'
    assert len(eng.dispatched_controls)==1
