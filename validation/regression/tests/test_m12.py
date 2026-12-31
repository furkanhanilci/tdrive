"""Synthetic unittest cases for tests/test_m12.py. Run with PYTHONPATH=src."""
import math
import unittest
from types import SimpleNamespace

from taudrive.policy.residual import Bounds, Candidate, Latent, Pose, Profile, refine


def candidate(speeds=(2.0, 2.0, 2.0, 2.0, 2.0)):
    metadata = SimpleNamespace(run_id='fixture-12', split='test',
                               source_version='synthetic-v1',
                               tolerances=(('atol', 1e-9), ('rtol', 1e-9)))
    selection = SimpleNamespace(index=0, key='straight', context=(0.25, -0.5),
                                logp=math.log(0.75), metadata=metadata)
    path = []
    x = 0.0
    for i, v in enumerate(speeds):
        if i:
            x += (speeds[i-1]+v)/2.0
        path.append(Pose(float(i), x, 0.0, v, 0.0))
    return Candidate(selection, tuple(path), (1.0, 0.5))


def fixed(values):
    return Latent(lambda context, embedding: (tuple(values), (0.0,)*8),
                  lambda: 0.0)


class ResidualTests(unittest.TestCase):
    def test_zero_preserves_raw_path_and_joint_density(self):
        selected = candidate()
        delivered = []
        calls = []

        def head(context, embedding):
            calls.append((context, embedding))
            return (0.0,)*8, (0.0,)*8

        result = refine(selected, Latent(head, lambda: 0.0),
                        Bounds(2.0, 0.5, send=delivered.append))
        self.assertEqual(calls, [(selected.selection.context, selected.embedding)])
        self.assertEqual(result.raw_path, selected.path)
        self.assertEqual(result.refined_path, selected.path)
        self.assertEqual(result.action, (0.0,)*8)
        self.assertAlmostEqual(result.log_jacobian, 0.0)
        self.assertAlmostEqual(result.logp, math.log(0.75)-4*math.log(2*math.pi))
        self.assertIs(result.metadata, selected.selection.metadata)
        self.assertEqual(delivered, [result])
        self.assertEqual(result.destination, 'M13')
        self.assertTrue(result.feasible)
        self.assertGreater(len(result.samples), len(selected.path))

    def test_saturated_draw_has_finite_log_probability(self):
        noise = (1000.0, -1000.0, -1000.0, 1000.0)*2
        draws = iter(noise)
        latent = Latent(lambda context, embedding: ((0.0,)*8, (0.0,)*8),
                        lambda: next(draws))
        result = refine(candidate(), latent, Bounds(1.5, 0.4))
        self.assertEqual(result.raw_sample, noise)
        self.assertTrue(math.isfinite(result.logp))
        self.assertTrue(math.isfinite(result.log_jacobian))
        self.assertEqual(result.action, (1.5, -0.4, -1.5, 0.4)*2)
        profile = Profile(result.action, 0.0, 4.0)
        self.assertEqual(profile.evaluate(0.0), (0.0, 0.0, 0.0, 0.0))
        for i in range(4001):
            dv, lateral, _, _ = profile.evaluate(i/1000.0)
            self.assertLessEqual(abs(dv), 1.5)
            self.assertLessEqual(abs(lateral), 0.4)

    def test_interior_speed_violation_reaches_m13(self):
        # On [0,1], speed = 2+t-smoothstep(t). Both endpoints are 2.
        # The interior maximum occurs at (1-sqrt(1/3))/2.
        selected = candidate((2.0, 3.0, 3.0, 3.0, 3.0))
        delivered = []
        result = refine(selected, fixed((-1000.0, 0.0)*4),
                        Bounds(1.0, 0.5, subdivisions=2, max_speed=2.09,
                               send=delivered.append))
        self.assertTrue(all(p.speed <= 2.09 for p in result.refined_path))
        violations = [s for s in result.samples if 'SPEED' in s.violations]
        self.assertTrue(violations)
        self.assertAlmostEqual(violations[0].pose.t, (1-math.sqrt(1/3))/2)
        self.assertFalse(result.feasible)
        self.assertIs(delivered[0], result)

    def test_speed_integration_and_local_normal(self):
        selected = candidate()
        raw = (math.atanh(-0.5), math.atanh(0.5))*4
        result = refine(selected, fixed(raw), Bounds(1.0, 0.4))
        last = result.refined_path[-1]
        self.assertAlmostEqual(last.x, 8.0-0.5*3.5)
        self.assertAlmostEqual(last.y, 0.2)
        self.assertAlmostEqual(last.speed, 1.5)
        self.assertAlmostEqual(result.samples[-1].arc_length, last.x)
        self.assertEqual(result.raw_path[-1].x, 8.0)
        self.assertEqual(result.raw_path[-1].y, 0.0)
        self.assertTrue(any(abs(s.pose.heading) > 0.01 for s in result.samples))
        self.assertTrue(any(abs(s.pose.acceleration) > 0.01 for s in result.samples))
        self.assertTrue(any(abs(s.pose.curvature) > 0.01 for s in result.samples))

    def test_invalid_inputs_are_rejected(self):
        with self.assertRaises(ValueError):
            Bounds(0.0, 0.2)
        with self.assertRaises(ValueError):
            refine(candidate(), fixed((0.0,)*7), Bounds(1.0, 0.2))
        with self.assertRaises(ValueError):
            refine(candidate(), fixed((float('nan'),)*8), Bounds(1.0, 0.2))
        missing = candidate()
        missing.selection.index = None
        with self.assertRaises(ValueError):
            refine(missing, fixed((0.0,)*8), Bounds(1.0, 0.2))


if __name__ == '__main__':
    unittest.main()
