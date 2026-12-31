from dataclasses import dataclass
from hashlib import sha256
from math import isfinite
from threading import Lock
from typing import Optional
import json


@dataclass(frozen=True)
class ControlResult:
    generation: int
    reference: str
    command: tuple
    finish_ns: int
    validated: bool
    status: str = 'success'


@dataclass(frozen=True)
class Authorization:
    cycle: int
    generation: int
    token: Optional[str]
    source: str
    command: Optional[tuple]
    issued_ns: int
    expires_ns: int
    reason: str
    reference: Optional[str]

    def valid_at(self, now_ns):
        return self.token is not None and self.issued_ns <= now_ns < self.expires_ns


class Guardian:
    def __init__(self, run_id, episode_id):
        if not all(isinstance(x, str) and x.strip() for x in (run_id, episode_id)):
            raise ValueError('run_id and episode_id required')
        self.run_id = run_id
        self.episode_id = episode_id
        self._lock = Lock()
        self._decisions = {}
        self._last_cycle = -1
        self._last_time = -1
        self._events = []

    @property
    def events(self):
        with self._lock:
            return tuple(dict(e) for e in self._events)

    def get_decision(self, cycle: int) -> Optional[Authorization]:
        """Thread-safe public read-only lookup of a finalized cycle authorization."""
        with self._lock:
            return self._decisions.get(cycle)

    @staticmethod
    def _check(result, generation, reference, opened_ns, now_ns, deadline_ns):
        if result is None:
            return 'missing'
        if not isinstance(result, ControlResult):
            return 'invalid_result'
        if type(result.generation) is not int or result.generation != generation:
            return 'wrong_generation'
        if not isinstance(result.reference, str) or not result.reference.strip() or result.reference != reference:
            return 'wrong_reference'
        if result.status != 'success' or result.validated is not True:
            return 'unvalidated'
        if type(result.finish_ns) is not int or not opened_ns <= result.finish_ns <= now_ns:
            return 'invalid_finish_time'
        if result.finish_ns > deadline_ns:
            return 'late'
        command = result.command
        if type(command) is not tuple or len(command) != 3:
            return 'invalid_command'
        if any(type(v) not in (float, int) or not -1 <= v <= 1 or not isfinite(v) for v in command):
            return 'invalid_command'
        throttle, steer, brake = command
        if throttle < 0 or brake < 0 or (throttle > 0 and brake > 0):
            return 'invalid_command'
        return None

    def decide(self, cycle, generation, *, opened_ns, now_ns, deadline_ns, expires_ns, reference, evidence_valid, primary=None, alternative=None, alternative_reference=None):
        times = (cycle, generation, opened_ns, now_ns, deadline_ns, expires_ns)
        if any(type(v) is not int or v < 0 for v in times):
            raise ValueError('nonnegative integer identifiers and times required')
        if not opened_ns <= deadline_ns < expires_ns or now_ns < opened_ns:
            raise ValueError('invalid cycle timing')
        with self._lock:
            if cycle in self._decisions:
                self._events.append(dict(cycle=cycle, generation=generation, time_ns=now_ns, reason='already_finalized'))
                return self._decisions[cycle]
            if cycle <= self._last_cycle or now_ns < self._last_time:
                raise ValueError('stale cycle or clock regression')
            source, chosen, reason = 'none', None, 'no_valid_result'
            primary_error = self._check(primary, generation, reference, opened_ns, now_ns, deadline_ns)
            alternative_error = self._check(alternative, generation, alternative_reference, opened_ns, now_ns, expires_ns - 1)
            if now_ns >= expires_ns:
                reason = 'expired'
            elif evidence_valid is not True:
                reason = 'invalid_evidence'
            elif primary_error is None and now_ns <= deadline_ns:
                source, chosen, reason = 'primary', primary, 'accepted'
            elif alternative_error is None:
                source, chosen = 'alternative', alternative
                reason = primary_error or 'decision_deadline_elapsed'
            else:
                reason = primary_error or 'decision_deadline_elapsed'
            token = None
            if chosen is not None:
                identity = [self.run_id, self.episode_id, cycle, generation, source, chosen.reference, chosen.command, now_ns, expires_ns]
                token = sha256(json.dumps(identity, separators=(',', ':'), allow_nan=False).encode()).hexdigest()
            decision = Authorization(cycle, generation, token, source, chosen.command if chosen else None, now_ns, expires_ns, reason, chosen.reference if chosen else None)
            self._decisions[cycle] = decision
            self._last_cycle, self._last_time = cycle, now_ns
            self._events.append(dict(cycle=cycle, generation=generation, time_ns=now_ns, source=source, reason=reason, primary_error=primary_error, alternative_error=alternative_error, token=token))
            return decision


@dataclass(frozen=True)
class Cycle:
    guardian: Guardian
    number: int
    generation: int
    opened_ns: int
    deadline_ns: int
    expires_ns: int
    reference: str
    alternative_reference: Optional[str] = None


@dataclass(frozen=True)
class Evidence:
    valid: bool
    alternative: Optional[ControlResult] = None


def authorize(cycle, result, now, evidence):
    """Use one shared guardian per episode. All timestamps are monotonic nanoseconds."""
    if not isinstance(cycle, Cycle) or not isinstance(cycle.guardian, Guardian):
        raise ValueError('cycle with episode guardian required')
    valid = isinstance(evidence, Evidence) and evidence.valid is True
    return cycle.guardian.decide(
        cycle.number, cycle.generation, opened_ns=cycle.opened_ns, now_ns=now,
        deadline_ns=cycle.deadline_ns, expires_ns=cycle.expires_ns,
        reference=cycle.reference, evidence_valid=valid, primary=result,
        alternative=evidence.alternative if valid else None,
        alternative_reference=cycle.alternative_reference)
