"""v4.30: errors from two Gemini reviews of v4.28 and v4.29 (docs/ai-workflow/v4.30-decisions.md)."""

from __future__ import annotations

from typing import Any

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan
from pyramids.engine1.g2_geometry import granite_delivery
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine2.ramp_kinematics import haul_trip
from pyramids.engine2.schedule import BuildSchedule

SITE, PRIMS = load_site(), load_primitives()
RUNS = repo_root() / "plans" / "agent-runs"
FROM_20M = load_plan(RUNS / "2026-12-25-edge-ramp-granite-from-20m" / "plan.yaml")
FROM_GROUND = load_plan(RUNS / "2026-12-25-edge-ramp-rising-granite" / "plan.yaml")
ROLLING = load_plan(RUNS / "2026-12-25-steep-ramp-rolling-blocks" / "plan.yaml")


def _granite(plan: ConstructionPlan, **changes: Any) -> ConstructionPlan:
    return plan.model_copy(update={"megalith_plan": plan.megalith_plan.model_copy(update=changes)})


def test_the_ramp_to_the_handover_height_takes_time() -> None:
    low = evaluate_engine1_gates(SITE, PRIMS, FROM_20M)
    ground = evaluate_engine1_gates(SITE, PRIMS, FROM_GROUND)
    assert low.granite_campaign_years > ground.granite_campaign_years + 0.2
    # The trip holds up the course where the beams arrive, and nothing is lost or counted twice
    arrives = next(i for i, c in enumerate(SITE.courses) if c.z_top_m > 20.0)
    assert low.pause_years[arrives] > 0.2
    for metrics in (low, ground):
        changing_roads = metrics.transition_years - metrics.channel_refill_years
        assert sum(metrics.pause_years) == pytest.approx(metrics.granite_campaign_years + changing_roads)


def test_no_declared_slope_switches_off_the_ramp_checks() -> None:
    ramp = granite_delivery(FROM_20M, SITE)
    assert ramp is not None
    assert granite_delivery(_granite(FROM_20M, grade_tan_theta=ramp[1]), SITE) == ramp


def test_haulers_and_lever_crews_are_counted_apart() -> None:
    metrics = evaluate_engine1_gates(SITE, PRIMS, FROM_20M)
    assert metrics.granite_crew > metrics.raising_crew > 0
    ground = evaluate_engine1_gates(SITE, PRIMS, FROM_GROUND)
    assert ground.raising_crew == metrics.raising_crew


def test_a_course_ends_at_the_later_of_two_waits() -> None:
    for stone, total in ((0.1, 1.8), (3.0, 3.0)):
        schedule = BuildSchedule((1.0,), (stone,), (0.8,), 0.0)
        assert float(schedule.bulk_years()) + 0.8 == pytest.approx(total)


def test_the_way_back_needs_no_room_for_the_rope() -> None:
    ramp, course = ROLLING.lifting_phases[0], SITE.courses[49]
    trip = haul_trip(PRIMS, ROLLING, ramp, course, 0.2, "central")
    assert trip.team_length_m - trip.empty_length_m == pytest.approx(PRIMS.engine.rolling_stage_m.central)
