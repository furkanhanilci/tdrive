"""The list of main drives of the ready model."""
from collections import Counter

from ready_campaign import ARMS, MAIN, claim, plan


def test_every_arm_drives_the_same_routes_and_short_ones_come_first():
    p = [x for x in plan() if x['stage'] == 1]
    per = {a: [x['route'] for x in p if x['arm'] == a] for a in MAIN}
    assert len(set(map(tuple, per.values()))) == 1 and len(per['N0']) == len(set(per['N0'])) == 30
    order = [x['scale'] for x in p]
    assert order == sorted(order, key=('small', 'medium', 'large').index)


def test_arms_of_one_route_stay_together_so_a_stop_leaves_whole_pairs():
    p = [x for x in plan() if x['stage'] == 1]
    assert all(len({x['route'] for x in p[i:i+len(MAIN)]}) == 1 for i in range(0, len(p), len(MAIN)))


def test_arms_differ_only_in_what_their_name_says():
    assert ARMS['N0'] == dict(READY_GOAL='target_point', READY_COMMENT='0', READY_PICTURE='full')
    diff = lambda a, b: {k for k in ARMS[a] if ARMS[a][k] != ARMS[b][k]}
    assert diff('N0', 'N1') == {'READY_COMMENT'} and diff('N0', 'K0') == {'READY_GOAL'} and diff('N0', 'P0') == {'READY_PICTURE'}
    assert diff('K0', 'K1') == {'READY_COMMENT'}


def test_two_workers_never_take_the_same_drive(tmp_path):
    p = plan()[:3]
    got = [claim(p, tmp_path), claim(p, tmp_path), claim(p, tmp_path)]
    assert [g['route']+g['arm'] for g in got] == [x['route']+x['arm'] for x in p] and claim(p, tmp_path) is None
    assert Counter(q.name for q in tmp_path.rglob('*.taken')).total() == 3


def test_four_workers_have_their_own_ports_and_homes(tmp_path):
    from ready_campaign import PORTS, home
    from stop_lamp import PORTS as allowed
    assert set(PORTS) == set(allowed) and len({home(tmp_path, c, p) for p, c in PORTS.items()}) == 4
    assert sorted(PORTS.values()) == [0, 0, 1, 1] and min(abs(a-b) for a in PORTS for b in PORTS if a != b) >= 50
    assert all(home(tmp_path, c, p).name.startswith('card') for p, c in PORTS.items())


def test_drives_side_by_side_never_share_a_traffic_manager():
    from ready_campaign import PORTS, settings
    e = [settings(dict(arm='N1'), c, p) for p, c in PORTS.items()]
    tm = {x['READY_TM'] for x in e}
    assert len(tm) == 4 and not tm & {str(p+d) for p in PORTS for d in range(3)}
    assert all(x['READY_COMMENT'] == '1' and x['ASTRA_ARM'] == 'ready_N1' for x in e)
