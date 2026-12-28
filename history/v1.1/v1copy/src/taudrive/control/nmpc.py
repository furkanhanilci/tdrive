"""M14 nonlinear predictive controller, SI units, Python 3.10.

The default backend is a deterministic, bounded direct-shooting search.
It is a synthetic reference implementation. No native solver or vehicle
validation is claimed. Inject calibrated Parameters and a backend for other
experiments. The result is a candidate for independent M22 supervision.
"""
from dataclasses import dataclass, fields
from math import atan2, ceil, cos, hypot, isfinite, sin, tan
from time import monotonic_ns
from typing import Callable, Optional


@dataclass(frozen=True)
class Parameters:
    # Illustrative values. Axle distances are measured from the CG in m.
    mass: float = 1500.0
    inertia: float = 2500.0
    front: float = 1.2
    rear: float = 1.6
    cf: float = 70000.0  # N/rad, entire front axle
    cr: float = 75000.0  # N/rad, entire rear axle
    blend_low: float = 1.0
    blend_high: float = 3.0
    relaxation: float = 0.12
    integration_step: float = 0.01


@dataclass(frozen=True)
class State:
    # World x/y in m, yaw in rad, body velocities in m/s, positive left.
    # Positive yaw rate is counterclockwise, positive steering turns left.
    x: float
    y: float
    yaw: float
    vx: float
    vy: float = 0.0
    yaw_rate: float = 0.0
    steering: float = 0.0
    acceleration: float = 0.0


@dataclass(frozen=True)
class Input:
    steering_rate: float = 0.0  # rad/s
    jerk: float = 0.0  # m/s^3


@dataclass(frozen=True)
class Settings:
    stages: int = 10
    step_ns: int = 100000000
    sweeps: int = 2
    position_weight: float = 5.0
    heading_weight: float = 3.0
    speed_weight: float = 2.0
    change_weight: float = 0.025
    terminal_weight: float = 5.0
    slack_weight: float = 100.0


@dataclass(frozen=True)
class Limits:
    decision_ns: int
    deadline_ns: int  # absolute time in the injected clock's domain
    run_id: str
    split: str
    source_version: str
    episode: str
    previous: Input = Input()
    max_speed: float = 35.0
    max_steering: float = 0.55
    max_steering_rate: float = 0.6
    max_acceleration: float = 4.0
    max_braking: float = 7.0
    max_jerk: float = 8.0
    max_lateral_acceleration: float = 5.0
    max_curvature: float = 0.25
    tracking_radius: float = 0.5  # only this constraint may be softened
    max_slack: float = 2.0
    atol: float = 1e-8
    rtol: float = 1e-6


@dataclass(frozen=True)
class WarmStart:
    identity: tuple
    decision_ns: int
    controls: tuple
    targets: tuple


@dataclass(frozen=True)
class Candidate:
    status: int
    controls: tuple


@dataclass(frozen=True)
class Rollout:
    states: tuple
    slack: tuple
    errors: tuple  # (absolute_ns, position_m, signed_heading_rad, speed_m_s)
    cost: float


@dataclass(frozen=True)
class Problem:
    initial: State
    targets: tuple
    limits: Limits
    settings: Settings
    parameters: Parameters
    seed: tuple
    evaluate: Callable


@dataclass(frozen=True)
class ControlResult:
    reference_id: Optional[str]
    status: int
    reason: str
    controls: tuple
    states: tuple
    slack: tuple
    errors: tuple
    started_ns: int
    finished_ns: int
    elapsed_ns: int
    warm_start: Optional[WarmStart]
    warm_used: bool
    parameters: Parameters
    settings: Settings
    limits: Limits
    provenance: tuple
    cost: Optional[float]

    @property
    def eligible(self):
        return self.status == 0 and self.reason == 'candidate' and bool(self.controls)

    @property
    def command(self):
        # M22 must still check freshness, finite values and current limits.
        return self.controls[0] if self.eligible else None


def _finite(value):
    return type(value) in (float, int) and isfinite(value)


def _numbers(obj):
    return all(_finite(getattr(obj, f.name)) for f in fields(obj))


def _angle(a):
    return atan2(sin(a), cos(a))


def _clip(x, low, high):
    return max(low, min(high, x))


def _validate(p, cfg, lim, state):
    if not isinstance(state, State) or not _numbers(state):
        raise ValueError('invalid_state')
    if not _numbers(p) or min(vars(p).values()) <= 0 or p.blend_low >= p.blend_high:
        raise ValueError('invalid_parameters')
    if not _numbers(cfg) or min(vars(cfg).values()) < 0:
        raise ValueError('invalid_settings')
    if any(type(v) is not int or v < 1 for v in (cfg.stages, cfg.step_ns, cfg.sweeps)):
        raise ValueError('invalid_settings')
    if any(type(t) is not int or t < 0 for t in (lim.decision_ns, lim.deadline_ns)):
        raise ValueError('invalid_time')
    if not all(isinstance(x, str) and x for x in (lim.run_id, lim.split, lim.source_version, lim.episode)):
        raise ValueError('missing_provenance')
    if not isinstance(lim.previous, Input) or not _numbers(lim.previous):
        raise ValueError('invalid_previous_input')
    for name, value in vars(lim).items():
        if name.startswith('max_') or name in ('tracking_radius', 'atol', 'rtol'):
            if not _finite(value) or value < 0:
                raise ValueError('invalid_limits')
    if lim.max_steering >= 1.5:
        raise ValueError('invalid_steering_limit')


def _targets(ref, now, cfg):
    if getattr(ref, 'accepted', False) is not True or not isinstance(ref.reference_id, str) or not ref.reference_id:
        raise ValueError('unaccepted_reference')
    if ref.path is None or getattr(ref, 'failure', None) is not None:
        raise ValueError('unaccepted_reference')
    rows = tuple(ref.path.samples)
    if len(rows) < 2:
        raise ValueError('short_reference')
    last = -1
    for t, x, y, yaw in rows:
        if type(t) is not int or t <= last or not all(map(_finite, (x, y, yaw))):
            raise ValueError('invalid_reference')
        last = t
    if rows[0][0] > now or rows[-1][0] < now + cfg.stages * cfg.step_ns:
        raise ValueError('unsupported_horizon')
    result = []
    j = 0
    for k in range(cfg.stages + 1):
        t = now + k * cfg.step_ns
        while j + 2 < len(rows) and rows[j + 1][0] <= t:
            j += 1
        a, x, y, yaw = rows[j]
        b, u, v, end_yaw = rows[j + 1]
        f = (t - a) / (b - a)
        speed = hypot(u - x, v - y) * 1e9 / (b - a)
        target = (t, x + f * (u - x), y + f * (v - y), _angle(yaw + f * _angle(end_yaw - yaw)), speed)
        if not all(map(_finite, target[1:])):
            raise ValueError('invalid_reference')
        result.append(target)
    return tuple(result)


def _derivative(s, u, p):
    # Body dynamics: m*(vy_dot + vx*r) = Fyf*cos(delta) + Fyr.
    # Iz*r_dot = lf*Fyf*cos(delta) - lr*Fyr. Forces in N, moments in Nm.
    v = max(0.0, s.vx)
    d = s.steering
    r = s.yaw_rate
    denom = max(v, p.blend_low)
    fyf = p.cf * (d - atan2(s.vy + p.front * r, denom))
    fyr = -p.cr * atan2(s.vy - p.rear * r, denom)
    front_y = fyf * cos(d)
    dynamic_y = (front_y + fyr) / p.mass - v * r
    dynamic_r = (p.front * front_y - p.rear * fyr) / p.inertia
    dynamic_x = s.acceleration + s.vy * r - fyf * sin(d) / p.mass
    kin_r = v * tan(d) / (p.front + p.rear)
    kin_y = p.rear * kin_r
    weight = _clip((v - p.blend_low) / (p.blend_high - p.blend_low), 0.0, 1.0)
    weight = weight * weight * (3.0 - 2.0 * weight)
    lateral = weight * s.vy + (1.0 - weight) * kin_y
    rotation = weight * r + (1.0 - weight) * kin_r
    c, sn = cos(s.yaw), sin(s.yaw)
    return (v * c - lateral * sn, v * sn + lateral * c, rotation,
            weight * dynamic_x + (1.0 - weight) * s.acceleration,
            weight * dynamic_y + (1.0 - weight) * (kin_y - s.vy) / p.relaxation,
            weight * dynamic_r + (1.0 - weight) * (kin_r - r) / p.relaxation,
            u.steering_rate, u.jerk)


def _advance(s, derivative, dt):
    values = [a + dt * b for a, b in zip(vars(s).values(), derivative)]
    if not all(map(_finite, values)):
        raise ValueError('nonfinite_prediction')
    values[2] = _angle(values[2])
    # Unilateral standstill model prevents reversing under braking.
    values[3] = max(0.0, values[3])
    return State(*values)


def _hard(s, u, p, lim):
    if not _numbers(s) or not _numbers(u):
        return False
    if not (0 <= s.vx <= lim.max_speed and abs(s.steering) <= lim.max_steering
            and -lim.max_braking <= s.acceleration <= lim.max_acceleration
            and abs(u.steering_rate) <= lim.max_steering_rate and abs(u.jerk) <= lim.max_jerk):
        return False
    if abs(tan(s.steering) / (p.front + p.rear)) > lim.max_curvature:
        return False
    derivative = _derivative(s, u, p)
    lateral_accel = derivative[4] + s.vx * derivative[2]
    return all(map(_finite, derivative)) and abs(lateral_accel) <= lim.max_lateral_acceleration


def _step(s, u, dt, p, lim):
    count = max(1, ceil(dt / p.integration_step))
    h = dt / count
    for _ in range(count):
        if not _hard(s, u, p, lim):
            return None
        mid = _advance(s, _derivative(s, u, p), h / 2)
        if not _hard(mid, u, p, lim):
            return None
        s = _advance(s, _derivative(mid, u, p), h)
    return s if _hard(s, u, p, lim) else None


def _rollout(initial, controls, targets, lim, cfg, p):
    if len(controls) != cfg.stages:
        return None
    states = [initial]
    errors, slack = [], []
    previous = lim.previous
    total = 0.0
    for k, u in enumerate(controls, 1):
        if not isinstance(u, Input) or not _numbers(u):
            return None
        s = _step(states[-1], u, cfg.step_ns / 1e9, p, lim)
        if s is None:
            return None
        t, x, y, yaw, speed = targets[k]
        distance = hypot(s.x - x, s.y - y)
        heading = _angle(s.yaw - yaw)
        velocity = s.vx - speed
        excess = max(0.0, distance - lim.tracking_radius)
        if excess > lim.max_slack:
            return None
        tracking = (cfg.position_weight * distance**2 + cfg.heading_weight * heading**2
                    + cfg.speed_weight * velocity**2)
        change = (u.steering_rate - previous.steering_rate)**2 + (u.jerk - previous.jerk)**2
        total += tracking * (cfg.terminal_weight if k == cfg.stages else 1.0)
        total += cfg.change_weight * change + cfg.slack_weight * excess**2
        if not isfinite(total):
            return None
        states.append(s)
        errors.append((t, distance, heading, velocity))
        slack.append(excess)
        previous = u
    return Rollout(tuple(states), tuple(slack), tuple(errors), total)


def shooting_backend(problem):
    """Bounded coordinate search. Status zero denotes a feasible candidate."""
    cfg, lim = problem.settings, problem.limits
    best, score = None, float('inf')
    def consider(seq):
        nonlocal best, score
        trajectory = problem.evaluate(seq)
        if trajectory is not None and trajectory.cost < score:
            best, score = seq, trajectory.cost
    zeros = (Input(),) * cfg.stages
    consider(problem.seed)
    consider(zeros)
    # Include constant-rate sequences to escape infeasible zero-input starts.
    for jerk in (-lim.max_jerk, lim.max_jerk):
        for n in range(1, cfg.stages + 1):
            consider((Input(0.0, jerk),) * n + zeros[n:])
    for sweep in range(cfg.sweeps):
        scale = 0.5 ** (sweep + 1)
        for i in range(cfg.stages):
            base = best if best is not None else zeros
            u = base[i]
            for sign in (-1, 1):
                rate = _clip(u.steering_rate + sign * scale * lim.max_steering_rate,
                             -lim.max_steering_rate, lim.max_steering_rate)
                jerk = _clip(u.jerk + sign * scale * lim.max_jerk, -lim.max_jerk, lim.max_jerk)
                for match in (Input(rate, u.jerk), Input(u.steering_rate, jerk)):
                    consider(base[:i] + (match,) + base[i + 1:])
    return Candidate(0, best) if best is not None else Candidate(1, ())


def _continuous(warm, identity, now, targets, cfg, lim):
    if not isinstance(warm, WarmStart) or warm.identity != identity:
        return False
    dt_elapsed = now - warm.decision_ns
    if dt_elapsed <= 0 or dt_elapsed > cfg.step_ns or len(warm.controls) != cfg.stages:
        return False
    if len(warm.targets) != len(targets):
        return False
    if dt_elapsed == cfg.step_ns:
        for old, new in zip(warm.targets[1:], targets[:-1]):
            if old[0] != new[0]:
                return False
            for j in (1, 2, 3):
                difference = _angle(old[j] - new[j]) if j == 3 else old[j] - new[j]
                if not _finite(difference) or abs(difference) > lim.atol + lim.rtol * abs(new[j]):
                    return False
    else:
        # Sub-step control rate (e.g., 20 Hz control with 100 ms NMPC discretization):
        # verify spatial continuity along the same reference trajectory.
        dx = targets[0][1] - warm.targets[0][1]
        dy = targets[0][2] - warm.targets[0][2]
        dyaw = _angle(targets[0][3] - warm.targets[0][3])
        max_move = lim.max_speed * (dt_elapsed / 1e9) + lim.tracking_radius + lim.atol
        if not (_finite(dx) and _finite(dy) and _finite(dyaw)):
            return False
        if hypot(dx, dy) > max_move or abs(dyaw) > 0.5:
            return False
    return all(isinstance(u, Input) and _numbers(u) for u in warm.controls)


class Controller:
    def __init__(self, *, backend=shooting_backend, clock=monotonic_ns,
                 parameters=Parameters(), settings=Settings(), notify_m22=None):
        self.backend = backend
        self.clock = clock
        self.parameters = parameters
        self.settings = settings
        self.notify_m22 = notify_m22

    def solve(self, ref, state, limits, warm_start):
        started = self.clock()
        p, cfg = self.parameters, self.settings
        rid = getattr(ref, 'reference_id', None)
        provenance = (limits.run_id, limits.split, limits.source_version,
                      limits.atol, limits.rtol, getattr(ref, 'provenance', ()))
        status, reason, controls, trajectory = -1, 'invalid_input', (), None
        used = False
        identity, targets = (), ()
        try:
            _validate(p, cfg, limits, state)
            if type(started) is not int or started < 0:
                raise ValueError('invalid_clock')
            targets = _targets(ref, limits.decision_ns, cfg)
            identity = (limits.run_id, limits.split, limits.source_version, limits.episode,
                        rid, ref.path.path_id, cfg, p)
            if not _hard(state, Input(), p, limits):
                raise ValueError('initial_constraint')
            def evaluate(seq):
                return _rollout(state, seq, targets, limits, cfg, p)
            seed = (Input(),) * cfg.stages
            if _continuous(warm_start, identity, limits.decision_ns, targets, cfg, limits):
                if limits.decision_ns - warm_start.decision_ns == cfg.step_ns:
                    shifted = tuple(warm_start.controls[1:]) + (warm_start.controls[-1],)
                else:
                    shifted = tuple(warm_start.controls)
                if evaluate(shifted) is not None:
                    seed, used = shifted, True
            if started >= limits.deadline_ns:
                status, reason = -2, 'deadline'
            else:
                problem = Problem(state, targets, limits, cfg, p, seed, evaluate)
                candidate = self.backend(problem)
                if type(candidate.status) is not int:
                    raise ValueError('invalid_status')
                status = candidate.status
                reason = 'solver_failure'
                if status == 0:
                    controls = tuple(candidate.controls)
                    trajectory = evaluate(controls)
                    if trajectory is None:
                        controls, reason = (), 'invalid_candidate'
                    else:
                        reason = 'candidate'
        except (ValueError, TypeError, AttributeError, IndexError, ArithmeticError) as exc:
            status, reason, controls, trajectory = -1, str(exc) or 'invalid_input', (), None
        except Exception:
            status, reason, controls, trajectory = -3, 'backend_exception', (), None
        finished = self.clock()
        valid_clock = type(started) is int and type(finished) is int and 0 <= started <= finished
        if not valid_clock:
            reason = 'invalid_clock'
        elif type(limits.deadline_ns) is int and finished > limits.deadline_ns:
            reason = 'deadline'
        warm = None
        if reason == 'candidate' and status == 0:
            warm = WarmStart(identity, limits.decision_ns, controls, targets)
        result = ControlResult(rid, status, reason, controls,
                               trajectory.states if trajectory else (),
                               trajectory.slack if trajectory else (),
                               trajectory.errors if trajectory else (),
                               started, finished, finished - started if valid_clock else 0,
                               warm, used, p, cfg, limits, provenance,
                               trajectory.cost if trajectory else None)
        if self.notify_m22 is not None:
            self.notify_m22(result)
        return result


def solve(ref, state, limits, warm_start):
    return Controller().solve(ref, state, limits, warm_start)
