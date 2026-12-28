"""Synthetic unittest fixtures. Run with src on PYTHONPATH."""
import unittest
from dataclasses import replace
from math import cos, hypot, sin, tan
from types import SimpleNamespace

from taudrive.control.nmpc import (
    Candidate, Controller, Input, Limits, Parameters, Settings, State,
)


DT_NS = 100000000
DT = DT_NS / 1e9
CFG = Settings(stages=5, step_ns=DT_NS, sweeps=2)
PARAMS = Parameters()


def limits(**changes):
    base = Limits(0, 1000000, 'synthetic-run', 'test', 'fixture-v1', 'episode-1')
    return replace(base, **changes)


def reference(rows, rid='ref-1'):
    path = SimpleNamespace(path_id='path-1', samples=tuple(rows))
    return SimpleNamespace(accepted=True, reference_id=rid, path=path,
                           failure=None, provenance=('synthetic',))


def kinematic_reference(initial, count=9):
    # Independent constant-acceleration CG bicycle reference. Integrate the
    # circular arc analytically using the longitudinal distance travelled.
    x, y, yaw, speed = initial.x, initial.y, initial.yaw, initial.vx
    curvature = tan(initial.steering) / (PARAMS.front + PARAMS.rear)
    rows = [(0, x, y, yaw)]
    for i in range(1, count + 1):
        acceleration = initial.acceleration
        interval = DT
        if acceleration < 0:
            interval = min(DT, speed / -acceleration)
        distance = speed * interval + 0.5 * acceleration * interval**2
        speed = max(0.0, speed + acceleration * DT)
        end = yaw + curvature * distance
        if abs(curvature) < 1e-12:
            x += distance * cos(yaw)
            y += distance * sin(yaw)
        else:
            x += (sin(end) - sin(yaw)) / curvature + PARAMS.rear * (cos(end) - cos(yaw))
            y += (cos(yaw) - cos(end)) / curvature + PARAMS.rear * (sin(end) - sin(yaw))
        yaw = end
        rows.append((i * DT_NS, x, y, yaw))
    return reference(rows)


def controller(**kwargs):
    kwargs.setdefault('clock', lambda: 10)
    return Controller(settings=CFG, parameters=PARAMS, **kwargs)


class TestM14(unittest.TestCase):
    def test_straight_curve_stop_and_restart_against_kinematic_reference(self):
        cases = {
            'straight': State(0, 0, 0, 5),
            'curve': State(0, 0, 0, 0.8, steering=0.18),
            'stop': State(0, 0, 0, 0.4, acceleration=-1.0),
            'restart': State(0, 0, 0, 0, acceleration=1.0),
        }
        for name, initial in cases.items():
            with self.subTest(scenario=name):
                ref = kinematic_reference(initial)
                result = controller().solve(ref, initial, limits(), None)
                self.assertTrue(result.eligible, result.reason)
                self.assertEqual(result.states[0], initial)
                self.assertEqual(len(result.states), CFG.stages + 1)
                self.assertEqual(len(result.errors), CFG.stages)
                self.assertEqual(len(result.slack), CFG.stages)
                for predicted, row, error in zip(result.states[1:], ref.path.samples[1:], result.errors):
                    t, x, y, yaw = row
                    self.assertEqual(t, error[0])
                    self.assertAlmostEqual(error[1], hypot(predicted.x - x, predicted.y - y))
                    self.assertLess(error[1], 0.06)
                    self.assertLess(abs(predicted.yaw - yaw), 0.04)
                    self.assertGreaterEqual(predicted.vx, 0.0)
                if name == 'stop':
                    self.assertLess(result.states[-1].vx, 0.05)
                if name == 'restart':
                    self.assertGreater(result.states[-1].vx, 0.3)
                if name == 'curve':
                    self.assertGreater(result.states[-1].y, 0.0)
                self.assertEqual(result.provenance[:3], ('synthetic-run', 'test', 'fixture-v1'))
                self.assertEqual(result.parameters, PARAMS)
                self.assertEqual(result.settings, CFG)

    def test_late_success_is_auditable_but_has_no_command(self):
        initial = State(0, 0, 0, 3)
        ticks = iter((100, 301))
        events = []
        backend = lambda problem: Candidate(0, (Input(),) * CFG.stages)
        mpc = controller(clock=lambda: next(ticks), backend=backend, notify_m22=events.append)
        result = mpc.solve(kinematic_reference(initial), initial, limits(deadline_ns=300), None)
        self.assertEqual(result.status, 0)
        self.assertEqual(result.reason, 'deadline')
        self.assertEqual(result.elapsed_ns, 201)
        self.assertFalse(result.eligible)
        self.assertIsNone(result.command)
        self.assertIsNone(result.warm_start)
        self.assertEqual(len(result.states), CFG.stages + 1)
        self.assertEqual(events, [result])

    def test_shift_and_reset_on_episode_or_reference_discontinuity(self):
        initial = State(0, 0, 0, 2)
        ref = kinematic_reference(initial)
        sequence = tuple(Input(0.0, i * 0.1) for i in range(CFG.stages))
        seeds = []
        def backend(problem):
            seeds.append(problem.seed)
            return Candidate(0, sequence)
        mpc = controller(backend=backend)
        first = mpc.solve(ref, initial, limits(), None)
        self.assertTrue(first.eligible)
        next_limits = limits(decision_ns=DT_NS, previous=sequence[0])
        current = first.states[1]
        second = mpc.solve(ref, current, next_limits, first.warm_start)
        self.assertTrue(second.warm_used)
        self.assertEqual(seeds[-1], sequence[1:] + (sequence[-1],))
        shifted_path = reference((t, x, y + 0.1, a) for t, x, y, a in ref.path.samples)
        for new_ref, new_limits in (
            (ref, replace(next_limits, episode='episode-2')),
            (reference(ref.path.samples, 'ref-2'), next_limits),
            (shifted_path, next_limits),
            (ref, replace(next_limits, decision_ns=2 * DT_NS)),
        ):
            result = mpc.solve(new_ref, current, new_limits, first.warm_start)
            self.assertFalse(result.warm_used)
            self.assertEqual(seeds[-1], (Input(),) * CFG.stages)

    def test_nonfinite_and_hard_limit_candidates_are_rejected(self):
        initial = State(0, 0, 0, 2)
        for bad in (Input(float('nan'), 0), Input(0, 9), Input(0.7, 0)):
            with self.subTest(control=bad):
                backend = lambda problem: Candidate(0, (bad,) * CFG.stages)
                result = controller(backend=backend).solve(kinematic_reference(initial), initial, limits(), None)
                self.assertEqual(result.reason, 'invalid_candidate')
                self.assertIsNone(result.command)
                self.assertIsNone(result.warm_start)

    def test_tracking_slack_is_bounded_and_logged(self):
        initial = State(0, 0, 0, 2)
        ref = reference((i * DT_NS, i * DT * 2, 0.75, 0) for i in range(9))
        mpc = controller(backend=lambda problem: Candidate(0, problem.seed))
        result = mpc.solve(ref, initial, limits(max_slack=0.3), None)
        self.assertTrue(result.eligible)
        for slack in result.slack:
            self.assertAlmostEqual(slack, 0.25)
        rejected = mpc.solve(ref, initial, limits(max_slack=0.2), None)
        self.assertIsNone(rejected.command)
        self.assertEqual(rejected.reason, 'invalid_candidate')

    def test_dynamic_turn_has_correct_force_and_moment_sign(self):
        initial = State(0, 0, 0, 6, steering=0.03)
        ref = kinematic_reference(initial)
        mpc = controller(backend=lambda problem: Candidate(0, problem.seed))
        result = mpc.solve(ref, initial, limits(), None)
        self.assertTrue(result.eligible, result.reason)
        self.assertGreater(result.states[1].yaw_rate, 0)
        self.assertGreater(result.states[1].vy, 0)
        self.assertLess(max(row[1] for row in result.errors), 0.15)

    def test_rejected_reference_does_not_invoke_solver(self):
        initial = State(0, 0, 0, 1)
        ref = kinematic_reference(initial)
        ref.accepted = False
        calls = []
        result = controller(backend=calls.append).solve(ref, initial, limits(), None)
        self.assertEqual(calls, [])
        self.assertEqual(result.reason, 'unaccepted_reference')
        self.assertIsNone(result.command)


if __name__ == '__main__':
    unittest.main()
