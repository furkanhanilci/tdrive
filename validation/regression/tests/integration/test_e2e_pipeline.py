"""Unified end-to-end integration tests across M00..M23 (03_Entegrasyon.md §4)."""
from __future__ import annotations

from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[2]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from taudrive.runtime.pipeline import PipelineConfig, run_cycle_on_fixture
from tests.fixtures.scenarios import build_fixtures


class TestEndToEndPipeline(unittest.TestCase):
    def setUp(self) -> None:
        self.fixtures = build_fixtures()

    def test_four_canonical_fixtures_p0_casadi(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            for name, fixture in self.fixtures.items():
                cfg = PipelineConfig(
                    run_id=f"test_{name}",
                    episode_id=f"ep_{name}",
                    profile="P0",
                    selector_mode="heuristic",
                    zero_residual=True,
                    solver_backend="casadi",
                )
                out_dir = Path(tmp) / name
                result = run_cycle_on_fixture(fixture, cfg, output_dir=out_dir)
                s = result["summary"]

                self.assertTrue(s["m00_accepted"], name)
                self.assertLessEqual(s["m01_round_trip_error"], 1e-9, name)
                self.assertTrue(s["m02_equivalent"], name)
                self.assertTrue(s["m08_parity_passed"], name)
                self.assertEqual(s["m09_k"], 6, name)
                self.assertEqual(s["m09_actual_k"], 6, name)
                self.assertGreater(s["m10_feasible"], 0, name)
                self.assertEqual(s["m06_statuses"], [fixture.expected_grounding_status], name)
                self.assertTrue(s["m13_accepted"], name)
                self.assertEqual(s["m14_status"], 0, name)
                self.assertTrue(s["m22_authorized"], name)
                self.assertEqual(s["m22_source"], "primary", name)
                self.assertTrue(s["m15_accepted"], name)
                self.assertEqual(s["m15_dispatch_count"], 1, name)
                self.assertTrue(s["m17_ok"], name)
                # Trace from M15 write back to M00 camera roots
                self.assertIn("write:1", s["m17_write_cameras"], name)
                self.assertEqual(len(s["m17_write_cameras"]["write:1"]), 3, name)

                # Exported run artifacts exist
                for fname in ("manifest.json", "metrics.json", "events.parquet", "events.csv", "G16.csv"):
                    self.assertTrue((out_dir / fname).is_file(), f"missing {fname} for {name}")

    def test_fault_injection_late_solve_rejected_by_m22(self) -> None:
        fixture = self.fixtures["straight"]
        cfg = PipelineConfig(
            run_id="test_late",
            episode_id="ep_late",
            profile="P0",
            solver_backend="casadi",
            control_deadline_ms=50,
            injected_solver_delay_ms=60,  # finishes at 65 ms > 50 ms deadline
        )
        result = run_cycle_on_fixture(fixture, cfg)
        s = result["summary"]
        self.assertEqual(s["m14_reason"], "deadline")
        self.assertFalse(s["m22_authorized"])
        self.assertFalse(s["m15_accepted"])
        self.assertEqual(s["m15_dispatch_count"], 0)
        self.assertTrue(s["m17_ok"])

    def test_fault_injection_wrong_generation_rejected_by_m22(self) -> None:
        fixture = self.fixtures["straight"]
        cfg = PipelineConfig(
            run_id="test_wrong_gen",
            episode_id="ep_wrong_gen",
            profile="P0",
            solver_backend="shooting",
            inject_wrong_generation=True,
        )
        result = run_cycle_on_fixture(fixture, cfg)
        s = result["summary"]
        self.assertFalse(s["m22_authorized"])
        self.assertEqual(s["m22_reason"], "wrong_generation")
        self.assertEqual(s["m15_dispatch_count"], 0)

    def test_compact_semantic_profile_p2_and_learned_selector(self) -> None:
        fixture = self.fixtures["straight"]
        cfg = PipelineConfig(
            run_id="test_p2_learned",
            episode_id="ep_p2",
            profile="P2",
            selector_mode="learned",
            zero_residual=False,
            solver_backend="casadi",
        )
        result = run_cycle_on_fixture(fixture, cfg)
        s = result["summary"]
        self.assertEqual(len(s["m06_statuses"]), 5)  # 5 horizons from M05
        self.assertTrue(s["m15_accepted"])
        self.assertTrue(s["m17_ok"])


if __name__ == "__main__":
    unittest.main(verbosity=2)
