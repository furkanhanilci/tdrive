import sys
import unittest
from dataclasses import replace
from pathlib import Path
from random import Random

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'src'))

from taudrive.explain.replay import (
    Checkpoint, Claim, Intervention, Outcome, ReplayTrace, replay,
)
from taudrive.trace.events import append_event


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.decision = append_event({
            'id': 'frame', 'kind': 'camera', 'time_ns': 1,
            'config_hash': 'fixture-config', 'run_id': 'synthetic',
            'split': 'test', 'source_version': 'fixture-v1',
        }, (), 'fixture-payload')
        self.checkpoint = Checkpoint(
            [0.25], ('straight', 'offset'), ('a', 'b'), (True, True),
            {'observation': [3]}, (Claim('relevant', 'active'), Claim('unrelated', 'active')),
            seed=21, policy_version='fixture-policy',
        )
        self.rng_state = Random(self.checkpoint.seed).getstate()
        self.calls = []
        self.recorded = self.run_fixture(self.checkpoint, self.rng_state)
        self.calls.clear()
        self.trace = ReplayTrace(self.decision, self.checkpoint, self.recorded, self.run_fixture)

    def run_fixture(self, checkpoint, rng_state):
        self.calls.append((checkpoint, rng_state))
        rng = Random(0)
        rng.setstate(rng_state)
        noise = rng.random() / 10
        active = Claim('relevant', 'active') in checkpoint.claims
        probability = (0.8 if active else 0.2) + noise
        return Outcome(
            (probability, 1 - probability), 'a' if active else 'b',
            ((0.0, 0.0), (1.0, 0.0 if active else 1.0)),
            (noise, 0.0 if active else 0.1), active,
            None if active else 'fixture rejection', None if active else 'fallback',
            (0.0,),
        )

    def test_unrelated_claim_and_ineffective_status_are_negative_controls(self):
        for intervention in (Intervention('unrelated'), Intervention('relevant', 'active')):
            with self.subTest(intervention=intervention):
                effect = replay(self.trace, intervention, self.rng_state)
                self.assertTrue(effect.included)
                self.assertEqual(effect.changed_layers, ())
                self.assertEqual(effect.distribution_delta, (0.0, 0.0))
                self.assertEqual(effect.total_variation, 0.0)
                self.assertFalse(effect.proposal_changed)
                self.assertFalse(effect.command_changed)

    def test_changed_proposal_rejection_and_fallback_with_same_command(self):
        effect = replay(self.trace, Intervention('relevant'), self.rng_state)
        self.assertTrue(effect.included)
        self.assertTrue(effect.proposal_changed)
        self.assertFalse(effect.command_changed)
        self.assertAlmostEqual(effect.total_variation, 0.6)
        self.assertAlmostEqual(effect.distribution_delta[0], -0.6)
        self.assertEqual(effect.counterfactual.rejection_reason, 'fixture rejection')
        self.assertEqual(effect.counterfactual.alternative, 'fallback')
        self.assertEqual(effect.run_id, 'synthetic')
        self.assertEqual(effect.split, 'test')
        self.assertIs(effect.decision, self.decision)
        baseline_call, modified_call = self.calls
        self.assertEqual(baseline_call[1], modified_call[1])
        self.assertEqual(replace(modified_call[0], claims=self.checkpoint.claims), self.checkpoint)
        self.assertEqual(modified_call[0].claims, (Claim('unrelated', 'active'),))

    def test_unreproducible_case_is_excluded_before_intervention(self):
        trace = replace(self.trace, recorded=replace(self.recorded, selection='b', command=(1.0,)))
        effect = replay(trace, Intervention('relevant'), self.rng_state)
        self.assertFalse(effect.included)
        self.assertEqual(effect.exclusion_reason, 'baseline mismatch: selection')
        self.assertIsNone(effect.total_variation)
        self.assertIsNone(effect.counterfactual)
        self.assertEqual(len(self.calls), 1)


if __name__ == '__main__':
    unittest.main()
