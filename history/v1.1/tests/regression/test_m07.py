"""Synthetic M07 contract tests. Run with src on PYTHONPATH.

No official example or native model is exercised. These tests are supplied
without execution. The adapter contract assumes explicit per-sample seeds,
source timestamps and raw three-component poses.
"""
import unittest
from dataclasses import replace
from random import Random
from types import SimpleNamespace
from unittest.mock import Mock

from taudrive.planners.flow import (
    FlowScene, PlannerPool, Settings, compare_modes, compare_reference,
    compare_sampling, generate_flow, total_compute,
)


TIMES = tuple(i / 10 for i in range(1, 51))


class SyntheticPlanner:
    def __init__(self, weights):
        self.weights = weights
        self.calls = []

    def run(self, **kwargs):
        self.calls.append(kwargs)
        paths = []
        for seed in kwargs['seeds']:
            noise = Random(seed).uniform(-0.5, 0.5)
            paths.append([(2 * t, noise * t, 3.5 + noise * t)
                          for t in TIMES])
        return {'trajectories': paths, 'times_s': TIMES,
                'seeds': kwargs['seeds'],
                'reasoning': 'synthetic plan' if self.weights == 'planner-rl' else None,
                'compute_id': f'{self.weights}-{len(self.calls)}',
                'compute_cost': 2.0}


class FlowTests(unittest.TestCase):
    def setUp(self):
        self.loaded = []

        def load(weights, version):
            model = SyntheticPlanner(weights)
            self.loaded.append((weights, version, model))
            return model

        scene = SimpleNamespace(frame_id='synthetic-frame', t0=100,
                                view_a={'front': (((1, 2, 3),),)},
                                ego_xy=(10, 20), history=((100, (10, 20)),))
        settings = Settings('run-01', 'synthetic', ('forward', 'left'),
                            'raw radians counterclockwise')
        self.input = FlowScene(scene, ((0, 0), (10, 0)), PlannerPool(load),
                               settings, m03_task='synthetic perception',
                               sampling={'steps': 8})

    def test_repeat_diversity_horizon_and_batch_equivalence(self):
        batch, singles, deviations = compare_sampling(self.input, 3, 41)
        repeat = generate_flow(self.input, 3, 41)
        different = generate_flow(self.input, 1, 44)
        self.assertEqual(batch.seeds, (41, 42, 43))
        self.assertEqual(batch.trajectories, repeat.trajectories)
        self.assertEqual(len({p.poses for p in batch.trajectories}), 3)
        self.assertNotEqual(batch.trajectories[0].poses,
                            different.trajectories[0].poses)
        self.assertEqual(batch.duplicate_pairs, ())
        self.assertTrue(all(d.within_tolerance for d in deviations))
        for path, single in zip(batch.trajectories, singles):
            self.assertEqual(path, single.trajectories[0])
            self.assertEqual(len(path.poses), 50)
            self.assertEqual(path.times_s, TIMES)
            self.assertEqual(path.times_s[-1], 5.0)
        self.assertEqual(len(self.loaded), 1)
        call = self.loaded[0][2].calls[0]
        self.assertEqual(call['mode'], 'REASONING_PLANNING')
        self.assertEqual(call['num_samples'], 3)
        self.assertEqual(call['seeds'], batch.seeds)
        self.assertEqual(call['route'], self.input.route)
        self.assertEqual(call['ego_xy'], (10, 20))
        self.assertEqual(call['view_a'], self.input.scene.view_a)
        self.assertEqual(batch.sampling, {'steps': 8})
        self.assertTrue(batch.shared_reasoning)
        self.assertEqual(batch.planning_reasoning, 'synthetic plan')
        self.assertEqual(batch.m03_task, 'synthetic perception')

    def test_single_candidate_synthetic_reference_deviation(self):
        poses = [(i * 0.2, 0.0, 3.75) for i in range(1, 51)]
        model = Mock()
        model.run.return_value = {'trajectories': [poses], 'times_s': TIMES}
        scene = replace(self.input, planners=PlannerPool(lambda w, v: model))
        result = generate_flow(scene, 1, 7)
        reference = [(i / 5, 0.0, 3.75) for i in range(1, 51)]
        deviation = compare_reference(result, reference, TIMES)
        self.assertTrue(deviation.within_tolerance)
        self.assertAlmostEqual(deviation.max_position, 0.0)
        self.assertEqual(deviation.max_heading, 0.0)
        self.assertEqual(deviation.max_time, 0.0)
        self.assertEqual(result.trajectories[0].poses[0][2], 3.75)
        reference[0] = (0.5, 0.4, 4.0)
        shifted = list(TIMES)
        shifted[0] += 0.01
        deviation = compare_reference(result, reference, shifted)
        self.assertFalse(deviation.within_tolerance)
        self.assertAlmostEqual(deviation.max_position, 0.5)
        self.assertAlmostEqual(deviation.max_heading, 0.25)
        self.assertAlmostEqual(deviation.max_time, 0.01)

    def test_modes_and_shared_cost(self):
        outputs = compare_modes(self.input, 3, 12)
        rl, sft = outputs['planner-rl'], outputs['planner-sft']
        self.assertEqual(rl.mode, 'REASONING_PLANNING')
        self.assertEqual(sft.mode, 'PLANNING')
        self.assertEqual(rl.seeds, sft.seeds)
        self.assertEqual(len(self.loaded), 2)
        self.assertEqual(rl.settings.run_id, 'run-01')
        self.assertEqual(rl.settings.split, 'synthetic')
        self.assertEqual(rl.settings.source_version, self.loaded[0][1])
        m03 = SimpleNamespace(compute_id=rl.compute_id, compute_cost=2.0)
        self.assertEqual(total_compute([rl, m03, sft]), 4.0)
        m03.compute_cost = 3.0
        with self.assertRaises(ValueError):
            total_compute([rl, m03])

    def test_duplicate_diagnostics_and_invalid_outputs(self):
        model = Mock()
        scene = replace(self.input, planners=PlannerPool(lambda w, v: model))
        path = [(0.0, 0.0, 0.0)] * 50
        model.run.return_value = {'trajectories': [path] * 3, 'times_s': TIMES}
        result = generate_flow(scene, 3, 1)
        self.assertEqual(result.duplicate_pairs, ((0, 1), (0, 2), (1, 2)))
        for paths, times in (([path], TIMES[:-1] + (5.1,)),
                             ([path], TIMES[:1] + TIMES[:-1]),
                             ([path[:-1]], TIMES),
                             ([path, path], TIMES),
                             ([[(float('nan'), 0, 0)] + path[1:]], TIMES)):
            with self.subTest(length=len(paths), end=times[-1]):
                model.run.return_value = {'trajectories': paths, 'times_s': times}
                with self.assertRaises(ValueError):
                    generate_flow(scene, 1, 1)
        for k, seed in ((0, 1), (True, 1), (1, -1), (1, False)):
            with self.assertRaises(ValueError):
                generate_flow(scene, k, seed)


if __name__ == '__main__':
    unittest.main()
