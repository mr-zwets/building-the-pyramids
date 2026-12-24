"""v4.21: errors found by the second round of pharaoh agents (docs/ai-workflow/v4.21-decisions.md)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    FeasibilityReport,
    LiftingPhase,
    SimulatorConfig,
)
from pyramids.engine1.gate_common import lever_faces
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import quarry_haul_distance_m, reuse_from_course
from pyramids.engine2.ramp_kinematics import _ramp_headway_parts_s, haul_trip

RUNS = Path(__file__).parents[1] / "plans" / "agent-runs"
SITE = load_site()
PRIMS = load_primitives()
ENGINEER = load_plan(RUNS / "2026-12-23-engineer-staged" / "plan.yaml")
TRADITIONALIST = load_plan(RUNS / "2026-12-23-traditionalist-staged" / "plan.yaml")


def _agent(folder: str, name: str) -> ConstructionPlan:
    return load_plan(RUNS / f"2026-12-23-{folder}" / f"{name}.yaml")


STEEP = _agent("engineer-one-steep-ramp", "plan")


def _run(plan: ConstructionPlan, **config: Any) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled", **config))


def _phases(plan: ConstructionPlan, phases: list[LiftingPhase]) -> ConstructionPlan:
    return plan.model_copy(update={"lifting_phases": phases})


def _found(report: FeasibilityReport, gate: str, text: str) -> bool:
    return any(text in m for m in [*report.gates[gate].conditions, *report.gates[gate].violations])


def test_ramp_stone_takes_up_room_on_the_ramp() -> None:
    v14, v15 = (_agent("mason-two-stone-ramps", f"tests/{n}") for n in ("v14", "v15"))
    lift = [sum(w.lift_days for w in evaluate_engine1_gates(SITE, PRIMS, p).course_work) for p in (v14, v15)]
    assert lift[0] != pytest.approx(lift[1], rel=0.02)  # 614,000 against 965,000 m3 of ramp
    assert _run(TRADITIONALIST).gates["G6"].details["ramp_stone_on_lanes_years"] > 1.0


def test_filling_a_channel_goes_strip_by_strip() -> None:
    """The Sequencer calculated 5.75 years by hand, with part of the last strip at half pace."""
    plan = _agent("sequencer-road-of-missing-stone", "plan")
    years = float(_run(plan).gates["G6"].details["channel_refill_years"])
    assert 4.0 < years < 6.0


def test_one_lane_down_limits_the_lanes_up() -> None:
    ramp = STEEP.lifting_phases[0]
    course = SITE.courses[60]

    def per_lane(up: int, down: int) -> float:
        phase = ramp.model_copy(update={"lanes_up": up, "lanes_down": down})
        return _ramp_headway_parts_s(PRIMS, STEEP, phase, course, 0.18, "central")[0]

    assert per_lane(20, 1) == pytest.approx(2.0 * per_lane(10, 1))
    assert per_lane(1, 1) == pytest.approx(per_lane(1, 5))


def test_poor_footing_sets_the_crew_and_the_pace() -> None:
    steps = STEEP.lifting_phases[0]
    smooth = steps.model_copy(update={"edge_type": EdgeType.STRAIGHT_RAMP})
    on_steps, on_clay = (
        haul_trip(PRIMS, STEEP, p, SITE.courses[60], 0.18, "central") for p in (steps, smooth)
    )
    assert on_clay.crew > 1.2 * on_steps.crew  # 1.4 until part of the other crew slipped too (v4.27, v4.28)


def test_haul_from_the_quarry_ends_at_the_foot_of_the_ramp() -> None:
    ramp = STEEP.lifting_phases[0]
    top_m = SITE.courses[ramp.course_end - 1].z_top_m
    south, west = (
        quarry_haul_distance_m(STEEP, SITE, ramp.model_copy(update={"active_faces": [f]}), top_m)
        for f in ("south", "west")
    )
    assert south < 200.0
    assert west == pytest.approx(750.0, rel=0.05)  # 740 m by hand (Engineer), 771 m (Sequencer)


def test_a_machine_is_not_faster_than_its_own_cycle() -> None:
    slow = _agent("dreamer-hide-cushions", "tests/test_beam_slow")
    base = _agent("dreamer-hide-cushions", "tests/test_base")
    assert _run(slow).estimated_years_total > _run(base).estimated_years_total + 10.0


def test_levers_work_only_where_blocks_arrive() -> None:
    four, south = (_agent("engineer-one-steep-ramp", f"tests/{n}") for n in ("t02", "t07"))
    assert [lever_faces(p, p.lifting_phases[-1]) for p in (four, south, ENGINEER)] == [
        1,
        1,
        1,
    ]  # v4.22: one winding road ends on one side


def test_face_ramps_need_a_way_to_their_side() -> None:
    assert _found(_run(TRADITIONALIST), "G2", "3 of its roads start on a side where no blocks arrive")
    assert not _found(_run(ENGINEER), "G2", "start on a side where")


def test_a_ramp_that_narrows_is_paid_for_once() -> None:
    narrow, wide = _run(_agent("engineer-one-steep-ramp", "tests/e9_narrowing_ramp")), _run(STEEP)
    assert narrow.total_temp_fill_m3 < wide.total_temp_fill_m3
    fill = _run(
        _agent("sequencer-road-of-missing-stone", "tests/e4_road_narrowed_above_100")
    ).total_temp_fill_m3
    assert fill == pytest.approx(603_000, rel=0.01)  # the Sequencer's hand calculation


def test_a_steep_ramp_in_use_does_not_pay_for_the_granite_ramp() -> None:
    south = _run(_agent("sequencer-road-of-missing-stone", "tests/t06"))
    west = _run(_agent("sequencer-road-of-missing-stone", "tests/e1_granite_ramp_beside_west_road"))
    assert south.total_temp_fill_m3 == pytest.approx(west.total_temp_fill_m3, rel=0.01)


def test_a_ramp_is_reused_only_after_the_last_beam() -> None:
    plan = _agent("mason-two-stone-ramps", "tests/t1_reuse_before_chevrons")
    ramp = plan.lifting_phases[0]
    assert ramp.course_end == 79
    assert reuse_from_course(plan, SITE, ramp) >= 85


def test_two_ramps_on_one_side_must_fit() -> None:
    assert _found(
        _run(_agent("mason-two-stone-ramps", "tests/t2_overlapping_south_ramps")), "G2", "overlap by"
    )
    assert not _found(_run(ENGINEER), "G2", "overlap by")


def test_quarry_shortage_open_channel_and_beams_at_bends_are_conditions() -> None:
    assert _found(_run(_agent("mason-two-stone-ramps", "plan")), "G7", "more than the measured volume")
    sequencer = _run(_agent("sequencer-road-of-missing-stone", "plan"))
    assert _found(sequencer, "G3", "wall behind the open channel, up to 17.8 m high")
    assert _found(sequencer, "G5", "pulling round a post at a bend")


def test_a_machine_on_the_steps_needs_support_for_its_blocks() -> None:
    assert _found(_run(_agent("dreamer-hide-cushions", "plan")), "G2", "less than half of the block's depth")


def test_lever_lanes_do_not_widen_the_setbacks() -> None:
    *rest, levers = STEEP.lifting_phases
    p90 = []
    for down in (0, 1):
        plan = _phases(STEEP, [*rest, levers.model_copy(update={"lanes_down": down})])
        summary = _run(plan, stochastic_runs=300).stochastic_summary
        assert summary is not None
        p90.append(summary.p90_years)
    assert p90[0] == p90[1]
