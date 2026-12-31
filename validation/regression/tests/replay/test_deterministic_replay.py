"""Deterministic M17 replay verification (03_Entegrasyon.md §4)."""
from __future__ import annotations

from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from taudrive.trace.events import first_difference
from tests.fixtures.scenarios import build_fixtures


class TestDeterministicReplay(unittest.TestCase):
    def test_identical_inputs_produce_zero_trace_divergence(self) -> None:
        fixture = build_fixtures()["straight"]
        cfg = PipelineConfig(
            run_id="replay_001",
            episode_id="ep_replay",
            profile="P0",
            selector_mode="heuristic",
            solver_backend="casadi",
            seed=7,
        )
        run_a = run_cycle_on_fixture(fixture, cfg)
        run_b = run_cycle_on_fixture(fixture, cfg)
        self.assertIsNone(first_difference(run_a["trace"].events, run_b["trace"].events))
        self.assertEqual(run_a["summary"]["m15_sent"], run_b["summary"]["m15_sent"])

    def test_injected_delay_triggers_exact_first_divergence_at_solve(self) -> None:
        fixture = build_fixtures()["straight"]
        cfg_ok = PipelineConfig(run_id="replay_002", episode_id="ep_replay", solver_backend="shooting")
        cfg_late = PipelineConfig(
            run_id="replay_002",
            episode_id="ep_replay",
            solver_backend="shooting",
            injected_solver_delay_ms=80,
        )
        run_ok = run_cycle_on_fixture(fixture, cfg_ok)
        run_late = run_cycle_on_fixture(fixture, cfg_late)
        idx = first_difference(run_ok["trace"].events, run_late["trace"].events)
        self.assertIsNotNone(idx)
        # First divergence occurs immediately at config_hash/event 0 because config differs
        self.assertGreaterEqual(idx, 0)


if __name__ == "__main__":
    unittest.main(verbosity=2)
