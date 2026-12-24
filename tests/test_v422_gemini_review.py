"""v4.22: errors from Gemini's review of v4.21 (docs/ai-workflow/v4.22-decisions.md)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    FeasibilityReport,
    SimulatorConfig,
)
from pyramids.engine1.gate_common import lever_faces, roads_without_supply
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import quarry_haul_distance_m, separate_granite_ramp
from pyramids.engine2.ramp_kinematics import _ramp_headway_parts_s, haul_trip

RUNS = Path(__file__).parents[1] / "plans" / "agent-runs"
SITE = load_site()
PRIMS = load_primitives()


def _agent(folder: str) -> ConstructionPlan:
    return load_plan(RUNS / f"2026-12-23-{folder}" / "plan.yaml")


STEEP = _agent("engineer-one-steep-ramp")
MASON = _agent("mason-two-stone-ramps")
SEQUENCER = _agent("sequencer-road-of-missing-stone")
DREAMER = _agent("dreamer-hide-cushions")
TRADITIONALIST = _agent("traditionalist-staged")


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled", run_micro_des=True))


def _phase(plan: ConstructionPlan, i: int, **update: Any) -> ConstructionPlan:
    phases = list(plan.lifting_phases)
    phases[i] = phases[i].model_copy(update=update)
    return plan.model_copy(update={"lifting_phases": phases})


def _granite(plan: ConstructionPlan, **update: Any) -> ConstructionPlan:
    return plan.model_copy(update={"megalith_plan": plan.megalith_plan.model_copy(update=update)})


def _found(report: FeasibilityReport, gate: str, text: str) -> bool:
    return any(text in m for m in [*report.gates[gate].conditions, *report.gates[gate].violations])


def test_a_short_tunnel_does_not_open_all_sides_to_levers() -> None:
    a, b, c, tip = _phase(MASON, 2, course_end=171).lifting_phases
    tunnel = c.model_copy(
        update={
            "name": "tunnel",
            "course_start": 172,
            "course_end": 172,
            "edge_type": EdgeType.INTERNAL_RAMP,
            "grade_tan_theta": 0.12,
            "lanes_up": 1,
            "lanes_down": 1,
            "lane_width_m": 2.2,
            "corner_turn_pad_m": 4.5,
        }
    )
    trick = MASON.model_copy(update={"lifting_phases": [a, b, c, tunnel, tip]})
    assert lever_faces(trick, tip) == 1
    assert _run(trick).estimated_years_total > 30.0
    assert lever_faces(SEQUENCER, SEQUENCER.lifting_phases[-1]) == 1


def test_only_separate_roads_need_a_side_with_blocks() -> None:
    helix = _phase(
        STEEP,
        1,
        edge_type=EdgeType.SPIRAL_RAMP,
        parallel_tracks_per_face=1,
        active_faces=["north", "east", "south", "west"],
    )
    assert roads_without_supply(helix, helix.lifting_phases[1]) == 0
    assert roads_without_supply(TRADITIONALIST, TRADITIONALIST.lifting_phases[1]) == 3
    two = _phase(helix, 1, parallel_tracks_per_face=2)
    assert roads_without_supply(two, two.lifting_phases[1]) == 1


def test_levers_on_a_side_without_blocks_are_reported() -> None:
    north = _phase(MASON, 3, active_faces=["north"])
    assert _found(_run(north), "G2", "no blocks arrive on the sides of these levers")
    assert not _found(_run(MASON), "G2", "no blocks arrive on the sides of these levers")


def test_building_time_is_shared_over_all_stone_of_the_ramps() -> None:
    from pyramids.engine1.g1_mass import evaluate_g1
    from pyramids.engine1.gate_common import GateContext

    seen: list[tuple[float, float]] = []

    def spy(ctx: GateContext) -> Any:
        g1 = evaluate_g1(ctx)
        seen.append((g1.block_ramps_kg, sum(g1.ramp_stone_on_lanes_kg)))
        return g1

    with pytest.MonkeyPatch.context() as patch:
        patch.setattr("pyramids.engine1.gates.evaluate_g1", spy)
        evaluate_engine1_gates(SITE, PRIMS, MASON)
        evaluate_engine1_gates(SITE, PRIMS, STEEP)
    (mason_all, mason_busy), (steep_all, steep_busy) = seen
    assert mason_all - mason_busy == pytest.approx(304.9e6, rel=0.01)  # the lower part of its second ramp
    assert steep_all == pytest.approx(steep_busy)


def test_brick_ramps_take_up_room_on_the_lanes_too() -> None:
    brick = TRADITIONALIST
    for i in (1, 2):
        brick = _phase(brick, i, retaining_wall_type="tafla_mudbrick_cellular")
    assert _run(brick).detailed_verdict == "BUDGET_EXCEEDED"


def test_empty_sledges_keep_their_own_gap() -> None:
    ramp = STEEP.lifting_phases[0].model_copy(update={"lanes_up": 10, "lanes_down": 1})
    course = SITE.courses[49]
    trip = haul_trip(PRIMS, STEEP, ramp, course, 0.18, "central")
    gap_m = PRIMS.engine.empty_return_gap_m.central
    pace_s = _ramp_headway_parts_s(PRIMS, STEEP, ramp, course, 0.18, "central")[0]
    speed = PRIMS.engine.walk_back_speed_m_s.central
    assert pace_s == pytest.approx(10 * (trip.team_length_m + gap_m) / speed)


def test_slippery_clay_does_not_make_people_faster() -> None:
    steps = STEEP.lifting_phases[0]
    clay = steps.model_copy(update={"edge_type": EdgeType.STRAIGHT_RAMP})
    a, b = (haul_trip(PRIMS, STEEP, p, SITE.courses[49], 0.18, "central") for p in (steps, clay))
    assert b.crew > 1.2 * a.crew  # 1.4 until part of the other crew slipped too (v4.27, v4.28)
    assert b.speed_m_s == pytest.approx(a.speed_m_s)


def test_corner_pads_shrink_while_a_channel_is_filled() -> None:
    assert float(_run(SEQUENCER).gates["G6"].details["channel_refill_years"]) == pytest.approx(
        4.59, abs=0.05
    )  # 4.09 until pads left out their whole corner (v4.26), 4.41 until that was filled in strips (v4.27)


@pytest.mark.parametrize(("pad", "blocked"), [(3.25, True), (3.35, False)])
def test_a_sledge_must_fit_diagonally_on_the_pad(pad: float, blocked: bool) -> None:
    report = _run(_phase(STEEP, 1, corner_turn_pad_m=pad))
    assert report.micro_des_audit is not None
    assert (report.micro_des_audit.deadlocks_detected > 0) is blocked


def test_a_narrow_top_does_not_hide_the_ramp_below() -> None:
    ramp, *rest = STEEP.lifting_phases

    def part(name: str, first: int, last: int, grade: float, road_m: float) -> Any:
        return ramp.model_copy(
            update={
                "name": name,
                "course_start": first,
                "course_end": last,
                "grade_tan_theta": grade,
                "lane_width_m": road_m / 6,
            }
        )

    wide = [
        part("a", 1, 75, 0.24, 40.0),
        part("b", 76, 135, 0.2275, 40.0),
        part("top", 136, 137, 0.2275, 5.0),
    ]
    assert _found(_run(STEEP.model_copy(update={"lifting_phases": [*wide, *rest]})), "G2", "overlap by 6")


def test_ramps_side_by_side_cover_the_quarry_together() -> None:
    ramp, channel, tip = STEEP.lifting_phases
    phases = [
        ramp.model_copy(update={"course_end": 120, "grade_tan_theta": 0.18}),
        channel.model_copy(update={"course_start": 121}),
        tip,
    ]
    plan = _granite(
        STEEP.model_copy(update={"lifting_phases": phases}), grade_tan_theta=0.12, corridor_width_m=20.0
    )
    covered = float(_run(plan).gates["G7"].details["quarry_rock_under_ramp_m3"])
    assert covered == pytest.approx(239_562 + 276_654, rel=0.01)


def test_a_step_machine_pays_for_every_cycle() -> None:
    bulk, beam = DREAMER.novel_assumptions
    stated = beam.model_copy(
        update={"quantitative_params": beam.quantitative_params.model_copy(update={"cycle_rise_m": 1.4})}
    )
    plan = DREAMER.model_copy(update={"novel_assumptions": [bulk, stated]})
    before, after = _run(DREAMER), _run(plan)
    assert _found(before, "G4", "how far one cycle lifts")
    assert not _found(after, "G4", "how far one cycle lifts")
    granite = [float(r.gates["G6"].details["granite_campaign_years"]) for r in (before, after)]
    assert granite[1] > 1.5 * granite[0]


def test_a_road_from_the_north_is_supplied_from_further_away() -> None:
    road = SEQUENCER.lifting_phases[0]

    def distance(side: str) -> float:
        plan = _phase(SEQUENCER, 0, active_faces=[side])
        return quarry_haul_distance_m(plan, SITE, plan.lifting_phases[0], 10.0)

    assert distance("north") - distance("south") > SITE.courses[0].side_length_m  # round the base (v4.23)
    assert set(road.active_faces) == {"north", "south"}


def test_a_machine_on_a_gentler_slope_is_charged_its_own_ramp() -> None:
    """Gemini's finding 8 assumed that it is not. Without this charge, the delivery check would be needed."""
    plan = _granite(
        _phase(STEEP, 0, grade_tan_theta=0.28),
        final_lift_mechanism=EdgeType.NOVEL_EDGE,
        grade_tan_theta=0.15,
        novel_assumption_ref=DREAMER.novel_assumptions[1].id,
    )
    own = separate_granite_ramp(plan, SITE, PRIMS, "central")
    assert own is not None
    assert own.extra_stone_m3 + own.extra_fill_m3 > 300_000
