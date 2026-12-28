"""Real PyTorch + TorchRL hybrid categorical/squashed-Gaussian PPO + CVaR tests (04_Ogrenme.md §5-§6)."""
from __future__ import annotations

import unittest

import torch

from taudrive.policy.ppo_cvar import (
    CVaRLagrangianState,
    HybridPPOConfig,
    HybridRiskPolicy,
    ppo_cvar_loss,
    squashed_gaussian_log_prob,
)


class TestHybridPPOCVaR(unittest.TestCase):
    def setUp(self) -> None:
        torch.manual_seed(42)
        self.cfg = HybridPPOConfig()
        self.policy = HybridRiskPolicy(self.cfg)

    def test_unchanged_policy_importance_ratio_is_unity(self) -> None:
        bsz, k, c = 8, 6, 3
        cands = torch.randn(bsz, k, self.cfg.candidate_dim)
        mask = torch.ones(bsz, k, dtype=torch.bool)
        mask[0, -1] = False
        claims = torch.randn(bsz, c, self.cfg.claim_dim)
        fb = torch.randn(bsz, self.cfg.feedback_dim)

        out = self.policy.act(cands, mask, claims, fb)
        ev = self.policy.evaluate_actions(cands, mask, claims, fb, out["j"], out["z"])
        ratio = torch.exp(ev["logp"] - out["logp"])
        self.assertTrue(torch.allclose(ratio, torch.ones_like(ratio), atol=1e-5))

    def test_all_masked_cycle_produces_no_nan_and_excluded_from_actor(self) -> None:
        bsz, k, c = 4, 6, 2
        cands = torch.randn(bsz, k, self.cfg.candidate_dim)
        mask = torch.ones(bsz, k, dtype=torch.bool)
        mask[2, :] = False  # completely masked cycle
        claims = torch.randn(bsz, c, self.cfg.claim_dim)
        fb = torch.zeros(bsz, self.cfg.feedback_dim)

        out = self.policy.act(cands, mask, claims, fb)
        self.assertFalse(bool(out["actor_eligible"][2]))
        self.assertEqual(int(out["j"][2]), -1)
        self.assertTrue(torch.isfinite(out["logp"]).all())
        self.assertTrue(torch.isfinite(out["action"]).all())

        batch = {
            "candidates": cands,
            "cand_mask": mask,
            "claims": claims,
            "feedback": fb,
            "j": out["j"].detach(),
            "z": out["z"].detach(),
            "old_logp": out["logp"].detach(),
            "actor_eligible": out["actor_eligible"].detach(),
            "reward_adv": torch.randn(bsz),
            "tail_adv": torch.randn(bsz),
            "reward_return": torch.randn(bsz),
            "tail_return": torch.rand(bsz),
        }
        cvar = CVaRLagrangianState(alpha=0.90, cost_limit_d=0.25)
        loss, metrics = ppo_cvar_loss(self.policy, batch, cvar)
        loss.backward()
        self.assertTrue(torch.isfinite(loss))
        self.assertAlmostEqual(metrics["mean_ratio"], 1.0, places=5)
        self.assertAlmostEqual(metrics["eligible_fraction"], 0.75, places=5)

    def test_squashed_gaussian_saturation_remains_finite_and_bounded(self) -> None:
        z = torch.tensor([[-50.0, 50.0, 0.0, 100.0, -100.0, 1.0, -1.0, 10.0]])
        mean = torch.zeros_like(z)
        log_std = torch.zeros_like(z)
        bounds = torch.tensor([[2.0, 0.5] * 4])
        action, log_jac, logp = squashed_gaussian_log_prob(z, mean, log_std, bounds)
        self.assertTrue(torch.isfinite(log_jac).all())
        self.assertTrue(torch.isfinite(logp).all())
        self.assertTrue((torch.abs(action) <= bounds + 1e-6).all())

    def test_cvar_lagrangian_update_increases_lambda_on_tail_violation(self) -> None:
        cvar = CVaRLagrangianState(alpha=0.90, cost_limit_d=0.5, lr_eta=0.1, lr_lambda=0.1, eta_init=0.0, lambda_init=0.0)
        costs = torch.tensor([0.0] * 9 + [10.0])  # mean=1.0, CVaR_0.9=10.0 > 0.5
        stats = cvar.update(costs)
        self.assertGreater(stats["cvar"], 0.5)
        self.assertGreater(stats["lambda"], 0.0)
        self.assertEqual(stats["tail_count"], 1)


if __name__ == "__main__":
    unittest.main(verbosity=2)
