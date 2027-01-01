"""Staged events of the main routes, in route coordinates: station along the route, metres to its right, speed.

Every arm meets the same script. It reacts only to the station and speed of the ego, never to its plans.
"""
CAR, VAN, PERSON, BIKE, CONE = 'car', 'van', 'person', 'bike', 'cone'
NEAR = 45.                                       # m before the event at which it starts to move


class Actor:
    def __init__(self, body, s, y=0., v=0.):
        self.body, self.s, self.y, self.v, self.live, self.t = body, float(s), float(y), float(v), True, 0.


def _keep(e, a, ego, v, dt):
    pass


def _toward(a, speed, rate, dt):
    a.v = min(speed, a.v+rate*dt) if a.v < speed else max(speed, a.v-rate*dt)


def _leave(e, a, ego, v, dt):
    """Drives on and is taken away once it is out of reach."""
    _toward(a, e.limit, 2.5, dt)
    if a.s-ego > 60.:
        a.live = False


def _wait_then_leave(seconds):
    """Stands until the ego has been slow close behind it for a while."""
    def act(e, a, ego, v, dt):
        if a.t >= seconds:
            return _leave(e, a, ego, v, dt)
        a.t += dt if a.s-ego < 30. and v < 3. else 0.
    return act


def _brake(hard, moving):
    def act(e, a, ego, v, dt):
        if e.clock > 7.+hard:
            return _leave(e, a, ego, v, dt)
        _toward(a, 0. if e.clock > 3. else moving*e.limit, hard if e.clock > 3. else 2., dt)
    return act


def _slow_lead(e, a, ego, v, dt):
    if e.clock > 12.:
        return _leave(e, a, ego, v, dt)
    _toward(a, .55*e.limit, 2., dt)


def _slide_in(e, a, ego, v, dt):
    """From the next lane to the middle of this one in 2.5 s, then slower than allowed, then away."""
    if e.clock > 9.:
        return _leave(e, a, ego, v, dt)
    a.y = max(0., abs(a.y)-3.5/2.5*dt)*(1 if a.y > 0 else -1)
    _toward(a, .6*e.limit, 2., dt)


def _cross(speed):
    def act(e, a, ego, v, dt):
        a.v = 0.
        a.y -= speed*dt
        if a.y < -7.:
            a.live = False
    return act


def _ride(e, a, ego, v, dt):
    a.v = 4.
    if e.clock > 15.:
        a.y = min(3.2, a.y+.6*dt)


# body, metres after the event point, metres to the right, speed share, behaviour
STAGED = dict(
    queue=[(CAR, 0, 0, 0, _wait_then_leave(3.)), (CAR, 7, 0, 0, _wait_then_leave(3.)), (VAN, 15, 0, 0, _wait_then_leave(3.))],
    wait_queue=[(CAR, 0, 0, 0, _wait_then_leave(5.)), (CAR, 7, 0, 0, _wait_then_leave(5.))],
    lead_resume=[(CAR, 0, 0, 0, _wait_then_leave(2.))],
    breakdown=[(CAR, 0, 0, 0, _wait_then_leave(8.))],
    lead_brake=[(CAR, -15, 0, .6, _brake(5., .6))], secondary_brake=[(CAR, -15, 0, .6, _brake(7., .6)), (CAR, -6, 0, .6, _brake(5., .6))],
    low_grip=[(CAR, -15, 0, .6, _brake(4., .6))], follow=[(CAR, -15, 0, .5, _slow_lead)],
    cut_in=[(CAR, -28, 3.5, .8, _slide_in)], merge=[(CAR, -25, 3.5, .7, _slide_in)],
    far_ped=[(PERSON, 0, 4.5, 0, _cross(1.5))], cyclist=[(BIKE, -12, 1., .3, _ride)],
    pass_park=[(CAR, 0, 2.7, 0, _keep)], narrow=[(CAR, 0, 2.7, 0, _keep), (VAN, 9, 2.9, 0, _keep)],
    obstacle_pair=[(CAR, 0, 2.7, 0, _keep), (CAR, 25, 2.7, 0, _keep)],
    works=[(CONE, 3*i, 2.3, 0, _keep) for i in range(6)])
# Needs no actor, or is not staged here. The report names the second group.
NATURAL = dict(curve='road', clear='road', glare_signal='road lights', adjacent_green='road lights', junction_gap='road lights',
               rain_exit='weather', dropout='camera', worker_lag='not staged', partial_write='not staged',
               late_intent='not staged', ambulance='not staged')


class Event:
    def __init__(self, kind, at, limit):
        self.kind, self.at, self.limit = kind, float(at), limit
        self.actors, self.acts, self.started, self.clock = [], [], False, 0.

    def step(self, ego, speed, dt=.05):
        if self.kind in NATURAL:
            self.started = self.started or ego > self.at-NEAR
            return
        if not self.started and ego > self.at-NEAR:
            self.started = True
            for body, ahead, y, share, act in STAGED[self.kind]:
                self.actors.append(Actor(body, self.at+ahead, y, share*self.limit))
                self.acts.append(act)
        if not self.started:
            return
        self.clock += dt
        for a, act in zip(self.actors, self.acts):
            if a.live:
                act(self, a, ego, speed, dt)
                a.s += a.v*dt
                if ego-a.s > 40.:
                    a.live = False
