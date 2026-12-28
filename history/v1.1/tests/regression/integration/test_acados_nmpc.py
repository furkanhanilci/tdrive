"""Real CasADi + acados dynamic bicycle NMPC verification for M14 (05_Kontrol_Runtime.md §1)."""
from __future__ import annotations

import importlib.util
from math import cos, sin
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.control import nmpc as m14
from taudrive.control import supervisor as m13
from workers.solver import AcadosNMPCBackend, casadi_nmpc_backend


NS = 1_000_000_000


def _make_ref(path_id: str, samples: list[tuple[int, float, float, float]]) -> m13.AcceptedReference:
    return m13.AcceptedReference(
        accepted=True,
        reference_id=f"ref_{path_id}",
        path=m13.Path(path_id=path_id, samples=tuple(samples)),
        source="original",
        attempts=(),
        provenance=("test", "val", "v1"),
    )


class TestRealNMPCBackends(unittest.TestCase):
    def _limits(self, t0_ns: int = 0) -> m14.Limits:
        return m14.Limits(
            decision_ns=t0_ns,
            deadline_ns=t0_ns + 500_000_000,
            run_id="test_nmpc",
            split="validation",
            source_version="v1",
            episode="ep_nmpc",
            tracking_radius=1.0,
            max_slack=2.0,
        )

    def _straight_ref(self, speed: float = 6.0) -> m13.AcceptedReference:
        samples = [(i * 100_000_000, speed * i * 0.1, 0.0, 0.0) for i in range(15)]
        return _make_ref("straight", samples)

    def _curve_ref(self, speed: float = 5.0, radius: float = 25.0) -> m13.AcceptedReference:
        samples = []
        for i in range(15):
            t = i * 0.1
            theta = (speed * t) / radius
            samples.append((i * 100_000_000, radius * sin(theta), radius * (1.0 - cos(theta)), theta))
        return _make_ref("curve", samples)

    def test_casadi_tracks_straight_and_curve_better_or_equal_shooting(self) -> None:
        for ref, state in (
            (self._straight_ref(6.0), m14.State(x=0.0, y=0.15, yaw=0.0, vx=5.5)),
            (self._curve_ref(5.0, 25.0), m14.State(x=0.0, y=0.0, yaw=0.0, vx=5.0)),
        ):
            ctrl_shoot = m14.Controller(backend=m14.shooting_backend, clock=lambda: 10)
            ctrl_casadi = m14.Controller(backend=casadi_nmpc_backend, clock=lambda: 10)
            r_shoot = ctrl_shoot.solve(ref, state, self._limits(), None)
            r_casadi = ctrl_casadi.solve(ref, state, self._limits(), None)
            self.assertTrue(r_casadi.eligible, r_casadi.reason)
            self.assertEqual(r_casadi.status, 0)
            self.assertLessEqual(r_casadi.cost, r_shoot.cost + 1e-3)

    @unittest.skipUnless(importlib.util.find_spec("acados_template") is not None, "acados_template not installed")
    def test_acados_ocp_solves_straight_and_curve(self) -> None:
        backend = AcadosNMPCBackend(code_export_dir="/tmp/taudrive_test_acados_ocp")
        ctrl = m14.Controller(backend=backend, clock=lambda: 10)
        for ref, state in (
            (self._straight_ref(6.0), m14.State(x=0.0, y=0.1, yaw=0.0, vx=5.8)),
            (self._curve_ref(5.0, 25.0), m14.State(x=0.0, y=0.0, yaw=0.0, vx=5.0)),
        ):
            res = ctrl.solve(ref, state, self._limits(), None)
            self.assertTrue(res.eligible, f"acados failed: {res.status} {res.reason}")
            self.assertEqual(res.status, 0)
            self.assertLess(res.cost, 5.0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
