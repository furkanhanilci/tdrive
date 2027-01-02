"""Tables of the ready model as the preregistration describes them."""
import pytest

from ready_analysis import count, public, questions, truth


def row(**k):
    return dict(dict(rc=100., contacts={}, red=0, off_lane=.4, wrong=0., beside=.4, success=False), **k)


def test_the_lane_beside_costs_nothing_but_the_wrong_side_does():
    assert public(row()) == dict(success=True, ds=100.)
    assert public(row(wrong=.1)) == dict(success=False, ds=pytest.approx(90.))
    assert public(row(red=1, contacts=dict(vehicle=1))) == dict(success=False, ds=pytest.approx(42.))
    assert public(row(rc=99.))['success'] is False


def test_the_first_time_limit_is_reported_beside_the_new_one():
    from ready_analysis import first_rules
    old = dict(rc=60., contacts={}, red=0)
    assert public(row())['success'] and not first_rules(row(tight=old))['success'] and first_rules(row(tight=old))['ds'] == 60.
    assert first_rules(row(tight=dict(old, rc=100.)))['success']


def test_the_three_questions_are_not_read_before_all_routes_are_there():
    full = {a: {f'r{i}': dict(row(), id=i) for i in range(30)} for a in ('N0', 'N1', 'P0')}
    q = questions(full)
    assert q['Q1']['n'] == q['Q2']['n'] == 30 and q['Q1']['p_holm'] == 1.
    with pytest.raises(ValueError, match='not complete'):
        questions(dict(full, P0={k: v for k, v in full['P0'].items() if k != 'r3'}))


def test_a_sentence_is_checked_against_what_the_referee_saw():
    car = [7, 'vehicle', 12., 0., 0., 0., 0., 2.4, 1.]
    at = dict(x=0., y=0., yaw=0., light=None, actors=[])
    red, follow = 'Remain stopped due to the red traffic light.', 'Follow the black car that is to the front.'
    assert truth(red, dict(at, light='Red')) == dict(red_seen=True) and truth(red, dict(at, light='Green')) == dict(red_invented=True)
    assert truth('Accelerate.', dict(at, light='Red')) == dict(red_seen=False) and truth('Accelerate.', at) == {}
    assert truth(follow, dict(at, actors=[car])) == dict(car_true=True) and truth(follow, at) == dict(car_true=False)
    assert truth(follow, dict(at, actors=[[7, 'vehicle', -12., 0., 0., 0., 0., 2.4, 1.]])) == dict(car_true=False)
    assert count([dict(red_seen=True), dict(red_seen=False), {}]) == dict(red_seen=dict(n=2, share=.5))


def test_the_side_named_in_the_sentence_decides_where_the_car_must_be():
    at = lambda x, y: dict(x=0., y=0., yaw=0., light=None, actors=[[7, 'vehicle', x, y, 0., 0., 0., 2.4, 1.]])
    right = 'Accelerate to follow the black car that is to the front right in 18.1 meters.'
    left = right.replace('right', 'left')
    assert truth(right, at(16., 8.)) == dict(side_car_true=True) and truth(left, at(16., 8.)) == dict(side_car_true=False)
    assert truth(right, at(16., 30.)) == dict(side_car_true=False) and truth(right, at(70., 8.)) == dict(side_car_true=False)
    assert truth('Follow the red car that is to the front.', at(45., 0.)) == dict(car_true=True)


def rows_of(n, **k):
    return {f'r{i}': row(mean_kmh=20., **k) for i in range(n)}


def test_each_disturbance_is_compared_with_the_same_arm_on_the_same_routes():
    from ready_analysis import harm
    t = dict(N0=rows_of(30), H0night=rows_of(10, rc=80.))
    out = harm(t)
    assert list(out) == ['H0night-N0'] and out['H0night-N0']['ds']['n'] == 10 and out['H0night-N0']['ds']['mean'] == -20.
    assert harm(dict(t, H0night=rows_of(9))) == {}                         # not complete, so not shown
    out = harm(dict(Dsame=rows_of(12), Dwrong=rows_of(12, rc=40.), K0=rows_of(30)))
    assert list(out) == ['Dwrong-Dsame'] and out['Dwrong-Dsame']['rc']['mean'] == -60.


def test_the_rule_based_system_is_compared_only_on_all_thirty_routes():
    from ready_analysis import rule_based
    t = dict(N0=rows_of(30), RB=rows_of(30, rc=50.))
    assert rule_based(t)['N0-RB ds']['mean'] == 50. and rule_based(t)['N0-RB success']['mean'] == 1.
    with pytest.raises(ValueError, match='not complete'):
        rule_based(dict(t, RB=rows_of(29)))


def test_the_map_the_model_never_saw_gets_its_own_means():
    from ready_analysis import by_map
    t = dict(N0={'a': row(town='Town06', rc=40.), 'b': row(town='Town01'), 'c': row(town='Town02', rc=80.)})
    out = by_map(t)['N0']
    assert out['unseen'] == dict(n=1, ds=40., rc=40., success=0.) and out['seen'] == dict(n=2, ds=90., rc=90., success=.5)


def test_the_share_above_the_wanted_speed_counts_only_moving_time():
    from ready_analysis import too_fast
    assert too_fast([dict(kmh=v) for v in (0., 0., 30., 50.)], 40.) == .5 and too_fast([dict(kmh=0.)], 40.) == 0.


def test_finished_drives_are_listed_once_and_faulty_ones_never(tmp_path):
    from ready_analysis import finished
    for name, end in (('N0/a', 1), ('N0/b', 0), ('N0/c.fault0', 1), ('K0/a', 1), ('card0-28940/a', 1)):
        (tmp_path/name).mkdir(parents=True)
        if end:
            (tmp_path/name/'end.json').write_text('{}')
    assert [str(f.relative_to(tmp_path)) for f in finished(tmp_path)] == ['K0/a', 'N0/a']


def test_standing_without_a_reason_is_timed_and_waiting_is_not():
    from ready_analysis import idle
    at = lambda kmh, light=None, actors=(): dict(x=0., y=0., yaw=0., kmh=kmh, light=light, actors=list(actors))
    car = [7, 'vehicle', 8., 0., 0., 0., 0., 2.4, 1.]
    assert idle([at(0.)]*40+[at(20.)]+[at(0.)]*100) == 5.                          # the longest one, in seconds
    assert idle([at(0., 'Red')]*100+[at(0.)]*20) == 1. and idle([at(0., actors=[car])]*100) == 0.
    assert idle([at(0., actors=[[7, 'vehicle', -8., 0., 0., 0., 0., 2.4, 1.]])]*100) == 5.      # a car behind is no reason
