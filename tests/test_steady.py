"""The rule based arm decides in every tick. A stand-in for its two processes answers at once."""
import io
import json
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from steady import drive


class Worker:
    def __init__(self, name, seen):
        self.name, self.seen, self.stdin = name, seen, self

    def write(self, text):
        for line in text.split('\n'):
            if line:
                folder = Path(json.loads(line))
                meta = json.loads((folder/'input.json').read_text())
                assert len(list(folder.glob('scene_occluded_ped_*.npz'))) == 4
                self.seen.append((self.name, meta['frame'], meta['arm'], meta['target_kmh']))
                if self.name == 'cpu':
                    (folder/'decision.json').write_text(json.dumps(dict(frame=meta['frame'], gate_start=1, emergency=False, reference='rb2-x')))
                (folder/(self.name+'.done')).write_text(json.dumps(dict(frame=meta['frame'])))

    def flush(self):
        pass

    def poll(self):
        return None


def go(tmp_path, monkeypatch, ticks, hit=None):
    monkeypatch.setenv('ASTRA_ARM', 'rb2')
    seen, contacts, log = [], [], io.StringIO()
    snap = lambda k: dict(frame=k, arr_0=np.zeros((54, 96, 4), np.uint8), hist=np.array([[k*.5, 0, 0, 10., 0, 0, 0]]), a=0., gear=1)

    def observe(k):
        if k == hit:
            contacts.append([k, 'vehicle'])
        return snap(k), dict(frame=k, navigation={}), {}
    writer = SimpleNamespace(send=lambda n, d, frame: dict(interface='Ackermann', next_frame=frame+1, sent_for=d['frame']), halt=lambda why: [])
    args = SimpleNamespace(out=tmp_path, case='r', ticks=ticks)
    clips = [snap(k) for k in range(-20, 11)]
    for c in clips[:-1]:
        c['frame'] = 0
    drive(tmp_path, args, dict(target_kmh=40), dict(vision=Worker('vision', seen), cpu=Worker('cpu', seen)), writer, clips,
          dict(frame=10, navigation={}), {}, observe, contacts, SimpleNamespace(write=lambda im: None), log, 0, 'lock')
    return seen, log


def test_one_decision_per_tick_for_the_picture_of_that_tick(tmp_path, monkeypatch):
    seen, log = go(tmp_path, monkeypatch, 5)
    rows = [json.loads(x) for x in log.getvalue().splitlines()]
    assert [r['decision']['frame'] for r in rows] == [10, 11, 12, 13, 14] == [r['sent_for'] for r in rows]
    assert [s for s in seen if s[0] == 'cpu'] == [('cpu', k, 'rb2', 40) for k in range(10, 15)]
    assert rows[0]['interface'] == 'Ackermann' and rows[0]['speed'] == 10.
    assert json.loads((tmp_path/'prefix.json').read_text())['ticks'] == 5


def test_a_contact_ends_it_and_is_logged(tmp_path, monkeypatch):
    with pytest.raises(RuntimeError, match='collision'):
        go(tmp_path, monkeypatch, 5, hit=12)


def test_the_runner_picks_the_loop_by_arm(monkeypatch):
    from steady import loop_of
    from async_pipeline import drive as pipeline
    monkeypatch.setenv('ASTRA_PIPELINE', '1')
    assert loop_of('thesis_flow') is pipeline
    import os
    assert os.environ['ASTRA_PIPELINE'] == '1'
    assert loop_of('rb2') is drive and 'ASTRA_PIPELINE' not in os.environ
