"""Fault injection into the real asynchronous loop, follower and M15 endpoint."""
import io
import json
from collections import deque
from pathlib import Path
from types import SimpleNamespace

import numpy as np
import pytest

from test_safety_continuity import lane_image, rig, straight_plan          # noqa: F401


class Worker:
    """Process double. Lines written to stdin reach `handle`, as in the JSON-line protocol."""
    def __init__(self, handle):
        self.code, self.handle, self.stdin = None, handle, self

    def poll(self):
        return self.code

    @property
    def returncode(self):
        return self.code

    def write(self, text):
        if text.strip():
            if self.code is not None:
                raise BrokenPipeError
            self.handle(Path(json.loads(text)))

    def flush(self):
        pass


@pytest.fixture
def episode(rig, tmp_path, monkeypatch):                                     # noqa: F811
    import async_pipeline
    from generation import publish
    from trajectory_tracker import Follow
    ego, world, writer = rig(6.)
    follower = Follow()
    jobs, done = [], set()
    state = SimpleNamespace(latency=lambda k: 20, x=0., ego=ego, jobs=jobs, idle=0)

    def deliver():
        for job in jobs:
            folder, frame, n, v = job
            if n not in done and (state.idle > 50 or world.frame-frame >= state.latency(n)) and planner.code is None:
                done.add(n)
                np.save(folder/'bev.npy', np.zeros((2, 8, 8)))
                publish(folder/'forecast.json', dict(frame=frame, tracks=[]))
                publish(folder/'decision.json', straight_plan(frame, 7.))
                publish(folder/'cpu.done', dict(frame=frame))

    def plan(folder):
        frame = json.loads((folder/'input.json').read_bytes())['frame']
        jobs.append((folder, frame, len(jobs), ego.v))
        if len(jobs) == 1:
            first, state.latency = state.latency, lambda k: 0
            deliver()
            state.latency = first

    def track(folder):
        publish(folder/'follow.json', follower.decide(folder))

    planner, follow = Worker(plan), Worker(track)
    state.planner, state.follow = planner, follow

    def poll():
        # Wall time keeps passing for the worker when the runner waits without ticking.
        state.idle += 1
        deliver()
        return planner.code
    planner.poll = poll

    def observe(frame):
        state.x += ego.v*.05
        state.idle = 0
        snap = dict(frame=frame, arr_0=lane_image(), radar=np.empty(0, np.float32), a=ego.a, vy=0., r=0., gear=1,
                    hist=np.tile([state.x, 0., 0., ego.v, 0., ego.a, 0.], (16, 1)))
        meta = dict(frame=frame, capture_ns=1, previous_steer=0.,
                    navigation=dict(frame=frame, forward_m=40., right_m=0., maneuver='straight'))
        deliver()
        return snap, meta, dict(ok=True)

    def run(ticks):
        out = tmp_path/'out'
        (out/'defense_videos').mkdir(parents=True)
        root = tmp_path/'shm'
        root.mkdir()
        snap, meta, health = observe(world.frame)
        log = io.StringIO()
        log.fileno = lambda: 0
        monkeypatch.setattr(async_pipeline.os, 'fsync', lambda fd: None)
        state.log = log
        state.out = out
        async_pipeline.run(root, SimpleNamespace(out=out, ticks=ticks, case='bench'), dict(target_kmh=50),
                           dict(cpu=planner, follow=follow), writer, deque([snap]*31, maxlen=31), meta, health,
                           observe, [], SimpleNamespace(write=lambda im: None), log, 0, 'lock',
                           lambda fn, *a: fn(*a))
    state.run = run
    state.rows = lambda: [json.loads(x) for x in state.log.getvalue().splitlines()]
    return state


def test_late_plan_is_dropped_and_driving_continues(episode):
    episode.latency = lambda n: 30 if n == 1 else 15
    episode.run(80)
    rows = episode.rows()
    assert len(rows) == 80 and all(r['interface'] == 'Ackermann' for r in rows)
    used = {r['decision']['plan_frame'] for r in rows}
    assert episode.jobs[1][1] not in used and episode.jobs[2][1] in used
    summary = json.loads((episode.out/'prefix.json').read_bytes())
    assert [d['age_ticks'] for d in summary['stale_drops']] == [30]


def test_persistently_late_plans_end_in_a_standstill_not_a_crash(episode):
    episode.latency = lambda n: 30
    episode.run(120)
    rows = episode.rows()
    assert all(r['decision'].get('age_ms', 0) < 2400 or r['interface'] != 'Ackermann' for r in rows)
    assert rows[-1]['interface'] == 'MRC' and episode.ego.v < .1
    assert json.loads((episode.out/'prefix.json').read_bytes())['mrc_ticks'] > 0


def test_dead_planner_stops_the_vehicle_and_fails_the_episode(episode):
    def latency(n):
        if n == 2:
            episode.planner.code = 1
        return 15
    episode.latency = latency
    with pytest.raises(RuntimeError, match='cpu'):
        episode.run(400)
    assert episode.ego.v < .1 and episode.rows()[-1]['interface'] == 'MRC'


def test_dead_follower_brakes_to_rest_and_fails_the_episode(episode):
    alive = episode.follow.handle

    def handle(folder):
        if len(episode.log.getvalue().splitlines()) == 12:
            episode.follow.code = 1
        else:
            alive(folder)
    episode.follow.handle = handle
    with pytest.raises(RuntimeError, match='follow'):
        episode.run(60)
    assert episode.ego.v < .1
    halt = json.loads((episode.out/'halt.json').read_bytes())
    assert halt['log'] and all(r['readback'][2] == .95 for r in halt['log'])
