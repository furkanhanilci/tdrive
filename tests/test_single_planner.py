"""One frozen planner drives. No other family may enter, and a refused plan is never replaced by another source."""
import numpy as np
import pytest

from single_planner import Single, common_command, planner_of


def pool(n=6):
    return [np.c_[np.arange(1, 9)*(2.+i), np.zeros(8), np.zeros(8)].tolist() for i in range(n)]


def choose(s, packets, screen=lambda p: True, guard=lambda a, b: True, frame=1):
    return s.select(packets, frame, 0, 5., [], [0., 0.], screen, guard, None)


def test_the_first_candidate_that_passes_is_driven():
    s = Single('flow')
    path, events = choose(s, dict(flow=(None, pool())), screen=lambda p: p[0, 0] > 3.5)
    assert path[0, 0] == 4. and events[-1]['source'] == 'flow' and events[-1]['index'] == 2 and events[-1]['accepted']
    assert s.step == 1


def test_no_valid_candidate_is_no_path():
    s = Single('dit')
    path, events = choose(s, dict(dit=(None, pool())), guard=lambda a, b: False)
    assert path is None and len(events) == 6 and not any(e['accepted'] for e in events) and s.step == 0


def test_another_family_is_refused():
    with pytest.raises(ValueError):
        choose(Single('flow'), dict(dit=(None, pool())))
    with pytest.raises(ValueError):
        choose(Single('flow'), dict(flow=(None, pool()), geo=(None, pool())))


def test_the_same_or_an_older_frame_is_refused():
    s = Single('flow')
    choose(s, dict(flow=(None, pool())), frame=5)
    with pytest.raises(ValueError):
        choose(s, dict(flow=(None, pool())), frame=5)


def test_a_broken_candidate_is_an_error_not_a_choice():
    bad = np.array(pool())
    bad[0, 0, 0] = np.nan
    with pytest.raises(ValueError):
        choose(Single('flow'), dict(flow=(None, bad)))


def test_arm_names():
    assert planner_of('thesis_flow') == 'flow' and planner_of('thesis_dit') == 'dit' and planner_of('thesis_geo') == 'geo'
    assert planner_of('full') is None
    with pytest.raises(ValueError):
        planner_of('thesis_m11')


def test_the_frozen_planner_never_hears_the_command():
    turn = dict(frame=3, forward_m=20., right_m=-9., maneuver='left')
    told = common_command(turn)
    assert told['maneuver'] == 'straight' and (told['forward_m'], told['right_m']) == (20., -9.) and turn['maneuver'] == 'left'
