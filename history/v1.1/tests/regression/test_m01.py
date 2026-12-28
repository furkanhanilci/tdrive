"""Synthetic M01 tests. Run with src on the Python import path."""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace

from taudrive.io.observations import read_batch
from taudrive.io.scene import FrameGraph, align, interpolate, matrix, transform


class SceneTests(unittest.TestCase):
    def setUp(self):
        self.frames = [
            ('front', 80, 1, 'f80'), ('front', 95, 2, 'f95'),
            ('front', 95, 3, 'f95b'), ('front', 110, 4, 'f110'),
            ('left', 90, None, 'l90'), ('right', 99, None, 'r99'),
        ]
        self.config = {
            'front': {'max_age_ns': 20, 'calibration_version': 'front-v2',
                      'pose': (1.25, 0.0, 0.15)},
            'left': {'max_age_ns': 10, 'pose': (0, 1, math.pi / 2)},
            'right': {'max_age_ns': 10, 'pose': (0, -1, -math.pi / 2)},
        }

    def batch(self, frames=None):
        frames = self.frames if frames is None else frames
        row = dict(log='log1', episode='ep1', split='test', source_sha='s1',
                   transform_sha='t1', route=[(0, 0), (10, 0)],
                   ego_history=[(120, (999, 999)), (100, (10, 5)), (80, (6, 5))],
                   frames=[dict(camera=c, capture_ns=t, seq=s, ref=r)
                           for c, t, s, r in frames])
        source = SimpleNamespace(records={'frame': row}, audit=[],
                                 allowed_refs={r: (c, t, s) for c, t, s, r in frames})
        return read_batch(source, 'frame', 120)

    def test_shift_and_drop_do_not_select_future(self):
        frames = [(c, 105 if c == 'left' else t, s, r)
                  for c, t, s, r in self.frames if c != 'right']
        graph = FrameGraph(self.config, supports_mask=False)
        scene = align(self.batch(frames), 100, graph)
        self.assertEqual(scene.cameras, {'front': (95, 3, 'f95b')})
        self.assertEqual(scene.mask, {'front': True, 'left': False, 'right': False})
        self.assertEqual(scene.available, {'A': False, 'B': True})
        self.assertEqual(scene.view_b, scene.cameras['front'])
        self.assertEqual(scene.view_a['front'], ('f80', 'f95', 'f95b'))
        self.assertEqual(scene.view_a['left'], ())
        self.assertEqual(scene.ego_xy, (10, 5))
        self.assertTrue(all(t <= scene.t0 for t, _ in scene.history))
        self.assertEqual(scene.validation['active_sensors'], ('front',))

    def test_age_boundary_sequence_and_input_order(self):
        batch = self.batch()
        scene = align(replace(batch, frames=batch.frames[::-1]), 100, self.config)
        self.assertTrue(all(scene.mask.values()))
        self.assertEqual(scene.cameras['left'], (90, None, 'l90'))
        self.assertEqual(scene.cameras['front'], (95, 3, 'f95b'))
        self.assertEqual(scene.calibration['front'], 'front-v2')
        self.assertEqual(scene.calibration['left'], 't1')
        self.assertEqual(scene.validation['capture_ego_xy']['front'], (-1.0, 0.0))
        stale = align(batch, 101, self.config)
        self.assertFalse(stale.mask['left'])
        self.assertEqual(stale.ego_xy, (10, 5))

    def test_round_trip_tolerance_axes_and_double_transform(self):
        audit = []
        graph = FrameGraph(self.config, ego_yaw=math.pi / 2, tolerance=1e-10,
                           run_id='run-01', audit=audit)
        scene = align(self.batch(), 100, graph)
        pose = (*scene.ego_xy, graph.ego_yaw)
        right = transform((11, 5), pose, inverse=True)
        left = transform((9, 5), pose, inverse=True)
        self.assertAlmostEqual(right[1], -1.0)
        self.assertAlmostEqual(left[1], 1.0)
        self.assertAlmostEqual(scene.history[0][1][1], 4.0)
        for point in ((2, -3), (0, 1), (-4.25, 0.5)):
            world = transform(point, pose)
            recovered = transform(world, pose, inverse=True)
            self.assertLessEqual(math.dist(point, recovered), audit[0]['tolerance'])
            twice = transform(world, pose)
            self.assertGreater(math.dist(point, transform(twice, pose, inverse=True)),
                               audit[0]['tolerance'])
        self.assertEqual(scene.matrices['world_to_ego'], matrix(pose, inverse=True))
        self.assertEqual(scene.matrices[('right', 'ego')][1][2], -1)
        self.assertEqual(len(audit), 1)
        self.assertEqual(audit[0]['run_id'], 'run-01')
        self.assertEqual(audit[0]['split'], 'test')
        self.assertEqual(audit[0]['source_sha'], 's1')
        self.assertLessEqual(audit[0]['round_trip_error'], audit[0]['tolerance'])

    def test_interpolation_is_bounded_and_causal(self):
        scene = align(self.batch(), 100, self.config)
        self.assertEqual(interpolate(scene.history, 90), (-2.0, 0.0))
        for t in (79, 101):
            with self.assertRaises(ValueError):
                interpolate(scene.history, t)
        early = align(self.batch(), 95, self.config)
        self.assertEqual(early.ego_xy, (6, 5))
        self.assertIsNone(early.validation['capture_ego_xy']['front'])
        with self.assertRaisesRegex(ValueError, 'no causal ego'):
            align(self.batch(), 79, self.config)

    def test_missing_front_disables_b_and_skips_reader(self):
        batch = self.batch([row for row in self.frames if row[0] != 'front'])
        graph = FrameGraph(self.config, image_reader=lambda ref: self.fail(ref))
        scene = align(batch, 100, graph)
        self.assertIsNone(scene.view_b)
        self.assertEqual(scene.available, {'A': True, 'B': False})
        self.assertIsNone(scene.validation['tensor_difference'])

    def test_shared_image_rgb_crop_scale_and_intrinsics(self):
        calls = []
        def reader(ref):
            calls.append(ref)
            return (((1, 2, 3), (10, 20, 30)), ((4, 5, 6), (40, 50, 60)))
        self.config['front'].update(order='BGR', crop=(1, 0, 1, 2), size=(2, 4),
                                    intrinsics=(100, 120, 1.5, 1))
        graph = FrameGraph(self.config, image_reader=reader)
        scene = align(self.batch(), 100, graph)
        self.assertEqual(calls, ['f95b'])
        self.assertEqual(scene.validation['tensor_difference'], 0)
        self.assertEqual(scene.validation['intrinsics']['A'], (200, 240, 1, 2))
        self.assertEqual(scene.validation['intrinsics_difference'], 0)
        self.config['front']['B'] = {'order': 'RGB'}
        changed = align(self.batch(), 100, graph)
        self.assertEqual(changed.validation['tensor_difference'], 20)

    def test_invalid_decision_time_and_configuration(self):
        batch = self.batch()
        for t in (-1, 121, True, 100.0):
            with self.subTest(t=t), self.assertRaises(ValueError):
                align(batch, t, self.config)
        with self.assertRaises(ValueError):
            align(batch, 100, {'front': {'max_age_ns': -1}})
        with self.assertRaises(ValueError):
            align(batch, 100, FrameGraph(self.config, tolerance=float('nan')))
        with self.assertRaises(ValueError):
            transform((0, 1), (0, 0, float('inf')))


if __name__ == '__main__':
    unittest.main()
