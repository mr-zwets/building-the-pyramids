"""v4.23: errors from Gemini's review of v4.22 (docs/ai-workflow/v4.23-decisions.md)."""

from __future__ import annotations

from typing import Any

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, LiftingPhase, SimulatorConfig
from pyramids.engine1.g2_geometry import granite_delivery
from pyramids.engine1.gate_common import lever_faces, roads_without_supply
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import quarry_haul_distance_m, separate_granite_ramp

SITE = load_site()
PRIMS = load_primitives()
ALL_SIDES = ["north", "east", "south", "west"]


def _agent(folder: str) -> ConstructionPlan:
    return load_plan(repo_root() / "plans" / "agent-runs" / f"2026-12-23-{folder}" / "plan.yaml")


STEEP = _agent("engineer-one-steep-ramp")
MASON = _agent("mason-two-stone-ramps")
SEQUENCER = _agent("sequencer-road-of-missing-stone")
DREAMER = _agent("dreamer-hide-cushions")


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled", run_micro_des=True))


def _phases(plan: ConstructionPlan, phases: list[LiftingPhase]) -> ConstructionPlan:
    return plan.model_copy(update={"lifting_phases": phases})


def _granite(plan: ConstructionPlan, **update: Any) -> ConstructionPlan:
    return plan.model_copy(update={"megalith_plan": plan.megalith_plan.model_copy(update=update)})


def _with_course(plan: ConstructionPlan, **update: Any) -> ConstructionPlan:
    """The last course below the tip levers handled by another method."""
    *low, last, tip = plan.lifting_phases
    top = last.course_end
    one = last.model_copy(update={"name": "one-course", "course_start": top, "course_end": top, **update})
    return _phases(plan, [*low, last.model_copy(update={"course_end": top - 1}), one, tip])


def test_tracks_up_the_face_pay_for_the_way_back_once() -> None:
    no_lane_down = _phases(
        DREAMER,
        [
            p.model_copy(update={"lanes_down": 0}) if p.edge_type == EdgeType.NOVEL_EDGE else p
            for p in DREAMER.lifting_phases
        ],
    )
    assert _run(no_lane_down).estimated_years_total == pytest.approx(_run(DREAMER).estimated_years_total)


def test_one_course_does_not_open_four_sides_to_levers() -> None:
    small = {"lanes_up": 1, "lanes_down": 1, "corner_turn_pad_m": 4.5}
    channels = _with_course(
        SEQUENCER,
        active_faces=["south"],
        parallel_tracks_per_face=4,
        grade_tan_theta=0.18,
        lane_width_m=1.6,
        **small,
    )
    tunnels = _with_course(
        MASON,
        edge_type=EdgeType.INTERNAL_RAMP,
        parallel_tracks_per_face=4,
        grade_tan_theta=0.12,
        lane_width_m=2.2,
        **small,
    )
    tracks = _with_course(
        MASON, edge_type=EdgeType.FLANK_TRACK, active_faces=ALL_SIDES, grade_tan_theta=1.273
    )
    for plan in (channels, tunnels):
        assert lever_faces(plan, plan.lifting_phases[-1]) == 1
    # Tracks are charged from the ground up on each side, so they do serve four sides
    assert lever_faces(tracks, tracks.lifting_phases[-1]) == 4
    assert roads_without_supply(channels, channels.lifting_phases[-2]) == 3
    # Machines that stand on all sides from the ground up keep serving them
    assert lever_faces(DREAMER, DREAMER.lifting_phases[-1]) == 4


def test_levers_get_no_more_than_the_way_below_brings() -> None:
    """With a ramp that hardly works, the levers above it wait for blocks."""
    *low, last, tip = MASON.lifting_phases
    top = last.course_end

    def lever_days(availability: float) -> float:
        one = last.model_copy(
            update={
                "name": "top",
                "course_start": top,
                "course_end": top,
                "availability": availability,
                "lanes_up": 1,
            }
        )
        plan = _phases(MASON, [*low, last.model_copy(update={"course_end": top - 1}), one, tip])
        work = evaluate_engine1_gates(SITE, PRIMS, plan).course_work
        return sum(w.lift_days for w in work if w.course >= tip.course_start)

    assert lever_days(0.101) > 1.05 * lever_days(0.9)


def test_a_permanent_granite_ramp_stays_over_the_quarry() -> None:
    ramp, channel, tip = STEEP.lifting_phases
    low = ramp.model_copy(
        update={
            "course_end": 68,
            "grade_tan_theta": 0.115,
            "lanes_up": 8,
            "lanes_down": 2,
            "lane_width_m": 3.6,
            "recycle_into_upper_core_fraction": 0.95,
        }
    )
    plan = _phases(STEEP, [low, channel.model_copy(update={"course_start": 69}), tip])
    plan = _granite(plan, grade_tan_theta=0.115, corridor_width_m=12.0)
    details = _run(plan).gates["G7"].details
    assert float(details["quarry_rock_under_ramp_m3"]) == pytest.approx(338_598, rel=0.01)


def _step_machine(handover_m: float) -> ConstructionPlan:
    bulk, beam = DREAMER.novel_assumptions
    stated = beam.model_copy(
        update={"quantitative_params": beam.quantitative_params.model_copy(update={"cycle_rise_m": 1.4})}
    )
    plan = DREAMER.model_copy(update={"novel_assumptions": [bulk, stated]})
    return _granite(plan, handover_elevation_m=handover_m)


def test_a_handover_without_a_ramp_saves_no_cycles() -> None:
    years = [float(_run(_step_machine(h)).gates["G6"].details["granite_campaign_years"]) for h in (0.0, 42.9)]
    assert years[0] == pytest.approx(years[1])


def test_a_steeper_upper_ramp_that_delivers_beams_is_checked() -> None:
    ramp, channel, tip = STEEP.lifting_phases
    beam = DREAMER.novel_assumptions[1]
    machine = beam.model_copy(
        update={
            "quantitative_params": beam.quantitative_params.model_copy(update={"drive_mode": "capstan_winch"})
        }
    )
    phases = [
        ramp.model_copy(
            update={"edge_type": EdgeType.STRAIGHT_RAMP, "course_end": 60, "grade_tan_theta": 0.12}
        ),
        channel.model_copy(
            update={
                "course_start": 61,
                "course_end": 195,
                "grade_tan_theta": 0.24,
                "lanes_up": 2,
                "lane_width_m": 2.2,
                "corner_turn_pad_m": 8.8,
            }
        ),
        tip.model_copy(update={"course_start": 196}),
    ]
    plan = _granite(
        _phases(STEEP, phases).model_copy(update={"novel_assumptions": [machine]}),
        final_lift_mechanism=EdgeType.NOVEL_EDGE,
        grade_tan_theta=0.20,
        rope_count=10,
        delivery_mechanism=EdgeType.INTEGRATED_EDGE_RAMP,
        handover_elevation_m=64.5,
        novel_assumption_ref=machine.id,
    )
    assert separate_granite_ramp(plan, SITE, PRIMS, "central") is None
    assert granite_delivery(plan, SITE) is not None


def test_stone_for_the_north_side_goes_round_the_pyramid() -> None:
    first, *rest = SEQUENCER.lifting_phases
    north = first.model_copy(update={"active_faces": ["north"]})
    plan = _phases(SEQUENCER, [north, *rest])
    assert quarry_haul_distance_m(plan, SITE, north, 1.0) > 770.0
