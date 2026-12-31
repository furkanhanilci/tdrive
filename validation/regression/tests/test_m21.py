"""Synthetic unittest cases. Use src as the import root via PYTHONPATH.

Execution status: unrun.
"""
from dataclasses import replace
import unittest

from taudrive.data.iteration import (
    MissingNuRecAssets, Provenance, Record, SplitLeakage, SplitRules,
    Transfer, build_dataset,
)


class DatasetTests(unittest.TestCase):
    def setUp(self):
        self.record = Record('train-a', 'log-a', 'scene-a', 'route-a',
                             'hash-a', 10, 20, 'expert', 'late_brake')
        self.rules = SplitRules(
            lambda record: 'test' if record.sample_id.startswith('test-') else 'train',
            frozenset({'late_brake'}), 4,
        )
        self.provenance = Provenance('run-a', 'source-v1', 'dataset-v2',
                                     ('front',), 'labels-v1', 'rare-failures')

    def test_reencoded_log_copy_in_test_aborts_build(self):
        copy = replace(self.record, sample_id='test-copy', scene_origin='scene-copy',
                       route_family='route-copy', repeat_hash='hash-copy',
                       start_ns=12, end_ns=18)
        with self.assertRaisesRegex(SplitLeakage, 'log_id.*log-a.*train.*test'):
            build_dataset((self.record, copy), self.rules, self.provenance)

    def test_missing_nurec_asset_names_the_asset(self):
        transfer = Transfer('transfer-a', 'NAVSIM', 'CARLA', 'frozen', 'weights-v1',
                            ('scene.mesh', 'scene.toml'), 'E15')
        provenance = replace(self.provenance, transfers=(transfer,),
                             asset_available={'scene.toml'}.__contains__)
        with self.assertRaisesRegex(MissingNuRecAssets, r'Missing NuRec.*scene\.mesh'):
            build_dataset((self.record,), self.rules, provenance)

    def test_training_batch_deduplicates_and_matches_baseline_budget(self):
        copy = replace(self.record, sample_id='train-b', repeat_hash='reencoded')
        held_out = Record('test-a', 'log-b', 'scene-b', 'route-b', 'hash-b',
                          10, 20, 'geometry', 'late_brake')
        result = build_dataset((held_out, copy, self.record), self.rules, self.provenance)
        self.assertEqual(result.training_samples, (self.record,))
        self.assertEqual(result.baseline_sample_budget, 1)
        self.assertEqual(dict(result.split_summary), {'train': 2, 'validation': 0, 'test': 1})
        self.assertIn(('test-a', 'test', 'geometry', 'scene-b'), result.sample_origins)

    def test_transfer_table_records_frozen_and_separate_retrained_runs(self):
        frozen = Transfer('frozen-a', 'NAVSIM', 'CARLA', 'frozen', 'weights-v1',
                          ('scene.mesh',), 'E15')
        retrained = replace(frozen, run_id='retrained-a', mode='retrained',
                            checkpoint='weights-v2')
        provenance = replace(self.provenance, transfers=(frozen, retrained),
                             asset_available={'scene.mesh'}.__contains__)
        self.assertEqual(build_dataset((), self.rules, provenance).transfer_table,
                         (frozen, retrained))
        with self.assertRaisesRegex(ValueError, 'earlier frozen transfer'):
            build_dataset((), self.rules, replace(provenance, transfers=(retrained,)))
