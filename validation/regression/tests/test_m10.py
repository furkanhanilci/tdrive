"""Synthetic unittest cases for src/taudrive/planning/features.py.
Run with src on PYTHONPATH. No native solver or hardware is exercised.
"""
import unittest
from dataclasses import replace
from types import SimpleNamespace

from taudrive.planning.features import (
    CONTROL, UNITS, Constraints, Mode, Scene, SolverResult,
    paired_evaluation, score, without_control,
)


TIMES = (0.1, 0.2, 0.3, 0.4)
DECISION = 1_000_000_000


def candidate(index, poses=None, valid=True):
    if poses is None:
        poses = tuple((t*10, 0.0, 0.0) for t in TIMES)
    return SimpleNamespace(producer='synthetic', sample_id=str(index), index=index,
                           seed=index, run_id='run', split='test', source_version='planner-v1',
                           tolerances=(1e-6, 1e-6, 1e-9), poses=poses,
                           time_mask=(valid,)*len(TIMES), valid=valid)


def pool(*candidates):
    return SimpleNamespace(candidates=candidates, times_s=TIMES,
                           frame='ego_forward_left', t_decision=1.0)


def scene(*modes):
    return Scene(DECISION, modes, 'run', 'test', 'tracks-v1')


def config(**changes):
    base = Constraints(route=((0.0, 0.0), (100.0, 0.0)),
                       scales={name: (0.0, 1.0) for name in UNITS},
                       ego_length=1.0, ego_width=1.0,
                       scale_version='synthetic-train-v1')
    return replace(base, **changes)


class FeatureTests(unittest.TestCase):
    def test_aligned_modes_collision_and_clearance(self):
        crossing = Mode('actor', 'cross',
                        ((DECISION, 2.0, 4.0, 0.0),
                         (DECISION+400_000_000, 2.0, -4.0, 0.0)),
                        1.0, 1.0, 0.25)
        distant = Mode('actor', 'far',
                       ((DECISION, 2.0, 5.0, 0.0),
                        (DECISION+400_000_000, 2.0, 5.0, 0.0)),
                       1.0, 1.0, 0.5)
        calls = []
        def adapter(raw):
            calls.append(raw)
            return scene(crossing, distant)
        features = score(pool(candidate(0)), 'synthetic-input', config(evidence_adapter=adapter))
        self.assertEqual(calls, ['synthetic-input'])
        row = features.rows[0]
        self.assertEqual(features.feasible_mask, (False,))
        self.assertEqual(features.ranking, ())
        self.assertIn('collision', row.violations)
        self.assertEqual(row.modes[0].first_intersection_s, 0.2)
        self.assertEqual(row.modes[0].minimum_clearance, 0.0)
        self.assertAlmostEqual(row.modes[1].minimum_clearance, 4.0)
        self.assertIsNone(row.modes[1].first_intersection_s)
        self.assertEqual(row.values['uncertainty'], 0.5)
        self.assertEqual(row.values['progress'], 4.0)
        self.assertEqual(row.values['tracking'], 0.0)
        self.assertIsNotNone(row.cost)
        self.assertEqual(features.units['jerk'], 'm/s^3')
        self.assertEqual(row.provenance[2], 'planner-v1')
        self.assertEqual(features.evidence_provenance[2], 'tracks-v1')

    def test_unsupported_motion_and_invalid_candidate_fail_closed(self):
        mode = Mode(1, 0, ((DECISION, 20.0, 0.0, 0.0),
                           (DECISION+400_000_000, 20.0, 0.0, 0.0)),
                    1.0, 1.0, 0.1, remaining_ns=200_000_000)
        features = score(pool(candidate(0), candidate(1, valid=False)), scene(mode), config())
        self.assertEqual(features.feasible_mask, (False, False))
        self.assertIn('unsupported_motion', features.rows[0].violations)
        self.assertIn('clearance', features.rows[0].invalid)
        self.assertFalse(features.rows[0].modes[0].supported)
        self.assertIsNone(features.rows[0].cost)
        self.assertIn('invalid_candidate', features.rows[1].violations)
        self.assertEqual(set(features.rows[1].invalid), set(UNITS))
        self.assertEqual(without_control(features).feasible_mask, features.feasible_mask)

    def test_paired_ablation_reuses_solver_results_and_preserves_mask(self):
        fast = candidate(0, tuple((11*t, 0.0, 0.04*i) for i, t in enumerate(TIMES, 1)))
        straight = candidate(1)
        candidates = pool(fast, straight, candidate(2, valid=False))
        cfg = config(weights={'progress': -1.0, 'lateral_acceleration': 1.0},
                     max_lateral_acceleration=10.0)
        full = score(candidates, scene(), cfg)
        reduced = without_control(full)
        self.assertEqual(full.ranking, (1, 0))
        self.assertEqual(reduced.ranking, (0, 1))
        self.assertEqual(full.feasible_mask, reduced.feasible_mask)
        self.assertTrue(CONTROL.isdisjoint(reduced.rows[0].terms))
        self.assertIs(full.rows[0].values, reduced.rows[0].values)
        self.assertEqual(score(candidates, scene(), replace(cfg, use_control=False)).ranking,
                         reduced.ranking)
        calls = []
        def solver(c):
            calls.append(c.index)
            if c.index == 0:
                return SolverResult(False, -3.4, 0.8, 200)
            return SolverResult(True, -4.0, 0.1, 100)
        report = paired_evaluation(candidates, full, solver)
        self.assertEqual(calls, [0, 1])
        self.assertEqual(report['unique_compute_ns'], 300)
        self.assertEqual(set(report['budgets']), {1, 3, 6})
        top = report['budgets'][1]
        self.assertEqual(top['control'].compute_ns, 100)
        self.assertEqual(top['ablated'].compute_ns, 200)
        self.assertEqual(top['delta']['rejection_rate'], 1.0)
        self.assertAlmostEqual(top['delta']['mean_tracking_deviation_m'], 0.7)
        self.assertAlmostEqual(top['delta']['mean_absolute_cost_error'], 1.0)
        self.assertEqual(report['budgets'][6]['control'].indices, (1, 0))
        self.assertEqual(report['budgets'][3]['ablated'].compute_ns, 300)

    def test_solver_failure_is_distinct_from_missing_measurement(self):
        candidates = pool(candidate(0))
        features = score(candidates, scene(), config())
        report = paired_evaluation(candidates, features,
                                   lambda c: SolverResult(False, None, None, 25, solved=False))
        result = report['budgets'][1]['control']
        self.assertEqual(result.solve_failure_rate, 1.0)
        self.assertEqual(result.rejection_rate, 1.0)
        self.assertIsNone(result.mean_absolute_cost_error)
        self.assertIsNone(result.mean_tracking_deviation_m)
        self.assertEqual(result.cost_error_count, 0)

    def test_physical_rejection_survives_ablation_and_scales_are_checked(self):
        turning = candidate(0, tuple((10*t, 0.0, 0.1*i) for i, t in enumerate(TIMES, 1)))
        features = score(pool(turning), scene(), config(max_curvature=0.05))
        self.assertIn('curvature', features.rows[0].violations)
        self.assertEqual(without_control(features).ranking, ())
        with self.assertRaises(ValueError):
            score(pool(turning), scene(), config(scale_split='test'))
        scales = {name: (0.0, 1.0) for name in UNITS}
        scales['progress'] = (0.0, 0.0)
        with self.assertRaises(ValueError):
            score(pool(turning), scene(), config(scales=scales))
        with self.assertRaises(ValueError):
            score(pool(turning), replace(scene(), decision_ns=DECISION+100), config())


if __name__ == '__main__':
    unittest.main()
