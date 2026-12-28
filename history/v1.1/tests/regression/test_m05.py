"""tests/test_m05.py — synthetic unittest fixtures, intended for PYTHONPATH=src.
These tests are supplied without execution or native validation claims.
"""
import unittest
from dataclasses import replace
from itertools import count
from types import SimpleNamespace

from taudrive.semantics.compact import (
    NS, HORIZONS, CompactHead, Example, Metadata, Sample, Target, VisualHistory,
    calibration, infer_horizons, make_targets, masked_loss, split_scenes,
    target_from_claim, training_manifest,
)


class CompactTests(unittest.TestCase):
    def setUp(self):
        self.meta = Metadata('synthetic-run', 'train', 'fixture-v1', (('ece', 0.1),))
        self.model = CompactHead(('clear', 'stop'), (2, 1, 1), self.meta,
                                 seed=7, width=6, clock=count(0, 10).__next__,
                                 selector=lambda h, p: p[1])
        self.history = VisualHistory((Sample(0, (0.1, 0.3)),
                                      Sample(NS, (0.4, 0.2))), self.model)
        self.ego = Sample(NS, (0.5,))
        self.route = Sample(NS, (0.1,))
        self.targets = make_targets([
            Target(h, 'stop' if h % 2 else 'clear', True, 'teacher', f't{h}', 0.9)
            for h in reversed(HORIZONS)])
        self.example = Example('scene-a', self.history, self.ego, self.route, self.targets)

    def infer(self):
        return infer_horizons(self.history, self.ego, self.route)

    def test_horizon_shuffle_negative_control(self):
        for _ in range(150):
            self.model.train_step(self.example, learning_rate=0.4)
        output = self.infer()
        self.assertEqual(tuple(c.horizon for c in output.claims), HORIZONS)
        self.assertEqual(output.claims[0].kind, 'observation')
        self.assertTrue(all(c.kind == 'prediction' for c in output.claims[1:]))
        shuffled = tuple(replace(self.targets[i], horizon=h)
                         for h, i in enumerate((1, 0, 3, 2, 4)))
        self.assertGreater(masked_loss(output, shuffled).classification,
                           masked_loss(output, self.targets).classification)
        with self.assertRaises(ValueError):
            masked_loss(output, self.targets[::-1])

    def test_masked_target_changes_neither_loss_nor_gradients(self):
        first = list(self.targets)
        first[2] = replace(first[2], valid=False)
        second = list(first)
        second[2] = replace(second[2], label='unknown', confidence=float('nan'))
        output = self.infer()
        self.assertEqual(masked_loss(output, first), masked_loss(output, second))
        self.assertEqual(masked_loss(output, first).count, 4)
        other = CompactHead(('clear', 'stop'), (2, 1, 1), self.meta, seed=7, width=6)
        self.model.train_step(replace(self.example, targets=tuple(first)))
        other.train_step(replace(self.example, history=replace(self.history, model=other),
                                 targets=tuple(second)))
        for name in ('projection', 'embeddings', 'classifier', 'confidence_head'):
            self.assertEqual(getattr(self.model, name), getattr(other, name))
        empty = make_targets([])
        self.assertEqual(masked_loss(output, empty).total, 0.0)
        before = self.model.weight_summary()
        self.model.train_step(replace(self.example, targets=empty))
        self.assertEqual(before, self.model.weight_summary())

    def test_future_payload_is_never_read(self):
        class Forbidden:
            time_ns = 2 * NS

            @property
            def features(self):
                raise AssertionError('future payload accessed')
        future = replace(self.history, samples=self.history.samples + (Forbidden(),))
        with self.assertRaisesRegex(ValueError, 'future'):
            infer_horizons(future, self.ego, self.route)
        with self.assertRaisesRegex(ValueError, 'future'):
            infer_horizons(self.history, self.ego, Forbidden())
        with self.assertRaises(ValueError):
            infer_horizons(replace(self.history, samples=self.history.samples[::-1]),
                           self.ego, self.route)
        self.assertEqual(len(self.infer().claims), 5)

    def test_provenance_scene_split_and_claim_adapter(self):
        claim = SimpleNamespace(propositions=(
            SimpleNamespace(field='time', value=NS, id='time-id'),
            SimpleNamespace(field='relation', value=SimpleNamespace(label='stop'), id='r1')),
            request_id='request-1')
        bad = target_from_claim(claim, valid=False)
        self.assertFalse(bad.valid)
        self.assertEqual(bad.source_id, 'r1')
        human = Target(1, 'clear', True, 'human', 'review-7')
        targets = make_targets([human, bad])
        self.assertEqual(targets[1], human)
        self.assertEqual(sum(t.valid for t in targets), 1)
        examples = (replace(self.example, targets=targets), self.example,
                    replace(self.example, scene_id='scene-b'))
        assignments = {'scene-a': 'train', 'scene-b': 'test'}
        groups = split_scenes(examples, assignments)
        self.assertEqual(len(groups['train']), 2)
        self.assertEqual({e.scene_id for e in groups['test']}, {'scene-b'})
        manifest = training_manifest(examples, assignments, self.meta)
        self.assertEqual(manifest['records'][0]['provenance'][1], ('human', 'review-7'))
        self.assertEqual(manifest['metadata'], self.meta)

    def test_calibration_requires_training_and_reports_each_horizon(self):
        with self.assertRaisesRegex(ValueError, 'untrained'):
            calibration([(self.infer(), self.targets)], self.meta)
        self.model.train_step(self.example)
        output = self.infer()
        report = calibration([(output, self.targets)], self.meta)
        self.assertTrue(self.model.weight_summary()['trained'])
        self.assertEqual(len(report['horizons']), 5)
        for row in report['horizons']:
            self.assertEqual(row['count'], 1)
            self.assertEqual(row['mean_latency_ns'], 10)
            self.assertTrue(0 <= row['ece'] <= 1)
            self.assertIsNotNone(row['mean_selection_effect'])


if __name__ == '__main__':
    unittest.main()
