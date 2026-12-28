# tests/test_m03.py
"""Synthetic unittest cases. Run with src on PYTHONPATH. Not executed here."""
import json
import unittest
from dataclasses import dataclass, replace

from taudrive.semantics.teacher import (
    DEFAULT_PROMPT, Reply, SharedRepresentation, Teacher, describe, using_teacher,
)


@dataclass(frozen=True)
class SyntheticScene:
    frame_id: str = 'camera-17'
    t0: int = 100
    history: tuple = ((90, (0.0, 0.0)), (100, (1.0, 0.0)))
    image: tuple = (((10, 20, 30),),)
    permitted: bool = True


class TeacherTests(unittest.TestCase):
    def setUp(self):
        self.now = 1000
        self.generation = 7
        self.requests = []
        self.replies = {}
        self.scene = SyntheticScene()
        self.teacher = Teacher(
            submit=self.requests.append,
            poll=lambda request_id: self.replies.pop(request_id, None),
            clock_ns=lambda: self.now,
            generation=lambda: self.generation,
            select_images=lambda scene: (('front', scene.image),) if scene.permitted else (),
            tokenize=lambda prompt: tuple(map(ord, prompt)),
            prompts={'p1': DEFAULT_PROMPT}, processor_rev='processor-1',
            execution_path='synthetic/vision', settings={'temperature': 0},
            timeout_ns=20, run_id='run-1', split='test', source_version='fixture-1',
            tolerances={'time_ns': 0}, route=lambda scene: ('straight',),
        )
        context = using_teacher(self.teacher)
        context.__enter__()
        self.addCleanup(context.__exit__, None, None, None)
        self.raw = json.dumps({'actor': 'pedestrian', 'relation': 'ahead',
                               'time': 'now', 'uncertainty': 'unknown'})

    def reply(self, request, raw=None):
        return Reply(request.request_id, request.key, request.generation,
                     self.now, self.raw if raw is None else raw, 'joint-42')

    def test_one_word_change_invalidates_cached_response(self):
        first = describe(self.scene, 'p1', 'm1')
        request = self.requests[-1]
        self.replies[request.request_id] = self.reply(request)
        result = describe(self.scene, 'p1', 'm1')
        self.assertTrue(result.available)
        self.assertEqual(result.inference_id, 'joint-42')
        self.assertTrue(describe(self.scene, 'p1', 'm1').cached)
        self.teacher.prompts['p1'] = DEFAULT_PROMPT.replace('observable', 'visible')
        changed = describe(self.scene, 'p1', 'm1')
        self.assertNotEqual(first.key, changed.key)
        self.assertEqual(len(self.requests), 2)
        self.assertEqual(changed.status, 'pending')
        self.assertIsNone(changed.raw)
        self.assertEqual(self.teacher.audit[-1]['prompt'], self.teacher.prompts['p1'])

    def test_missing_reply_does_not_block_physical_evidence(self):
        physical_calls = []

        def physical_evidence(scene):
            physical_calls.append(scene.t0)
            return scene.history[-1][1]

        for timestamp, expected_status in ((1000, 'pending'), (1020, 'timeout'),
                                           (1050, 'timeout')):
            self.now = timestamp
            draft = describe(self.scene, 'p1', 'm1')
            evidence = physical_evidence(self.scene)
            self.assertFalse(draft.available)
            self.assertEqual(draft.status, expected_status)
            self.assertEqual(evidence, (1.0, 0.0))
        self.assertEqual(physical_calls, [100, 100, 100])
        self.assertEqual(len(self.requests), 1)

    def test_old_generation_reply_cannot_join_new_decision(self):
        describe(self.scene, 'p1', 'm1')
        old = self.requests[-1]
        self.generation += 1
        current = describe(self.scene, 'p1', 'm1')
        self.assertNotEqual(old.key, current.key)
        self.replies[current.request_id] = self.reply(old)
        stale = describe(self.scene, 'p1', 'm1')
        self.assertEqual(stale.status, 'stale')
        self.assertFalse(stale.available)
        self.assertIsNone(stale.actor)
        self.replies[current.request_id] = self.reply(self.requests[-1])
        self.assertTrue(describe(self.scene, 'p1', 'm1').available)

    def test_late_and_malformed_responses_are_distinct_and_audited(self):
        describe(self.scene, 'p1', 'm1')
        first = self.requests[-1]
        self.replies[first.request_id] = self.reply(first, 'free text')
        malformed = describe(self.scene, 'p1', 'm1')
        self.assertEqual(malformed.status, 'parse_error')
        self.assertEqual(malformed.raw, 'free text')
        self.assertFalse(malformed.available)
        describe(self.scene, 'p1', 'm2')
        second = self.requests[-1]
        self.now += 21
        self.replies[second.request_id] = self.reply(second)
        late = describe(self.scene, 'p1', 'm2')
        self.assertEqual(late.status, 'late')
        self.assertFalse(late.available)
        self.assertEqual(late.raw, self.raw)
        record = self.teacher.audit[-1]
        self.assertEqual(record['run_id'], 'run-1')
        self.assertEqual(record['split'], 'test')
        self.assertEqual(record['source_version'], 'fixture-1')
        self.assertEqual(record['tolerances'], {'time_ns': 0})
        self.assertEqual(record['raw'], self.raw)

    def test_time_model_processor_and_settings_invalidate_key(self):
        keys = [describe(self.scene, 'p1', 'm1').key]
        scene = replace(self.scene, t0=101)
        keys.append(describe(scene, 'p1', 'm1').key)
        keys.append(describe(scene, 'p1', 'm2').key)
        self.teacher.processor_rev = 'processor-2'
        keys.append(describe(scene, 'p1', 'm2').key)
        self.teacher.settings['temperature'] = 0.5
        keys.append(describe(scene, 'p1', 'm2').key)
        self.assertEqual(len(set(keys)), 5)
        self.assertEqual(len(self.requests), 5)

    def test_sharing_requires_all_three_matching_inputs(self):
        describe(self.scene, 'p1', 'm1')
        base = self.requests[-1]
        candidate = SharedRepresentation(base.image_digest, base.tokens,
                                         base.execution_path, 'latent')
        for variant in (replace(candidate, image_digest='different'),
                        replace(candidate, tokens=(1,)),
                        replace(candidate, execution_path='other'), candidate):
            self.generation += 1
            self.teacher.shared = lambda scene, item=variant: item
            describe(self.scene, 'p1', 'm1')
            expected = 'latent' if variant == candidate else None
            self.assertEqual(self.requests[-1].shared_representation, expected)

    def test_disallowed_camera_and_backend_failure_are_unavailable(self):
        denied = describe(replace(self.scene, permitted=False), 'p1', 'm1')
        self.assertEqual(denied.status, 'no_image')
        self.assertEqual(self.requests, [])

        def unavailable(request):
            raise RuntimeError('synthetic backend failure')

        self.teacher.submit = unavailable
        failed = describe(self.scene, 'p1', 'm1')
        self.assertEqual(failed.status, 'backend_error')
        self.assertFalse(failed.available)

    def test_command_fields_are_never_exposed_as_claims(self):
        draft = describe(self.scene, 'p1', 'm1')
        raw = json.dumps({'steering': 1, 'speed': 20})
        self.replies[draft.request_id] = self.reply(self.requests[-1], raw)
        result = describe(self.scene, 'p1', 'm1')
        self.assertEqual(result.status, 'parse_error')
        self.assertEqual(result.raw, raw)
        self.assertFalse(hasattr(result, 'steering'))
        self.assertFalse(hasattr(result, 'speed'))


if __name__ == '__main__':
    unittest.main()
