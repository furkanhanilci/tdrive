"""Synthetic M02 tests. Run with src on PYTHONPATH."""
import unittest
from dataclasses import replace
from types import SimpleNamespace

from taudrive.perception.export import (
    EvidenceConfig, ExportHistory, compare_outputs, export_evidence, forward_test,
)


class SyntheticTensor:
    def __init__(self, values, detached=False):
        self.values = values
        self.detached = detached

    def detach(self):
        return SyntheticTensor(self.values, True)

    def tolist(self):
        if not self.detached:
            raise AssertionError('tensor still attached')
        return self.values


class SyntheticModel:
    def __init__(self, track_id=7, token='car-A', visible=True,
                 motion_token=None, missing_motion=False):
        self.track_id = track_id
        self.token = token
        self.visible = visible
        self.motion_token = token if motion_token is None else motion_token
        self.missing_motion = missing_motion
        self.calls = 0

    def infer(self, scene, history):
        self.calls += 1
        def head(data):
            return {'source_time': scene.t0 - 1, 'data': data}
        identity = {'track_id': self.track_id, 'identity': self.token}
        raw = {
            'tracks': head([{**identity, 'visible': self.visible, 'score': 0.9}]),
            'boxes': head([{**identity, 'box': SyntheticTensor([3.0, 1.0, 2.0, 4.0])}]),
            'lanes': head([{'lane_id': 'ego'}, {'lane_id': 'other'}]),
            'occupancy': head(SyntheticTensor([[0.2, 0.8]])),
            'plan': head([[1.0, 0.0]]),
            'primary': {'prediction': [2.0, 4.0], 'track_id': self.track_id},
        }
        if not self.missing_motion:
            raw['motion'] = head([{'track_id': self.track_id,
                                   'identity': self.motion_token,
                                   'modes': [[[4.0, 1.0], [5.0, 1.0]]]}])
        return raw

    def finish(self, raw):
        primary = raw['primary']
        raw['boxes']['data'][0]['box'].values[0] = -99.0
        raw['tracks']['data'].clear()
        raw.clear()
        return primary


class TestIndependentEvidence(unittest.TestCase):
    def setUp(self):
        self.scene = SimpleNamespace(frame_id='frame-10', t0=10, calibration={})
        self.config = EvidenceConfig('run-1', 'validation', 'synthetic-v1')
        self.history = ExportHistory(SyntheticModel(), self.config, ego_lane='ego')

    def test_flag_preserves_primary_and_captures_before_cleanup(self):
        disabled = forward_test(self.scene, self.history, return_evidence=False)
        enabled_history = replace(self.history, model=SyntheticModel())
        enabled, (actors, forecast) = forward_test(
            self.scene, enabled_history, return_evidence=True)
        report = compare_outputs(disabled, enabled, self.config)
        self.assertTrue(report.equivalent, report.differences)
        self.assertEqual(report.config.run_id, 'run-1')
        self.assertEqual(self.history.model.calls, 1)
        self.assertEqual(enabled_history.model.calls, 1)
        self.assertEqual(actors.boxes.data[0]['box'][0], 3.0)
        self.assertEqual(actors.tracks.data[0]['track_id'], 7)
        self.assertEqual(forecast.occupancy.data, ((0.2, 0.8),))
        self.assertEqual(forecast.motion.source_time, 9)
        self.assertIsNone(actors.c10_plan)
        self.assertFalse(actors.coverage['signals']['available'])
        self.assertIsNone(actors.signals.data)
        with self.assertRaises(TypeError):
            actors.tracks.data[0]['score'] = 0.0
        enabled['prediction'][0] += 0.1
        self.assertFalse(compare_outputs(disabled, enabled, self.config).equivalent)

    def test_occluded_actor_is_retained_with_false_visibility(self):
        history = replace(self.history, model=SyntheticModel(visible=False))
        actors, forecast = export_evidence(self.scene, history)
        self.assertFalse(actors.visibility_mask[7])
        self.assertEqual(actors.identities[7], 'car-A')
        self.assertEqual(actors.boxes.data[0]['track_id'], 7)
        self.assertTrue(forecast.motion.available)

    def test_green_for_another_lane_is_not_ego_green(self):
        history = replace(
            self.history,
            detect_regions=lambda scene: {'source_time': 8, 'data': [
                {'region': [1, 2, 4, 5], 'crop': [[0, 255, 0]]}]},
            classify_color=lambda crop: 'green' if crop[0][1] == 255 else 'unknown',
            associate_signal=lambda region, lanes: ('other', 'stop-2'))
        actors, _ = export_evidence(self.scene, history)
        signal = actors.signals.data[0]
        self.assertEqual(signal.color, 'green')
        self.assertEqual(signal.stop_line_id, 'stop-2')
        self.assertFalse(signal.relevant)
        self.assertEqual(signal.ego_color, 'unknown')
        actors, _ = export_evidence(self.scene, replace(
            history, associate_signal=lambda region, lanes: ('ego', 'stop-1')))
        self.assertEqual(actors.signals.data[0].ego_color, 'green')

    def test_reused_identity_rejects_stale_motion(self):
        previous, _ = export_evidence(self.scene, self.history)
        scene = SimpleNamespace(frame_id='frame-11', t0=11, calibration={})
        history = replace(self.history, previous=previous,
                          model=SyntheticModel(token='car-B', motion_token='car-A'))
        actors, forecast = export_evidence(scene, history)
        self.assertEqual(actors.identity_changes, (('id_reused', 7, 'car-A', 'car-B'),))
        self.assertFalse(forecast.motion.available)
        self.assertIsNone(forecast.motion.data)
        self.assertEqual(forecast.rejected_motion, ((0, 'unproven_identity'),))
        self.assertTrue(actors.boxes.available)

    def test_track_id_change_is_explicit(self):
        previous, _ = export_evidence(self.scene, self.history)
        scene = SimpleNamespace(frame_id='frame-11', t0=11, calibration={})
        actors, forecast = export_evidence(scene, replace(
            self.history, previous=previous, model=SyntheticModel(track_id=12)))
        self.assertEqual(actors.identity_changes, (('id_changed', 'car-A', 7, 12),))
        self.assertFalse(actors.visibility_mask[7])
        self.assertTrue(actors.visibility_mask[12])
        self.assertEqual(forecast.motion.data[0]['track_id'], 12)

    def test_missing_motion_and_c10_plan(self):
        history = replace(self.history, model=SyntheticModel(missing_motion=True),
                          config=replace(self.config, purpose='C10'))
        actors, forecast = export_evidence(self.scene, history)
        self.assertEqual(actors.c10_plan.data, ((1.0, 0.0),))
        self.assertTrue(actors.coverage['boxes']['available'])
        self.assertEqual(forecast.coverage['motion']['reason'], 'head_missing')
        self.assertIsNone(forecast.motion.data)

    def test_future_source_is_rejected(self):
        class FutureModel(SyntheticModel):
            def infer(self, scene, history):
                raw = super().infer(scene, history)
                raw['occupancy']['source_time'] = scene.t0 + 1
                return raw
        with self.assertRaisesRegex(ValueError, 'source time'):
            export_evidence(self.scene, replace(self.history, model=FutureModel()))

    def test_dataset_checks_are_injected_separately(self):
        carla = replace(self.config, dataset='CARLA', model_config='tiny',
                        weights_version='fixture-weights')
        with self.assertRaises(ValueError):
            export_evidence(self.scene, replace(self.history, config=carla))
        history = replace(self.history, config=carla,
                          validate_model=lambda cfg, weights: (cfg, weights) ==
                          ('tiny', 'fixture-weights'))
        self.assertTrue(export_evidence(self.scene, history)[0].tracks.available)
        navsim = replace(self.config, dataset='NAVSIM')
        with self.assertRaises(ValueError):
            export_evidence(self.scene, replace(history, config=navsim))
        history = replace(history, config=navsim,
                          validate_geometry=lambda calibration: calibration == {})
        self.assertTrue(export_evidence(self.scene, history)[0].tracks.available)


if __name__ == '__main__':
    unittest.main()
