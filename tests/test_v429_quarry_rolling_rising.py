"""v4.29: quarry levels open in turn, blocks that roll, granite that rises (docs/ai-workflow/v4.29-decisions.md)."""

from __future__ import annotations

import math

import pytest
from pydantic import ValidationError

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, FeasibilityReport, LiftingPhase, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.ramp_kinematics import haul_trip
from pyramids.engine2.schedule import cut_with_levels_opening

SITE, PRIMS = load_site(), load_primitives()
RUNS = repo_root() / "plans" / "agent-runs"
STEEP = load_plan(RUNS / "2026-12-23-engineer-one-steep-ramp-repaired" / "plan.yaml")
ROLLING = load_plan(RUNS / "2026-12-25-steep-ramp-rolling-blocks" / "plan.yaml")
EDGE = load_plan(RUNS / "2026-12-25-rosell-roig-edge-ramp-repaired" / "plan.yaml")
RISING = load_plan(RUNS / "2026-12-25-edge-ramp-rising-granite" / "plan.yaml")


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled"))


def test_levels_open_in_turn() -> None:
    # Half pace for a year, then full pace: 0.5 is cut in the first year, the rest takes as long as before
    assert cut_with_levels_opening([0.25, 0.75, 1.0], [0.5, 1.0], 1.0) == pytest.approx([0.5, 1.0, 1.0])
    assert sum(cut_with_levels_opening([2.0], [0.5, 1.0], 1.0)) == pytest.approx(2.5)
    # One level, or no wait: nothing changes
    assert cut_with_levels_opening([0.3, 0.4], [1.0], 1.0) == [0.3, 0.4]
    assert cut_with_levels_opening([0.3, 0.4], [0.5, 1.0], 0.0) == [0.3, 0.4]


def test_a_rope_over_the_block_halves_the_pull_and_doubles_the_walk() -> None:
    ramp, course = ROLLING.lifting_phases[0], SITE.courses[49]
    trip = haul_trip(PRIMS, ROLLING, ramp, course, 0.2, "central")
    theta = math.atan(ramp.grade_tan_theta)
    pull = course.typical_block_mass_kg * 9.81 * (math.sin(theta) + 0.2 * math.cos(theta)) / 2.0
    assert trip.crew == pytest.approx(pull / 120.0, abs=1.0)
    walk = 80.0 / (120.0 + 70.0 * 9.81 * math.sin(theta))  # a person's power over pull and own weight
    assert trip.speed_m_s == pytest.approx(15.0 / (2.0 * 15.0 / walk + 120.0), rel=0.02)


def test_rolling_is_only_for_straight_ramps() -> None:
    corner = STEEP.lifting_phases[1].model_dump()
    with pytest.raises(ValidationError, match="no trial of turning"):
        LiftingPhase.model_validate({**corner, "lubricant": "rolling_block"})


def test_the_rolling_plan_changes_nothing_else() -> None:
    first = ROLLING.lifting_phases[0].model_copy(update={"lubricant": "wetted_tafla_sleepers"})
    assert (first, *ROLLING.lifting_phases[1:]) == tuple(STEEP.lifting_phases)
    assert ROLLING.megalith_plan == STEEP.megalith_plan
    assert ROLLING.disputed_assumptions == STEEP.disputed_assumptions
    assert _run(ROLLING).estimated_years_total > 2.0 * _run(STEEP).estimated_years_total


def test_rising_granite_needs_no_corner_but_must_be_ready_first() -> None:
    assert RISING.lifting_phases == EDGE.lifting_phases
    before, after = _run(EDGE), _run(RISING)
    assert any("to turn on phase" in v for v in before.gates["G2"].violations)
    assert not any("to turn on phase" in v for v in after.gates["G2"].violations)
    assert before.engine2_report is not None and after.engine2_report is not None
    assert before.engine2_report.granite_stall_years == 0.0
    assert after.engine2_report.granite_stall_years > 3.0


def test_slow_raising_holds_up_the_laying() -> None:
    machine = RISING.novel_assumptions[0]

    def with_cycle(seconds: float) -> ConstructionPlan:
        params = machine.quantitative_params.model_copy(update={"cycle_time_s": seconds})
        slow = machine.model_copy(update={"quantitative_params": params})
        return RISING.model_copy(update={"novel_assumptions": [slow]})

    fast, slow = (_run(with_cycle(s)).estimated_years_granite_campaign for s in (600.0, 60_000.0))
    assert slow > fast + 1.0
