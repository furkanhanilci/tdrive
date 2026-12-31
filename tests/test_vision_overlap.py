"""Track evidence runs beside the keyframe models. Same calls, same results, no hidden failure."""
import json
import threading
from types import SimpleNamespace

import numpy as np
import pytest
import torch


@pytest.fixture
def worker(monkeypatch, tmp_path):
    import continuous_worker as w
    import future_world
    order, gate, local = [], threading.Event(), threading.local()
    state = SimpleNamespace(order=order, gate=gate, fail=False, wait=False, modes=[])

    def build(tag, imgs, dtype, prompts=None, resident=None):
        order.append('build '+tag)
        resident[tag] = True

        def run(*_):
            return torch.zeros(6, 1, 1, 4, 4) if tag == 'sam2' else torch.ones(6, 4, 4)
        if tag == 'dino':
            def boxes():
                if state.wait:
                    assert gate.wait(5), 'track evidence did not start beside dino'
                order.append('dino')
                return [[[0., 0., 1., 1.]]]*6, [[]]*6
            run.boxes = boxes
        return run

    def semantic(dtype, stack, resident):
        state.modes.append((torch.is_inference_mode_enabled(), getattr(local, 'dtype', None) == torch.bfloat16,
                            set(stack) >= {'rtdetr', 'ssd', 'sam2'}))
        order.append('tracks')
        gate.set()
        if state.fail:
            raise ValueError('tracker')
        return lambda: torch.zeros(1, 5, 6)

    monkeypatch.setattr(w, 'build', build)
    monkeypatch.setattr(w, 'semantic', semantic)
    monkeypatch.setattr(w, 'measure', lambda tag, fn: fn())
    monkeypatch.setattr(w, 'log', lambda **k: None)
    stream = SimpleNamespace(wait_stream=lambda s: None, synchronize=lambda: order.append('sync'))
    monkeypatch.setattr(torch.cuda, 'Stream', lambda: stream)
    monkeypatch.setattr(torch.cuda, 'current_stream', lambda: stream)
    import contextlib

    @contextlib.contextmanager
    def autocast(device, dtype, cache_enabled):
        local.dtype = dtype
        yield
        local.dtype = None
    monkeypatch.setattr(torch, 'autocast', autocast)
    monkeypatch.setattr(torch.cuda, 'stream', lambda s: contextlib.nullcontext())
    monkeypatch.setattr(future_world, 'Response',
                        lambda: SimpleNamespace(prepare=lambda *a: lambda: torch.zeros(18, 8)))
    import surround
    monkeypatch.setattr(surround, 'align', lambda *a: dict(scale=1.))
    monkeypatch.setattr(surround, 'fuse', lambda *a: (np.zeros((400, 400), int), np.zeros((400, 400), int), {}))
    im = np.zeros((8, 8, 4), np.uint8)
    np.savez(tmp_path/'scene_occluded_ped_0.npz', frame=7, radar=np.zeros(4, np.float32),
             **{f'arr_{i}': im for i in range(6)})
    pools = {k: np.ones((6, 8, 3)).tolist() for k in ('flow', 'dit', 'geo')}
    (tmp_path/'forecast.json').write_text(json.dumps(dict(frame=7, pools=pools, tracks=[], speed=1.)))
    state.resident = {}
    state.run = lambda: w.perception(state.resident, tmp_path, dict(frame=7))
    return state


def test_tracks_start_before_dino_ends_once_models_are_resident(worker):
    worker.run()
    assert worker.order.index('tracks') > worker.order.index('build sam2')     # cold start stays sequential
    worker.order.clear()
    worker.gate.clear()
    worker.wait = True
    worker.run()
    assert worker.order.index('tracks') < worker.order.index('dino')
    assert worker.modes == [(True, True, True)]*2
    assert worker.order.index('sync') > worker.order.index('tracks')


def test_a_track_failure_still_fails_the_keyframe(worker):
    worker.run()
    worker.fail = True
    with pytest.raises(ValueError, match='tracker'):
        worker.run()


def test_resident_detectors_skip_inputs_nobody_reads():
    from PIL import Image
    import astra_bench

    class Model(torch.nn.Module):
        def forward(self, *a, **k):
            raise AssertionError('not evaluated')

    def proc(*a, **k):
        raise AssertionError('unused preprocessing')
    ims = [Image.new('RGB', (960, 540))]*6
    for tag in ('rtdetr', 'ssd'):
        out = astra_bench.build(tag, ims, torch.bfloat16, resident={tag: (Model(), proc)})
        assert callable(out.detect)
