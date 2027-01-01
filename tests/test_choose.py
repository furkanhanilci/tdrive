"""The frozen planner is chosen on the validation town, after the same training for both."""
import numpy as np
import pytest

import choose
from correction import size


def part(town, off, n=60):
    rng = np.random.default_rng(3)
    path = np.zeros((n, 8, 3), np.float32)
    path[:, :, 0] = np.arange(1, 9)*2
    want = path.copy()
    want[:, :, 1] += off*np.linspace(0, 1, 8)*rng.choice([-1, 1], (n, 1))
    return dict(x=rng.normal(size=(n, size())).astype(np.float32), visual=rng.normal(size=(n, 256)).astype(np.float32), path=path,
                want=want, round=np.zeros(n, int), group=np.repeat(np.arange(6), 10)), [town]


def test_the_nearer_planner_wins(monkeypatch):
    monkeypatch.setattr(choose, 'gather', lambda f, r=0, base='dit': part(f[0], 6. if base == 'dit' else .2))
    r = choose.compare(['Town12'], ['Town15'], steps=5, seeds=(307,))
    assert r['chosen'] == 'flow' and r['flow']['after'] < r['dit']['after']


def test_only_the_validation_town_may_choose(monkeypatch):
    monkeypatch.setattr(choose, 'gather', lambda f, r=0, base='dit': part(f[0], 1.))
    with pytest.raises(ValueError):
        choose.compare(['Town12'], ['Town05'], steps=5, seeds=(307,))
