"""Parity & coordinate/clock contract tests (03_Entegrasyon.md §2 & §4)."""
from __future__ import annotations

from math import isclose, pi
import unittest

from taudrive.contracts.clocks import ClockDomainError, SimClock, WallClock, measure_age_ns, timing_breakdown_s
from taudrive.contracts.frames import (
    CARLAPose,
    EgoPose,
    carla_to_ego_pose,
    ego_to_carla_pose,
    reexpress_plan_poses,
    unwrap_angles,
    wrap_angle,
)


class TestContractsAndParity(unittest.TestCase):
    def test_carla_ego_round_trip(self) -> None:
        for pose in (CARLAPose(10.0, -3.5, 45.0), CARLAPose(-2.0, 5.0, -135.0), CARLAPose(0.0, 0.0, 180.0)):
            ego = carla_to_ego_pose(pose)
            recovered = ego_to_carla_pose(ego)
            self.assertAlmostEqual(recovered.x, pose.x, places=9)
            self.assertAlmostEqual(recovered.y, pose.y, places=9)
            self.assertAlmostEqual(
                wrap_angle((recovered.yaw_deg - pose.yaw_deg) * pi / 180.0),
                0.0,
                places=9,
            )

    def test_reexpress_old_plan_into_new_ego(self) -> None:
        old_ego = EgoPose(0.0, 0.0, 0.0)
        new_ego = EgoPose(2.0, 0.0, 0.0)
        reexpressed = reexpress_plan_poses([(5.0, 1.0, 0.0), (10.0, 1.0, 0.0)], old_ego, new_ego)
        self.assertAlmostEqual(reexpressed[0][0], 3.0, places=9)
        self.assertAlmostEqual(reexpressed[0][1], 1.0, places=9)
        self.assertAlmostEqual(reexpressed[1][0], 8.0, places=9)

    def test_angle_unwrap_across_pi_boundary(self) -> None:
        unwrapped = unwrap_angles([3.0, -3.0, -2.8])
        self.assertGreater(unwrapped[1], unwrapped[0])
        self.assertTrue(isclose(unwrapped[1] - unwrapped[0], 2 * pi - 6.0, abs_tol=1e-9))

    def test_clock_domain_isolation(self) -> None:
        sim = SimClock(12_000_000_000)
        wall = WallClock(source=lambda: 1_000_000_000)
        with self.assertRaises(ClockDomainError):
            _ = sim.stamp() - wall.stamp()
        cap = sim.stamp()
        sim.advance_ns(50_000_000)
        self.assertEqual(measure_age_ns(sim.stamp(), cap), 50_000_000)

        t = [0]
        w = WallClock(source=lambda: t[0])
        e = w.stamp()
        t[0] = 5_000_000
        s = w.stamp()
        t[0] = 20_000_000
        f = w.stamp()
        t[0] = 25_000_000
        u = w.stamp()
        bd = timing_breakdown_s(e, s, f, u)
        self.assertAlmostEqual(bd["queue_s"], 0.005, places=9)
        self.assertAlmostEqual(bd["execution_s"], 0.015, places=9)
        self.assertAlmostEqual(bd["consumption_wait_s"], 0.005, places=9)


if __name__ == "__main__":
    unittest.main(verbosity=2)
