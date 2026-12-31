"""Real PyTorch bridge importing upstream AutowareFoundation/auto_e2e reasoning modules
from tdrive/vendor/auto_e2e (commit bc7e27cdfaa961cbc6aabab8c75ea0304479e795).
"""
from __future__ import annotations

from pathlib import Path
import sys
from typing import Optional

import torch


def _ensure_auto_e2e_on_path(vendor_root: Optional[Path] = None) -> Path:
    if vendor_root is None:
        vendor_root = Path(__file__).resolve().parents[1] / "vendor"
    model_dir = (vendor_root / "auto_e2e" / "Model").resolve()
    if not model_dir.is_dir():
        raise FileNotFoundError(f"auto_e2e Model directory not found: {model_dir}")
    if str(model_dir) not in sys.path:
        sys.path.insert(0, str(model_dir))
    return model_dir


def build_upstream_horizon_head(
    *,
    visual_history_dim: int = 896,
    ego_context_dim: int = 256,
    hidden_dim: int = 256,
    vendor_root: Optional[Path] = None,
):
    """Instantiate the exact pinned upstream auto_e2e HorizonReasoningHead + DEFAULT_TAXONOMY."""
    _ensure_auto_e2e_on_path(vendor_root)
    from model_components.reasoning.horizon_reasoning_head import HorizonReasoningHead
    from model_components.reasoning.reasoning_taxonomy import DEFAULT_TAXONOMY

    head = HorizonReasoningHead(
        visual_history_dim=visual_history_dim,
        ego_context_dim=ego_context_dim,
        hidden_dim=hidden_dim,
        num_horizons=5,
        taxonomy=DEFAULT_TAXONOMY,
    )
    return head, DEFAULT_TAXONOMY


def run_upstream_horizon_probe(device: str = "cpu") -> dict:
    """Execute a forward pass on the real upstream auto_e2e HorizonReasoningHead."""
    head, taxonomy = build_upstream_horizon_head()
    head = head.to(device).eval()
    with torch.no_grad():
        vh = torch.randn(2, 896, device=device)
        ego = torch.randn(2, 256, device=device)
        pred = head(vh, ego)
    return {
        "taxonomy_groups": [g.name for g in taxonomy.groups] if isinstance(taxonomy.groups, (list, tuple)) else list(taxonomy.groups.keys()),
        "horizon_tokens_shape": list(pred.horizon_tokens.shape),
        "relation_logits_shape": list(pred.relation_to_ego_logits.shape),
        "hazard_logits_shape": list(pred.hazard_event_logits.shape),
        "confidence_shape": list(pred.confidence_logits.shape),
        "reasoning_latent_shape": list(pred.reasoning_latent.shape),
        "all_finite": bool(
            torch.isfinite(pred.relation_to_ego_logits).all()
            and torch.isfinite(pred.confidence_logits).all()
            and torch.isfinite(pred.reasoning_latent).all()
        ),
    }
