"""The iterative loop: each student collects its own data, and every round continues the weights before it."""
import json

import numpy as np
import pytest

import rounds
from correction import load, size


def fake(monkeypatch, tmp_path):
    calls = []

    def part(folders, round_=0, most=80, base='dit'):
        n = 40
        rng = np.random.default_rng(round_)
        path = np.zeros((n, 8, 3), np.float32)
        path[:, :, 0] = np.arange(1, 9)
        return dict(x=rng.normal(size=(n, size())).astype(np.float32), visual=rng.normal(size=(n, 256)).astype(np.float32), path=path,
                    want=path*.5, round=np.full(n, round_), group=np.array([str(f) for f in folders]*n)[:n]), ['Town12']

    def drive(specs, out, weights, base):
        calls.append((str(out), str(weights)))
        return [out/s['id'] for s in specs]
    monkeypatch.setattr(rounds, 'gather', part)
    monkeypatch.setattr(rounds, 'drive', drive)
    monkeypatch.setattr(rounds, 'budget', lambda arm: [4, 2, 2, 2] if arm in ('E2', 'E3') else [10])
    return calls


def test_three_rounds_each_driven_by_the_weights_before(monkeypatch, tmp_path):
    calls = fake(monkeypatch, tmp_path)
    rounds.iterate('E2', 307, [tmp_path/'d0'], tmp_path, 'dit')
    assert [c[1].split('/')[-1] for c in calls] == ['E2-307-r0.pt', 'E2-307-r1.pt', 'E2-307-r2.pt']
    sums = [float(load(tmp_path/f'E2-307-r{r}.pt')[0].net[0].weight.sum()) for r in range(4)]
    assert len(set(sums)) == 4
    info = load(tmp_path/'E2-307-r3.pt')[1]
    assert info['steps'] == 10 and info['round'] == 3 and info['examples'] == 160


def test_a_finished_round_is_not_driven_twice(monkeypatch, tmp_path):
    calls = fake(monkeypatch, tmp_path)
    rounds.iterate('E3', 431, [tmp_path/'d0'], tmp_path, 'dit')
    rounds.iterate('E3', 431, [tmp_path/'d0'], tmp_path, 'dit')
    assert len(calls) == 3


def test_a_validation_town_in_the_data_stops_training(monkeypatch, tmp_path):
    fake(monkeypatch, tmp_path)
    good = rounds.gather
    monkeypatch.setattr(rounds, 'gather', lambda *a, **k: (good(*a, **k)[0], ['Town12', 'Town15']))
    with pytest.raises(ValueError):
        rounds.static('V1', 307, [tmp_path/'d0'], tmp_path, 'dit')
