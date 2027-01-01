"""One refused keyframe does not cancel the approved plan before it. The age limit of a plan stays what it was."""
import pytest

from test_safety_continuity import lead, straight_plan, tick
from test_stop_in_lane import NO_PATH


@pytest.fixture
def make(monkeypatch):
    def build(arm):
        monkeypatch.setenv('ASTRA_ARM', arm)
        from trajectory_tracker import Follow
        return Follow()
    return build


def none(frame):
    return dict(NO_PATH, frame=frame)


def run(f, folder, *plans, first=20, tracks=()):
    """One tick per plan. The tracks belong to the last one."""
    for i, p in enumerate(plans):
        d = f.decide(tick(folder/str(i), first+i, 5., p, tracks if i == len(plans)-1 else ()))
    return d


def test_the_approved_plan_is_driven_until_it_is_too_old(make, tmp_path):
    f = make('thesis_flow')
    d = run(f, tmp_path, straight_plan(10, 5.), none(21))
    assert not d.get('fallback') and d['kept'] is True and d['plan_frame'] == 10 and d['age_ms'] == 550
    assert d['reference'] == 'm11-receipt'
    (tmp_path/'b').mkdir()
    f.last = 56
    assert not run(f, tmp_path/'b', none(21), first=57).get('fallback')     # 47 ticks old
    (tmp_path/'c').mkdir()
    assert run(f, tmp_path/'c', none(21), first=58)['fallback'].startswith('no_path')


def test_an_obstacle_or_an_emergency_ends_it(make, tmp_path):
    for name in 'ab':
        (tmp_path/name).mkdir()
    d = run(make('thesis_flow'), tmp_path/'a', straight_plan(10, 5.), none(21), tracks=[lead(1.)])
    assert d['emergency'] and not d.get('kept')
    d = run(make('thesis_flow'), tmp_path/'b', straight_plan(10, 5.), dict(straight_plan(20, 5.), emergency=True), none(22))
    assert d['fallback'].startswith('no_path')


def test_without_an_earlier_plan_and_in_the_aethra_arms_nothing_changes(make, tmp_path):
    for name in 'ab':
        (tmp_path/name).mkdir()
    assert run(make('thesis_flow'), tmp_path/'a', none(19))['fallback'].startswith('no_path')
    assert run(make('full'), tmp_path/'b', straight_plan(10, 5.), none(21))['fallback'].startswith('no_path')
