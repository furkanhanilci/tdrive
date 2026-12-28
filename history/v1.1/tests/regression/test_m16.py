"""Synthetic M16 tests. Run with src on PYTHONPATH using unittest discovery."""
import unittest
from concurrent.futures import Future, TimeoutError

from taudrive.runtime.scheduler import (
    Observation, Profile, Scheduler, Service, schedule,
)


class Clock:
    def __init__(self):
        self.value = 10.0

    def __call__(self):
        return self.value

    def advance(self, seconds):
        self.value += seconds


class ManualBackend:
    def __init__(self):
        self.jobs = []

    def submit(self, service, action):
        future = Future()
        self.jobs.append((service, action, future))
        return future

    def start(self, index):
        return self.jobs[index][2].set_running_or_notify_cancel()

    def finish(self, index):
        _, action, future = self.jobs[index]
        if not future.running() and not future.set_running_or_notify_cancel():
            return
        try:
            value = action()
        except Exception as exc:
            future.set_exception(exc)
        else:
            future.set_result(value)


class WaitingFuture(Future):
    def __init__(self, action, clock, delay):
        super().__init__()
        self.action = action
        self.clock = clock
        self.delay = delay

    def result(self, timeout=None):
        if not self.done():
            if timeout is not None and timeout < self.delay:
                self.clock.advance(timeout)
                raise TimeoutError()
            self.clock.advance(self.delay)
            self.set_running_or_notify_cancel()
            try:
                value = self.action()
            except Exception as exc:
                self.set_exception(exc)
            else:
                self.set_result(value)
        return super().result(timeout=0)


class WaitingBackend:
    def __init__(self, clock, delay):
        self.clock = clock
        self.delay = delay

    def submit(self, service, action):
        return WaitingFuture(action, self.clock, self.delay)


class SchedulerTests(unittest.TestCase):
    def setUp(self):
        self.clock = Clock()
        self.backend = ManualBackend()

    def make_queue(self, backend=None, workers=None, **hooks):
        return Scheduler(backend or self.backend,
                         workers or {'source': lambda req: req.observation.payload},
                         clock=self.clock, run_id='synthetic-run', split='test',
                         source_version='fixture-v1', tolerances={'time': 1e-9},
                         **hooks)

    def test_reordered_responses_cannot_replace_newer_generation(self):
        queue = self.make_queue()
        profile = Profile('P1', (Service('source', depth=2, period=0.1),))
        schedule(Observation(0.0, 'old'), queue, profile)
        self.backend.start(0)
        schedule(Observation(0.1, 'new'), queue, profile)
        self.backend.finish(1)
        fresh = schedule(Observation(0.11), queue, profile)
        self.assertEqual(fresh.results['source'].value, 'new')
        self.backend.finish(0)
        again = schedule(Observation(0.12), queue, profile)
        result = again.results['source']
        self.assertEqual((result.generation, result.value), (2, 'new'))
        self.assertAlmostEqual(result.age, 0.02)
        self.assertEqual(queue.report()['counts']['stale_generation'], 1)

    def test_stopped_worker_is_missing_even_after_late_completion(self):
        queue = self.make_queue()
        schedule(Observation(0, 'late'), queue, 'P1')
        self.backend.start(0)
        queue.stop('source')
        missing = schedule(Observation(0.1), queue, 'P1')
        self.assertTrue(missing.results['source'].missing)
        self.assertEqual(missing.results['source'].reason, 'worker_stopped')
        self.assertEqual(len(missing), 0)
        self.backend.finish(0)
        after = schedule(Observation(0.2), queue, 'P1')
        self.assertTrue(after.results['source'].missing)
        self.assertIsNone(after.results['source'].value)
        self.assertEqual(after.pending['source'], 0)
        self.assertEqual(queue.report()['dropped'][0]['reason'], 'worker_stopped')

    def test_p0_wait_is_wall_time_only(self):
        def worker(req):
            self.clock.advance(0.125)
            return req.observation.payload

        queue = self.make_queue(WaitingBackend(self.clock, 0.25), {'source': worker})
        active = schedule(Observation(7.0, 'reference', capture_wall=9.875), queue, 'P0')
        result = active.results['source']
        self.assertFalse(result.missing)
        self.assertEqual(result.age, 0.0)
        self.assertEqual(result.use_sim, 7.0)
        self.assertAlmostEqual(active.wait_wall, 0.375)
        report = queue.report()
        wait = next(r for r in report['timeline'] if r['kind'] == 'wait')
        use = next(r for r in report['timeline'] if r['kind'] == 'use')
        self.assertAlmostEqual(wait['wait_wall'], 0.375)
        self.assertAlmostEqual(use['queue_wall'], 0.25)
        self.assertAlmostEqual(use['execution_wall'], 0.125)
        self.assertAlmostEqual(use['end_to_end_wall'], 0.5)
        self.assertEqual(report['age_distribution']['source'], [0.0])
        self.assertEqual(report['metadata']['source_version'], 'fixture-v1')

    def test_p0_timeout_marks_missing_and_records_wait(self):
        queue = self.make_queue(WaitingBackend(self.clock, 2.0))
        profile = Profile('P0', (Service('source'),), timeout=0.25)
        active = schedule(Observation(1, 'unavailable'), queue, profile)
        self.assertTrue(active.results['source'].missing)
        self.assertEqual(active.results['source'].reason, 'timeout')
        self.assertAlmostEqual(active.wait_wall, 0.25)
        self.assertEqual(queue.report()['counts']['cancelled'], 1)

    def test_bounded_queue_replaces_waiting_work_and_rejects_overflow(self):
        queue = self.make_queue()
        profile = Profile('P1', (Service('source', depth=1, period=0),))
        schedule(Observation(0, 'first'), queue, profile)
        second = schedule(Observation(0.1, 'second'), queue, profile)
        self.assertTrue(self.backend.jobs[0][2].cancelled())
        self.assertEqual(second.pending['source'], 1)
        self.backend.start(1)
        third = schedule(Observation(0.2, 'third'), queue, profile)
        self.assertEqual(len(third), 0)
        self.assertEqual(third.pending['source'], 1)
        counts = queue.report()['counts']
        self.assertEqual(counts['superseded'], 1)
        self.assertEqual(counts['cancelled'], 1)
        self.assertEqual(counts['queue_full'], 1)

    def test_expiration_and_worker_failure_are_explicit(self):
        def worker(req):
            if req.generation == 2:
                raise RuntimeError('synthetic failure')
            return 'ok'

        queue = self.make_queue(workers={'source': worker})
        profile = Profile('P1', (Service('source', max_age=0.2, period=1.0),))
        schedule(Observation(0), queue, profile)
        self.backend.finish(0)
        self.assertFalse(schedule(Observation(0.1), queue, profile).results['source'].missing)
        expired = schedule(Observation(0.3), queue, profile)
        self.assertEqual(expired.results['source'].reason, 'expired')
        schedule(Observation(1.0), queue, profile)
        self.backend.finish(1)
        failed = schedule(Observation(1.1), queue, profile)
        self.assertEqual(failed.results['source'].reason, 'worker_failed')
        self.assertTrue(failed.results['source'].missing)

    def test_same_history_for_all_policies(self):
        history = (Observation(0), Observation(0.1), Observation(0.2))
        services = (Service('a', deadline=0.5), Service('b', deadline=0.05))
        orders = {}
        for policy in ('periodic', 'edf', 'age'):
            backend = ManualBackend()
            queue = self.make_queue(backend, {'a': lambda r: 'a', 'b': lambda r: 'b'})
            profile = Profile('P1', services, policy=policy, budget=1)
            orders[policy] = []
            for obs in history:
                active = schedule(obs, queue, profile)
                orders[policy].append(active.requests[0].service)
                backend.finish(len(backend.jobs) - 1)
            self.assertEqual(queue.report()['metadata']['profile']['policy'], policy)
        self.assertEqual(orders['periodic'][0], 'a')
        self.assertEqual(orders['edf'][0], 'b')
        self.assertEqual(orders['age'][:2], ['a', 'b'])

    def test_conditional_plan_and_injected_interfaces(self):
        calls = []
        traces = []
        pose_at = lambda t: (0, 0, 0)

        def canonicalize(native, decision, poses):
            calls.append((native, decision, poses))
            return ('canonical', native)

        def append_event(event, parents, payload_hash):
            traces.append((event, parents, payload_hash))
            return event['id']

        queue = self.make_queue(workers={'compact': lambda r: 'small',
                                         'plan': lambda r: 'native'},
                                canonicalize=canonicalize, pose_at=pose_at,
                                canonical_services=('plan',), append_event=append_event)
        first = schedule(Observation(0, parents=('parent',)), queue, 'P3')
        self.assertEqual([r.service for r in first], ['compact'])
        self.assertEqual(first.results['plan'].reason, 'not_requested')
        second = schedule(Observation(0.01, plan_required=True, parents=('parent',)),
                          queue, 'P3')
        self.assertEqual([r.service for r in second], ['plan'])
        self.backend.finish(1)
        third = schedule(Observation(0.02, plan_required=True, parents=('parent',)),
                         queue, 'P3')
        self.assertEqual(third.results['plan'].value, ('canonical', 'native'))
        self.assertEqual(calls, [('native', 0.02, pose_at)])
        self.assertTrue(traces)
        self.assertEqual(traces[-1][1], ('parent',))
        self.assertEqual(len(traces[-1][2]), 64)

    def test_reject_backwards_simulation_clock(self):
        queue = self.make_queue()
        schedule(Observation(1.0), queue, 'P1')
        with self.assertRaises(ValueError):
            schedule(Observation(0.9), queue, 'P1')


if __name__ == '__main__':
    unittest.main()
