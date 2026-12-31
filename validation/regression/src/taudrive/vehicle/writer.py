# src/taudrive/vehicle/writer.py
"""M15 single-owner vehicle command writer. Synthetic reference implementation."""
from contextlib import contextmanager
from contextvars import ContextVar
from dataclasses import dataclass, replace
from math import isfinite
from threading import Lock
from typing import Callable, Optional

from taudrive.runtime.guardian import Authorization, Cycle, Guardian


@dataclass(frozen=True)
class Calibration:
    max_steering: float
    max_acceleration: float
    max_braking: float
    steering_sign: int = -1
    atol: float = 1e-8
    rtol: float = 1e-6

    def __post_init__(self):
        scales = (self.max_steering, self.max_acceleration, self.max_braking)
        if not all(_finite(x) and x > 0 for x in scales):
            raise ValueError('positive finite calibration scales required')
        if type(self.steering_sign) is not int or self.steering_sign not in (-1, 1):
            raise ValueError('invalid steering sign')
        if not all(_finite(x) and x >= 0 for x in (self.atol, self.rtol)):
            raise ValueError('invalid tolerances')


@dataclass(frozen=True)
class MotionCommand:
    steering: float         # rad, positive left
    acceleration: float     # m/s^2
    steering_rate: float    # rad/s
    jerk: float             # m/s^3
    interval_ns: int        # first application interval


@dataclass(frozen=True)
class VehicleControl:
    throttle: float
    steer: float
    brake: float

    def as_tuple(self):
        return self.throttle, self.steer, self.brake


@dataclass(frozen=True)
class AppliedCommand:
    run_id: str
    episode_id: str
    split: str
    source_version: str
    cycle: Optional[int]
    generation: Optional[int]
    token: Optional[str]
    source: Optional[str]
    time_ns: Optional[int]
    requested: object
    mapped: Optional[tuple]
    sent: Optional[tuple]
    observed: Optional[tuple]
    deviation: Optional[tuple]
    within_tolerance: Optional[bool]
    calibration: Calibration
    accepted: bool
    reason: str
    control: object = None
    observed_ns: Optional[int] = None


def _finite(value):
    if type(value) not in (int, float):
        return False
    try:
        return isfinite(value)
    except OverflowError:
        return False


def _valid_control(values):
    if type(values) is not tuple or len(values) != 3:
        return False
    if not all(_finite(v) and -1 <= v <= 1 for v in values):
        return False
    throttle, _, brake = values
    return throttle >= 0 and brake >= 0 and not (throttle > 0 and brake > 0)


def map_command(command, calibration):
    """Map physical targets or an already normalized M22 tuple to vehicle fields."""
    if type(command) is tuple:
        if not _valid_control(command):
            raise ValueError('invalid normalized command')
        return VehicleControl(*map(float, command))
    if type(command) is not MotionCommand:
        raise ValueError('unsupported command')
    values = (command.steering, command.acceleration, command.steering_rate, command.jerk)
    if not all(map(_finite, values)):
        raise ValueError('invalid physical command')
    if type(command.interval_ns) is not int or command.interval_ns <= 0:
        raise ValueError('invalid interval')
    dt = command.interval_ns / 1_000_000_000
    angle = command.steering + command.steering_rate * dt
    acceleration = command.acceleration + command.jerk * dt
    if not all(map(_finite, (angle, acceleration))):
        raise ValueError('nonfinite integrated target')
    steer = calibration.steering_sign * max(-1.0, min(1.0, angle / calibration.max_steering))
    throttle = min(1.0, max(0.0, acceleration / calibration.max_acceleration))
    brake = min(1.0, max(0.0, -acceleration / calibration.max_braking))
    return VehicleControl(throttle, steer, brake)


def mapping_curves(calibration, samples=21):
    """Return (physical input, normalized output) samples for M17 export."""
    if type(samples) is not int or samples < 2:
        raise ValueError('at least two samples required')
    steering, longitudinal = [], []
    for i in range(samples):
        fraction = i / (samples - 1)
        angle = (2 * fraction - 1) * calibration.max_steering
        accel = (fraction * calibration.max_acceleration
                 - (1 - fraction) * calibration.max_braking)
        control = map_command(MotionCommand(angle, accel, 0.0, 0.0, 1), calibration)
        steering.append((angle, control.steer))
        longitudinal.append((accel, control.throttle, control.brake))
    return {'steering': tuple(steering), 'longitudinal': tuple(longitudinal)}


def guardian_decision(guardian, number):
    """Read the supplied M22 decision store via its public lookup without creating a new decision."""
    if hasattr(guardian, 'get_decision'):
        return guardian.get_decision(number)
    with guardian._lock:
        return guardian._decisions.get(number)


class Writer:
    """Use one instance per vehicle episode and share it across all callers.

    In direct mode apply_control owns delivery. In return mode the agent receives
    the control exactly once and is solely responsible for delivery.
    """
    def __init__(self, *, guardian: Guardian, calibration: Calibration,
                 clock_ns: Callable, current_cycle: Callable, split: str,
                 source_version: str, apply_control: Optional[Callable] = None,
                 control_factory: Callable = VehicleControl, mode='direct',
                 decision_lookup: Callable = guardian_decision):
        if not isinstance(guardian, Guardian) or type(calibration) is not Calibration:
            raise ValueError('guardian and calibration required')
        if not all(type(v) is str and v.strip() for v in (split, source_version)):
            raise ValueError('missing provenance')
        if not all(map(callable, (clock_ns, current_cycle, control_factory, decision_lookup))):
            raise ValueError('invalid dependency')
        if mode not in ('direct', 'return'):
            raise ValueError('invalid delivery mode')
        if mode == 'direct' and not callable(apply_control):
            raise ValueError('direct mode requires apply_control')
        if mode == 'return' and apply_control is not None:
            raise ValueError('return mode forbids apply_control')
        self._guardian = guardian
        self._run_id = guardian.run_id
        self._episode_id = guardian.episode_id
        self._calibration = calibration
        self._clock = clock_ns
        self._current = current_cycle
        self._lookup = decision_lookup
        self._split = split
        self._version = source_version
        self._apply = apply_control
        self._factory = control_factory
        self._mode = mode
        self._lock = Lock()
        self._used_cycles = set()
        self._used_tokens = set()
        self._last_time = -1
        self._last_cycle = -1
        self._records = []
        self._submitted = {}

    @property
    def records(self):
        with self._lock:
            return tuple(self._records)

    @property
    def curves(self):
        return dict(run_id=self._run_id, episode_id=self._episode_id,
                    split=self._split, source_version=self._version,
                    calibration=self._calibration,
                    curves=mapping_curves(self._calibration))

    def _check(self, auth, cycle, now):
        if type(now) is not int or now < 0 or now < self._last_time:
            return 'invalid_clock'
        self._last_time = now
        if type(cycle) is not Cycle or cycle.guardian is not self._guardian:
            return 'wrong_episode'
        if (self._guardian.run_id, self._guardian.episode_id) != (self._run_id, self._episode_id):
            return 'wrong_episode'
        identifiers = (cycle.number, cycle.generation, cycle.opened_ns,
                       cycle.deadline_ns, cycle.expires_ns)
        if any(type(x) is not int or x < 0 for x in identifiers):
            return 'invalid_cycle'
        if not cycle.opened_ns <= cycle.deadline_ns < cycle.expires_ns:
            return 'invalid_cycle'
        if cycle.number in self._used_cycles:
            return 'duplicate_cycle'
        if cycle.number < self._last_cycle:
            return 'stale_cycle'
        active = self._current()
        if type(active) is not Cycle or active.guardian is not self._guardian or active != cycle:
            return 'inactive_cycle'
        if type(auth) is not Authorization or type(auth.token) is not str or not auth.token:
            return 'unauthorized'
        if auth.token in self._used_tokens:
            return 'duplicate_token'
        if any(type(x) is not int or x < 0 for x in
               (auth.cycle, auth.generation, auth.issued_ns, auth.expires_ns)):
            return 'invalid_authorization'
        if auth.cycle != cycle.number or auth.generation != cycle.generation:
            return 'wrong_identity'
        if auth.source not in ('primary', 'alternative'):
            return 'unauthorized'
        expected = cycle.reference if auth.source == 'primary' else cycle.alternative_reference
        if type(expected) is not str or not expected.strip() or auth.reference != expected:
            return 'wrong_reference'
        if auth.expires_ns != cycle.expires_ns or auth.issued_ns < cycle.opened_ns:
            return 'wrong_window'
        if auth.source == 'primary' and auth.issued_ns > cycle.deadline_ns:
            return 'late_decision'
        if now < auth.issued_ns:
            return 'not_yet_valid'
        if now >= auth.expires_ns:
            return 'expired'
        if not _valid_control(auth.command):
            return 'invalid_authorized_command'
        decision = self._lookup(self._guardian, cycle.number)
        if type(decision) is not Authorization or decision != auth:
            return 'unknown_authorization'
        return None

    def write_once(self, auth, command, cycle):
        mapped = None
        now = None
        requested = command if type(command) in (MotionCommand, tuple) else None
        with self._lock:
            def record(reason, accepted=False, sent=None, control=None):
                event = AppliedCommand(
                    self._run_id, self._episode_id, self._split, self._version,
                    cycle.number if type(cycle) is Cycle else None,
                    cycle.generation if type(cycle) is Cycle else None,
                    auth.token if type(auth) is Authorization else None,
                    auth.source if type(auth) is Authorization else None,
                    now, requested, mapped, sent, None, None, None,
                    self._calibration, accepted, reason, control)
                self._records.append(event)
                return event

            try:
                now = self._clock()
                error = self._check(auth, cycle, now)
            except Exception:
                return record('authorization_check_failed')
            if error:
                return record(error)
            try:
                mapped = map_command(command, self._calibration).as_tuple()
            except (ValueError, TypeError, OverflowError):
                return record('invalid_command')
            # M22 approves the exact normalized payload. Observation tolerances
            # never enlarge the authority granted by the decision.
            if mapped != auth.command:
                return record('command_mismatch')
            try:
                control = self._factory(throttle=mapped[0], steer=mapped[1], brake=mapped[2])
                actual = (control.throttle, control.steer, control.brake)
                if not _valid_control(actual) or actual != mapped:
                    return record('factory_payload_mismatch')
            except Exception:
                return record('control_construction_failed')
            try:
                now = self._clock()
                error = self._check(auth, cycle, now)
            except Exception:
                return record('authorization_check_failed')
            if error:
                return record(error)
            # Reserve before crossing the delivery boundary. An exception may
            # occur after a simulator has already received the command.
            self._used_cycles.add(cycle.number)
            self._used_tokens.add(auth.token)
            self._last_cycle = cycle.number
            index = len(self._records)
            self._submitted[cycle.number] = index
            if self._mode == 'return':
                return record('returned', True, actual, control)
            record('dispatching', False, actual)

        # No lock is held across the external simulator callback.
        try:
            self._apply(control)
        except Exception:
            reason, accepted = 'delivery_uncertain', False
        else:
            reason, accepted = 'sent', True
        with self._lock:
            event = replace(self._records[index], reason=reason, accepted=accepted)
            self._records[index] = event
            return event

    def observe(self, cycle_number, observed, observed_ns):
        """Attach the next state's normalized response to its originating cycle."""
        if type(cycle_number) is not int or not _valid_control(observed):
            raise ValueError('invalid observation')
        with self._lock:
            if cycle_number not in self._submitted:
                raise ValueError('no submitted command')
            index = self._submitted[cycle_number]
            original = self._records[index]
            if original.observed is not None:
                raise ValueError('observation already recorded')
            if type(observed_ns) is not int or observed_ns <= original.time_ns:
                raise ValueError('observation must follow dispatch')
            delta = tuple(a - b for a, b in zip(observed, original.sent))
            cal = self._calibration
            within = all(abs(d) <= cal.atol + cal.rtol * abs(sent)
                         for d, sent in zip(delta, original.sent))
            updated = replace(original, observed=observed, deviation=delta,
                              within_tolerance=within, observed_ns=observed_ns)
            self._records[index] = updated
            return updated


_bound_writer = ContextVar('taudrive_vehicle_writer', default=None)


@contextmanager
def bind_writer(writer):
    """Bind an existing episode writer without constructing another owner."""
    if not isinstance(writer, Writer):
        raise TypeError('Writer required')
    token = _bound_writer.set(writer)
    try:
        yield writer
    finally:
        _bound_writer.reset(token)


def write_once(auth, command, cycle):
    writer = _bound_writer.get()
    if writer is None:
        raise RuntimeError('no episode writer bound')
    return writer.write_once(auth, command, cycle)
