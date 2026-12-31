"""Synthetic M19 tests. Run with PYTHONPATH=src python -m unittest discover -s tests -p test_m19.py."""
import unittest

from taudrive.evaluation.metrics import Prediction, Protocol, Run, Score, evaluate


class EvaluationTests(unittest.TestCase):
    def test_missing_crashed_and_unsupported_runs(self):
        manifest = [
            Run(name, 'fixture', 'v1', 'test', 'A', name, 0,
                unsupported_reason='sensor_unavailable' if name == 'unsupported' else None)
            for name in ('success', 'failure', 'missing', 'crash', 'unsupported')
        ]
        predictions = {
            'success': Prediction(True), 'failure': Prediction(False),
            'crash': Prediction(failure_reason='simulator_exit'),
            'unexpected': Prediction(True),
        }
        protocol = Protocol({('fixture', 'v1'): lambda run, payload, cache: Score(payload)})
        result = evaluate(manifest, predictions, protocol)
        summary, = result.summaries
        self.assertEqual((summary['expected'], summary['found'], summary['completed']), (5, 3, 2))
        self.assertEqual((summary['successes'], summary['success_denominator']), (1, 4))
        self.assertEqual(summary['success_rate'], 0.25)
        self.assertEqual(summary['reasons'], {
            ('missing', 'prediction_missing'): 1,
            ('crashed', 'simulator_exit'): 1,
            ('unsupported', 'sensor_unavailable'): 1,
        })
        self.assertEqual(result.unexpected_predictions, ('unexpected',))

    def test_versioned_caches_and_clustered_pairs(self):
        caches = {}

        def score(run, payload, cache):
            self.assertIs(caches.setdefault(run.source_version, cache), cache)
            return Score(True, {'progress': payload})

        versions = ('v1', 'v2')
        manifest = [
            Run(f'{version}-{method}-{route}-{seed}', 'fixture', version, 'test', method, route, seed)
            for version in versions for method in ('A', 'B')
            for route, seed in (('r1', 0), ('r1', 1), ('r2', 0), ('missing', 0))
        ]
        predictions = {
            run.run_id: Prediction(2 if run.method == 'B' else 0) for run in manifest
            if (run.route, run.method) != ('missing', 'B')
        }
        protocol = Protocol({('fixture', version): score for version in versions},
                            comparisons=(('A', 'B'),), bootstrap_samples=50)
        result = evaluate(manifest, predictions, protocol)
        self.assertIsNot(caches['v1'], caches['v2'])
        self.assertEqual(len(result.comparisons), 2)
        for comparison in result.comparisons:
            self.assertEqual(comparison['expected_pairs'], 4)
            self.assertEqual(comparison['eligible_pairs'], 3)
            self.assertEqual(comparison['exclusions'], (
                (('missing', 0), (('B', 'missing', 'prediction_missing'),)),
            ))
            self.assertEqual(comparison['estimates']['metric:progress'], {
                'pairs': 3, 'clusters': 2, 'mean_delta': 2.0, 'ci95': (2.0, 2.0),
            })


if __name__ == '__main__':
    unittest.main()
