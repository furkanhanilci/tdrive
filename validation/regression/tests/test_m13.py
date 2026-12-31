"""Run with PYTHONPATH=src python -m unittest discover -s tests.
Synthetic fixtures only. No native checker or hardware is exercised.
"""
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock

from taudrive.control.supervisor import (
    Limits, Path, Proposal, Snapshot, check_reference,
)


SECOND = 1000000000
NOW = 10 * SECOND
END = NOW + 2 * SECOND


def path(name, distance=10.0, parent=None):
    return Path(name, ((NOW, 100.0, 20.0, 0.0),
                       (END, 100.0 + distance, 20.0, 0.0)), parent)


def actor(y0=0.0, y1=0.0, x=5.0):
    return SimpleNamespace(track_id='vehicle', mode_id='mode-1', valid=True,
                           samples=((NOW, x, y0, 0.0), (END, x, y1, 0.0)),
                           length=1.0, width=1.0, uncertainty_m=0.0,
                           remaining_ns=2 * SECOND)


def snapshot(*modes):
    scene = SimpleNamespace(decision_ns=NOW, modes=modes, valid=True,
                            run_id='synthetic-run', split='test',
                            source_version='fixture-1', atol=1e-7, rtol=1e-7)
    limits = Limits(length=1.0, width=1.0, start_speed=5.0,
                    step_ns=2 * SECOND, resolution_ns=1000000,
                    road_spacing=0.25)
    return Snapshot(NOW, (100.0, 20.0, 0.0), 5.0, scene,
                    lambda x, y: 3.0 - abs(y), limits,
                    new_id=Mock(side_effect=['ref-1', 'ref-2']),
                    notify_m22=Mock(), audit=Mock())


class SupervisorTests(unittest.TestCase):
    def test_clear_endpoints_midpoint_collision_and_invalid_original(self):
        snap = snapshot(actor())
        proposal = Proposal(path('corrected', parent='raw'), path('raw'))
        result = check_reference(proposal, [path('safe', 2.0, 'raw')], snap)
        self.assertTrue(result.accepted)
        self.assertEqual(result.path.path_id, 'safe')
        self.assertEqual(result.reference_id, 'ref-1')
        self.assertEqual(result.source, 'alternative')
        self.assertEqual([a.reason for a in result.attempts],
                         ['collision_or_clearance', 'collision_or_clearance', None])
        self.assertEqual(result.attempts[0].actor, ('vehicle', 'mode-1'))
        self.assertEqual(result.attempts[2].parent_id, 'raw')
        expected = NOW + 800000000
        self.assertLessEqual(result.first_violation_ns, expected)
        self.assertLessEqual(expected-result.first_violation_ns, snap.limits.resolution_ns)
        self.assertEqual(result.provenance, ('synthetic-run', 'test', 'fixture-1', 1e-7, 1e-7, NOW))
        snap.notify_m22.assert_not_called()
        snap.audit.assert_called_once_with(result)

    def test_invalid_original_never_returned_when_all_fail(self):
        snap = snapshot(actor())
        independent = Mock(return_value=None)
        snap = replace(snap, independent=independent)
        result = check_reference(Proposal(path('edit'), path('raw')), (), snap)
        self.assertFalse(result.accepted)
        self.assertIsNone(result.path)
        self.assertIsNone(result.reference_id)
        self.assertEqual(result.failure, 'M22_NO_FEASIBLE_REFERENCE')
        self.assertEqual(len(result.attempts), 2)
        independent.assert_called_once_with(snap)
        snap.new_id.assert_not_called()
        snap.notify_m22.assert_called_once_with(result)

    def test_dynamic_crossing_between_grid_samples(self):
        snap = snapshot(actor(-5.0, 5.0))
        result = check_reference(Proposal(path('moving'), path('stop', 0.0)), [], snap)
        self.assertEqual(result.source, 'original')
        self.assertEqual(result.attempts[0].reason, 'collision_or_clearance')
        self.assertTrue(NOW < result.first_violation_ns < END)

    def test_empty_pool_independent_and_fresh_identity(self):
        provider = Mock(return_value=path('independent', 1.0))
        snap = replace(snapshot(), independent=provider)
        first = check_reference(Proposal(), [], snap)
        second = check_reference(Proposal(), [], snap)
        self.assertEqual(first.source, 'independent')
        self.assertEqual(first.path.samples[0], (NOW, 0.0, 0.0, 0.0))
        self.assertNotEqual(first.reference_id, second.reference_id)
        self.assertEqual(provider.call_count, 2)

    def test_time_alignment_and_prediction_support(self):
        mode = actor(x=30.0)
        mode.remaining_ns = SECOND
        snap = snapshot(mode)
        old = Path('old', ((NOW-SECOND, 95.0, 20.0, 0.0),
                           (END, 110.0, 20.0, 0.0)))
        result = check_reference(Proposal(old), [], snap)
        self.assertFalse(result.accepted)
        self.assertEqual(result.attempts[0].reason, 'prediction_horizon')
        self.assertEqual(result.first_violation_ns, NOW+SECOND)
        accepted = check_reference(Proposal(old), [], snapshot())
        self.assertEqual(accepted.path.samples[0], (NOW, 0.0, 0.0, 0.0))

    def test_body_road_boundary_and_stale_evidence(self):
        snap = replace(snapshot(), road_margin=lambda x, y: 0.4-abs(y))
        result = check_reference(Proposal(path('wide')), [], snap)
        self.assertEqual(result.attempts[0].reason, 'road_boundary')
        snap.evidence.decision_ns -= 1
        result = check_reference(Proposal(path('stale')), [], snap)
        self.assertEqual(result.failure, 'M22_INVALID_SNAPSHOT')
        snap.new_id.assert_not_called()

    def test_dynamic_limits_and_discontinuity(self):
        snap = snapshot()
        fast = replace(snap, limits=replace(snap.limits, max_speed=4.0))
        self.assertEqual(check_reference(Proposal(path('fast')), [], fast).attempts[0].reason, 'speed')
        jump = Path('jump', ((NOW, 103.0, 20.0, 0.0), (END, 110.0, 20.0, 0.0)))
        result = check_reference(Proposal(jump), [], snap)
        self.assertEqual(result.attempts[0].reason, 'start_discontinuity')
        braking = Path('brake', ((NOW, 100.0, 20.0, 0.0),
                                 (NOW+SECOND, 109.0, 20.0, 0.0),
                                 (END, 110.0, 20.0, 0.0)))
        result = check_reference(Proposal(braking), [], snap)
        self.assertEqual(result.attempts[0].reason, 'acceleration')
        self.assertEqual(result.first_violation_ns, NOW+SECOND)


if __name__ == '__main__':
    unittest.main()
