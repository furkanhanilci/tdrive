"""Synthetic M08 tests. Run with src on PYTHONPATH. No native validation."""
import unittest
from dataclasses import replace
from types import SimpleNamespace

from taudrive.planners.diffusion import (
    DiffusionAdapter, NativeTrajectorySet, RunConfig, STAGES,
    generate_diffusion, image_tensor,
)


class SyntheticBackend:
    def __init__(self):
        self.builds = 0
        self.inputs = []
        self.calls = []
        self.embedding_offset = 0.0

    def build_backbone(self):
        self.builds += 1

        def encode(image):
            self.inputs.append(image)
            offset = self.embedding_offset if len(self.inputs) % 2 == 0 else 0.0
            return tuple(sum(sum(row) for row in channel) + offset
                         for channel in image)
        return encode

    def condition(self, embedding, ego, route):
        return embedding + ego + (float({'straight': 0, 'left': 1}[route]),)

    def get_action(self, conditioning, noise):
        self.calls.append((conditioning, noise))
        speed = 1.0 + sum(conditioning[:3]) + noise[0]
        turn = conditioning[-1] + noise[1]
        return {'pred_traj': tuple((speed * i / 2, turn * i / 2, turn / 10)
                                   for i in range(1, 9))}


class DiffusionTests(unittest.TestCase):
    def setUp(self):
        self.image = (((255, 0, 0), (0, 128, 0)),
                      ((0, 0, 64), (12, 24, 36)))
        self.images = {'record-1': self.image}
        self.backend = SyntheticBackend()
        self.config = RunConfig('run-1', 'synthetic', 'fixture-v1', 1e-9, 1e-8)
        self.audit = []
        self.adapter = DiffusionAdapter(self.backend, self.config,
                                        self.images.__getitem__, self.audit)
        self.recorded = self.adapter.recorded('s1', 'record-1', (2, 3), 'left')
        self.live = self.adapter.memory('s1', self.image, (2, 3), 'left')
        self.latent = (0.1, -0.2)

    def test_recorded_memory_parity_and_three_candidates(self):
        live, record = self.adapter.verify(self.recorded, self.live, self.latent)
        self.assertTrue(record.passed)
        self.assertEqual(record.max_abs_error, dict.fromkeys(STAGES, 0.0))
        self.assertEqual(self.audit, [record])
        self.assertEqual(record.config, self.config)
        self.assertEqual(record.recorded_features, record.memory_features)
        image_info = record.recorded_features[0]
        self.assertEqual((image_info.name, image_info.shape, image_info.dtype,
                          image_info.sample_id), ('image', (3, 2, 2), 'float64', 's1'))
        self.assertEqual(self.backend.builds, 1)
        self.assertEqual(self.backend.inputs, [image_tensor(self.image)] * 2)
        self.assertEqual(self.backend.inputs[0][0][0][0], 1.0)
        self.assertEqual(self.backend.inputs[0][2][1][0], 64 / 255.0)
        self.assertEqual(self.backend.calls[0], self.backend.calls[1])
        noise = (self.latent, (0.3, 0.4), (-0.5, 0.6))
        result = generate_diffusion(live, 3, noise)
        self.assertIsInstance(result, NativeTrajectorySet)
        self.assertEqual(result.k, 3)
        self.assertEqual(result.parity, record)
        self.assertEqual(result.times_s, (0.5, 1, 1.5, 2, 2.5, 3, 3.5, 4))
        self.assertEqual(len(set(result.pred_traj)), 3)
        self.assertTrue(all(len(t) == 8 and all(len(p) == 3 for p in t)
                            for t in result.pred_traj))
        self.assertEqual(len(self.backend.inputs), 3)
        calls = self.backend.calls[-3:]
        self.assertEqual(tuple(n for _, n in calls), noise)
        self.assertTrue(all(c is calls[0][0] for c, _ in calls))
        single = generate_diffusion(self.live, 1, (self.latent,))
        self.assertEqual(single.pred_traj[0], result.pred_traj[0])

    def test_changed_camera_changes_features_and_fails_parity(self):
        changed = (((0, 0, 0), (0, 128, 0)), self.image[1])
        scene = self.adapter.memory('s1', changed, (2, 3), 'left')
        old = self.adapter.features(self.live)
        new = self.adapter.features(scene)
        self.assertNotEqual(old['embedding'], new['embedding'])
        self.assertNotEqual(old['conditioning'], new['conditioning'])
        checked, record = self.adapter.verify(self.recorded, scene, self.latent)
        self.assertEqual(record.first_divergence, 'image')
        self.assertEqual(record.max_abs_error['image'], 1.0)
        self.assertGreater(record.max_abs_error['denoising'], 0.0)
        with self.assertRaises(ValueError):
            generate_diffusion(checked, 2, (self.latent, (0, 0)))

    def test_first_divergence_and_tolerance(self):
        self.backend.embedding_offset = 0.01
        _, record = self.adapter.verify(self.recorded, self.live, self.latent)
        self.assertEqual(record.first_divergence, 'embedding')
        self.assertAlmostEqual(record.max_abs_error['embedding'], 0.01)
        self.backend.embedding_offset = 1e-12
        _, record = self.adapter.verify(self.recorded, self.live, self.latent)
        self.assertTrue(record.passed)
        self.assertGreater(record.max_abs_error['embedding'], 0.0)

    def test_carla_and_aligned_views_use_live_pixels(self):
        bgra = tuple(tuple((b, g, r, 255) for r, g, b in row) for row in self.image)
        carla = self.adapter.carla('s1', bgra, (2, 3), 'left')
        envelope = SimpleNamespace(frame_id='s1', view_b=self.image,
                                   ego_xy=(2, 3), available={'B': True})
        aligned = self.adapter.aligned(envelope, 'left')
        self.assertEqual(carla.image, self.live.image)
        self.assertEqual(self.adapter.features(carla), self.adapter.features(aligned))
        self.assertEqual(len(self.backend.inputs), 2)
        envelope.available['B'] = False
        with self.assertRaises(ValueError):
            self.adapter.aligned(envelope, 'left')

    def test_sampling_guards_and_output_shape(self):
        with self.assertRaises(ValueError):
            generate_diffusion(self.live, 2, (self.latent, (0, 0)))
        verified, _ = self.adapter.verify(self.recorded, self.live, self.latent)
        for k, noise in ((0, ()), (True, (self.latent,)), (2, (self.latent,)),
                         (2, (self.latent, self.latent)), (1, ((float('nan'), 0),))):
            with self.subTest(k=k, noise=noise), self.assertRaises(ValueError):
                generate_diffusion(verified, k, noise)
        with self.assertRaises(ValueError):
            generate_diffusion(replace(verified, route='straight'), 2,
                               (self.latent, (0, 0)))
        self.backend.get_action = lambda context, noise: {'pred_traj': [(0, 0, 0)] * 7}
        with self.assertRaises(ValueError):
            generate_diffusion(self.live, 1, (self.latent,))


if __name__ == '__main__':
    unittest.main()
