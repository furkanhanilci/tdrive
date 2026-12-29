import importlib.util
import sys
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

import numpy as np
import pytest
from stream_audit import StreamAudit


def test_changes_and_stalls():
    a = StreamAudit()
    rgb = [np.arange(w*h*4,dtype=np.uint8).reshape(h,w,4)
           for w,h in [(960,540)]+[(384,216)]*5]
    first = a.observe(1,rgb,b'')
    rgb[2][0,0,0] ^= 1
    rgb[1][:,:,3] ^= 1
    second = a.observe(2,rgb,b'')
    assert second['runs']==[2,2,1,2,2,2] and first['runs']==[1]*6
    with pytest.raises(ValueError): a.observe(4,rgb,b'')
    with pytest.raises(ValueError): a.observe(3,rgb,b'bad')
    with pytest.raises(ValueError): a.observe(3,rgb[:5],b'')
    rgb[0].fill(0)
    with pytest.raises(ValueError): a.observe(3,rgb,b'')


def test_wait_for_map_and_physics():
    path=Path(__file__).parents[1]/'scripts/world_setup.py'
    spec=importlib.util.spec_from_file_location('isolated_world_setup',path)
    setup=importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules,carla=SimpleNamespace()):
        spec.loader.exec_module(setup)
    settings=SimpleNamespace(synchronous_mode=True,no_rendering_mode=False,fixed_delta_seconds=.05,
                             substepping=True,max_substeps=16,max_substep_delta_time=.003125)
    ids=iter(['Town05','Town06','Town06'])
    world=SimpleNamespace(get_map=lambda:SimpleNamespace(name=next(ids)),get_settings=lambda:settings)
    client=SimpleNamespace(get_world=lambda:world)
    assert setup.ready(client,'Town06') is world
    settings.no_rendering_mode=True
    with pytest.raises(TimeoutError): setup.ready(client,'Town06',timeout=0)


def test_nav_schema_and_producer_conventions():
    from generation import nav
    p=dict(frame=7,forward_m=20.,right_m=-10.,maneuver='left')
    assert nav(p,7)==((20.,-10.),0,(1.,0.,0.,0.),1)
    assert nav(dict(p,maneuver='straight'),7)[3]==0
    assert nav(dict(p,maneuver='right'),7)[3]==2
    for update in [dict(frame='7'),dict(frame=8),dict(lane_id=2),dict(light='red'),
                   dict(truth=[]),dict(right_m=float('nan')),dict(forward_m=[10,15])]:
        with pytest.raises(ValueError):nav(dict(p,**update),7)


def test_context_no_valid_token_is_truncated():
    from generation import padded_context,exact_context
    import torch
    seq=[torch.arange(n*8).reshape(n,8).bfloat16() for n in [1258,1263,1264]]
    x,m,l=padded_context(seq)
    assert l==m.sum(1).tolist()==[1258,1263,1264]
    for i,t in enumerate(seq):
        assert torch.equal(t,exact_context(x,m,i)[0])


def test_publication_exclusive_and_bound_to_capture(tmp_path):
    from generation import publish,receive,validate_packet
    import time
    p=tmp_path/'head'
    row=dict(frame=4,gen_id=4,source_ms=200,ttl_ms=50,capture_ns=12,ready_ns=16)
    publish(p,row)
    with pytest.raises(FileExistsError):publish(p,dict(row,gen_id=7))
    assert validate_packet(receive(p,time.monotonic()+1),4,12)==row
    for f,c in [(5,12),(4,13)]:
        with pytest.raises(ValueError):validate_packet(row,f,c)
    with pytest.raises(TimeoutError):receive(tmp_path/'absent',time.monotonic())


def test_evaluator_footprints_and_line_crossing():
    import event_judge as j
    box=j.footprint(0,0,0,2,1)
    turn=j.footprint(0,0,np.pi/2,2,1)
    assert j.intersection(box,turn)==pytest.approx(4)
    assert j.initial_overlaps({1:(box,0,2),2:(turn,0,2),3:(turn,5,7)})==[(1,2)]
    earlier=j.footprint(0,5,0,2,1)
    assert j.cut_in(box,[earlier,box],[5,0])['valid']
    assert not j.cut_in(box,[box,earlier],[0,5])['valid']
    line=([0,-2],[0,2],[1,0],True)
    assert j.bumper_crossing([-1,0],[1,0],*line)
    assert not j.bumper_crossing([-1,3],[1,3],*line)
    assert not j.bumper_crossing([1,0],[-1,0],*line)
    assert j.lead_resume([5,0,0,1],[2,1,1,2],0)==dict(valid=True,stop=1,resume=3,ego_stopped=False)


def test_factorial_uses_paired_target_pixels():
    from event_judge import visibility
    r={(v,p):('pose',np.zeros((4,4),bool)) for v in (0,1) for p in (0,1)}
    assert visibility(r)['ratio'] is None
    r[0,1][1][:]=True
    r[1,1][1][0]=True
    assert visibility(r)['ratio']==.25
    r[1,1]=('wrong pose',r[1,1][1])
    with pytest.raises(ValueError): visibility(r)


def test_driver_modules_do_not_import_privileged_simulator_or_judge():
    import ast
    root=Path(__file__).parents[1]
    paths=['scripts/continuous_worker.py','scripts/continuous_policy.py','src/generation.py',
           'src/stream_audit.py','src/astra_policy.py','src/evidence.py','scripts/astra_flow.py',
           'scripts/astra_intern.py','src/mapfree.py','src/control.py','src/future_world.py']
    for file in paths:
        for n in ast.walk(ast.parse((root/file).read_text())):
            if isinstance(n,ast.ImportFrom):
                assert n.module not in {'carla','event_judge','continuous_smoke','benchmark_routes'}
            if isinstance(n,ast.Import):
                assert not any(alias.name in {'carla','event_judge','continuous_smoke','benchmark_routes'} for alias in n.names)
            if isinstance(n,ast.Attribute):
                assert n.attr not in {'get_map','get_actors','get_traffic_light','get_traffic_light_state','apply_control'}
