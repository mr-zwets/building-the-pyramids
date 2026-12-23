"""v4.18: the errors Gemini found in v4.17 (docs/ai-workflow/gemini-review-v4.17.md)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, PrimitiveSet, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import separate_granite_ramp_top_m
from pyramids.engine2.schedule import BuildSchedule, level_crew

RUNS = Path(__file__).parents[1] / "plans" / "agent-runs"
SITE = load_site()
PRIMS = load_primitives()
ENGINEER = load_plan(RUNS / "2026-12-23-engineer-staged" / "plan.yaml")
TRADITIONALIST = load_plan(RUNS / "2026-12-23-traditionalist-staged" / "plan.yaml")


def _run(plan: ConstructionPlan, prims: PrimitiveSet = PRIMS) -> FeasibilityReport:
    return evaluate_plan(SITE, prims, plan, SimulatorConfig(supply_mode="coupled"))


def _with(plan: ConstructionPlan, phase: int = 0, granite: Any = None, **update: Any) -> ConstructionPlan:
    phases = list(plan.lifting_phases)
    phases[phase] = phases[phase].model_copy(update=update)
    megalith = plan.megalith_plan.model_copy(update=granite or {})
    return plan.model_copy(update={"lifting_phases": phases, "megalith_plan": megalith})


GENTLE = {"final_lift_mechanism": EdgeType.HATNUB_RAMP, "grade_tan_theta": 0.09}
STEEP = {"edge_type": EdgeType.HATNUB_RAMP, "grade_tan_theta": 0.22}


def test_granite_cannot_borrow_a_steeper_ramp_at_a_gentle_slope() -> None:
    honest = _with(ENGINEER, 0, {**GENTLE, "grade_tan_theta": 0.22}, **STEEP)
    fake = _with(ENGINEER, 0, GENTLE, **STEEP)
    assert separate_granite_ramp_top_m(honest, SITE) == 0.0
    assert separate_granite_ramp_top_m(fake, SITE) > 60.0
    # Its own 9% ramp costs far more stone than the 22% ramp it pretended to use
    assert _run(fake).total_temp_fill_m3 > 1.5 * _run(honest).total_temp_fill_m3


def test_two_teams_in_one_corner_need_two_full_boxes_and_give_a_condition() -> None:
    def said(pad: float) -> bool:
        gate = _run(_with(ENGINEER, 1, corner_turn_pad_m=pad)).gates["G2"]
        return any("turn at the same time" in c for c in gate.conditions)

    assert not said(8.0)
    assert said(9.0)


def test_waiting_for_granite_counts_before_the_crew_is_levelled() -> None:
    saw = PRIMS.copper_saw_granite_cm3_per_hr.model_copy(update={"central": 2.85})
    prims = PRIMS.model_copy(update={"copper_saw_granite_cm3_per_hr": saw})
    share = prims.engine.levelling_delay_share.model_copy(update={"central": 0.0})
    sprint = prims.model_copy(
        update={"engine": prims.engine.model_copy(update={"levelling_delay_share": share})}
    )
    plan = _with(ENGINEER, 1, corner_turn_pad_m=9.0)
    before = _run(plan, sprint).estimated_years_total
    # A deadline just after the unlevelled build leaves almost no time to spare
    assumptions = plan.disputed_assumptions.model_copy(update={"max_duration_years": round(before + 0.02, 2)})
    tight = plan.model_copy(update={"disputed_assumptions": assumptions})
    report = _run(tight, prims)
    assert report.engine2_report is not None and report.engine2_report.granite_stall_years > 1.0
    assert report.estimated_years_total <= before + 0.021


def test_a_short_spike_is_levelled_all_the_way_down() -> None:
    def people(_i: int, laying_days: float, _start: float) -> int:
        return int(30_000 / laying_days)

    schedule = BuildSchedule((0.01, *(0.1,) * 9), (0.0,) * 10, (0.0,) * 10, 0.0)
    _, crew, _ = level_crew(schedule, 300, people, 0.1)
    assert crew < 1_100


def test_parallel_tracks_widen_a_ground_ramp_for_the_granite() -> None:
    ramp, edge, *rest = ENGINEER.lifting_phases
    ramp = ramp.model_copy(update={"course_end": 60, "lanes_up": 2, "lanes_down": 1, "lane_width_m": 2.7})
    edge = edge.model_copy(update={"course_start": 61, "lane_width_m": 3.5, "corner_turn_pad_m": 10.6})
    granite = {
        "final_lift_mechanism": EdgeType.INTEGRATED_EDGE_RAMP,
        "corridor_width_m": 10.0,
        "has_90deg_turns": True,
    }
    for tracks, blocked in ((1, True), (2, False)):
        wide = ramp.model_copy(update={"parallel_tracks_per_face": tracks})
        plan = _with(ENGINEER.model_copy(update={"lifting_phases": [wide, edge, *rest]}), 0, granite)
        assert any("of width on phase" in v for v in _run(plan).gates["G2"].violations) is blocked


@pytest.mark.parametrize("plan", [ENGINEER, TRADITIONALIST], ids=["engineer", "traditionalist"])
def test_the_reported_time_is_the_sum_of_its_parts(plan: ConstructionPlan) -> None:
    report = _run(plan)
    assert report.engine2_report is not None
    assert report.estimated_years_total > report.engine2_report.bulk_years_in_course_order
