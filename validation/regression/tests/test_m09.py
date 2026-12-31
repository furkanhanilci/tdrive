"""Synthetic unittest fixtures for M09. Run with src on PYTHONPATH."""
import math
import unittest
from types import SimpleNamespace as NS

from taudrive.planning.canonical import TIMES, TimedNative, canonicalize


def stationary(t):
    return (0.0, 0.0, 0.0)


def circle(t):
    angle = 1.1 * t
    return (3 * math.sin(angle), 3 * (1 - math.cos(angle)),
            math.atan2(math.sin(angle), math.cos(angle)))


def diffusion(times=None, rows=None):
    times = tuple(i / 2 for i in range(1, 9)) if times is None else times
    if rows is None:
        rows = (tuple(circle(t) for t in times),)
    return NS(sample_id='synthetic', pred_traj=rows, times_s=times,
              frame='ego_forward_left', config=NS(run_id='run-b', split='test',
              source_version='b1', atol=1e-8, rtol=1e-6))


def flow():
    times = tuple(i / 10 for i in range(1, 51))
    poses = tuple((x, -y, -yaw) for x, y, yaw in map(circle, times))
    cfg = NS(run_id='run-a', split='test', source_version='a1',
             axes=('forward', 'right'), heading_convention='cw',
             position_tolerance=1e-8, heading_tolerance=1e-8,
             time_tolerance=1e-9)
    return NS(frame_id='synthetic', t0=0, settings=cfg, seeds=(17,),
              duplicate_pairs=(), trajectories=(NS(seed=17, poses=poses,
                                                   times_s=times),))


class CanonicalTests(unittest.TestCase):
    def test_circle_common_knots_and_unwrapped_heading(self):
        a, b = flow(), diffusion()
        pool = canonicalize((a, b), 0, stationary)
        self.assertEqual(pool.times_s, TIMES)
        self.assertEqual((pool.k, pool.actual_k), (2, 2))
        self.assertEqual(pool.candidate_mask, (True, True))
        self.assertEqual(len(pool.tensor[0]), 40)
        self.assertEqual(len(pool.candidates[0].raw_poses), 50)
        self.assertEqual(pool.candidates[0].seed, 17)
        self.assertIs(pool.candidates[1].native, b)
        self.assertEqual(pool.candidates[1].source_version, 'b1')
        for j, t in enumerate(b.times_s):
            i = 5 * (j + 1) - 1
            for left, right in zip(pool.tensor[0][i], pool.tensor[1][i]):
                self.assertAlmostEqual(left, right, places=10)
            self.assertEqual(pool.tensor[1][i][:2], b.pred_traj[0][j][:2])
            self.assertAlmostEqual(pool.tensor[1][i][2], 1.1 * t)
        for row in pool.tensor:
            self.assertGreater(row[-1][2], math.pi)
            self.assertTrue(all(a[2] < b[2] for a, b in zip(row, row[1:])))
        self.assertAlmostEqual(pool.tensor[1][0][0], b.pred_traj[0][0][0] / 5)

    def test_short_candidate_has_no_extrapolation(self):
        b = diffusion(tuple(i / 2 for i in range(1, 8)))
        pool = canonicalize(b, 0, stationary)
        self.assertEqual(pool.time_mask[0], (True,) * 35 + (False,) * 5)
        self.assertEqual(pool.remaining_s, (3.5,))
        self.assertEqual(pool.candidate_mask, (False,))
        self.assertEqual(pool.actual_k, 0)
        for pose in pool.tensor[0][-5:]:
            self.assertTrue(all(math.isnan(v) for v in pose))

    def test_missing_duplicate_and_late(self):
        row = diffusion().pred_traj[0]
        batch = diffusion(rows=(row, row, None))
        late = TimedNative(diffusion(), source_time=0, available_at=0.2)
        pool = canonicalize((TimedNative(batch, seeds=(2, 3, 4)), late), 0, stationary)
        self.assertEqual(pool.candidate_mask, (True, False, False, False))
        self.assertEqual(pool.duplicate_mask, (False, True, False, False))
        self.assertEqual(pool.missing_mask, (False, False, True, False))
        self.assertEqual(pool.late_mask, (False, False, False, True))
        self.assertEqual((pool.k, pool.actual_k), (4, 1))
        self.assertFalse(any(pool.time_mask[2]))
        self.assertFalse(any(pool.time_mask[3]))
        self.assertEqual(pool.candidates[1].seed, 3)

    def test_decision_frame_and_remaining_support(self):
        times = tuple(i / 2 for i in range(1, 9))
        batch = diffusion(times, (tuple((t, 0, 0) for t in times),))
        def ego(t):
            return (0, 0, 0) if t == 0 else (0.5, 0, math.pi / 2)
        pool = canonicalize(TimedNative(batch, source_time=0), 0.5, ego)
        x, y, yaw = pool.tensor[0][0]
        self.assertAlmostEqual(x, 0.0)
        self.assertAlmostEqual(y, -0.1)
        self.assertAlmostEqual(yaw, -math.pi / 2)
        self.assertEqual(pool.remaining_s, (3.5,))
        self.assertEqual(sum(pool.time_mask[0]), 35)
        self.assertEqual(pool.actual_k, 0)

    def test_invalid_data_rejected(self):
        for times in ((0.5, 0.5), (1.0, 0.5), (0.0, 1.0),
                      (0.5, math.nan), (0.5, math.inf)):
            with self.subTest(times=times), self.assertRaises(ValueError):
                canonicalize(diffusion(times, (((1, 0, 0), (2, 0, 0)),)), 0, stationary)
        with self.assertRaises(ValueError):
            canonicalize(diffusion((0.5,), (((math.nan, 0, 0),),)), 0, stationary)
        with self.assertRaises(ValueError):
            canonicalize(diffusion((0.5, 1.0), (((1, 0, 0),),)), 0, stationary)


if __name__ == '__main__':
    unittest.main()
