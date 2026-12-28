"""Independent simulation and wall clock domains (05_Kontrol_Runtime.md §3).

Subtracting simulation time from monotonic wall time is explicitly forbidden.
"""
from __future__ import annotations

from dataclasses import dataclass
from time import monotonic_ns


class ClockDomainError(ValueError):
    """Raised when timestamps from incompatible clock domains are mixed."""


@dataclass(frozen=True)
class Timestamp:
    domain: str
    ns: int

    def __sub__(self, other: "Timestamp") -> int:
        if not isinstance(other, Timestamp) or self.domain != other.domain:
            raise ClockDomainError(
                f"cannot subtract timestamps across domains: {self.domain!r} vs {getattr(other, 'domain', None)!r}"
            )
        return self.ns - other.ns


class SimClock:
    """Monotonic integer-nanosecond simulation clock."""

    def __init__(self, initial_ns: int = 0) -> None:
        if type(initial_ns) is not int or initial_ns < 0:
            raise ValueError("initial_ns must be nonnegative int")
        self._now_ns = initial_ns

    @property
    def now_ns(self) -> int:
        return self._now_ns

    @property
    def now_s(self) -> float:
        return self._now_ns / 1_000_000_000

    def stamp(self) -> Timestamp:
        return Timestamp("sim", self._now_ns)

    def advance_ns(self, delta_ns: int) -> int:
        if type(delta_ns) is not int or delta_ns < 0:
            raise ValueError("simulation clock cannot move backwards")
        self._now_ns += delta_ns
        return self._now_ns

    def set_ns(self, target_ns: int) -> int:
        if type(target_ns) is not int or target_ns < self._now_ns:
            raise ValueError("simulation clock cannot move backwards")
        self._now_ns = target_ns
        return self._now_ns


class WallClock:
    """Monotonic wall clock in nanoseconds (injectable for deterministic tests)."""

    def __init__(self, source=monotonic_ns) -> None:
        self._source = source
        self._origin = int(source())
        self._last = 0

    def now_ns(self) -> int:
        val = int(self._source()) - self._origin
        if val < self._last:
            raise ValueError("wall clock regression")
        self._last = val
        return val

    def now_s(self) -> float:
        return self.now_ns() / 1_000_000_000

    def stamp(self) -> Timestamp:
        return Timestamp("wall", self.now_ns())


def measure_age_ns(use_stamp: Timestamp, capture_stamp: Timestamp) -> int:
    """Return measurement age in the same clock domain (use - capture)."""
    age = use_stamp - capture_stamp
    if age < 0:
        raise ValueError("capture timestamp lies in the future relative to use time")
    return age


def timing_breakdown_s(
    enqueue_wall: Timestamp,
    start_wall: Timestamp,
    finish_wall: Timestamp,
    use_wall: Timestamp,
) -> dict[str, float]:
    """Compute M16 queue, execution, and consumption wait durations in wall seconds."""
    if not all(t.domain == "wall" for t in (enqueue_wall, start_wall, finish_wall, use_wall)):
        raise ClockDomainError("timing breakdown requires wall-clock timestamps")
    queue_ns = start_wall - enqueue_wall
    exec_ns = finish_wall - start_wall
    wait_ns = use_wall - finish_wall
    if min(queue_ns, exec_ns, wait_ns) < 0:
        raise ValueError("non-monotonic wall timing sequence")
    return {
        "queue_s": queue_ns / 1e9,
        "execution_s": exec_ns / 1e9,
        "consumption_wait_s": wait_ns / 1e9,
        "total_s": (use_wall - enqueue_wall) / 1e9,
    }
