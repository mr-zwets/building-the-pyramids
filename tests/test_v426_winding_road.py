"""v4.26: open roads climb only between level corner pads (docs/ai-workflow/v4.26-decisions.md)."""

from __future__ import annotations

import math

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, LiftingPhase, SimulatorConfig
from pyramids.engine1.gate_common import channel_notch_m3
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine1.winding_road import free_deck_m2, pads_notch_m3, rise_below_m, road_gaps, turns_in_phase

SITE = load_site()
TAN = math.tan(math.radians(SITE.slope_deg))
PLANS = repo_root() / "plans"
MINIMALIST = load_plan(PLANS / "agent-runs" / "2026-12-23-minimalist-one-rubble-ramp" / "plan.yaml")
OPEN_ROADS = load_plan(PLANS / "baselines" / "06b-rosell-roig-steelman.yaml")
ROAD = MINIMALIST.lifting_phases[1]


def _road(**update: object) -> LiftingPhase:
    return ROAD.model_copy(update=update)


def test_geminis_figures_for_the_way_down() -> None:
    """Four sides below course 174 and 200: 4.11 m and 0.26 m gained, by an independent calculation."""
    assert rise_below_m(ROAD, 37.51, 4, TAN) == pytest.approx(4.11, abs=0.02)
    assert rise_below_m(MINIMALIST.lifting_phases[2], 13.84, 4, TAN) == pytest.approx(0.26, abs=0.05)


def test_pads_as_wide_as_the_side_leave_no_climb() -> None:
    assert rise_below_m(_road(corner_turn_pad_m=20.0), 40.0, 1, TAN) == 0.0


def test_walking_up_and_down_agree() -> None:
    gap = road_gaps(MINIMALIST, SITE, TAN, 5.0)[ROAD.name][0]
    below = SITE.courses[gap.course - 1]
    side_above = below.side_length_m - 2.0 * gap.rise_m / TAN
    assert rise_below_m(ROAD, side_above, 4, TAN) == pytest.approx(gap.rise_m, rel=1e-3)


def test_the_road_is_followed_into_the_next_phase() -> None:
    """A wide road under a narrow one: the wall behind the wide pad counts."""
    names = road_gaps(MINIMALIST, SITE, TAN, 5.0)
    assert any(g.course > 160 and g.rise_m < g.needed_m for g in names[ROAD.name])


def test_a_road_that_ends_below_a_full_turn_cannot_overlap() -> None:
    short = MINIMALIST.model_copy(update={"lifting_phases": [_road(course_start=81, course_end=95)]})
    assert road_gaps(short, SITE, TAN, 5.0) == {}


def test_room_beside_the_roads() -> None:
    course = SITE.courses[178]
    roads = OPEN_ROADS.lifting_phases[0]
    side, area = course.side_length_m, course.area_m2
    free = free_deck_m2(roads, side, area, TAN)
    assert 0.3 * area < free < 0.5 * area  # subtracting four whole triangles gave less than nothing
    assert channel_notch_m3(1.0 / roads.grade_tan_theta, 7.2, TAN, 4) > area
    # Far down, where nothing overlaps, the two agree but for the level pads
    low = SITE.courses[20]
    room = free_deck_m2(_road(), low.side_length_m, low.area_m2, TAN)
    slope_only = channel_notch_m3(1.0 / ROAD.grade_tan_theta, 12.78, TAN, 1)
    assert slope_only < low.area_m2 - room < 2.0 * slope_only


def test_a_pad_leaves_out_the_corner_above_it() -> None:
    pad = 16.6
    n = 400
    cells = [(i + 0.5) * pad / n for i in range(n)]
    corner = sum(min(x, y) for x in cells for y in cells) * (pad / n) ** 2 * TAN
    assert pads_notch_m3(ROAD, SITE, TAN) / turns_in_phase(ROAD, SITE) == pytest.approx(corner, rel=1e-3)


@pytest.mark.parametrize(
    "name",
    [
        "minimalist-one-rubble-ramp",
        "engineer-one-steep-ramp",
        "sequencer-road-of-missing-stone",
        "leaning-rubble-ramp",
    ],
)
def test_the_repair_clears_and_goes_as_far_as_it_can(name: str) -> None:
    plan = load_plan(PLANS / "agent-runs" / f"2026-12-23-{name}-repaired" / "plan.yaml")

    def clears(p: ConstructionPlan) -> bool:
        return all(g.rise_m >= g.needed_m for v in road_gaps(p, SITE, TAN, 5.0).values() for g in v)

    assert clears(plan)
    phases = [
        p.model_copy(update={"course_end": p.course_end + 1}) if p.name == "narrow_road" else p
        for p in plan.lifting_phases
        if p.edge_type.value != "lever_tier"
    ]
    assert not clears(plan.model_copy(update={"lifting_phases": phases}))


def test_filling_the_roads_gets_setbacks_too() -> None:
    plan = load_plan(PLANS / "agent-runs" / "2026-12-23-minimalist-one-rubble-ramp-repaired" / "plan.yaml")
    sim = SimulatorConfig(supply_mode="coupled", stochastic_runs=2000, seed=1)
    report = evaluate_plan(SITE, load_primitives(), plan, sim)
    assert report.stochastic_summary is not None
    refill = float(report.gates["G6"].details["channel_refill_years"])
    spread = report.stochastic_summary.p90_years - report.stochastic_summary.p50_years
    assert refill > 1.0 and spread > 2.0
    assert any("wet clay without steps" in c for c in report.conditions)
