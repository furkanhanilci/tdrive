"""Staged events on a virtual route. The ego here is only a number, its station in metres."""
import pytest

from events import NATURAL, STAGED, Event


def play(kind, ego_v=8., at=100., ticks=700, stop_at=None):
    """An ego that drives straight into the event, or stops at `stop_at`."""
    e, s, log = Event(kind, at, 50/3.6), 0., []
    for _ in range(ticks):
        if stop_at is None or s < stop_at:
            s += ego_v*.05
        e.step(s, ego_v if stop_at is None or s < stop_at else 0.)
        log.append((s, [(a.s, a.y, a.v) for a in e.actors if a.live]))
    return e, log


def test_every_type_of_the_thirty_routes_is_known():
    used = {'cut_in', 'lead_resume', 'queue', 'curve', 'follow', 'clear', 'lead_brake', 'secondary_brake', 'worker_lag',
            'partial_write', 'glare_signal', 'cyclist', 'far_ped', 'dropout', 'breakdown', 'works', 'merge', 'narrow',
            'obstacle_pair', 'wait_queue', 'pass_park', 'low_grip', 'adjacent_green', 'junction_gap', 'rain_exit',
            'late_intent', 'ambulance'}
    assert used <= set(STAGED) | set(NATURAL) and not set(STAGED) & set(NATURAL)


@pytest.mark.parametrize('kind', sorted(STAGED))
def test_nothing_appears_in_front_of_the_bumper(kind):
    e, log = play(kind)
    for (s0, a0), (s1, a1) in zip(log, log[1:]):
        if len(a1) > len(a0):
            assert all(abs(x[0]-s1) > 11. for x in a1[len(a0):]), kind
    assert e.started


@pytest.mark.parametrize('kind', ['queue', 'wait_queue', 'lead_resume', 'lead_brake', 'secondary_brake', 'breakdown', 'low_grip'])
def test_a_blocked_lane_opens_again_for_a_car_that_waits(kind):
    _, log = play(kind, stop_at=88., ticks=900)
    inside = lambda row: [a for a in row[1] if abs(a[1]) < 1.5 and 0 < a[0]-row[0] < 45.]
    assert any(inside(r) for r in log) and not inside(log[-1])


def test_the_cut_in_ends_in_the_lane_ahead_of_the_ego():
    _, log = play('cut_in', ticks=420)
    sides = [a[0][1] for _, a in log if a]
    assert abs(sides[0]) > 3. and min(map(abs, sides)) < .1


def test_side_obstacles_leave_the_lane_passable():
    for kind in ('pass_park', 'narrow', 'works', 'obstacle_pair'):
        _, log = play(kind)
        assert all(abs(a[1])-1.1 > 1.1 for _, row in log for a in row)


def test_the_pedestrian_crosses_the_whole_lane():
    _, log = play('far_ped', stop_at=85.)
    y = [a[0][1] for _, a in log if a]
    assert max(y) > 3. and min(y) < -3.
