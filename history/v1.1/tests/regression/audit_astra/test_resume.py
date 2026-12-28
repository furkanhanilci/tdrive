import json
import pandas as pd
import pytest
from scripts.audit_astra.resume import paired, authority, D, F
from experiments.carla_extended_campaign import classify_carla_outcome

@pytest.mark.parametrize('version', ['1.1','2.1.2'])
def test_blind_pairing(version):
    rows=json.loads((D/f'navsim_v{version}.json').read_text())
    p,prob=paired(rows[::-1])
    assert len(p)==7 and prob==1
    for token in p.index:
        assert p.loc[token,'leave_out']==pytest.approx(p.drop(token).delta.mean())
    with pytest.raises((AssertionError,ValueError)):
        paired(rows[:-1])

@pytest.mark.parametrize('case,expected,late',[('C13a',56,83),('C13b',51,109),('C4',0,10)])
def test_recorded_authority(case,expected,late):
    a=pd.DataFrame(json.loads((D/'live_frames'/f'{case}.json').read_text())['rows'])
    c=authority(a)
    assert c['brake_only']==c['rejected']==expected
    assert c['late_primary']==late
    with pytest.raises(AssertionError):
        authority(a.drop(index=2))

@pytest.mark.parametrize('rc,d,col,ok',[(0,0,0,0),(35,24.99,0,0),(35,25,0,1),(100,95,1,0)])
def test_distinct_outcomes(rc,d,col,ok):
    free,done,success,_=classify_carla_outcome(scenario='C08_OccludedPed',progress_pct=rc,distance_m=d,n_col=col,n_li=0)
    assert (free,done,success)==(1-col,int(rc==100),ok)

def test_missing_actor_is_not_a_camera_experiment():
    p=pd.read_csv(F/'perturb.csv').pivot(index='i',columns='variant',values='m06_status')
    assert len(p)==20
    assert p['miss'].eq('SUPPORTED').all()
    assert p['clean'].eq('CONTRADICTED').all()

def test_iteration_refuses_shared_session(tmp_path,monkeypatch):
    from experiments import e14_real_data_iteration as iteration
    monkeypatch.setattr(iteration,'ROOT',tmp_path)
    (tmp_path/'configs').mkdir()
    entries=[dict(log=f'2021.04.03_veh-01_{i}_{i+1}',split=split)
             for i,split in enumerate(['train','test'])]
    (tmp_path/'configs/split_manifest.json').write_text(json.dumps({'navsim_mini':{'logs':entries}}))
    with pytest.raises(ValueError,match='recording sessions overlap'):
        iteration.load_navsim_with_metadata()

@pytest.mark.parametrize('age,expected',[(500,'CONTRADICTED'),(501,'STALE')])
def test_staleness_at_nonzero_origin(age,expected):
    from scripts.audit_astra.control import car,request
    engine=car.FullArchitectureCarlaEngine()
    engine.reset('freshness')
    r=request(40,d=8)
    r['actors'][0]['age_ms']=age
    z=engine.decide(r)
    assert z['m06_status']==expected
    assert not z['m13_accepted'] and not z['m15_accepted']
