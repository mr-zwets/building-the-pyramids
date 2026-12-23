"""The main quarry: where a south ramp ends, what rock it blocks and whether the stone suffices."""

from __future__ import annotations

import math

import pytest

from pyramids.analysis.sensitivity import with_time_limit
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import FeasibilityReport, GateStatus, SimulatorConfig, SiteDossier
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import ramp_foot_m

RUNS = repo_root() / "plans/agent-runs"
SITE = load_site("giza-khufu")


def _site(**central: float) -> SiteDossier:
    """Giza with other central values for the main quarry; a volume moves its whole band."""
    quarry = SITE.quarries[0]
    changes = {}
    for name, value in central.items():
        band = getattr(quarry, name)
        scale = value / band.central
        changes[name] = band.model_copy(
            update={"central": value, "low": band.low * scale, "high": band.high * scale}
        )
    return SITE.model_copy(update={"quarries": [quarry.model_copy(update=changes), *SITE.quarries[1:]]})


def _run(slug: str, site: SiteDossier = SITE) -> FeasibilityReport:
    plan = with_time_limit(load_plan(RUNS / slug / "plan.yaml"), 40.0)  # too slow since v4.16
    return evaluate_plan(site, load_primitives(), plan, SimulatorConfig(supply_mode="coupled"))


def test_ramp_foot_leaves_out_the_part_over_the_face() -> None:
    assert ramp_foot_m(65.0, 0.10, 1.25) == pytest.approx(650.0 - 52.0)
    assert ramp_foot_m(65.0, 2.0, 1.25) == 0.0


def test_long_ramp_covers_the_quarry_and_the_steep_one_stops_short() -> None:
    long_ramp = _run("2026-12-22-mode-a-engineer").gates["G7"].details
    steep = _run("2026-12-22-strict-w1a-traditionalist").gates["G7"].details
    assert 230 < float(long_ramp["ramp_over_quarry_m"]) < 260
    assert float(long_ramp["quarry_rock_under_ramp_m3"]) > 300_000
    assert steep["ramp_over_quarry_m"] == 0


def test_too_little_stone_warns_at_the_central_volume_and_sets_a_condition_past_the_high_one() -> None:
    slug = "2026-12-22-mode-a-engineer"
    details = _run(slug).gates["G7"].details
    need = max(
        float(details["quarry_stone_needed_total_m3"]),
        float(details["quarry_stone_needed_with_ramp_m3"]) + float(details["quarry_rock_under_ramp_m3"]),
    )
    quarry = SITE.quarries[0]
    assert quarry.rock_volume_m3 is not None
    ratio = quarry.rock_volume_m3.high / quarry.rock_volume_m3.central
    for high, fails in ((need * 1.001, False), (need * 0.999, True)):
        gate = _run(slug, _site(rock_volume_m3=high / ratio)).gates["G7"]
        assert any("Main quarry too small" in v for v in gate.conditions) is fails
        assert gate.status is GateStatus.MARGINAL and not gate.violations  # other quarries existed
    plenty = _run(slug, _site(rock_volume_m3=need * 1.5)).gates["G7"]
    assert float(plenty.details["quarry_stone_margin_central"]) > 0


def test_sites_without_a_measured_quarry_are_not_checked() -> None:
    quarry = SITE.quarries[0].model_copy(update={"near_edge_from_base_m": None})
    bare = SITE.model_copy(update={"quarries": [quarry, *SITE.quarries[1:]]})
    assert "ramp_over_quarry_m" not in _run("2026-12-22-mode-a-engineer", bare).gates["G7"].details


def test_mean_depth_matches_the_measured_volume() -> None:
    quarry = SITE.quarries[0]
    assert quarry.rock_volume_m3 is not None
    assert math.isclose(quarry.mean_depth_m, quarry.rock_volume_m3.central / (400 * 265), rel_tol=0.01)
