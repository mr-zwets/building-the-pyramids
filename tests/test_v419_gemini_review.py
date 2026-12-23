"""v4.19: the errors Gemini found in v4.18 (docs/ai-workflow/gemini-review-v4.18.md)."""

from __future__ import annotations

import math
from pathlib import Path
from typing import Any

import pytest

from pyramids.bounds.ground_ramp import shared_outline_m2
from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, PrimitiveSet, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import separate_granite_ramp, separate_granite_ramp_top_m

RUNS = Path(__file__).parents[1] / "plans" / "agent-runs"
SITE = load_site()
PRIMS = load_primitives()
ENGINEER = load_plan(RUNS / "2026-12-23-engineer-staged" / "plan.yaml")
TRADITIONALIST = load_plan(RUNS / "2026-12-23-traditionalist-staged" / "plan.yaml")
FACE = math.tan(math.radians(SITE.slope_deg))


def _run(plan: ConstructionPlan, prims: PrimitiveSet = PRIMS) -> FeasibilityReport:
    return evaluate_plan(SITE, prims, plan, SimulatorConfig(supply_mode="coupled"))


def _masonry(plan: ConstructionPlan) -> float:
    report = _run(plan).engine2_report
    assert report is not None
    return report.ramp_masonry_volume_m3


def _plan(plan: ConstructionPlan, phases: list[Any], **granite: Any) -> ConstructionPlan:
    megalith = plan.megalith_plan.model_copy(update=granite)
    return plan.model_copy(update={"lifting_phases": phases, "megalith_plan": megalith})


def _own_area(top: float, grade: float) -> float:
    return 0.5 * top**2 * (1.0 / grade - 1.0 / FACE)


def test_shared_outline_of_two_ramps() -> None:
    low, high = (52.3, 0.10), (64.5, 0.22)
    assert shared_outline_m2(high, high, FACE) == pytest.approx(_own_area(*high), rel=1e-3)
    # A steeper, lower ramp lies wholly inside a gentle one; a gentle one reaches beyond a steep one
    assert shared_outline_m2((50.0, 0.22), (64.5, 0.09), FACE) == pytest.approx(
        _own_area(50.0, 0.22), rel=1e-3
    )
    shared = shared_outline_m2(low, high, FACE)
    assert shared == shared_outline_m2(high, low, FACE)
    assert _own_area(52.3, 0.22) < shared < min(_own_area(*low), _own_area(*high))


def test_a_narrow_dummy_ramp_does_not_carry_a_wide_granite_road() -> None:
    ramp, *rest = ENGINEER.lifting_phases
    steep = {"course_end": 79, "edge_type": EdgeType.HATNUB_RAMP, "grade_tan_theta": 0.22}
    dummy = {"name": "dummy", "course_start": 80, "lanes_up": 1, "lanes_down": 0, "lane_width_m": 2.0}
    phases = [
        ramp.model_copy(update=steep),
        ramp.model_copy(update={**dummy, "grade_tan_theta": 0.09}),
        *rest,
    ]
    road = {"grade_tan_theta": 0.09, "burst_heave_and_chock": False, "rope_redirection": "none"}
    plan = _plan(ENGINEER, phases, corridor_width_m=25.0, rope_count=8, rope_diameter_m=0.06, **road)
    assert separate_granite_ramp_top_m(plan, SITE) > 60.0
    assert not _run(plan).possible


def test_widening_a_ramp_for_the_granite_costs_stone_and_people() -> None:
    ramp, *rest = TRADITIONALIST.lifting_phases
    narrow = {"lanes_up": 3, "lanes_down": 1, "lane_width_m": 2.7, "parallel_tracks_per_face": 1}
    phases = [ramp.model_copy(update=narrow), *rest]
    fits, wide = (_plan(TRADITIONALIST, phases, corridor_width_m=w) for w in (10.0, 25.0))
    assert separate_granite_ramp_top_m(fits, SITE) == 0.0
    assert _masonry(wide) > _masonry(fits) + 50_000


def test_a_steeper_granite_ramp_above_a_gentle_one_is_charged() -> None:
    ramp, edge, *rest = ENGINEER.lifting_phases
    phases = [
        ramp.model_copy(update={"course_end": 62, "grade_tan_theta": 0.10}),
        edge.model_copy(update={"course_start": 63}),
        *rest,
    ]
    steep = {"final_lift_mechanism": EdgeType.HATNUB_RAMP, "grade_tan_theta": 0.22, "corridor_width_m": 19.0}
    plan = _plan(ENGINEER, phases, **steep)
    extended = separate_granite_ramp(plan, SITE, PRIMS, "central")
    alone = separate_granite_ramp(_plan(ENGINEER, rest, **steep), SITE, PRIMS, "central")
    assert extended is not None and alone is not None
    added = extended.extra_stone_m3 + extended.extra_fill_m3
    missing = 19.0 * (_own_area(64.5, 0.22) - shared_outline_m2((52.3, 0.10), (64.5, 0.22), FACE))
    assert added > missing > 5_000  # at least the part of the road that is not there yet
    assert added < 0.8 * (alone.extra_stone_m3 + alone.extra_fill_m3)
    report = _run(plan).engine2_report  # and G1 passes the stone on to the quarry
    ramp_only = _run(_plan(ENGINEER, phases, final_lift_mechanism=EdgeType.LEVER_TIER)).engine2_report
    assert report is not None and ramp_only is not None
    assert report.ramp_masonry_volume_m3 - ramp_only.ramp_masonry_volume_m3 == pytest.approx(
        extended.extra_stone_m3, abs=1.0
    )


def test_a_beam_needs_a_wide_enough_ramp_to_reach_a_counterweight() -> None:
    ramp, *rest = ENGINEER.lifting_phases
    for lane, blocked in ((1.2, True), (1.4, False)):
        thin = ramp.model_copy(update={"lanes_up": 1, "lanes_down": 0, "lane_width_m": lane})
        plan = _plan(
            ENGINEER, [thin, *rest], final_lift_mechanism=EdgeType.COUNTERWEIGHT, handover_elevation_m=43.0
        )
        said = any("wide enough for it" in v for v in _run(plan).gates["G2"].violations)
        assert said is blocked


CONSTANTS = [
    name for name, v in PRIMS.engine if hasattr(v, "central") and (v.low, v.high) != (v.central, v.central)
]


@pytest.mark.parametrize("end", ["low", "high"])
def test_reported_time_and_deadline_agree_for_every_engine_constant(end: str) -> None:
    for name in CONSTANTS:
        value = getattr(PRIMS.engine, name)
        moved = PRIMS.engine.model_copy(
            update={name: value.model_copy(update={"central": getattr(value, end)})}
        )
        report = _run(TRADITIONALIST, PRIMS.model_copy(update={"engine": moved}))
        late = any("Coupled schedule" in v for v in report.gates["G7"].violations)
        limit = TRADITIONALIST.disputed_assumptions.max_duration_years
        if abs(report.estimated_years_total - limit) > 0.006:  # reported to 0.01 year
            assert late is (report.estimated_years_total > limit), name
