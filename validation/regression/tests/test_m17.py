"""Synthetic unittest cases for M17. Run with src on the Python import path."""
import unittest
from dataclasses import replace

from taudrive.trace.events import (
    DecisionLog, DigestMismatch, DuplicateIdentity, MissingParent,
    append_event, first_difference,
)


def event(key, kind, time_ns, **extra):
    return dict(id=key, kind=kind, time_ns=time_ns, config_hash='cfg-v1', **extra)


def make_log(reader=None):
    return DecisionLog('run-1', 'episode-1', 'synthetic', 'source-v1',
                       {'position': 0.001}, digest_reader=reader)


def replay(payload='candidate-hash'):
    log = make_log()
    log.append_event(event('cam', 'camera', 1), [], 'frame-hash')
    log.append_event(event('obs', 'observation', 2), ['cam'], 'obs-hash')
    log.append_event(event('alt', 'candidate', 3, selected=True), ['obs'], payload)
    log.append_event(event('auth', 'authorization', 4, candidate_id='alt',
                           authorized=True), ['alt'], 'auth-hash')
    log.append_event(event('out', 'write', 5, candidate_id='alt'), ['auth'], 'write-hash')
    return log


class DecisionTraceTests(unittest.TestCase):
    def test_alternative_has_exactly_one_authorization(self):
        log = replay()
        self.assertEqual(log.events[-1].parents, ('auth',))
        self.assertEqual(log.events[-1].metadata['auth_id'], 'auth')
        self.assertEqual(log.cameras('out'), ('cam',))
        self.assertTrue(log.integrity_report()['ok'])
        log.append_event(event('second', 'authorization', 4, candidate_id='alt'),
                         ['alt'], 'other-auth')
        for parents in ([], ['alt'], ['auth', 'second']):
            with self.subTest(parents=parents), self.assertRaises(ValueError):
                log.append_event(event('invalid', 'write', 6), parents, 'bad')
        with self.assertRaises(ValueError):
            log.append_event(event('wrong', 'write', 6, candidate_id='other'),
                             ['auth'], 'bad')
        self.assertEqual(len(log.events), 6)

    def test_first_divergence_and_prefix(self):
        original = replay().events
        same = replay().events
        changed = replay('changed').events
        self.assertIsNone(first_difference(iter(original), iter(same)))
        self.assertEqual(first_difference(original, changed), 2)
        self.assertNotEqual(original[-1].digest, changed[-1].digest)
        self.assertEqual(first_difference(original, same[:-1]), 4)
        self.assertEqual(first_difference([], original), 0)

    def test_distinct_integrity_failures(self):
        hashes = {'cam': 'frame', 'obs': 'expected'}
        log = make_log(hashes.get)
        root = log.append_event(event('cam', 'camera', 1), [], 'frame')
        with self.assertRaises(DuplicateIdentity):
            log.append_event(event('cam', 'camera', 1), [], 'frame')
        with self.assertRaises(MissingParent):
            log.append_event(event('obs', 'observation', 2), ['absent'], 'expected')
        with self.assertRaises(DigestMismatch):
            log.append_event(event('obs', 'observation', 2), [root], 'wrong')
        with self.assertRaises(DigestMismatch):
            append_event(event('obs', 'observation', 2),
                         [replace(root, payload_hash='tampered')], 'expected')
        report = log.integrity_report()
        self.assertFalse(report['ok'])
        self.assertEqual([row[1] for row in report['errors']],
                         ['DuplicateIdentity', 'MissingParent', 'DigestMismatch'])
        self.assertEqual(log.events, (root,))

    def test_checkpoint_snapshot_and_injected_export(self):
        log = make_log()
        log.append_event(event('cam', 'camera', 1), [], 'frame')
        state = {'gru': 'gru-hash', 'rng': [2, 3],
                 'candidate_order': ['a', 'b'], 'mask': [True, False]}
        trace = log.append_event(event('cp', 'checkpoint', 2, replay=state,
            tensors=[{'ref': 'synthetic:gru', 'shape': [1, 8],
                      'dtype': 'float32', 'hash': 'gru-hash'}]), ['cam'], 'state')
        state['rng'][0] = 99
        self.assertEqual(trace.metadata['replay']['rng'], [2, 3])
        rows, replay_data, report = log.export(lambda *parts: parts)
        self.assertEqual(len(rows), 2)
        self.assertEqual(replay_data['checkpoints'][0]['digest'], trace.digest)
        self.assertEqual(report['context']['split'], 'synthetic')
        self.assertEqual(report['context']['tolerances'], {'position': 0.001})
        rows[1]['event']['replay']['mask'][0] = False
        self.assertTrue(trace.metadata['replay']['mask'][0])

    def test_rejected_path_and_selected_unwritten_candidate(self):
        log = make_log()
        log.append_event(event('cam', 'camera', 1), [], 'frame')
        log.append_event(event('alt', 'candidate', 2, selected=True), ['cam'], 'candidate')
        denied = log.append_event(event('denied', 'authorization', 3,
            candidate_id='alt', authorized=False, reason='masked'), ['alt'], 'denial')
        self.assertEqual(denied.reason, 'masked')
        with self.assertRaises(ValueError):
            log.append_event(event('out', 'write', 4), ['denied'], 'command')
        self.assertEqual(log.integrity_report()['selected_not_written'], ['alt'])
        self.assertEqual(log.events[-1], denied)

    def test_invalid_lineage_and_canonical_metadata(self):
        root = append_event(event('cam', 'camera', 5), [], 'frame')
        with self.assertRaises(ValueError):
            append_event(event('early', 'observation', 4), [root], 'obs')
        with self.assertRaises(DuplicateIdentity):
            append_event(event('dup', 'observation', 6), [root, root], 'obs')
        with self.assertRaises(MissingParent):
            append_event(event('orphan', 'candidate', 6), [], 'candidate')
        a = append_event(event('obs', 'observation', 6, info={'b': 2, 'a': 1}), [root], 'obs')
        b = append_event(event('obs', 'observation', 6, info={'a': 1, 'b': 2}), [root], 'obs')
        self.assertEqual(a.digest, b.digest)


if __name__ == '__main__':
    unittest.main()
