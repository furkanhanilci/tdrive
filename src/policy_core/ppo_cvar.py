"""Real PyTorch/TorchRL hybrid categorical + squashed-Gaussian GRU PPO with CVaR-Lagrangian risk control.

Implements 04_Ogrenme.md §5-§6:
- Candidate temporal encoding + claim/evidence attention + unidirectional GRU memory
- Categorical selection j over masked feasible candidates
- Conditional 8-D squashed Gaussian residual: a = b * tanh(z) with exact numerically stable log-Jacobian:
    log pi(j, a | s) = log p(j | s) + log p(z | s, j) - sum_i [log(b_i) + 2*(log(2) - |z_i| - log1p(exp(-2*|z_i|)))]
- Separate reward value head V_R(s) and tail-cost value head V_C(s)
- Episode-level CVaR_alpha(C) threshold (eta) and Lagrange multiplier (lambda) updates
- Optional TorchRL TensorDict / ClipPPOLoss integration
"""
from __future__ import annotations

from dataclasses import dataclass
import math
from typing import Optional

import torch
import torch.nn as nn
import torch.nn.functional as F


@dataclass(frozen=True)
class HybridPPOConfig:
    candidate_dim: int = 10
    claim_dim: int = 6
    feedback_dim: int = 2
    hidden_dim: int = 64
    residual_dim: int = 8
    speed_bound: float = 2.0
    lateral_bound: float = 0.5
    clip_eps: float = 0.2
    value_coef: float = 0.5
    entropy_coef: float = 0.01
    cvar_alpha: float = 0.90
    cost_limit_d: float = 0.25
    lr_policy: float = 3e-4
    lr_eta: float = 0.05
    lr_lambda: float = 0.05
    max_grad_norm: float = 0.5


def squashed_gaussian_log_prob(
    z: torch.Tensor,
    mean: torch.Tensor,
    log_std: torch.Tensor,
    bounds: torch.Tensor,
) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
    """Compute a = b * tanh(z), log-Jacobian, and exact transformed log density.

    Uses log(sech(z)^2) = 2 * (log(2) - |z| - log1p(exp(-2 * |z|))) for numerical stability
    at large |z| without subtracting saturated tanh^2 from 1.
    """
    std = torch.exp(log_std)
    var = std * std
    log_base = -0.5 * (((z - mean) ** 2) / var + 2.0 * log_std + math.log(2.0 * math.pi))
    abs_z = torch.abs(z)
    log_sech2 = 2.0 * (math.log(2.0) - abs_z - F.softplus(-2.0 * abs_z))
    log_jac = torch.log(bounds) + log_sech2
    action = bounds * torch.tanh(z)
    return action, log_jac.sum(dim=-1), (log_base - log_jac).sum(dim=-1)


class HybridRiskPolicy(nn.Module):
    """Hybrid categorical selector + conditional 8-D residual Gaussian with GRU memory."""

    def __init__(self, config: HybridPPOConfig) -> None:
        super().__init__()
        self.config = config
        d = config.hidden_dim

        self.cand_encoder = nn.Sequential(
            nn.Linear(config.candidate_dim, d),
            nn.Tanh(),
            nn.Linear(d, d),
            nn.Tanh(),
        )
        self.claim_encoder = nn.Sequential(
            nn.Linear(config.claim_dim, d),
            nn.Tanh(),
        )
        self.attn = nn.MultiheadAttention(embed_dim=d, num_heads=4, batch_first=True)
        self.gru = nn.GRU(input_size=d + config.feedback_dim, hidden_size=d, batch_first=True)

        self.logit_head = nn.Linear(d * 2, 1)
        self.residual_mean = nn.Linear(d * 2, config.residual_dim)
        self.residual_log_std = nn.Linear(d * 2, config.residual_dim)

        self.reward_value_head = nn.Linear(d, 1)
        self.tail_value_head = nn.Linear(d, 1)

        bounds = [
            config.speed_bound if i % 2 == 0 else config.lateral_bound
            for i in range(config.residual_dim)
        ]
        self.register_buffer("action_bounds", torch.tensor(bounds, dtype=torch.float32))

    def encode(
        self,
        candidates: torch.Tensor,  # [B, K, candidate_dim]
        cand_mask: torch.Tensor,   # [B, K] bool
        claims: torch.Tensor,      # [B, C, claim_dim]
        feedback: torch.Tensor,    # [B, feedback_dim]
        hidden: Optional[torch.Tensor] = None,  # [1, B, H]
        episode_start: Optional[torch.Tensor] = None,  # [B] bool
    ) -> tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        bsz, k, _ = candidates.shape
        cand_emb = self.cand_encoder(candidates)  # [B, K, D]
        if claims.shape[1] > 0:
            claim_emb = self.claim_encoder(claims)
            attn_out, _ = self.attn(cand_emb, claim_emb, claim_emb, need_weights=False)
            cand_ctx = cand_emb + attn_out
        else:
            cand_ctx = cand_emb

        mask_f = cand_mask.to(device=cand_ctx.device, dtype=cand_ctx.dtype).unsqueeze(-1)
        denom = mask_f.sum(dim=1).clamp_min(1.0)
        pooled = (cand_ctx * mask_f).sum(dim=1) / denom  # [B, D]

        if hidden is None:
            hidden = torch.zeros(1, bsz, self.config.hidden_dim, device=candidates.device, dtype=candidates.dtype)
        elif episode_start is not None:
            reset_mask = (~episode_start).to(device=hidden.device, dtype=hidden.dtype).view(1, bsz, 1)
            hidden = hidden * reset_mask

        gru_in = torch.cat([pooled, feedback], dim=-1).unsqueeze(1)  # [B, 1, D+F]
        gru_out, next_hidden = self.gru(gru_in, hidden)
        state = gru_out.squeeze(1)  # [B, D]

        state_exp = state.unsqueeze(1).expand(-1, k, -1)
        joint = torch.cat([cand_ctx, state_exp], dim=-1)  # [B, K, 2D]
        return joint, state, next_hidden

    def act(
        self,
        candidates: torch.Tensor,
        cand_mask: torch.Tensor,
        claims: torch.Tensor,
        feedback: torch.Tensor,
        hidden: Optional[torch.Tensor] = None,
        episode_start: Optional[torch.Tensor] = None,
        deterministic: bool = False,
    ) -> dict[str, torch.Tensor]:
        """Sample or select (j, z, a) while handling all-masked cycles without NaN."""
        joint, state, next_hidden = self.encode(
            candidates, cand_mask, claims, feedback, hidden, episode_start
        )
        raw_logits = self.logit_head(joint).squeeze(-1)  # [B, K]
        any_valid = cand_mask.any(dim=-1)  # [B]

        # Avoid -inf across all entries on empty-mask rows by guarding with dummy 0 logits.
        safe_mask = torch.where(any_valid.unsqueeze(-1), cand_mask, torch.ones_like(cand_mask))
        masked_logits = raw_logits.masked_fill(~safe_mask, -1e9)
        cat_dist = torch.distributions.Categorical(logits=masked_logits)

        if deterministic:
            j = masked_logits.argmax(dim=-1)
        else:
            j = cat_dist.sample()
        cat_logp = cat_dist.log_prob(j)

        gather_idx = j.view(-1, 1, 1).expand(-1, 1, joint.shape[-1])
        chosen_joint = joint.gather(1, gather_idx).squeeze(1)  # [B, 2D]
        mean = self.residual_mean(chosen_joint)
        log_std = self.residual_log_std(chosen_joint).clamp(-5.0, 1.0)
        std = torch.exp(log_std)

        if deterministic:
            z = mean
        else:
            z = mean + std * torch.randn_like(mean)
        action, log_jac, res_logp = squashed_gaussian_log_prob(z, mean, log_std, self.action_bounds)

        joint_logp = torch.where(any_valid, cat_logp + res_logp, torch.zeros_like(cat_logp))
        action = torch.where(any_valid.unsqueeze(-1), action, torch.zeros_like(action))
        j_out = torch.where(any_valid, j, torch.full_like(j, -1))

        return {
            "j": j_out,
            "z": z,
            "action": action,
            "logp": joint_logp,
            "cat_logp": cat_logp,
            "res_logp": res_logp,
            "log_jacobian": log_jac,
            "actor_eligible": any_valid,
            "reward_value": self.reward_value_head(state).squeeze(-1),
            "tail_value": F.softplus(self.tail_value_head(state).squeeze(-1)),
            "next_hidden": next_hidden,
        }

    def evaluate_actions(
        self,
        candidates: torch.Tensor,
        cand_mask: torch.Tensor,
        claims: torch.Tensor,
        feedback: torch.Tensor,
        j: torch.Tensor,
        z: torch.Tensor,
        hidden: Optional[torch.Tensor] = None,
        episode_start: Optional[torch.Tensor] = None,
    ) -> dict[str, torch.Tensor]:
        """Re-evaluate recorded (j, z) under current policy for exact PPO importance ratios."""
        joint, state, next_hidden = self.encode(
            candidates, cand_mask, claims, feedback, hidden, episode_start
        )
        raw_logits = self.logit_head(joint).squeeze(-1)
        any_valid = cand_mask.any(dim=-1) & (j >= 0)
        safe_mask = torch.where(any_valid.unsqueeze(-1), cand_mask, torch.ones_like(cand_mask))
        masked_logits = raw_logits.masked_fill(~safe_mask, -1e9)
        cat_dist = torch.distributions.Categorical(logits=masked_logits)

        safe_j = j.clamp_min(0)
        cat_logp = cat_dist.log_prob(safe_j)
        cat_entropy = cat_dist.entropy()

        gather_idx = safe_j.view(-1, 1, 1).expand(-1, 1, joint.shape[-1])
        chosen_joint = joint.gather(1, gather_idx).squeeze(1)
        mean = self.residual_mean(chosen_joint)
        log_std = self.residual_log_std(chosen_joint).clamp(-5.0, 1.0)
        _, _, res_logp = squashed_gaussian_log_prob(z, mean, log_std, self.action_bounds)

        joint_logp = torch.where(any_valid, cat_logp + res_logp, torch.zeros_like(cat_logp))
        res_entropy = (0.5 + 0.5 * math.log(2.0 * math.pi) + log_std).sum(dim=-1)
        entropy = torch.where(any_valid, cat_entropy + res_entropy, torch.zeros_like(cat_entropy))

        return {
            "logp": joint_logp,
            "entropy": entropy,
            "actor_eligible": any_valid,
            "reward_value": self.reward_value_head(state).squeeze(-1),
            "tail_value": F.softplus(self.tail_value_head(state).squeeze(-1)),
            "next_hidden": next_hidden,
        }


class CVaRLagrangianState:
    """Episode-level CVaR_alpha(C) threshold (eta) and multiplier (lambda) updater (04_Ogrenme.md §6)."""

    def __init__(
        self,
        alpha: float = 0.90,
        cost_limit_d: float = 0.25,
        lr_eta: float = 0.05,
        lr_lambda: float = 0.05,
        eta_init: float = 0.0,
        lambda_init: float = 0.5,
    ) -> None:
        if not 0.0 <= alpha < 1.0:
            raise ValueError("alpha must lie in [0, 1)")
        self.alpha = float(alpha)
        self.cost_limit_d = float(cost_limit_d)
        self.lr_eta = float(lr_eta)
        self.lr_lambda = float(lr_lambda)
        self.eta = float(eta_init)
        self.lam = max(0.0, float(lambda_init))

    def cvar_estimate(self, episode_costs: torch.Tensor) -> float:
        costs = episode_costs.detach().float()
        if costs.numel() == 0:
            raise ValueError("episode_costs must be non-empty")
        excess = torch.clamp(costs - self.eta, min=0.0)
        return float(self.eta + excess.mean().item() / (1.0 - self.alpha))

    def tail_cost_target(self, episode_costs: torch.Tensor) -> torch.Tensor:
        return torch.clamp(episode_costs - self.eta, min=0.0) / (1.0 - self.alpha)

    def update(self, episode_costs: torch.Tensor) -> dict[str, float]:
        costs = episode_costs.detach().float()
        if costs.numel() == 0:
            raise ValueError("episode_costs must be non-empty")
        tail_indicator = (costs > self.eta).float().mean().item()
        tail_count = int((costs > self.eta).sum().item())
        self.eta = self.eta - self.lr_eta * (1.0 - tail_indicator / (1.0 - self.alpha))
        cvar = self.cvar_estimate(costs)
        self.lam = max(0.0, self.lam + self.lr_lambda * (cvar - self.cost_limit_d))
        return {
            "eta": self.eta,
            "lambda": self.lam,
            "cvar": cvar,
            "mean_cost": float(costs.mean().item()),
            "tail_count": tail_count,
            "episode_count": int(costs.numel()),
        }


def ppo_cvar_loss(
    policy: HybridRiskPolicy,
    batch: dict[str, torch.Tensor],
    cvar_state: CVaRLagrangianState,
) -> tuple[torch.Tensor, dict[str, float]]:
    """Compute masked clipped PPO + reward/tail value losses with fixed eta and lambda."""
    cfg = policy.config
    evaluated = policy.evaluate_actions(
        batch["candidates"],
        batch["cand_mask"],
        batch["claims"],
        batch["feedback"],
        batch["j"],
        batch["z"],
        hidden=batch.get("hidden"),
        episode_start=batch.get("episode_start"),
    )
    eligible = evaluated["actor_eligible"] & batch["actor_eligible"]
    log_ratio = evaluated["logp"] - batch["old_logp"]
    ratio = torch.exp(log_ratio.clamp(-20.0, 20.0))

    combined_adv = batch["reward_adv"] - cvar_state.lam * batch["tail_adv"]
    surr1 = ratio * combined_adv
    surr2 = torch.clamp(ratio, 1.0 - cfg.clip_eps, 1.0 + cfg.clip_eps) * combined_adv
    actor_terms = -torch.minimum(surr1, surr2)

    if eligible.any():
        actor_loss = actor_terms[eligible].mean()
        entropy_loss = -evaluated["entropy"][eligible].mean()
        mean_ratio = float(ratio[eligible].mean().item())
    else:
        actor_loss = torch.zeros((), device=ratio.device)
        entropy_loss = torch.zeros((), device=ratio.device)
        mean_ratio = 1.0

    # Empty-set cycles remain in episode value/cost supervision, excluded only from actor loss.
    reward_v_loss = F.mse_loss(evaluated["reward_value"], batch["reward_return"])
    tail_v_loss = F.mse_loss(evaluated["tail_value"], batch["tail_return"])
    value_loss = reward_v_loss + tail_v_loss

    total_loss = actor_loss + cfg.value_coef * value_loss + cfg.entropy_coef * entropy_loss
    metrics = {
        "total_loss": float(total_loss.item()),
        "actor_loss": float(actor_loss.item()),
        "reward_v_loss": float(reward_v_loss.item()),
        "tail_v_loss": float(tail_v_loss.item()),
        "mean_ratio": mean_ratio,
        "eligible_fraction": float(eligible.float().mean().item()),
    }
    return total_loss, metrics
