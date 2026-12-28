"""Synthetic unittest cases for tests/test_m11.py. Run with src on sys.path."""
import math
import unittest
from dataclasses import replace
from types import SimpleNamespace
from unittest.mock import Mock, patch

from taudrive.policy.selector import (
    Feedback, Metadata, Selector, Weights, clipped_actor_loss, select,
    validation_report,
)


def candidates(mask=(True, False, True), decision_ns=100):
    rows = tuple(SimpleNamespace(
        key=('synthetic', i), feasible=allowed,
        standardized={'progress': float(i), 'clearance': 1.0 - i,
                      'uncertainty': 0.3 * i},
        cost=float(i) if allowed else None,
        modes=(SimpleNamespace(track_id=i, identity=None),))
        for i, allowed in enumerate(mask))
    return SimpleNamespace(rows=rows, feasible_mask=mask, decision_ns=decision_ns)


def grounded_claim():
    return SimpleNamespace(status='SUPPORTED', confidence=0.8, actor_id=2,
                           evidence=(SimpleNamespace(family='synthetic', visible=True),))


class SelectorTests(unittest.TestCase):
    def setUp(self):
        self.features = candidates()
        self.claims = (grounded_claim(),)
        self.feedback = Feedback(tracking=0.3, intervention=1.0,
                                 metadata=Metadata('run-1', 'train', 'fixture-v1'))
        self.policy = Selector(draw=lambda: 0.25)

    def test_unchanged_joint_policy_ratio_is_one_without_resampling(self):
        step, h = self.policy.select(self.features, self.claims, self.feedback, 0.4)
        self.assertEqual(step.h_initial, 0.4)
        self.assertEqual(h, step.h_next)
        self.assertEqual(step.behavior_version, self.policy.weights.version)
        self.assertEqual(step.key, self.features.rows[step.index].key)
        self.assertAlmostEqual(math.exp(step.logp), step.probabilities[step.index])
        self.policy.draw = Mock(side_effect=AssertionError('unexpected sampling'))
        ratio = self.policy.importance_ratio(step, self.features, self.claims,
                                             self.feedback, old_m12_logp=-0.7,
                                             new_m12_logp=-0.7)
        self.assertEqual(ratio, 1.0)
        changed = self.policy.importance_ratio(step, self.features, self.claims,
                                               self.feedback, old_m12_logp=-0.7,
                                               new_m12_logp=-0.2)
        self.assertAlmostEqual(changed, math.exp(0.5))
        self.policy.draw.assert_not_called()

    def test_episode_boundary_resets_memory_and_previous_feedback(self):
        start = replace(self.feedback, episode_start=True)
        a, ha = self.policy.select(self.features, self.claims, start, 0.95)
        b, hb = self.policy.select(self.features, self.claims,
                                   replace(start, tracking=0.0, intervention=0.0), None)
        self.assertEqual(a.h_initial, 0.0)
        self.assertEqual(ha, hb)
        self.assertEqual(a.probabilities, b.probabilities)
        continued, hc = self.policy.select(self.features, self.claims, self.feedback, 0.95)
        self.assertEqual(continued.h_initial, 0.95)
        self.assertNotEqual(hc, ha)

    def test_all_masked_skips_normalization_and_sampling_and_preserves_cost(self):
        draw = Mock(side_effect=AssertionError('unexpected sampling'))
        events = []
        policy = Selector(draw=draw, emit=events.append)
        feedback = replace(self.feedback, cycle_cost=12.0)
        with patch('taudrive.policy.selector._softmax',
                   side_effect=AssertionError('unexpected normalization')):
            step, h = policy.select(candidates((False, False)), self.claims, feedback, 0.2)
            empty, _ = policy.select(candidates((), 101), (), feedback, h)
        draw.assert_not_called()
        self.assertEqual(len(events), 2)
        self.assertEqual(events[0].destination, 'M13')
        self.assertEqual(events[0], step.event)
        self.assertEqual(step.probabilities, (0.0, 0.0))
        self.assertEqual(empty.probabilities, ())
        self.assertIsNone(step.index)
        self.assertIsNone(step.logp)
        self.assertFalse(step.actor_eligible)
        self.assertEqual(step.cycle_cost, 12.0)
        self.assertTrue(all(math.isfinite(x) for x in
                            (*step.context, h, step.reward_value, step.tail_cost_value)))
        self.assertIsNone(policy.importance_ratio(step, candidates((False, False)), (),
                                                  feedback, old_m12_logp=0.0,
                                                  new_m12_logp=0.0))
        self.assertIsNone(clipped_actor_loss(None, 1, 1, risk_weight=0.5))

    def test_invalid_candidates_never_receive_mass(self):
        for u in (0.0, 0.25, 0.999999999999):
            policy = Selector(draw=lambda: u)
            step, _ = policy.select(self.features, self.claims, self.feedback, None)
            self.assertEqual(step.probabilities[1], 0.0)
            self.assertAlmostEqual(sum(step.probabilities), 1.0)
            self.assertIn(step.index, (0, 2))
        single, _ = select(candidates((False, True, False)), (), self.feedback, None)
        self.assertEqual(single.probabilities, (0.0, 1.0, 0.0))
        self.assertEqual(single.index, 1)

    def test_supervised_ranking_improves_expert_probability(self):
        before = self.policy.evaluate(self.features, self.claims, self.feedback, 0.0)
        loss = self.policy.supervised_step(self.features, self.claims, self.feedback,
                                           0.0, 2, learning_rate=0.2, version='trained-v2')
        after = self.policy.evaluate(self.features, self.claims, self.feedback, 0.0)
        self.assertAlmostEqual(loss, -math.log(before.probabilities[2]))
        self.assertGreater(after.probabilities[2], before.probabilities[2])
        self.assertEqual(self.policy.weights.version, 'trained-v2')
        self.assertEqual(after.reward_value, before.reward_value)
        self.assertEqual(after.tail_cost_value, before.tail_cost_value)
        with self.assertRaises(ValueError):
            self.policy.supervised_step(self.features, (), self.feedback, None, 1,
                                        learning_rate=0.1, version='trained-v3')
        with self.assertRaises(ValueError):
            self.policy.supervised_step(self.features, (), replace(self.feedback,
                metadata=Metadata('run-1', 'test', 'fixture-v1')), None, 2,
                learning_rate=0.1, version='trained-v3')

    def test_report_includes_failed_cycle_in_upper_tail(self):
        good, _ = self.policy.select(self.features, (), replace(self.feedback, cycle_cost=2), None)
        bad, _ = self.policy.select(candidates((False,), 101), (),
                                    replace(self.feedback, cycle_cost=10), None)
        report = validation_report(self.policy.weights, (good, bad), (0.0, 0.5, 0.9))
        self.assertEqual(report.metadata, self.feedback.metadata)
        self.assertEqual(report.weights, self.policy.weights)
        self.assertEqual(report.mask_checks, ((100, True), (101, True)))
        self.assertEqual(report.actor_exclusions, ((101, 'NO_FEASIBLE_CANDIDATE'),))
        self.assertAlmostEqual(report.risk_curve[0][1], 6.0)
        self.assertAlmostEqual(report.risk_curve[1][1], 10.0)
        self.assertAlmostEqual(report.risk_curve[2][1], 10.0)

    def test_attention_and_separate_value_heads(self):
        plain = self.policy.evaluate(self.features, (), self.feedback, None)
        grounded = self.policy.evaluate(self.features, self.claims, self.feedback, None)
        self.assertNotEqual(plain.probabilities, grounded.probabilities)
        self.assertGreater(grounded.vectors[2][9], grounded.vectors[0][9])
        other = Selector(replace(Weights(), reward=(0.0,) * 12))
        changed = other.evaluate(self.features, self.claims, self.feedback, None)
        self.assertEqual(changed.reward_value, 0.0)
        self.assertEqual(changed.tail_cost_value, grounded.tail_cost_value)
        self.assertEqual(changed.probabilities, grounded.probabilities)

    def test_ppo_clipping_and_replay_support_guard(self):
        self.assertAlmostEqual(clipped_actor_loss(2.0, 2.0, 1.0, risk_weight=0.5), -1.8)
        self.assertAlmostEqual(clipped_actor_loss(0.1, -1.0, 0.0, risk_weight=0.5), 0.8)
        step, _ = self.policy.select(self.features, (), self.feedback, None)
        with self.assertRaises(ValueError):
            self.policy.importance_ratio(step, candidates((True, True, True)), (),
                                         self.feedback, old_m12_logp=0.0, new_m12_logp=0.0)


if __name__ == '__main__':
    unittest.main()
