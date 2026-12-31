"""Learned models were trained on filtered acceleration. Simulator spikes must not reach them."""
import numpy as np
import pytest


def test_steady_acceleration_is_reported_exactly():
    from ego_motion import acceleration
    v = [(2.*.05*i, -1.*.05*i) for i in range(20)]
    assert acceleration(v) == pytest.approx([2., -1.])


def test_a_one_tick_launch_spike_stays_in_the_training_range():
    from ego_motion import acceleration
    v = [(0., 0.)]*20+[(.6, 0.)]                                      # 12 m/s2 for one 50 ms tick
    assert acceleration(v)[0] == pytest.approx(1.2)                    # training logs never exceed 2.83


def test_warm_up_uses_the_available_window_only():
    from ego_motion import acceleration
    assert acceleration([(3., 0.)]) == [0., 0.]
    assert acceleration([(0., 0.), (.1, 0.)]) == pytest.approx([2., 0.])


def test_controllers_keep_the_raw_measurement():
    # The follower and the QP react to physics, not to the filtered model input.
    import ast
    from pathlib import Path
    tree = ast.parse(Path('scripts/continuous_smoke.py').read_text())
    fn = next(n for n in tree.body if isinstance(n, ast.FunctionDef) and n.name == 'observe')
    text = ast.unparse(fn)
    assert 'a=acc.x * c + acc.y * s' in text and '*acceleration(' in text
