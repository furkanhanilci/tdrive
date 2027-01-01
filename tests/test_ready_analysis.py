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
