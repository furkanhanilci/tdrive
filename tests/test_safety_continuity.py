"""Every control tick must end in an authorised command: tracking, controlled stop or BRK."""
import json
import sys
import time
from types import SimpleNamespace

import numpy as np
import pytest

FOCAL_RATIO = 1.6                                    # camera height, metres


def lane_image(marked=True):
    """Front 960x540 BGRA view of two painted lines 1.78 m either side."""
    im = np.full((540, 960, 4), 60, np.uint8)
    if marked:
        for row in range(271, 540):
            for y in (-1.78, 1.78):
                u = 480+y*(row-270)/FOCAL_RATIO
                half = max(1., .06*(row-270)/FOCAL_RATIO)
                im[row, max(0, int(u-half)):max(0, int(u+half)+1), :3] = 230
    return im


def straight_plan(frame, v, **update):
    x = v*.5*np.arange(1, 9)
    return dict(dict(frame=frame, emergency=False, reference='m11-receipt',
                     path=np.c_[x, np.zeros((8, 2))].tolist(), attempts=[dict(accepted=True)]), **update)


def tick(folder, frame, v, decision, tracks=(), marked=True, ax=0.):
    folder.mkdir()
    lane_image(marked).tofile(folder/'front.bgra')
    np.empty(0, np.float32).tofile(folder/'radar.f32')
    state = dict(hist=[0., 0., 0., v, 0., ax, 0.], frame=frame, a=ax, vy=0., r=0.)
    (folder/'input.json').write_text(json.dumps(dict(
        frame=frame, gate_ns=1, previous_steer=0., target_kmh=50, state=state,
        navigation=dict(frame=frame, forward_m=40., right_m=0., maneuver='straight'),
        plan=dict(decision=decision, origin=[0., 0., 0.], tracks=list(tracks)))))
    return folder


def lead(gap, **update):
    return dict(dict(x=gap+2.46, y=0., vx=0., vy=0., kind='vehicle'), **update)


@pytest.fixture
def follow():
    from trajectory_tracker import Follow
    return Follow()


def assert_brk(d):
    assert d['emergency'] is True and d['cmd'][0] == 0. and d['cmd'][2] == .95 and 'vcu' not in d


def assert_controlled_stop(d, reason):
    assert d['emergency'] is False and reason in d['fallback']
    assert d['cmd'][0] == 0. and 0. < d['cmd'][2] < .95 and 'vcu' not in d


def test_clear_road_tracks_the_m11_path(follow, tmp_path):
    d = follow.decide(tick(tmp_path/'a', 10, 5., straight_plan(10, 5.)))
    assert not d['emergency'] and d.get('fallback') is None and d['reference'] == 'm11-receipt'


@pytest.mark.parametrize('v', [1., 1.85, 3.03, 5., 7., 10., 13.8])
def test_every_stationary_gap_yields_a_command(tmp_path, v):
    from trajectory_tracker import Follow
    braked = []
    for i, gap in enumerate(np.arange(.1, 30., .4)):
        d = Follow().decide(tick(tmp_path/str(i), 10, v, straight_plan(10, v), [lead(gap)]))
        assert d['emergency'] or 'vcu' in d or 'fallback' in d
        braked.append(d['emergency'])
    # One closed near zone: no hole between raw braking and ordinary tracking.
    assert braked[0] and not braked[-1] and braked == sorted(braked, reverse=True)


def test_predicted_overlap_brakes_in_the_same_tick(follow, tmp_path):
    d = follow.decide(tick(tmp_path/'a', 10, 3.03, straight_plan(10, 3.03), [lead(3.)]))
    assert_brk(d)


def test_lane_loss_is_a_controlled_stop(follow, tmp_path):
    d = follow.decide(tick(tmp_path/'a', 10, 8., straight_plan(10, 8.), marked=False))
    assert_controlled_stop(d, 'lane')


def test_expired_plan_is_never_followed(follow, tmp_path):
    assert 'fallback' not in follow.decide(tick(tmp_path/'a', 57, 5., straight_plan(10, 5.)))
    d = follow.decide(tick(tmp_path/'b', 58, 5., straight_plan(10, 5.)))
    assert_controlled_stop(d, 'STALE_DROP')


def test_threat_overrides_missing_lane_and_expired_plan(follow, tmp_path):
    d = follow.decide(tick(tmp_path/'a', 90, 8., straight_plan(10, 8.), [lead(2.)], marked=False))
    assert_brk(d)


def test_unavailable_plan_stops_without_latching_raw_brake(follow, tmp_path):
    old = dict(frame=10, emergency=True, reference='BRK-10', cmd=[0., 0., .95])
    d = follow.decide(tick(tmp_path/'a', 12, 5., old))
    assert_controlled_stop(d, 'no_path')


def test_emergency_plan_keeps_braking_for_its_own_threat(follow, tmp_path):
    old = dict(frame=10, emergency=True, reference='BRK-10', cmd=[0., 0., .95])
    ped = lead(3., kind='pedestrian')
    assert_brk(follow.decide(tick(tmp_path/'a', 12, 6., old, [ped])))


def test_brake_does_not_chatter_while_threat_remains_ahead(follow, tmp_path):
    # 6 m/s needs 5.42 m. Slowing to 5 m/s alone lowers that to 4.17 m.
    assert_brk(follow.decide(tick(tmp_path/'a', 10, 6., straight_plan(10, 6.), [lead(5.3)])))
    assert_brk(follow.decide(tick(tmp_path/'b', 11, 5., straight_plan(11, 5.), [lead(4.9)])))
    d = follow.decide(tick(tmp_path/'c', 12, 5., straight_plan(12, 5.)))
    assert not d['emergency']


def test_wrong_generation_is_still_an_error(follow, tmp_path):
    follow.decide(tick(tmp_path/'a', 10, 5., straight_plan(10, 5.)))
    with pytest.raises(ValueError, match='generation'):
        follow.decide(tick(tmp_path/'b', 12, 5., straight_plan(10, 5.)))


# --- M15 endpoint against CARLA 0.9.15's own Ackermann controller equations ---------

class Vehicle:
    """Longitudinal double. Controller state follows AckermannController.cpp and its Reset."""
    id = 7

    def __init__(self, v):
        self.v, self.a, self.active, self.applied = v, 0., False, []
        self.sent, self.congested = [], False
        self.pedal = self.steer = 0.
        self.reset()
        self.speed, self.active = v, True             # already driving under Ackermann

    def reset(self):
        self.speed = self.accel = self.want = self.target_pedal = self.last_in = 0.

    # Commands are asynchronous RPCs. Only a synchronous call proves the server has them.
    def arrive(self):
        while self.sent:
            self.sent.pop(0)()

    def apply_ackermann_controller_settings(self, s):
        self.sent.append(lambda: setattr(self, 'gains', s))

    def get_ackermann_controller_settings(self):
        self.arrive()
        return self.gains

    def apply_control(self, c):
        self.sent.append(lambda: self.on_raw(c))

    def apply_ackermann_control(self, c):
        self.sent.append(lambda: self.on_ackermann(c))

    def on_raw(self, c):
        if self.active:
            self.reset()
        self.active = False
        self.raw = c
        self.applied.append('raw')

    def on_ackermann(self, c):
        self.active = True
        self.q = c
        self.applied.append('vcu')

    def get_control(self):
        return SimpleNamespace(throttle=max(0., self.pedal), brake=max(0., -self.pedal), steer=self.steer, reverse=False)

    def get_velocity(self):
        return SimpleNamespace(x=self.v, y=0., z=0.)

    def step(self):
        if self.active:
            g, last = self.gains, self.speed
            self.speed = self.v
            self.accel = (4*self.accel+(self.speed-last)/.05)/5
            if self.v < .1 and self.q.speed < .1:
                self.pedal = -1.
            else:
                bound = abs(self.q.acceleration)
                self.want = min(bound, max(-bound, self.want+g.speed_kp*(self.q.speed-self.speed)))
                delta = g.accel_kp*(self.want-self.accel)-g.accel_kd*(self.accel-self.last_in)/.05
                self.last_in = self.accel
                self.target_pedal = min(1., max(-1., self.target_pedal+delta))
                self.pedal = self.target_pedal
            self.steer = self.q.steer/1.22
        else:
            self.pedal, self.steer = self.raw.throttle-self.raw.brake, self.raw.steer
        # First-order brake/drive response. 0.95 brake settles near the recorded -7.3 m/s².
        wanted = 7.7*self.pedal if self.pedal < 0 else 3.5*self.pedal
        self.a += .35*(wanted-self.a)
        self.v = max(0., self.v+.05*self.a)


class World:
    def __init__(self, ego):
        self.ego, self.frame = ego, 100

    def get_snapshot(self):
        return SimpleNamespace(frame=self.frame)

    def get_actor(self, _):
        return self.ego

    def tick(self):
        if not self.ego.congested:
            self.ego.arrive()
        self.ego.step()
        self.frame += 1
        return self.frame


@pytest.fixture
def rig(monkeypatch):
    monkeypatch.setitem(sys.modules, 'carla', SimpleNamespace(
        AckermannControllerSettings=SimpleNamespace, VehicleControl=SimpleNamespace,
        VehicleAckermannControl=SimpleNamespace))
    from m15_bridge import Endpoint

    def build(v):
        ego = Vehicle(v)
        world = World(ego)
        return ego, world, Endpoint(ego, world, 'bench')
    return build


def send(end, world, n, **d):
    return end.send(n, dict(dict(frame=world.frame, gate_start=time.monotonic_ns(), emergency=False,
                                 reference='t'+str(n)), **d), world.frame)


BRK = dict(emergency=True, cmd=[0., 0., .95])


def cruise(v):
    from vcu import request
    return dict(vcu=request(v, 1., 0.))


@pytest.mark.parametrize('v', [2., 4., 6.7, 10., 13.8])
def test_brake_release_never_exceeds_the_emergency_command(rig, v):
    ego, world, end = rig(v)
    n = 0
    for _ in range(4):
        assert send(end, world, n, **BRK)['readback'][2] == .95
        n += 1
    brakes = []
    for _ in range(20):
        brakes.append(send(end, world, n, **cruise(v))['readback'][2])
        n += 1
    assert max(brakes) <= .95
    assert all(b <= a+1e-9 for a, b in zip(brakes, brakes[1:]))      # monotone release
    assert brakes[0] > .3 and brakes[-1] < .05                        # neither dropped nor dragged


def test_normal_gains_return_after_release_and_brk_interrupts_it(rig):
    ego, world, end = rig(8.)
    n = 0
    for d in [BRK]*3+[cruise(8.)]*3+[BRK]:
        r = send(end, world, n, **d)
        n += 1
    assert r['interface'] == 'BRK' and r['readback'][2] == .95
    for _ in range(40):
        r = send(end, world, n, **cruise(8.))
        n += 1
    assert r['gains'] == [.15, 0., 0., .012, 0., .003] and ego.gains.accel_kd == .003


def test_controlled_stop_is_authorised_separately_and_cannot_accelerate(rig):
    ego, world, end = rig(6.)
    r = send(end, world, 0, cmd=[0., .1, .45], fallback='lane_missing')
    assert r['interface'] == 'MRC' and r['writer']['source'] == 'alternative'
    for bad in (dict(cmd=[.2, 0., 0.]), dict(cmd=[0., 0., 0.]), dict(cmd=[0., 0., .95]), cruise(6.)):
        with pytest.raises(ValueError, match='MRC'):
            send(end, world, 1, fallback='lane_missing', **bad)


def test_controlled_stop_ramps_from_the_current_pedal_and_rests(rig):
    ego, world, end = rig(8.)
    brakes = [send(end, world, n, cmd=[0., 0., .45], fallback='no_path')['readback'][2] for n in range(80)]
    assert brakes[0] <= .1+1e-9 and max(np.diff(brakes)) <= .1+1e-9 and max(brakes) == .45
    assert ego.v == 0.


def test_halt_brings_a_moving_vehicle_to_rest(rig):
    ego, world, end = rig(9.)
    send(end, world, 0, **cruise(9.))
    log = end.halt('follower lost')
    assert ego.v < .1 and set(ego.applied[1:]) == {'raw'}
    assert all(r['readback'][2] == .95 for r in log) and log[0]['reason'] == 'follower lost'


def test_commands_act_in_their_own_tick_when_sensor_traffic_delays_the_rpc(rig):
    # Measured live with the full sensor rig: 32 of 320 raw commands missed their tick.
    ego, world, end = rig(8.)
    ego.congested = True
    send(end, world, 0, **cruise(8.))
    assert ego.applied == ['vcu'] and ego.q.speed == 8.
    assert send(end, world, 1, **BRK)['readback'][2] == .95
    assert send(end, world, 2, cmd=[0., 0., .45], fallback='no_path')['readback'][2] == pytest.approx(.85)
    send(end, world, 3, **cruise(8.))
    assert ego.gains.accel_kp == 0. and ego.applied[-1] == 'vcu'    # release gains arrive with it


def test_slowing_request_discards_the_accumulated_drive_demand(rig):
    # CARLA bounds its stored demand symmetrically, so -2.5 used to permit +2.5.
    from vcu import request
    ego, world, end = rig(13.)
    for n in range(12):
        send(end, world, n, vcu=request(13.8, 3.5, 0.))
    assert ego.want > .5
    ego.v = 14.2
    send(end, world, 12, vcu=request(13.8, -2.5, 0.))
    assert ego.want <= 1e-3
    send(end, world, 13, vcu=request(13.8, -2.5, 0.))
    assert ego.want < 0. and ego.q.acceleration == 2.5


@pytest.mark.parametrize('v', [12.5, 13.8, 14.5])
def test_tracking_profile_respects_the_nominal_speed(v):
    from longitudinal import Longitudinal
    t = .5*np.arange(1, 9)
    path = np.c_[v*t+t*t, np.zeros((8, 2))]                # M11 path faster than 50 km/h
    free, capped = Longitudinal(), Longitudinal()
    free.track(path, v, 0., 1e4, 0.)
    capped.track(path, v, 0., 1e4, 0., limit=50/3.6)
    end = v+.05*sum(capped.prev)
    assert end < v+.05*sum(free.prev) and end <= max(v, 50/3.6)+.05
    slow = np.c_[5*t, np.zeros((8, 2))]
    a, b = Longitudinal(), Longitudinal()
    a.track(slow, 5., 0., 1e4, 0.)
    b.track(slow, 5., 0., 1e4, 0., limit=50/3.6)
    assert np.array_equal(a.prev, b.prev)                  # slower M11 paths are untouched


def test_follower_does_not_accelerate_past_the_target(follow, tmp_path):
    v = 13.8
    t = .5*np.arange(1, 9)
    fast = straight_plan(10, v, path=np.c_[v*t+t*t, np.zeros((8, 2))].tolist())
    d = follow.decide(tick(tmp_path/'a', 10, v, fast))
    assert d['vcu']['speed'] <= 50/3.6 and abs(d['vcu']['acceleration']) < .5
