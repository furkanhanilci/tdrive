"""Synthetic M23 tests. Run with src on the Python import path."""
import math
import unittest
from types import SimpleNamespace

from taudrive.perception.propagate import (
    Provenance, TrackBatch, error_curve, identity_motion, propagate,
)


class PropagationTests(unittest.TestCase):
    def setUp(self):
        self.measured = 12_450_000_000
        self.decision = 12_500_000_000
        self.config = Provenance('run-23', 'synthetic-test', 'fixture-v1')
        self.row = {
            'track_id': 7, 'identity': 'actor-7',
            'measured_ns': self.measured,
            'forecast_start_ns': self.measured,
            'position': (1.0, 2.0), 'velocity': (10.0, 0.0),
            'visible': True, 'uncertainty': {'radius': 0.2},
            'support_ns': 4_000_000_000,
            'modes': [{'mode_id': 'straight', 'weight': 0.8,
                       'samples': [(self.measured, 1.0, 2.0),
                                   (self.measured + 4_000_000_000, 41.0, 2.0)]}],
        }

    def batch(self, **kwargs):
        return TrackBatch((self.row,), self.config, version=23, **kwargs)

    def test_age_support_and_no_double_motion(self):
        batch = self.batch()
        snapshot = propagate(batch, self.decision, identity_motion)
        track = snapshot.tracks[0]
        self.assertEqual(track.measured_ns, 12_450_000_000)
        self.assertEqual(track.forecast_start_ns, self.measured)
        self.assertEqual(track.decision_ns, 12_500_000_000)
        self.assertEqual(track.age_ns, 50_000_000)
        self.assertEqual(track.remaining_ns, 3_950_000_000)
        self.assertTrue(track.support_mask)
        self.assertEqual(track.position, (1.5, 2.0))
        self.assertEqual(track.modes[0].samples[0], (self.decision, 1.5, 2.0))
        self.assertEqual(track.method, 'native')
        self.assertEqual(track.version, snapshot.version)
        self.assertEqual(snapshot.version, 23)
        self.assertTrue(track.visible)
        self.assertEqual(track.uncertainty['radius'], 0.2)
        later = propagate(batch, self.decision + 100_000_000, identity_motion).tracks[0]
        self.assertEqual(later.age_ns, 150_000_000)
        self.assertEqual(later.remaining_ns, 3_850_000_000)
        self.assertEqual(later.measured_ns, track.measured_ns)
        self.assertEqual(track.remaining_ns, 3_950_000_000)

    def test_exhaustion_drop_and_identity_are_separate(self):
        batch = self.batch(previous_identities={7: 'old-7', 8: 'gone'})
        end = self.measured + 4_000_000_000
        snapshot = propagate(batch, end, identity_motion)
        self.assertEqual(snapshot.dropped, (8,))
        self.assertEqual(snapshot.identity_changes, ((7, 'old-7', 'actor-7'),))
        self.assertEqual(snapshot.exhausted, (7,))
        track = snapshot.tracks[0]
        self.assertEqual(track.position, (41.0, 2.0))
        self.assertFalse(track.support_mask)
        self.assertFalse(track.modes[0].valid)
        later = propagate(batch, end + 1, identity_motion).tracks[0]
        self.assertEqual(later.remaining_ns, 0)
        self.assertEqual(later.modes[0].samples, ())
        self.assertFalse(later.support_mask)

    def test_alignment_and_variable_step_fallback(self):
        self.row.pop('modes')
        self.row['error_envelope_m'] = 0.1
        calls = []

        def motion(source, target):
            calls.append((source, target))
            return (5.0, 1.0, math.pi / 2)

        batch = self.batch(acceleration_bound=2.0)
        track = propagate(batch, self.decision, motion).tracks[0]
        self.assertEqual(calls, [(self.measured, self.decision)])
        self.assertAlmostEqual(track.position[0], 3.0)
        self.assertAlmostEqual(track.position[1], 2.5)
        self.assertAlmostEqual(track.velocity[1], 10.0)
        self.assertAlmostEqual(track.error_envelope_m, 0.1025)
        self.assertEqual(track.method, 'constant_velocity')
        self.assertEqual(track.remaining_ns, 3_950_000_000)
        later = propagate(batch, self.measured + 500_000_000, motion).tracks[0]
        self.assertAlmostEqual(later.position[1], 7.0)
        self.assertAlmostEqual(later.error_envelope_m, 0.35)

    def test_native_alignment_and_distinct_forecast_start(self):
        start = self.measured + 20_000_000
        self.row['forecast_start_ns'] = start
        self.row['modes'][0]['samples'] = [(start, 3, 4), (start + 100_000_000, 4, 4)]
        track = propagate(self.batch(), self.decision,
                          lambda a, b: (10, 0, math.pi / 2)).tracks[0]
        self.assertEqual(track.age_ns, 50_000_000)
        self.assertEqual(track.forecast_start_ns, start)
        self.assertEqual(track.remaining_ns, 70_000_000)
        self.assertAlmostEqual(track.position[0], 6.0)
        self.assertAlmostEqual(track.position[1], 3.3)

    def test_error_curve_and_immutable_evidence(self):
        batch = self.batch()
        self.row['uncertainty']['radius'] = 9
        first = propagate(batch, self.decision, identity_motion)
        second = propagate(batch, self.decision + 100_000_000, identity_motion)
        self.assertEqual(first.tracks[0].uncertainty['radius'], 0.2)
        with self.assertRaises(TypeError):
            first.tracks[0].uncertainty['radius'] = 99
        curve = error_curve([second, first], lambda snapshot, track: (1.0, 2.0))
        self.assertEqual(curve.provenance, self.config)
        self.assertEqual([p.age_ns for p in curve.points], [50_000_000, 150_000_000])
        self.assertAlmostEqual(curve.points[0].mean_error_m, 0.5)
        self.assertAlmostEqual(curve.points[1].max_error_m, 1.5)

    def test_m02_rejects_motion_for_reused_id(self):
        row = dict(self.row)
        for key in ('measured_ns', 'forecast_start_ns', 'modes', 'support_ns', 'visible'):
            row.pop(key)
        actors = SimpleNamespace(config=self.config, frame_id='f1', t0=self.decision,
                                 tracks=SimpleNamespace(available=True, data=(row,),
                                                        source_time=self.measured),
                                 visibility_mask={7: True})
        stale = {'track_id': 7, 'identity': 'old-7', 'modes': self.row['modes']}
        forecasts = SimpleNamespace(config=self.config, frame_id='f1', t0=self.decision,
                                    rejected_motion=(), motion=SimpleNamespace(
                                        available=True, data=(stale,), source_time=self.measured))
        batch = TrackBatch.from_m02(actors, forecasts)
        snapshot = propagate(batch, self.decision, identity_motion)
        self.assertEqual(snapshot.rejected_motion, ((7, 'old-7'),))
        self.assertEqual(snapshot.tracks[0].method, 'constant_velocity')
        self.assertFalse(snapshot.tracks[0].support_mask)
        self.assertEqual(snapshot.tracks[0].age_ns, 50_000_000)
        self.assertTrue(snapshot.tracks[0].visible)

    def test_rejects_future_measurement_and_unsorted_samples(self):
        with self.assertRaises(ValueError):
            propagate(self.batch(), self.measured - 1, identity_motion)
        self.row['modes'][0]['samples'].reverse()
        with self.assertRaises(ValueError):
            propagate(self.batch(), self.decision, identity_motion)


if __name__ == '__main__':
    unittest.main()
