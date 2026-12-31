"""Check the manual review contract without opening the sealed scenario data."""
import hashlib
import json
from pathlib import Path

import pytest

from review_evidence import budget, timing


ROOT = Path(__file__).resolve().parents[1]
HANDOFF = json.loads((ROOT / "reports/pre_antigravity/ANTIGRAVITY_HANDOFF.json").read_text())


def test_active_decisions_and_rubric_agree():
    briefs = sorted(ROOT.glob("aethra/*/*_BRIEFING.md"))
    assert len(briefs) == 4
    gates = HANDOFF["review"]["rubric"]
    assert [g["id"] for g in gates] == [f"R{i}" for i in range(1, 8)]
    known = HANDOFF["current_contract"]
    assert known["project_deadline"] is None and known["time_limit"] is False
    assert known["nominal_cruise_kmh"] == 50 and known["frozen_targets_kmh"] == [40, 50]
    assert HANDOFF["branch"] == json.loads((ROOT / "records/qualification.json").read_text())["branch"] == "main"
    assert "50 km/sa" in gates[0]["requirement"] and "20–50" not in gates[0]["requirement"]
    assert "iki dal" not in gates[-1]["requirement"]
    blocks = set()
    for p in [*briefs, ROOT / "Denetim/03_KIRMIZI_CIZGILER_VE_KAPILAR.md", ROOT / "DURUM.md"]:
        text = p.read_text()
        start, end = "<!-- guncel-karar-baslangic -->", "<!-- guncel-karar-son -->"
        assert text.count(start) == text.count(end) == 1
        blocks.add(text.split(start)[1].split(end)[0])
        if p.name != "DURUM.md":
            for g in gates:
                assert f"| {g['id']} | {g['requirement']} |" in text
    assert len(blocks) == 1
    for keyword in ["zaman kısıtı", "50 km/sa", "LiDAR", "Altı RGB", "pasifleştirme", "65,44"]:
        assert keyword in next(iter(blocks))


def test_review_package_integrity():
    for line in (ROOT / "Denetim/SHA256SUMS").read_text().splitlines():
        digest, path = line.split("  ", 1)
        assert hashlib.sha256((ROOT / "Denetim" / path).read_bytes()).hexdigest() == digest
    for path, digest in HANDOFF["review"]["sha256"].items():
        assert hashlib.sha256((ROOT / path).read_bytes()).hexdigest() == digest
    for key in ("decision_history", "comparison_budget_note", "offline_evidence"):
        assert (ROOT / HANDOFF["current_contract"][key]).is_file()
    assert not any("$PWD/.local/results" in cmd for cmd in HANDOFF["commands"]["live_smoke_only"])


def test_budget_retains_every_arm():
    plan = json.loads((ROOT / "v2_6h_core_ids.json").read_text())
    assert plan["lock"] == HANDOFF["manifest_sha256"]
    computed = budget(plan)
    b = computed["B"]
    assert b["routes"] == 42 and b["ticks_per_arm"] == 228720
    assert b["sim_hours"] == pytest.approx(34.94333333)
    assert b["hours_by_arm_count"][11] == pytest.approx(65.43695)
    assert b["rtf_needed"][8] == pytest.approx(4.36791667)
    assert computed["A"]["routes"] == 84
    plan["subsets"]["B"].append(plan["subsets"]["B"][0])
    with pytest.raises(ValueError, match="invalid subset"):
        budget(plan)


def test_sensor_timing_requires_matched_frame_and_monotonic_clock():
    row = dict(tick_start=1, decision={"gate_start": 2}, apply_ts=3, tick_end=4,
               wall_ns=9, archive_ns=1, next_frame=50)
    other = dict(tick_start=11, input=dict(frame=50, capture_ns=7))
    rows = [{}, row, other]
    out = timing(rows)["intervals"]
    assert out["total"]["mean_ms"] == pytest.approx(10e-6)
    assert out["rig_barrier"]["share_pct"] == pytest.approx(30)
    other["input"]["capture_ns"] = 2
    with pytest.raises(ValueError, match="monotonic"):
        timing(rows)
    other["input"]["frame"] = 51
    with pytest.raises(ValueError, match="another frame"):
        timing(rows)


def test_measurement_plan_covers_the_registered_design():
    from generate_scenarios import FAMILIES

    contract = HANDOFF["current_contract"]
    path = contract["comparison_metrics"]
    assert path in HANDOFF["review"]["sha256"]
    text = (ROOT / path).read_text()
    plan = json.loads((ROOT / "v2_6h_core_ids.json").read_text())
    assert len(plan["arms"]) == contract["arms"] == 11
    for arm in plan["arms"]:
        assert text.count(f"| `{arm}` |") == 1
    assert len(FAMILIES) == 13
    for package in FAMILIES:
        assert f"`{package}`" in text
    for key in ("KANIT EKSİK", "UYGULANMAZ", "MARUZİYET YOK"):
        assert key in text
