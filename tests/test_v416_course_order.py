"""v4.16: building in course order, crews counted from the round trip, closed loopholes (docs/ai-workflow/v4.16-decisions.md)."""

from __future__ import annotations

from typing import Any

import numpy as np
import pytest
from pydantic import ValidationError

from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    CourseSpec,
    EdgeType,
    FeasibilityReport,
    LiftingPhase,
    SimulatorConfig,
)
from pyramids.engine1.gate_common import lever_run_start, lever_stations
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.ramp_kinematics import _ramp_headway_parts_s
from pyramids.engine2.schedule import BuildSchedule, stone_need_by_course

RUNS = repo_root() / "plans/agent-runs"
SITE = load_site("giza-khufu")
PRIMS = load_primitives()
ENGINEER = load_plan(RUNS / "2026-12-23-engineer-staged/plan.yaml")
TRADITIONALIST = load_plan(RUNS / "2026-12-23-traditionalist-staged/plan.yaml")


def _run(plan: ConstructionPlan, worldview: str | None = None) -> FeasibilityReport:
    wv = load_worldviews()[worldview] if worldview else None
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled"), worldview=wv)


def _change(plan: ConstructionPlan, name: str, **changes: Any) -> ConstructionPlan:
    phases = [p.model_copy(update=changes) if p.name == name else p for p in plan.lifting_phases]
    return plan.model_copy(update={"lifting_phases": phases})


def test_late_stone_cannot_be_used_early() -> None:
    # Two courses: lifting takes 1 + 9 years, cutting 9 + 1. Totals alone would say 10 years.
    s = BuildSchedule((1.0, 9.0), (9.0, 1.0), (0.0, 0.0), 0.0)
    assert float(s.bulk_years()) == pytest.approx(18.0)
    # The other way round the stockpile hides the slow quarry
    assert float(BuildSchedule((9.0, 1.0), (1.0, 9.0), (0.0, 0.0), 0.0).bulk_years()) == pytest.approx(10.0)


def test_the_quarry_gets_ahead_before_laying_and_during_pauses() -> None:
    assert float(BuildSchedule((1.0,), (9.0,), (0.0,), 2.0).bulk_years()) == pytest.approx(7.0)
    assert float(BuildSchedule((1.0,), (9.0,), (3.0,), 0.0).bulk_years()) == pytest.approx(6.0)
    # With a fast quarry pauses and head starts change nothing
    assert float(BuildSchedule((4.0,), (1.0,), (3.0,), 2.0).bulk_years()) == pytest.approx(4.0)


def test_many_runs_at_once_equal_one_by_one() -> None:
    s = BuildSchedule((1.0, 4.0, 2.0), (3.0, 1.0, 2.0), (0.0, 0.5, 0.0), 0.7)
    lift, quarry = np.array([0.9, 1.0, 1.4]), np.array([1.2, 1.0, 0.8])
    together = s.bulk_years(lift, quarry)
    assert s.plain_course_ends() == pytest.approx([float(t) for t in s.course_ends()])
    assert together == pytest.approx([float(s.bulk_years(a, b)) for a, b in zip(lift, quarry, strict=True)])


def test_stone_need_adds_up_and_reuse_only_helps_higher_courses() -> None:
    need = stone_need_by_course([10.0, 10.0, 10.0], [1.0, 3.0, 0.0], 8.0, [(3, 5.0)], 4.0)
    assert need == pytest.approx([10.0 - 4.0 + 2.0, 10.0 + 6.0, 10.0 - 5.0])


@pytest.mark.parametrize("plan", [ENGINEER, TRADITIONALIST], ids=["engineer", "traditionalist"])
def test_course_order_lies_between_the_larger_total_and_the_sum(plan: ConstructionPlan) -> None:
    rep = _run(plan)
    e2 = rep.engine2_report
    assert e2 is not None
    lift = float(rep.gates["G6"].details["bulk_stacking_years"])
    assert max(lift, e2.quarry_constrained_years) < e2.bulk_years_in_course_order
    assert e2.bulk_years_in_course_order < lift + e2.quarry_constrained_years
    m = evaluate_engine1_gates(SITE, PRIMS, plan)
    assert sum(w.lift_days for w in m.course_work) / 300.0 == pytest.approx(
        m.bulk_stacking_years * plan.disputed_assumptions.working_days_per_year / 300.0
    )
    assert sum(m.ramp_growth_m3) == pytest.approx(m.ramp_masonry_volume_m3 + m.ramp_rubble_volume_m3)


def test_people_follow_the_real_pace() -> None:
    work = evaluate_engine1_gates(SITE, PRIMS, TRADITIONALIST).course_work[59]
    full = work.n_blocks / work.lift_days
    assert work.people(full / 2, 1, 10**6) < 0.6 * work.people(full, 1, 10**6)


def test_empty_sledges_use_a_corner_without_a_place_of_their_own() -> None:
    phase = next(p for p in ENGINEER.lifting_phases if p.name == "edge_lower")
    course: CourseSpec = SITE.courses[99]

    def corner(pad: float, down: int = 1) -> float:
        p = phase.model_copy(update={"corner_turn_pad_m": pad, "lanes_down": down, "lanes_up": 1})
        return _ramp_headway_parts_s(PRIMS, ENGINEER, p, course, 0.2, "central")[1]

    turn = PRIMS.engine.ramp_turn_90_dwell_s.central * PRIMS.engine.empty_turn_share.central
    assert corner(4.6) - corner(9.1) == pytest.approx(turn)
    assert corner(4.6, down=0) == corner(9.1)  # its whole lane is slowed elsewhere


def test_splitting_the_levers_hides_no_crews() -> None:
    levers = ENGINEER.lifting_phases[-1]
    low = levers.model_copy(update={"name": "a", "course_end": 205})
    high = levers.model_copy(update={"name": "b", "course_start": 206})
    split = ENGINEER.model_copy(update={"lifting_phases": [*ENGINEER.lifting_phases[:-1], low, high]})
    assert lever_run_start(split, high) == levers.course_start
    side = SITE.courses[207].side_length_m
    assert lever_stations(high, 208, side, 5000, lever_run_start(split, high)) == lever_stations(
        levers, 208, side, 5000
    )


def test_one_ramp_in_two_phases_costs_the_same() -> None:
    ramp = ENGINEER.lifting_phases[0]
    low = ramp.model_copy(update={"name": "a", "course_end": 40})
    high = ramp.model_copy(update={"name": "b", "course_start": 41})
    split = ENGINEER.model_copy(update={"lifting_phases": [low, high, *ENGINEER.lifting_phases[1:]]})
    one, two = _run(ENGINEER), _run(split)
    assert two.total_temp_fill_m3 == pytest.approx(one.total_temp_fill_m3, rel=1e-6)
    assert two.estimated_years_total == pytest.approx(one.estimated_years_total, abs=0.1)


@pytest.mark.parametrize("unit", ["buoyancy", "counterweight"])
def test_water_and_counterweights_need_their_device(unit: str) -> None:
    raw = ENGINEER.model_dump()
    raw["lifting_phases"][0]["haul_unit"] = unit
    with pytest.raises(ValidationError, match="cannot move blocks"):
        ConstructionPlan.model_validate(raw)
    raw = ENGINEER.model_dump()
    raw["megalith_plan"]["haul_unit"] = unit
    with pytest.raises(ValidationError, match="cannot move blocks"):
        ConstructionPlan.model_validate(raw)


def test_names_references_and_order_are_checked() -> None:
    raw = ENGINEER.model_dump()
    raw["lifting_phases"].reverse()
    assert ConstructionPlan.model_validate(raw) == ENGINEER
    raw["lifting_phases"][0]["name"] = raw["lifting_phases"][1]["name"]
    with pytest.raises(ValidationError, match="its own name"):
        ConstructionPlan.model_validate(raw)
    raw = ENGINEER.model_dump()
    raw["lifting_phases"][0]["novel_assumption_ref"] = "nobody"
    with pytest.raises(ValidationError, match="unknown novel_assumption_ref"):
        ConstructionPlan.model_validate(raw)
    bad_sink = _run(_change(ENGINEER, ENGINEER.lifting_phases[0].name, spoil_sink="the moon"))
    assert any("no spoil sink 'the moon'" in v for v in bad_sink.gates["G1"].violations)


def test_granite_needs_a_way_up() -> None:
    def gaps(**changes: Any) -> list[str]:
        plan = TRADITIONALIST.model_copy(
            update={"megalith_plan": TRADITIONALIST.megalith_plan.model_copy(update=changes)}
        )
        return [v for v in _run(plan).gates["G2"].violations if v.startswith("Granite")]

    assert not gaps()
    assert "does not climb" in gaps(grade_tan_theta=0.0)[0]
    assert "no internal_ramp" in gaps(final_lift_mechanism=EdgeType.INTERNAL_RAMP)[0]


def test_pads_and_lanes_have_to_fit() -> None:
    name = "edge_lower"
    huge = _run(_change(ENGINEER, name, corner_turn_pad_m=60.0)).gates["G2"].violations
    assert any("takes more than half" in v for v in huge)
    narrow = _run(_change(ENGINEER, name, lane_width_m=1.0)).gates["G2"].violations
    assert any("too narrow" in v for v in narrow)
    tight = _run(_change(ENGINEER, name, lane_width_m=1.4)).gates["G2"]
    assert any("too narrow" in v for v in tight.conditions)


def test_elephants_are_counted_per_lane() -> None:
    plan = load_plan(repo_root() / "plans/baselines/09-green-sahara-elephants.yaml")
    phase: LiftingPhase = next(p for p in plan.lifting_phases if p.haul_unit == "elephant_team")

    def need(lanes: int) -> int:
        da = plan.disputed_assumptions
        poor = da.model_copy(update={"draft_animals": da.draft_animals.model_copy(update={"elephants": 1})})
        rep = _run(
            _change(plan, phase.name, lanes_up=lanes).model_copy(update={"disputed_assumptions": poor})
        )
        text = next(v for v in rep.gates["G5"].violations if "elephants (" in v)
        return int(text.split("requires ")[1].split()[0])

    assert need(4) == 2 * need(2)


def test_the_labour_system_is_part_of_the_worldview() -> None:
    assert _run(TRADITIONALIST, "W1a").overall_worldview_verdict == "PASS"
    da = TRADITIONALIST.disputed_assumptions.model_copy(update={"labor_regime": "permanent_professionals"})
    changed = TRADITIONALIST.model_copy(update={"disputed_assumptions": da})
    assert _run(changed, "W1a").overall_worldview_verdict == "WORLDVIEW_FAIL"
