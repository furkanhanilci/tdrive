# tests/test_m15.py
"""Synthetic unittest fixtures. Run with src on PYTHONPATH. Not executed here."""
import sys
import unittest
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace
from pathlib import Path
from threading import Barrier
from unittest.mock import Mock

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from taudrive.runtime.guardian import ControlResult, Cycle, Guardian
from taudrive.vehicle.writer import (
    Calibration, MotionCommand, VehicleControl, Writer, bind_writer,
    map_command, mapping_curves, write_once,
)


class WriterTests(unittest.TestCase):
    def setUp(self):
        self.guardian = Guardian('synthetic-run', 'episode-1')
        self.cycle = Cycle(self.guardian, 7, 3, 100, 150, 200, 'ref', 'fallback')
        self.active = self.cycle
        self.now = 125
        self.cal = Calibration(0.5, 4.0, 8.0)
        self.command = (0.25, -0.5, 0.0)
        self.apply = Mock()
        self.writer = self.make_writer()

    def make_writer(self, **overrides):
        options = dict(guardian=self.guardian, calibration=self.cal,
                       clock_ns=lambda: self.now, current_cycle=lambda: self.active,
                       split='synthetic', source_version='fixture-v1',
                       apply_control=self.apply)
        options.update(overrides)
        return Writer(**options)

    def decide(self, valid=True, command=None, alternative=False):
        cycle = self.cycle
        result = ControlResult(cycle.generation,
                               'fallback' if alternative else 'ref',
                               self.command if command is None else command,
                               115, True)
        return self.guardian.decide(
            cycle.number, cycle.generation, opened_ns=cycle.opened_ns,
            now_ns=120, deadline_ns=cycle.deadline_ns, expires_ns=cycle.expires_ns,
            reference=cycle.reference, evidence_valid=valid,
            primary=None if alternative else result,
            alternative=result if alternative else None,
            alternative_reference=cycle.alternative_reference)

    def test_same_authorization_is_delivered_once(self):
        auth = self.decide()
        with bind_writer(self.writer):
            first = write_once(auth, self.command, self.cycle)
            second = write_once(auth, self.command, self.cycle)
        self.assertTrue(first.accepted)
        self.assertFalse(second.accepted)
        self.assertEqual(second.reason, 'duplicate_cycle')
        self.apply.assert_called_once_with(VehicleControl(*self.command))
        self.assertEqual(len(self.writer.records), 2)
        self.assertIsNone(second.sent)

    def test_unauthorized_cycle_never_writes(self):
        denied = self.decide(valid=False)
        for auth in (None, denied, replace(denied, token='invented')):
            with self.subTest(auth=auth):
                event = self.writer.write_once(auth, self.command, self.cycle)
                self.assertFalse(event.accepted)
                self.assertIsNone(event.sent)
        self.apply.assert_not_called()

    def test_forged_token_wrong_identity_and_command_are_rejected(self):
        auth = self.decide()
        other = Guardian('synthetic-run', 'episode-2')
        attempts = (
            (replace(auth, token='forged'), self.command, self.cycle),
            (replace(auth, generation=4), self.command, self.cycle),
            (auth, self.command, replace(self.cycle, guardian=other)),
            (auth, (0.5, -0.5, 0.0), self.cycle),
            (auth, (0.25, -0.5, 0.1), self.cycle),
            (auth, (float('nan'), 0.0, 0.0), self.cycle),
        )
        for args in attempts:
            with self.subTest(args=args):
                self.assertFalse(self.writer.write_once(*args).accepted)
        self.apply.assert_not_called()
        self.assertTrue(self.writer.write_once(auth, self.command, self.cycle).accepted)
        self.apply.assert_called_once()

    def test_expiry_is_exclusive(self):
        auth = self.decide()
        self.now = self.cycle.expires_ns
        event = self.writer.write_once(auth, self.command, self.cycle)
        self.assertEqual(event.reason, 'expired')
        self.apply.assert_not_called()

    def test_inactive_cycle_is_rejected(self):
        auth = self.decide()
        self.active = replace(self.cycle, number=8)
        event = self.writer.write_once(auth, self.command, self.cycle)
        self.assertEqual(event.reason, 'inactive_cycle')
        self.apply.assert_not_called()

    def test_expiry_during_construction_prevents_delivery(self):
        auth = self.decide()
        def factory(**fields):
            self.now = 200
            return VehicleControl(**fields)
        writer = self.make_writer(control_factory=factory)
        self.assertEqual(writer.write_once(auth, self.command, self.cycle).reason, 'expired')
        self.apply.assert_not_called()

    def test_concurrent_replay_has_one_delivery(self):
        auth = self.decide()
        barrier = Barrier(8)
        def submit(_):
            barrier.wait(timeout=5)
            return self.writer.write_once(auth, self.command, self.cycle)
        with ThreadPoolExecutor(max_workers=8) as pool:
            results = list(pool.map(submit, range(8)))
        self.assertEqual(sum(event.accepted for event in results), 1)
        self.apply.assert_called_once()
        self.assertEqual(len(self.writer.records), 8)

    def test_delivery_exception_does_not_allow_retry(self):
        auth = self.decide()
        self.apply.side_effect = RuntimeError('synthetic transport failure')
        first = self.writer.write_once(auth, self.command, self.cycle)
        second = self.writer.write_once(auth, self.command, self.cycle)
        self.assertEqual(first.reason, 'delivery_uncertain')
        self.assertEqual(second.reason, 'duplicate_cycle')
        self.apply.assert_called_once()

    def test_physical_integration_and_observation(self):
        request = MotionCommand(0.125, 0.5, 0.25, 1.0, 500_000_000)
        auth = self.decide()
        event = self.writer.write_once(auth, request, self.cycle)
        self.assertTrue(event.accepted)
        self.assertEqual(event.requested, request)
        self.assertEqual(event.sent, self.command)
        self.assertIsNone(event.observed)
        observed = (0.125, -0.5, 0.0)
        updated = self.writer.observe(7, observed, 175)
        self.assertEqual(updated.observed, observed)
        self.assertEqual(updated.deviation, (-0.125, 0.0, 0.0))
        self.assertFalse(updated.within_tolerance)
        self.assertEqual(updated.split, 'synthetic')
        self.assertEqual(updated.source_version, 'fixture-v1')
        with self.assertRaises(ValueError):
            self.writer.observe(7, observed, 180)

    def test_braking_sign_and_calibration_curves(self):
        request = MotionCommand(-0.25, -2.0, 0.0, -4.0, 500_000_000)
        mapped = map_command(request, self.cal)
        self.assertEqual(mapped.as_tuple(), (0.0, 0.5, 0.5))
        auth = self.decide(command=mapped.as_tuple(), alternative=True)
        self.assertTrue(self.writer.write_once(auth, request, self.cycle).accepted)
        self.apply.assert_called_once_with(mapped)
        curves = mapping_curves(self.cal, 3)
        self.assertEqual(curves['steering'][0], (-0.5, 1.0))
        self.assertEqual(curves['steering'][-1], (0.5, -1.0))
        self.assertEqual(curves['longitudinal'][0], (-8.0, 0.0, 1.0))
        self.assertEqual(curves['longitudinal'][-1], (4.0, 1.0, 0.0))

    def test_return_mode_never_calls_simulator(self):
        auth = self.decide()
        writer = self.make_writer(mode='return', apply_control=None)
        first = writer.write_once(auth, self.command, self.cycle)
        replay = writer.write_once(auth, self.command, self.cycle)
        self.assertEqual(first.control, VehicleControl(*self.command))
        self.assertEqual(first.reason, 'returned')
        self.assertIsNone(replay.control)
        self.apply.assert_not_called()
        with self.assertRaises(ValueError):
            self.make_writer(mode='return')


if __name__ == '__main__':
    unittest.main()
