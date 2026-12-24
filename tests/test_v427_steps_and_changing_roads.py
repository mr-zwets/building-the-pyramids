"""v4.27: who walks on the steps of a stepped ramp, and roads whose number changes (v4.27-decisions.md)."""

from __future__ import annotations

import math

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, LiftingPhase, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine1.winding_road import road_gaps
from pyramids.engine2.ramp_kinematics import corner_pad_m, stepped_lane, wet_clay_grip

SITE, PRIMS = load_site(), load_primitives()
TAN = math.tan(math.radians(SITE.slope_deg))
RUNS = repo_root() / "plans" / "agent-runs"
STEEP = load_plan(RUNS / "2026-12-23-engineer-one-steep-ramp-repaired" / "plan.yaml")
MASON = load_plan(RUNS / "2026-12-23-mason-two-stone-ramps" / "plan.yaml")
ROAD = next(p for p in STEEP.lifting_phases if p.edge_type == EdgeType.INTEGRATED_EDGE_RAMP)


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled", run_micro_des=True))


def _kind(plan: ConstructionPlan, kind: EdgeType) -> ConstructionPlan:
    phases = [
        p.model_copy(update={"edge_type": kind}) if p.edge_type == EdgeType.HATNUB_RAMP else p
        for p in plan.lifting_phases
    ]
    beams = plan.megalith_plan.model_copy(update={"final_lift_mechanism": kind})
    return plan.model_copy(update={"lifting_phases": phases, "megalith_plan": beams})


def test_a_lane_by_hand() -> None:
    """4.3 m: a wet strip of 1.5 m and 1.4 m of steps on each side, so two of the five files stand on steps."""
    room = stepped_lane(4.3, 1.3, 0.2275, True, 0.85)
    grip = 1.0 - 3.5 * (0.2275 - 0.12)
    assert (room.files, room.on_steps) == (5, 2)
    assert room.grip == pytest.approx((2 + 3 * grip) / 5)
    assert wet_clay_grip(0.2275) == pytest.approx(grip)


@pytest.mark.parametrize("width", [1.7, 2.55, 3.4, 4.3, 4.9, 6.65])
def test_steps_never_hurt(width: float) -> None:
    room = stepped_lane(width, 1.3, 0.25, True, 0.85)
    assert room.files == max(1, int(width / 0.85 + 1e-9))
    assert wet_clay_grip(0.25) <= room.grip <= 1.0


def test_dry_or_gentle_ramps_lose_nothing() -> None:
    assert stepped_lane(4.3, 1.3, 0.2275, False, 0.85).grip == 1.0
    assert stepped_lane(4.3, 1.3, 0.10, True, 0.85).grip == 1.0


@pytest.mark.parametrize("plan", [STEEP, MASON], ids=["steep", "mason"])
def test_some_steps_are_no_worse_than_none(plan: ConstructionPlan) -> None:
    with_steps, without = _run(plan), _run(_kind(plan, EdgeType.STRAIGHT_RAMP))
    assert with_steps.estimated_years_total <= without.estimated_years_total + 0.05
    assert any("wet strip of the sledge" in c for c in with_steps.conditions)


def _roads(first: int, change: int, last: int, before: int, after: int) -> ConstructionPlan:
    faces = ["south", "north", "east", "west"]

    def part(name: str, a: int, b: int, n: int) -> LiftingPhase:
        return ROAD.model_copy(
            update={
                "name": name,
                "course_start": a,
                "course_end": b,
                "active_faces": faces[:n],
                "lanes_up": 1,
                "lanes_down": 1,
                "lane_width_m": 4.0,
                "corner_turn_pad_m": 8.0,
                "grade_tan_theta": 0.12,
            }
        )

    phases = [part("low", first, change, before), part("high", change + 1, last, after)]
    return STEEP.model_copy(update={"lifting_phases": phases})


def _low(plan: ConstructionPlan) -> dict[int, float]:
    return {g.course: g.rise_m for g in road_gaps(plan, SITE, TAN, 5.0)["low"]}


def test_a_road_that_stops_gives_no_extra_height() -> None:
    """From two roads to one: the height between them keeps shrinking with the sides (Gemini)."""
    rises = list(_low(_roads(1, 140, 165, 2, 1)).values())
    assert all(b <= a + 1e-6 for a, b in zip(rises, rises[1:], strict=False))


def test_a_new_road_may_start_right_above() -> None:
    one = _low(_roads(1, 130, 165, 1, 1))
    four = _low(_roads(1, 130, 165, 1, 4))
    top = SITE.courses[129].z_top_m
    assert four[125] < one[125]
    # A road starts on every side as soon as the change is reached, give or take the side that reaches it
    assert four[125] <= (top - SITE.courses[124].z_top_m) + 8.0


def test_the_sequencers_two_roads_overlap_before_they_become_one() -> None:
    plan = load_plan(RUNS / "2026-12-23-sequencer-road-of-missing-stone" / "plan.yaml")
    gap = next(g for g in road_gaps(plan, SITE, TAN, 5.0)["two_roads"] if g.course == 100)
    side, rise = 108.0, 0.0  # by hand, two sides with pads of 14 m
    for _ in range(2):
        step = 0.12 * (side - 28.0) / (1.0 + 0.12 / TAN)
        rise, side = rise + step, side - 2.0 * step / TAN
    assert gap.rise_m == pytest.approx(rise, abs=0.1)
    assert gap.rise_m < gap.needed_m


def test_an_open_road_has_no_pad_narrower_than_itself() -> None:
    assert ROAD.corner_turn_pad_m == 5.7
    assert corner_pad_m(ROAD) == pytest.approx(6.4)
