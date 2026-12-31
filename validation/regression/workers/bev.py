"""M02 Independent BEV / Visual Evidence Worker (UniAD-Tiny / Bench2DriveZoo adapter)."""
from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass
from typing import Any, Callable, Optional


@dataclass
class BEVEvidenceModel:
    """Model adapter implementing M02 infer(scene, history) and finish(raw).

    Preserves primary model output invariance whether evidence export is enabled or disabled.
    """

    source_provider: Callable[[Any, tuple], dict[str, Any]]
    checkpoint_path: Optional[str] = None

    def infer(self, scene: Any, history: tuple) -> dict[str, Any]:
        return dict(self.source_provider(scene, history))

    def finish(self, raw: dict[str, Any]) -> dict[str, Any]:
        # Primary output depends strictly on raw['primary'], independent of M02 export hooks.
        return dict(raw.get("primary", {"status": "ok", "t0": raw.get("t0", 0)}))


def default_signal_adapters(signal_records: list[dict[str, Any]]):
    """Build M02 traffic-light ROI detection, color classification, and lane association hooks."""
    def detect_regions(scene: Any) -> dict[str, Any]:
        return {
            "source_time": scene.t0,
            "data": [
                {"region": row["region"], "crop": row["crop"]}
                for row in signal_records
            ],
        }

    def classify_color(crop: Any) -> str:
        # Expect crop as mapping or RGB triple representing dominant lamp color
        if isinstance(crop, Mapping) and "color" in crop:
            return str(crop["color"])
        if isinstance(crop, (tuple, list)) and len(crop) == 3:
            r, g, b = map(float, crop)
            if r > 0.6 and g < 0.3:
                return "red"
            if g > 0.6 and r < 0.3:
                return "green"
            if r > 0.5 and g > 0.5:
                return "yellow"
        return "unknown"

    def associate_signal(region: Any, lanes: Any):
        if isinstance(region, Mapping):
            return (region.get("lane_id"), region.get("stop_line_id"))
        return None

    return detect_regions, classify_color, associate_signal
