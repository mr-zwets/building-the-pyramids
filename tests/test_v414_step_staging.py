"""v4.14: levers on steps under half the block's depth fail unless the plan declares what holds the block."""

from __future__ import annotations

import math

import pytest

from pyramids.analysis.sensitivity import with_face_seating, with_step_staging, with_time_limit
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, SimulatorConfig, SiteDossier
from pyramids.engine1.simulator import evaluate_plan

RUNS = repo_root() / "plans/agent-runs"
SITE = load_site("giza-khufu")
PRIMS = load_primitives()
RHO = SITE.core_density_kg_m3.central
LEVERS = load_plan(RUNS / "2026-12-23-levers-granite-ramp/plan.yaml")
TIPS = "of the block's depth is supported"


def _tip_steps(first: int, last: int) -> int:
    face = math.tan(math.radians(SITE.slope_deg))
    courses = SITE.courses[first - 1 : last]
    return sum(c.height_m / face < 0.5 * c.block_depth_m(RHO) for c in courses)


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled"))


def test_khufu_blocks_are_square_and_other_sites_use_their_own_width() -> None:
    # The masses were generated from 1.85 m2 at the base (scripts/generate_khufu_courses.py)
    assert SITE.courses[0].block_depth_m(RHO) == pytest.approx(math.sqrt(1.85), rel=1e-3)
    red = load_site("dashur-red").courses[0]
    assert red.block_depth_m(RHO) == red.typical_block_width_m


@pytest.mark.parametrize(
    ("run", "first", "last", "tipping"),
    [
        ("2026-12-23-levers-granite-ramp", 1, 210, 140),
        ("2026-12-22-w6-wildcard-resonant-swings", 187, 210, 14),
        ("2026-12-22-wildcard-inheritor", 196, 210, 5),
        ("2026-12-22-mode-a-engineer", 201, 210, 0),
        ("2026-12-22-strict-w1a-traditionalist", 203, 210, 0),
    ],
)
def test_bare_levers_fail_only_where_blocks_tip(run: str, first: int, last: int, tipping: int) -> None:
    plan = load_plan(RUNS / run / "plan.yaml")
    levers = next(p for p in plan.lifting_phases if p.edge_type == EdgeType.LEVER_TIER)
    assert (levers.course_start, levers.course_end) == (first, last)
    assert _tip_steps(first, last) == tipping
    gate = _run(plan).gates["G2"]
    assert any(TIPS in v for v in gate.violations) is (tipping > 0)

    staged = [
        p.model_copy(update={"step_staging": "timber cribbing"}) if p is levers else p
        for p in plan.lifting_phases
    ]
    gate = _run(plan.model_copy(update={"lifting_phases": staged})).gates["G2"]
    assert not any(TIPS in v for v in gate.violations)
    assert any(TIPS in v for v in gate.conditions) is (tipping > 0)


def test_reloaded_site_keeps_its_square_blocks() -> None:
    again = SiteDossier.model_validate(SITE.model_dump())
    assert [c.block_depth_m(RHO) for c in again.courses] == [c.block_depth_m(RHO) for c in SITE.courses]


def test_each_course_uses_its_own_slope() -> None:
    """Gemini's example: the steep lower part of the Bent Pyramid (54.45 degrees) has 62 shallow steps."""
    bent = load_site("dashur-bent")
    levers = LEVERS.lifting_phases[0].model_copy(update={"course_end": len(bent.courses)})
    plan = LEVERS.model_copy(update={"site_id": "dashur-bent", "lifting_phases": [levers]})
    gate = evaluate_plan(bent, PRIMS, plan, SimulatorConfig(supply_mode="coupled")).gates["G2"]
    assert any("on 62 steps" in v for v in gate.violations)


def test_seated_ramps_do_not_stage_the_levers() -> None:
    plan = load_plan(RUNS / "2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    assert any(TIPS in v for v in _run(with_face_seating(plan)).gates["G2"].violations)
    assert _run(with_time_limit(with_step_staging(with_face_seating(plan)), 40.0)).possible
