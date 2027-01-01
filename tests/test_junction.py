"""The turn reference where no paint of the own lane is in sight. Same 1 m limit, slow, thesis branch only."""
import math

import numpy as np
import pytest

from junction import SLOW, Junction, along, onward
from mapfree import LIMIT

T = .5*np.arange(1, 9)


def go(x, y, say='left'):
    return dict(forward_m=x, right_m=y, maneuver=say)


def turned(sign, radius, start, step=2.):
    """A plan that drives straight for `start` metres, then a quarter turn."""
    s = np.arange(1, 9)*step
    a = np.clip((s-start)/radius, 0, math.pi/2)
    rest = np.maximum(0, s-start-radius*math.pi/2)
    return np.c_[np.minimum(s, start)+radius*np.sin(a), sign*(radius*(1-np.cos(a))+rest), sign*a]


def test_the_right_turn_passes_and_going_straight_does_not():
    for sign, say, radius in ((-1, 'left', 12.), (1, 'right', 8.)):
        j = Junction()
        j.read(go(6.+radius, sign*(radius+6.), say), 0., 1)
        assert j.admits(turned(sign, radius, 6.)) and j.admits(turned(sign, radius+1.5, 5.))
        assert not j.admits(np.c_[2.5*np.arange(1, 9), np.zeros(8), np.zeros(8)][2:]) and not j.admits(turned(-sign, radius, 1.))


def test_the_limit_is_the_old_one():
    j = Junction()
    j.read(go(30., 0., 'straight'), 0., 1, seen=False)
    for off, fine in ((LIMIT-.05, True), (LIMIT+.05, False)):
        assert j.admits(np.c_[2*T, np.full(8, off), np.zeros(8)]) == fine


def test_half_way_through_the_exit_is_still_known():
    """The heading at which the turn began is kept, so the curve ends at a right angle to it."""
    j = Junction()
    j.read(go(20., -20.), 1., 1)
    line = j.read(go(20., -14.), 1.-math.pi/4, 20)
    end = line[-1]-line[-2]
    assert math.atan2(end[1], end[0]) == pytest.approx(-math.pi/4, abs=.02)


def test_it_ends_after_the_turn():
    j = Junction()
    assert j.read(go(30., 0., 'straight'), 0., 1) is None
    assert j.read(go(20., 20., 'right'), 0., 2) is not None
    assert j.read(go(30., 8., 'straight'), .6, 3) is not None           # still turning
    assert j.read(go(30., 0., 'straight'), 1.55, 4) is None             # done
    j.read(go(20., 20., 'right'), 0., 5)
    assert j.read(go(30., 0., 'straight'), .7, 5+61) is None            # a bend that never was a quarter turn


def test_it_is_slow_and_slower_in_the_tight_turn():
    j = Junction()
    j.read(go(8., 14., 'right'), 0., 1)                                 # the bend begins here
    assert j.pace(4.) <= math.sqrt(2.2*8.)+1e-6 <= SLOW and SLOW == pytest.approx(20/3.6)
    assert j.pace(12.) == pytest.approx(11.)                            # comes down at 2 m/s2, no jump
    j.read(go(45., 14., 'right'), 0., 2)
    assert j.pace(4.) > SLOW                                            # the bend is still 30 m away
    j = Junction()
    j.read(go(30., 0., 'straight'), 0., 1, seen=False)
    assert j.pace(3.) == pytest.approx(SLOW)


def test_points_along_the_curve_and_a_short_plan_goes_on_beside_it():
    j = Junction()
    line = j.read(go(14., 14., 'right'), 0., 1)
    p = along(line, np.array([0., 5., 30.]))
    assert p[0] == pytest.approx([0, 0, 0], abs=1e-6) and p[1, 0] == pytest.approx(5., abs=.05) and p[2, 2] == pytest.approx(math.pi/2, abs=.02)
    more = onward(np.array([[1., .3], [2., .3]]), line, 12.)
    assert np.hypot(*np.diff(more, axis=0).T).sum() >= 12. and np.abs(more[:3, 1]-[0., .3, .3]).max() < 1e-9 and more[-1, 1] > 3.
    assert (np.hypot(*np.diff(more, axis=0).T) > .05).all()


def test_a_bend_with_a_turn_command_keeps_its_painted_lane():
    """The rule based arm has no plans to choose from. It takes the paint if that leads to the target."""
    x = np.arange(0., 60.)
    bend, across = np.c_[x, x*x/110.], np.c_[x, np.zeros(60)]
    j = Junction()
    j.read(go(36., 36.**2/110, 'right'), 0., 1)
    assert j.choose(bend, True) is bend and j.choose(bend, False) is j.line
    j.read(go(14., 14., 'right'), 0., 2)
    assert j.choose(across, True) is j.line
    j = Junction()
    j.read(go(40., 0., 'straight'), 0., 1)
    assert j.choose(across, True) is across
