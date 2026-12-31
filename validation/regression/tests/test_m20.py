"""Synthetic M20 contract tests. Run with src on PYTHONPATH."""
import unittest
from dataclasses import replace
from unittest.mock import Mock

from taudrive.baselines.registry import (
    AllowedInputs, BaselineSpec, ComparisonProtocol, NativeResult,
    SharedEvaluator, adapt_baseline,
)
from taudrive.policy.residual import Pose


class BaselineAdapterTests(unittest.TestCase):
    def setUp(self):
        self.poses = (Pose(0, 0, 0, 1, 0), Pose(2, 2, 0, 1, 0))
        self.commands = ((0.0, 0.0), (0.0, 0.0))
        self.native = NativeResult(self.commands, {'completion': 1.0}, {'calls': 1})
        self.runner = Mock(return_value=self.native)
        self.rollout = Mock(return_value=self.poses)
        self.evaluator = Mock(return_value={'distance': 2.0})
        self.spec = BaselineSpec(
            'C3', 'Synthetic AutoE2E', 'fixture-v1', frozenset({'front'}),
            frozenset({'front'}), None, 'acceleration_curvature', 2.0,
            'native follower', self.runner, rollout=self.rollout,
        )
        protocol = ComparisonProtocol('run-1', 'fixture', 'equal_k', 2.0, {'k': 4})
        self.inputs = AllowedInputs({'front': 'fixture-frame', 'rear': 'private'},
                                    protocol, shared=SharedEvaluator('NMPC', self.evaluator))

    def test_native_and_adapter_agree_on_same_fixture(self):
        payload = {'sensors': {'front': 'fixture-frame'}}
        direct = self.runner(payload, self.inputs.protocol.budget)
        expected_poses = self.rollout(direct.output)
        self.runner.reset_mock()
        self.rollout.reset_mock()

        result = adapt_baseline(self.spec, self.inputs)

        self.runner.assert_called_once_with(payload, self.inputs.protocol.budget)
        self.rollout.assert_called_once_with(direct.output)
        self.evaluator.assert_called_once_with(expected_poses)
        self.assertEqual(result.native_panel, direct)
        self.assertEqual(result.trajectory, expected_poses)
        self.assertEqual(result.shared_panel, {'distance': 2.0})
        self.assertEqual(result.comparison_row['compute'], {'calls': 1})

    def test_missing_sensor_blocks_native_and_shared_evaluation(self):
        result = adapt_baseline(self.spec, replace(self.inputs, sensors={'rear': 'fixture'}))
        self.assertEqual(result.compatibility_differences, ('unsupported_sensor:front',))
        self.assertIsNone(result.native_panel)
        self.assertIsNone(result.shared_panel)
        self.runner.assert_not_called()
        self.evaluator.assert_not_called()

    def test_unsupported_horizon_preserves_native_metrics(self):
        protocol = replace(self.inputs.protocol, horizon=3.0)
        result = adapt_baseline(self.spec, replace(self.inputs, protocol=protocol))
        self.assertEqual(result.compatibility_differences, ('unsupported_horizon',))
        self.assertEqual(result.native_panel.metrics, {'completion': 1.0})
        self.assertIsNone(result.shared_panel)
        self.rollout.assert_not_called()
        self.evaluator.assert_not_called()

    def test_control_only_privileged_agent_has_native_panel(self):
        spec = replace(self.spec, baseline_id='full-autoware', output_kind='control',
                       rollout=None, map_access='hd')
        result = adapt_baseline(spec, replace(self.inputs, maps={'hd': 'fixture-map'}))
        self.assertEqual(result.access_panel, 'privileged')
        self.assertEqual(result.compatibility_differences, ('control_only',))
        self.assertEqual(result.native_panel, self.native)
        self.assertIsNone(result.trajectory)
        self.assertIsNone(result.shared_panel)
        self.evaluator.assert_not_called()


if __name__ == '__main__':
    unittest.main()
