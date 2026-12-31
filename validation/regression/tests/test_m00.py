"""Synthetic M00 tests. Run with src on the Python import path."""
import unittest
from dataclasses import FrozenInstanceError
from types import SimpleNamespace
from unittest.mock import Mock

from taudrive.io.observations import ObservationBatch, read_batch


def make_source():
    row = {
        'log': 'synthetic-log',
        'episode': 'episode-01',
        'split': 'validation',
        'source_sha': 'synthetic-source-v1',
        'transform_sha': 'synthetic-transform-v1',
        'frames': [
            {'camera': 'front', 'ref': 'front-100', 'capture_ns': 100, 'seq': 2},
            {'camera': 'front', 'ref': 'front-90', 'capture_ns': 90, 'seq': 1},
        ],
        'ego_history': [(90, [0.0, 0.0]), (100, [1.0, 0.0])],
        'route': [[2.0, 0.0], [3.0, 1.0]],
    }
    return SimpleNamespace(
        records={'frame-01': row},
        allowed_refs={'front-100': ('front', 100, 2),
                      'front-90': ('front', 90, 1)},
        audit=[],
    )


def run_model(source, model):
    return model(read_batch(source, 'frame-01', 100))


class ObservationTests(unittest.TestCase):
    def setUp(self):
        self.source = make_source()
        self.row = self.source.records['frame-01']

    def assert_rejected(self, reason):
        model = Mock()
        with self.assertRaisesRegex(ValueError, reason):
            run_model(self.source, model)
        model.assert_not_called()
        self.assertEqual(len(self.source.audit), 1)
        entry = self.source.audit[0]
        self.assertFalse(entry['accepted'])
        self.assertRegex(entry['reason'], reason)
        self.assertEqual(entry['frame'], 'frame-01')
        self.assertEqual(entry['cutoff_ns'], 100)

    def test_future_pedestrian_position_blocks_model_and_logs_one_violation(self):
        self.row['future_pedestrian_position'] = {'timestamp_ns': 101, 'xy': [4, 5]}
        self.assert_rejected('missing or forbidden field')
        self.assertEqual(self.source.audit[0]['provenance'][2], 'validation')
        self.assertIn('frame-01', self.source.records)

    def test_valid_snapshot_is_sorted_immutable_and_audited(self):
        model = Mock(return_value='ok')
        self.assertEqual(run_model(self.source, model), 'ok')
        model.assert_called_once()
        batch = model.call_args.args[0]
        self.assertIsInstance(batch, ObservationBatch)
        self.assertEqual(batch.frames, (('front', 90, 1, 'front-90'),
                                        ('front', 100, 2, 'front-100')))
        self.assertEqual(batch.provenance, ('synthetic-log', 'episode-01',
                                           'validation', 'synthetic-source-v1',
                                           'synthetic-transform-v1'))
        self.assertEqual(self.source.audit, [{'frame': 'frame-01', 'cutoff_ns': 100,
                                              'accepted': True,
                                              'provenance': batch.provenance}])
        self.row['route'][0][0] = 999
        self.row['ego_history'][0][1][0] = 999
        self.assertEqual(batch.route[0], (2.0, 0.0))
        self.assertEqual(batch.ego_history[0], (90, (0.0, 0.0)))
        with self.assertRaises(FrozenInstanceError):
            batch.cutoff_ns = 101

    def test_future_camera_is_rejected_without_substitution(self):
        self.row['frames'][0]['capture_ns'] = 101
        self.source.allowed_refs['front-100'] = ('front', 101, 2)
        self.assert_rejected('future or invalid timestamp')

    def test_future_ego_position_is_rejected(self):
        self.row['ego_history'].append((101, [2, 3]))
        self.assert_rejected('future or invalid timestamp')

    def test_reference_metadata_must_match(self):
        self.source.allowed_refs['front-100'] = ('rear', 100, 2)
        self.assert_rejected('reference mismatch')

    def test_unknown_reference_is_rejected(self):
        self.row['frames'][0]['ref'] = 'unregistered'
        self.assert_rejected('reference mismatch')

    def test_equal_capture_times_with_distinct_sequences_are_valid(self):
        self.row['frames'][1]['capture_ns'] = 100
        self.source.allowed_refs['front-90'] = ('front', 100, 1)
        batch = read_batch(self.source, 'frame-01', 100)
        self.assertEqual(tuple(frame[2] for frame in batch.frames), (1, 2))

    def test_equal_capture_times_without_sequence_are_rejected(self):
        self.row['frames'][1].update(capture_ns=100, seq=None)
        self.source.allowed_refs['front-90'] = ('front', 100, None)
        self.assert_rejected('ambiguous frame')

    def test_duplicate_sequence_is_rejected(self):
        self.row['frames'][1].update(capture_ns=100, seq=2)
        self.source.allowed_refs['front-90'] = ('front', 100, 2)
        self.assert_rejected('ambiguous frame')

    def test_nested_future_label_is_rejected(self):
        self.row['frames'][0]['future_pedestrian_position'] = [5, 6]
        self.assert_rejected('invalid camera fields')

    def test_missing_provenance_is_rejected(self):
        self.row['source_sha'] = ''
        self.assert_rejected('missing provenance')

    def test_nonfinite_route_is_rejected(self):
        self.row['route'][0][0] = float('nan')
        self.assert_rejected('invalid xy')

    def test_boolean_timestamp_is_rejected(self):
        self.row['ego_history'] = [(True, [0, 0])]
        self.assert_rejected('future or invalid timestamp')

    def test_empty_camera_history_is_rejected(self):
        self.row['frames'] = []
        self.assert_rejected('empty observation')

    def test_rejected_decision_survives_later_success(self):
        self.row['future_pedestrian_position'] = [1, 2]
        self.assert_rejected('missing or forbidden field')
        del self.row['future_pedestrian_position']
        read_batch(self.source, 'frame-01', 100)
        self.assertEqual([entry['accepted'] for entry in self.source.audit],
                         [False, True])
        self.assertEqual(sum(not entry['accepted'] for entry in self.source.audit), 1)


if __name__ == '__main__':
    unittest.main()
