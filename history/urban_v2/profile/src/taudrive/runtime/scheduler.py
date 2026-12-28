"""M16: bounded asynchronous scheduling with independent simulation and wall clocks.

All times are seconds. A backend supplies submit(service, callable), returning
an object implementing the concurrent.futures.Future interface. Workers are
injected callables accepting a Request. Call schedule from one coordinator
thread. Worker threads only update their own execution timestamps.

Use a fresh Scheduler per run/profile. The optional canonicalize and
append_event hooks accept the M09 and M17 interfaces respectively.
"""
from collections import Counter
from concurrent.futures import CancelledError, TimeoutError
from dataclasses import asdict, dataclass, field
from hashlib import sha256
import json
import logging
from math import isfinite
from threading import Lock
from time import monotonic
from typing import Callable, Mapping, Optional

_LOG = logging.getLogger(__name__)


def _seconds(value, name):
    if type(value) not in (int, float) or not isfinite(value) or value < 0:
        raise ValueError('invalid ' + name)
    return float(value)


@dataclass(frozen=True)
class Observation:
    sim_time: float
    payload: object = None
    plan_required: bool = False
    capture_wall: Optional[float] = None
    parents: tuple = ()


@dataclass(frozen=True)
class Service:
    name: str
    depth: int = 2
    max_age: float = 0.5
    period: float = 0.1
    deadline: float = 0.2
    conditional: bool = False

    def __post_init__(self):
        if not isinstance(self.name, str) or not self.name.strip():
            raise ValueError('invalid service name')
        if type(self.depth) is not int or self.depth < 1:
            raise ValueError('invalid queue depth')
        for key in ('max_age', 'period', 'deadline'):
            _seconds(getattr(self, key), key)


@dataclass(frozen=True)
class Profile:
    name: str
    services: tuple
    policy: str = 'periodic'
    timeout: float = 1.0
    budget: Optional[int] = None

    def __post_init__(self):
        if self.name not in ('P0', 'P1', 'P2', 'P3'):
            raise ValueError('unknown profile')
        if self.policy not in ('periodic', 'edf', 'age'):
            raise ValueError('unknown scheduling policy')
        if not self.services or len({s.name for s in self.services}) != len(self.services):
            raise ValueError('empty or duplicate services')
        _seconds(self.timeout, 'timeout')
        if self.budget is not None and (type(self.budget) is not int or self.budget < 1):
            raise ValueError('invalid dispatch budget')


PROFILES = {
    'P0': Profile('P0', (Service('source', depth=1, period=0),)),
    'P1': Profile('P1', (Service('source'),)),
    'P2': Profile('P2', (Service('compact'),)),
    'P3': Profile('P3', (Service('compact'), Service('plan', conditional=True))),
}


@dataclass(frozen=True)
class Request:
    service: str
    generation: int
    observation: Observation
    capture_wall: float
    enqueue_wall: float
    deadline_sim: float

    @property
    def capture_sim(self):
        return self.observation.sim_time


@dataclass(frozen=True)
class Result:
    service: str
    generation: Optional[int]
    value: object
    age: Optional[float]
    missing: bool
    reason: Optional[str]
    use_sim: float
    use_wall: float


@dataclass(frozen=True)
class ActiveRequests:
    requests: tuple
    results: Mapping[str, Result]
    pending: Mapping[str, int]
    wait_wall: float

    def __iter__(self):
        return iter(self.requests)

    def __len__(self):
        return len(self.requests)


@dataclass
class _Job:
    request: Request
    future: object = None
    start_wall: Optional[float] = None
    finish_wall: Optional[float] = None
    discarded: Optional[str] = None
    lock: object = field(default_factory=Lock)


@dataclass
class _State:
    generation: int = 0
    accepted: int = 0
    last_dispatch: Optional[float] = None
    latest: Optional[tuple] = None
    jobs: list = field(default_factory=list)
    reason: str = 'no_result'
    stopped: bool = False


class Scheduler:
    def __init__(self, backend, workers, *, run_id, split, source_version,
                 tolerances, clock=monotonic, canonicalize=None, pose_at=None,
                 canonical_services=(), append_event=None, config_hash=None):
        for value in (run_id, split, source_version):
            if not isinstance(value, str) or not value.strip():
                raise ValueError('invalid run metadata')
        self.metadata = {'run_id': run_id, 'split': split,
                         'source_version': source_version,
                         'tolerances': dict(tolerances)}
        for value in self.metadata['tolerances'].values():
            _seconds(value, 'tolerance')
        self.backend = backend
        self.workers = dict(workers)
        self.clock = clock
        self.canonicalize = canonicalize
        self.pose_at = pose_at
        self.canonical_services = frozenset(canonical_services)
        if self.canonical_services and (canonicalize is None or pose_at is None):
            raise ValueError('canonical services require canonicalize and pose_at')
        self.append_event = append_event
        self.config_hash = config_hash
        self.traces = []
        self.timeline = []
        self.dropped = []
        self.ages = {}
        self.counters = Counter()
        self.states = {}
        self.profile = None
        self.last_sim = None
        self._last_wall = None
        self._clock_lock = Lock()

    def _now(self):
        with self._clock_lock:
            now = _seconds(self.clock(), 'wall clock')
            if self._last_wall is not None and now < self._last_wall:
                raise ValueError('wall clock moved backwards')
            self._last_wall = now
            return now

    def _bind(self, profile):
        if isinstance(profile, str):
            profile = PROFILES[profile]
        if not isinstance(profile, Profile):
            raise TypeError('expected Profile or profile name')
        if self.profile is not None:
            if self.profile != profile:
                raise ValueError('use a separate scheduler for each profile')
            return profile
        for service in profile.services:
            if service.name not in self.workers:
                raise ValueError('missing worker ' + service.name)
        self.profile = profile
        self.states = {s.name: _State() for s in profile.services}
        self.ages = {s.name: [] for s in profile.services}
        self.metadata['profile'] = asdict(profile)
        if self.config_hash is None:
            self.config_hash = self._digest(self.metadata)
        return profile

    @staticmethod
    def _digest(data):
        raw = json.dumps(data, sort_keys=True, separators=(',', ':'), allow_nan=False)
        return sha256(raw.encode('utf-8')).hexdigest()

    def _record(self, kind, observation, job=None, **fields):
        row = {'kind': kind, 'sim_time': observation.sim_time,
               'wall_time': self._now(), **fields}
        if job is not None:
            req = job.request
            with job.lock:
                start, finish = job.start_wall, job.finish_wall
            row.update(service=req.service, generation=req.generation,
                       capture_sim=req.capture_sim, capture_wall=req.capture_wall,
                       enqueue_wall=req.enqueue_wall, start_wall=start,
                       finish_wall=finish, deadline_sim=req.deadline_sim,
                       queue_wall=None if start is None else start - req.enqueue_wall,
                       execution_wall=None if finish is None else finish - start)
        self.timeline.append(row)
        if kind == 'drop':
            self.dropped.append(row)
            self.counters[row['reason']] += 1
        if self.append_event is not None:
            event = {**self.metadata, **row,
                     'id': f"{self.metadata['run_id']}:m16:{len(self.timeline)}",
                     'kind': 'scheduler_' + kind,
                     'time_ns': round(observation.sim_time * 1000000000),
                     'config_hash': self.config_hash}
            self.traces.append(self.append_event(event, observation.parents,
                                                 self._digest(row)))

    def _execute(self, job):
        with job.lock:
            job.start_wall = self._now()
        try:
            return self.workers[job.request.service](job.request)
        finally:
            with job.lock:
                job.finish_wall = self._now()

    def _drop(self, state, job, observation, reason):
        if job.discarded is not None:
            return
        job.discarded = reason
        if job.request.generation >= state.accepted and state.latest is None:
            state.reason = reason
        self._record('drop', observation, job, reason=reason, missing=True)

    def _cancel(self, state, job, observation, reason):
        if job.discarded is not None:
            return False
        cancelled = job.future.cancel()
        if cancelled:
            self.counters['cancelled'] += 1
            state.jobs.remove(job)
        self._drop(state, job, observation, reason)
        return cancelled

    def _collect(self, service, observation):
        state = self.states[service.name]
        for job in tuple(state.jobs):
            if not job.future.done():
                continue
            state.jobs.remove(job)
            req = job.request
            if job.discarded is not None:
                self._record('discarded_finish', observation, job,
                             reason=job.discarded, missing=True)
                continue
            try:
                value = job.future.result()
            except CancelledError:
                self._drop(state, job, observation, 'cancelled')
                continue
            except Exception as exc:
                self._record('worker_error', observation, job,
                             error=type(exc).__name__)
                self._drop(state, job, observation, 'worker_failed')
                continue
            if state.stopped:
                reason = 'worker_stopped'
            elif req.generation <= state.accepted:
                reason = 'stale_generation'
            elif observation.sim_time - req.capture_sim > service.max_age:
                reason = 'expired'
            elif value is None:
                reason = 'missing_result'
            else:
                state.latest = (job, value)
                state.accepted = req.generation
                self._record('completed', observation, job,
                             deadline_missed=observation.sim_time > req.deadline_sim)
                continue
            self._drop(state, job, observation, reason)

    def stop(self, service, observation=None):
        """Invalidate a worker and cancel queued work after a stop notification."""
        state = self.states[service]
        if observation is None:
            observation = self._observation
        state.stopped = True
        state.latest = None
        state.reason = 'worker_stopped'
        for job in tuple(state.jobs):
            self._cancel(state, job, observation, 'worker_stopped')
        self._record('stopped', observation, service=service, missing=True,
                     reason='worker_stopped')

    def restart(self, service):
        state = self.states[service]
        state.stopped = False
        state.last_dispatch = None
        state.reason = 'no_result'

    def _dispatch(self, service, observation, capture_wall):
        state = self.states[service.name]
        state.generation += 1
        req = Request(service.name, state.generation, observation, capture_wall,
                      self._now(), observation.sim_time + service.deadline)
        job = _Job(req)
        if len(state.jobs) >= service.depth:
            for old in tuple(state.jobs):
                if old.discarded is None and old.future.cancel():
                    state.jobs.remove(old)
                    self.counters['cancelled'] += 1
                    self._drop(state, old, observation, 'superseded')
                    break
        if len(state.jobs) >= service.depth:
            self._drop(state, job, observation, 'queue_full')
            return None
        self._record('enqueue', observation, job)
        try:
            job.future = self.backend.submit(service.name,
                                             lambda: self._execute(job))
        except Exception as exc:
            self._record('submit_error', observation, job, error=type(exc).__name__)
            self._drop(state, job, observation, 'submit_failed')
            return None
        state.jobs.append(job)
        state.last_dispatch = observation.sim_time
        if state.latest is None:
            state.reason = 'pending'
        return job

    def _ordered(self, observation):
        now = observation.sim_time
        due = []
        for service in self.profile.services:
            state = self.states[service.name]
            if state.stopped or (service.conditional and not observation.plan_required):
                continue
            if state.last_dispatch is None or now + 1e-12 >= state.last_dispatch + service.period:
                due.append(service)

        def release(service):
            last = self.states[service.name].last_dispatch
            return now if last is None else last + service.period

        def age_key(service):
            state = self.states[service.name]
            if state.latest is None:
                return (0, state.last_dispatch if state.last_dispatch is not None else -1)
            return (1, state.latest[0].request.capture_sim)

        if self.profile.policy == 'edf':
            due.sort(key=lambda s: release(s) + s.deadline)
        elif self.profile.policy == 'age':
            due.sort(key=age_key)
        else:
            due.sort(key=release)
        return due

    def _use(self, service, observation, required_generation=None):
        state = self.states[service.name]
        latest = state.latest
        reason = state.reason
        if service.conditional and not observation.plan_required:
            if state.stopped:
                latest, reason = None, 'worker_stopped'
            elif latest is None:
                latest, reason = None, 'not_requested'
        elif state.stopped:
            latest, reason = None, 'worker_stopped'
        elif latest is not None and required_generation is not None:
            if latest[0].request.generation != required_generation:
                latest, reason = None, 'current_result_missing'
        if latest is not None:
            job, value = latest
            age = observation.sim_time - job.request.capture_sim
            if service.name in self.canonical_services:
                try:
                    value = self.canonicalize(value, observation.sim_time, self.pose_at)
                    if value is None or getattr(value, 'actual_k', 1) == 0:
                        raise ValueError('no valid candidates')
                except Exception as exc:
                    self._record('canonical_error', observation, job,
                                 error=type(exc).__name__)
                    latest, reason = None, 'invalid_result'
        wall = self._now()
        if latest is None:
            generation = required_generation if required_generation is not None else (state.generation or None)
            self._record('use', observation, service=service.name,
                         generation=generation, missing=True, reason=reason,
                         age=None, use_wall=wall, use_sim=observation.sim_time)
            return Result(service.name, generation, None, None, True, reason,
                          observation.sim_time, wall)
        self.ages[service.name].append(age)
        self._record('use', observation, job, age=age, missing=False,
                     use_wall=wall, use_sim=observation.sim_time,
                     end_to_end_wall=wall - job.request.capture_wall)
        return Result(service.name, job.request.generation, value, age, False,
                      None, observation.sim_time, wall)

    def schedule(self, observation, profile):
        profile = self._bind(profile)
        now = _seconds(observation.sim_time, 'simulation time')
        if self.last_sim is not None and now < self.last_sim:
            raise ValueError('simulation clock moved backwards')
        entered = self._now()
        capture = entered if observation.capture_wall is None else _seconds(
            observation.capture_wall, 'capture wall time')
        if capture > entered:
            raise ValueError('capture occurs in the future')
        self.last_sim = now
        self._observation = observation
        self._record('capture', observation, capture_sim=now, capture_wall=capture)
        for service in profile.services:
            state = self.states[service.name]
            self._collect(service, observation)
            if state.latest is not None:
                job = state.latest[0]
                if now - job.request.capture_sim > service.max_age:
                    state.latest = None
                    state.reason = 'expired'
                    self._drop(state, job, observation, 'expired')
            for job in tuple(state.jobs):
                if now - job.request.capture_sim > service.max_age:
                    self._cancel(state, job, observation, 'expired')
        submitted = []
        required = {}
        due = self._ordered(observation)
        for index, service in enumerate(due):
            if profile.budget is not None and index >= profile.budget:
                self._record('deferred', observation, service=service.name,
                             reason='dispatch_budget')
                continue
            job = self._dispatch(service, observation, capture)
            if profile.name == 'P0':
                required[service.name] = self.states[service.name].generation
            if job is not None:
                submitted.append(job)
        waited = 0.0
        if profile.name == 'P0':
            begin = self._now()
            for job in submitted:
                remaining = max(0.0, profile.timeout - (self._now() - begin))
                try:
                    job.future.result(timeout=remaining)
                except TimeoutError:
                    if not job.future.done():
                        self._cancel(self.states[job.request.service], job,
                                     observation, 'timeout')
                except Exception as exc:
                    # Collection records the worker failure with its identity.
                    _LOG.debug("P0 worker %s raised during wait: %s", job.request.service, exc)
            end = self._now()
            waited = end - begin
            self._record('wait', observation, wait_start_wall=begin,
                         wait_end_wall=end, wait_wall=waited)
        for service in profile.services:
            self._collect(service, observation)
        results = {s.name: self._use(s, observation, required.get(s.name))
                   for s in profile.services}
        return ActiveRequests(tuple(j.request for j in submitted), results,
                              {name: len(st.jobs) for name, st in self.states.items()},
                              waited)

    def report(self):
        """Return independent JSON-compatible run records and empirical ages."""
        data = {'metadata': self.metadata, 'timeline': self.timeline,
                'dropped': self.dropped, 'counts': dict(self.counters),
                'age_distribution': {name: sorted(values)
                                     for name, values in self.ages.items()},
                'services': {s.name: {'depth': s.depth, 'max_age': s.max_age,
                             'generation': self.states[s.name].generation,
                             'accepted_generation': self.states[s.name].accepted,
                             'pending': len(self.states[s.name].jobs),
                             'stopped': self.states[s.name].stopped}
                             for s in self.profile.services} if self.profile else {}}
        return json.loads(json.dumps(data, allow_nan=False))


def schedule(observation, queue, profile):
    """Submit eligible work, collect completed jobs and expose valid results."""
    return queue.schedule(observation, profile)
