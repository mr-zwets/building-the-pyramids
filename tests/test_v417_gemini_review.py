"""v4.17: the six errors Gemini found in v4.16 (docs/ai-workflow/gemini-review-v4.16.md)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pyramids.analysis.cross_site import build_site_archetype_plans
from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    FeasibilityReport,
    LiftingPhase,
    PrimitiveSet,
    SimulatorConfig,
)
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.ramp_kinematics import pad_places
from pyramids.engine2.schedule import BuildSchedule, level_crew, stone_need_by_course

RUNS = Path(__file__).parents[1] / "plans" / "agent-runs"
SITE = load_site()
PRIMS = load_primitives()
ENGINEER = load_plan(RUNS / "2026-12-23-engineer-staged" / "plan.yaml")
TRADITIONALIST = load_plan(RUNS / "2026-12-23-traditionalist-staged" / "plan.yaml")


def _run(plan: ConstructionPlan, prims: PrimitiveSet = PRIMS) -> FeasibilityReport:
    return evaluate_plan(SITE, prims, plan, SimulatorConfig(supply_mode="coupled"))


def _granite(plan: ConstructionPlan, **update: Any) -> ConstructionPlan:
    return plan.model_copy(update={"megalith_plan": plan.megalith_plan.model_copy(update=update)})


def _short_ramp(top_course: int, **channel: Any) -> ConstructionPlan:
    """The Engineer with its ground ramp ending below the granite and the edge channel taking over."""
    ramp, edge, *rest = ENGINEER.lifting_phases
    phases = [
        ramp.model_copy(update={"course_end": top_course}),
        edge.model_copy(update={"course_start": top_course + 1, **channel}),
        *rest,
    ]
    return ENGINEER.model_copy(update={"lifting_phases": phases})


def _constant(name: str, value: float) -> PrimitiveSet:
    old = getattr(PRIMS.engine, name)
    engine = PRIMS.engine.model_copy(update={name: old.model_copy(update={"central": value})})
    return PRIMS.model_copy(update={"engine": engine})


def _g2(plan: ConstructionPlan) -> str:
    return " | ".join(_run(plan).gates["G2"].violations)


def test_granite_cannot_climb_the_steps_on_levers() -> None:
    plan = _granite(_short_ramp(60), final_lift_mechanism=EdgeType.LEVER_TIER, grade_tan_theta=0.0)
    assert "less than half of it is supported" in _g2(plan)
    assert not _run(plan).possible


CHANNEL = {"final_lift_mechanism": EdgeType.INTEGRATED_EDGE_RAMP, "grade_tan_theta": 0.115}


@pytest.mark.parametrize(
    ("pad", "width", "turns", "message"),
    [
        (9.0, 20.0, True, "Granite needs 20.0 m of width"),
        (9.0, 8.0, False, "has_90deg_turns is false"),
        (7.0, 8.0, True, "to turn on phase"),
        (9.2, 8.0, True, ""),
    ],
)
def test_granite_in_the_channel_needs_width_and_room_to_turn(
    pad: float, width: float, turns: bool, message: str
) -> None:
    plan = _granite(
        _short_ramp(60, corner_turn_pad_m=pad), corridor_width_m=width, has_90deg_turns=turns, **CHANNEL
    )
    assert message in _g2(plan) if message else "ranite" not in _g2(plan)


def test_granite_route_starts_on_the_ground() -> None:
    ramp, edge, *rest = _short_ramp(60, corner_turn_pad_m=9.2).lifting_phases
    levers = ramp.model_copy(update={"edge_type": EdgeType.LEVER_TIER, "grade_tan_theta": 1.0})
    plan = ENGINEER.model_copy(update={"lifting_phases": [levers, edge, *rest]})
    plan = _granite(plan, corridor_width_m=8.0, has_90deg_turns=True, **CHANNEL)
    assert "does not carry the beams" in _g2(plan)


def test_the_handover_point_must_be_reached_too() -> None:
    plan = _granite(
        _short_ramp(40),
        final_lift_mechanism=EdgeType.COUNTERWEIGHT,
        delivery_mechanism=EdgeType.ZIGZAG_RAMP,
        handover_elevation_m=43.0,
        grade_tan_theta=0.49,
    )
    assert "no zigzag_ramp that reaches it" in _g2(plan)


@pytest.mark.parametrize("unit", ["counterweight", "buoyancy"])
def test_a_pulled_machine_is_not_moved_by_water_or_weights(unit: str) -> None:
    data = load_plan(RUNS / "2026-12-22-w6-wildcard-resonant-swings" / "plan.yaml").model_dump()
    data["lifting_phases"][0]["haul_unit"] = unit
    with pytest.raises(ValueError, match=f"haul_unit {unit} needs"):
        ConstructionPlan.model_validate(data)


def test_a_pause_does_not_set_the_headcount() -> None:
    # Ten equal courses, quarry-bound; a pause before course 5 piles up stone
    pauses = tuple(0.5 if i == 4 else 0.0 for i in range(10))
    schedule = BuildSchedule((0.1,) * 10, (1.0,) * 10, pauses, 0.0)

    def people(_i: int, laying_days: float, _start: float) -> int:
        return int(100_000 / laying_days)

    _, sprint, _ = level_crew(schedule, 300, people, 0.0)
    level, crew, _ = level_crew(schedule, 300, people, 0.1)
    assert crew <= sprint < 1.05 * people(0, 300, 0.0) * 2
    assert float(level.course_ends()[-1]) <= float(schedule.course_ends()[-1]) + 0.1 + 1e-6


@pytest.mark.parametrize("plan", [ENGINEER, TRADITIONALIST], ids=["engineer", "traditionalist"])
def test_levelling_saves_people_for_little_time_and_never_costs_the_deadline(plan: ConstructionPlan) -> None:
    even, sprint = _run(plan), _run(plan, _constant("levelling_delay_share", 0.0))
    assert even.engine2_report is not None and sprint.engine2_report is not None
    a, b = even.engine2_report, sprint.engine2_report
    assert a.peak_total_headcount_required < 0.87 * b.peak_total_headcount_required
    assert 0.0 <= even.estimated_years_total - sprint.estimated_years_total < 0.3
    if sprint.estimated_years_total <= 27.0:
        assert even.estimated_years_total <= 27.0


def test_people_who_work_before_laying_are_counted() -> None:
    # Puma Punku: the quarry is finished before the first course, so v4.16 reported 590 people
    site = load_site("tiwanaku-puma-punku")
    plan = dict(build_site_archetype_plans(site))["D_iron_capstan"]
    report = evaluate_plan(site, PRIMS, plan, SimulatorConfig(supply_mode="coupled")).engine2_report
    assert report is not None
    assert report.peak_total_headcount_required > 5_000


def _edge(pad: float, edge_type: EdgeType = EdgeType.INTEGRATED_EDGE_RAMP) -> LiftingPhase:
    return ENGINEER.lifting_phases[1].model_copy(update={"corner_turn_pad_m": pad, "edge_type": edge_type})


@pytest.mark.parametrize(
    ("pad", "edge", "margin", "places"),
    [
        (4.2, EdgeType.INTEGRATED_EDGE_RAMP, 0.45, 1),
        (8.0, EdgeType.INTEGRATED_EDGE_RAMP, 0.45, 1),
        (8.4, EdgeType.INTEGRATED_EDGE_RAMP, 0.45, 2),
        (12.6, EdgeType.INTEGRATED_EDGE_RAMP, 0.45, 3),
        (8.4, EdgeType.INTEGRATED_EDGE_RAMP, 0.75, 1),
        (8.0, EdgeType.ZIGZAG_RAMP, 0.45, 1),
        (8.4, EdgeType.ZIGZAG_RAMP, 0.45, 2),
    ],
)
def test_places_on_a_corner_pad_follow_the_turning_formula(
    pad: float, edge: EdgeType, margin: float, places: int
) -> None:
    assert pad_places(_edge(pad, edge), SITE.courses[99], 3.0, margin) == places


def test_each_ramp_gets_its_own_reuse_credit() -> None:
    need = stone_need_by_course([10.0] * 4, [0.0] * 4, 0.0, [(2, 12.0), (4, 3.0)], 0.0)
    assert need == pytest.approx([10.0, 0.0, 8.0, 7.0])


def _split(course: int, low: float, high: float) -> ConstructionPlan:
    ramp, *rest = ENGINEER.lifting_phases
    parts = [
        ramp.model_copy(
            update={"name": "low", "course_end": course, "recycle_into_upper_core_fraction": low}
        ),
        ramp.model_copy(
            update={"name": "high", "course_start": course + 1, "recycle_into_upper_core_fraction": high}
        ),
    ]
    return ENGINEER.model_copy(update={"lifting_phases": [*parts, *rest]})


@pytest.mark.parametrize("course", [40, 78])
def test_splitting_a_ramp_changes_nothing(course: int) -> None:
    whole, split = (evaluate_engine1_gates(SITE, PRIMS, p) for p in (ENGINEER, _split(course, 0.35, 0.35)))
    assert split.reused_ramp_stone_m3 == pytest.approx(whole.reused_ramp_stone_m3, rel=0.01)
    # v4.21: the beams use this ramp up to course 85, so none of its stone is free before course 86
    assert {first for first, _ in split.reuse_credits} == {86}
    a, b = _run(ENGINEER), _run(_split(course, 0.35, 0.35))
    assert b.estimated_years_total == pytest.approx(a.estimated_years_total, abs=0.1)  # crew search: 0.5%
