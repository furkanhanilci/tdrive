"""Our arms in the official Bench2Drive evaluation. Nothing here may touch a simulator it did not start."""
import json
import os
from pathlib import Path

import pytest

import b2d

KILL = '''        if crashed:
            cmd2 = "ps -ef | grep '-graphicsadapter="+ str(args.gpu_rank) + "' | grep -v grep | awk '{print $2}' | xargs -r kill -9"
            server = subprocess.Popen(cmd2, shell=True, preexec_fn=os.setsid)
            atexit.register(os.killpg, server.pid, signal.SIGKILL)
'''


def record(ds=100., status='Completed', **wrong):
    return dict(route_id='RouteScenario_1', status=status, scores=dict(score_composed=ds, score_route=100.), infractions=dict(dict(red_light=[], min_speed_infractions=['slow']), **wrong))


def test_the_evaluator_no_longer_kills_the_simulators_of_others():
    text = b2d.own_simulator_only('before\n'+KILL+'\n        return crashed\n')
    assert 'kill -9' not in text and 'ps -ef' not in text and 'before' in text and 'return crashed' in text
    with pytest.raises(ValueError):
        b2d.own_simulator_only('a version we have not read')


def test_the_authors_file_is_the_version_we_read():
    code = os.environ.get('READY_CODE')
    if not code:
        pytest.skip('the authors code is not on this machine')
    text = b2d.own_simulator_only((Path(code)/b2d.EVALUATOR).read_text())
    assert 'kill -9' not in text and text.count('os.killpg') == 1
    compile(text, 'evaluator', 'exec')


def test_success_is_the_rule_of_the_benchmark():
    assert b2d.row(record()) == dict(ds=100., rc=100., success=True)
    assert b2d.row(record(ds=70., red_light=['x']))['success'] is False
    assert b2d.row(record(status='Failed - Agent timed out'))['success'] is False


def test_routes_come_in_a_fixed_mixed_order_and_both_arms_drive_the_same_ones():
    names = [f'r_{i}.xml' for i in range(50)]
    j = b2d.jobs(names, ('N1', 'N0'))
    assert j == b2d.jobs(sorted(names, reverse=True), ('N1', 'N0')) and len(j) == 100
    assert all(a[0] == b[0] and (a[1], b[1]) == ('N1', 'N0') for a, b in zip(j[::2], j[1::2])) and [x[0] for x in j[::2]] != sorted(names)


def test_one_drive_belongs_to_one_worker_and_a_crash_is_no_result(tmp_path):
    todo = b2d.jobs(['a.xml'], ('N1',))
    assert b2d.claim(todo, tmp_path) == ('a.xml', 'N1') and b2d.claim(todo, tmp_path) is None
    f = tmp_path/'x.json'
    assert b2d.result(f) is None
    for status, good in (('Failed - Agent crashed', False), ('Failed - Simulation crashed', False), ("Failed - Agent couldn't be set up", False), ('Failed', False), ('Failed - Agent got blocked', True), ('Perfect', True)):
        f.write_text(json.dumps(dict(_checkpoint=dict(progress=[1, 1], records=[record(status=status)]))))
        assert (b2d.result(f) is not None) is good


def test_only_a_simulator_on_our_own_ports_is_cleaned_up():
    ours = ['CarlaUE4-Linux-Shipping', '-carla-rpc-port=31003', '-graphicsadapter=0']
    assert b2d.mine(ours, 31000) and not b2d.mine(ours, 31200)
    assert not b2d.mine(['CarlaUE4-Linux-Shipping', '-carla-rpc-port=28940', '-graphicsadapter=0'], 31000)
    assert not b2d.mine(['python', '--port=31000'], 31000) and not b2d.mine([], 31000)


def test_only_our_ports_are_used_and_none_of_the_main_campaign():
    used = {p for port in b2d.PORTS for p in range(port, port+130)}
    assert not used & {q+d for q in (28940, 28840, 28740, 28640) for d in range(30)} and len(used) == 130*len(b2d.PORTS)


def test_published_peers_cover_our_routes_and_give_their_printed_scores():
    if not os.environ.get('READY_CODE') or not b2d.peer_file().exists():
        pytest.skip('the licence of the peer results forbids publishing them, they stay on this machine')
    p = json.loads(b2d.peer_file().read_text())
    printed = {'UniAD-Base': (45.81, 16.36), 'UniAD-Tiny': (40.73, 13.18), 'VAD': (42.35, 15.00)}
    for name, (ds, sr) in printed.items():
        v = p['systems'][name].values()
        assert sum(x['ds'] for x in v)/220 == pytest.approx(ds, abs=.01)              # a missing route counts as zero, as on their page
        assert 100*sum(x['success'] for x in v)/220 == pytest.approx(sr, abs=.01)
        assert set(p['systems'][name]) <= set(p['routes'])
    assert len(p['routes']) == 220


def test_a_peer_is_compared_only_on_routes_both_have_driven():
    ours = {'bench2drive_00': dict(ds=80., rc=100., success=True), 'bench2drive_01': dict(ds=60., rc=100., success=False)}
    peers = dict(routes={'7': 'bench2drive_00', '8': 'bench2drive_01'}, systems=dict(VAD={'7': dict(ds=50., success=False)}))
    out = b2d.against(ours, peers)
    assert out['VAD']['ds']['n'] == 1 and out['VAD']['ds']['mean'] == 30. and out['VAD']['success']['mean'] == 1.


def test_a_route_is_held_or_hit_or_neither():
    assert b2d.kinds(record(status='Failed - Agent got blocked')) == dict(held=True, hit=False)
    assert b2d.kinds(record(status='Failed - TickRuntime')) == dict(held=True, hit=False)
    assert b2d.kinds(record(status='Failed - TickRuntime', collisions_vehicle=['x'])) == dict(held=False, hit=True)
    assert b2d.kinds(record(collisions_layout=['x'])) == dict(held=False, hit=True) and b2d.kinds(record()) == dict(held=False, hit=False)


def test_the_confirmation_corrects_over_its_two_measures():
    rows = lambda held, hit: {f'r{i}': dict(held=i < held, hit=i >= 40-hit) for i in range(40)}
    out = b2d.confirm(rows(2, 12), rows(12, 10))
    assert out['held']['mean'] == -.25 and out['held']['p'] == pytest.approx(2*.5**10) and out['held']['p_holm'] == pytest.approx(4*.5**10)
    assert out['hit']['mean'] == .05 and out['hit']['p'] == .5 and out['hit']['p_holm'] == .5
