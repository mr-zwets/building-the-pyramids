"""v4.20: the errors Gemini found in v4.19 (docs/ai-workflow/gemini-review-v4.19.md)."""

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
from pyramids.engine1.g2_geometry import granite_delivery
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import separate_granite_ramp, separate_granite_ramp_top_m

RUNS = Path(__file__).parents[1] / "plans" / "agent-runs"
SITE = load_site()
PRIMS = load_primitives()
ENGINEER = load_plan(RUNS / "2026-12-23-engineer-staged" / "plan.yaml")
TRADITIONALIST = load_plan(RUNS / "2026-12-23-traditionalist-staged" / "plan.yaml")
RAMP, EDGE, *UPPER = ENGINEER.lifting_phases


def _run(plan: ConstructionPlan, **config: Any) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled", **config))


def _plan(
    plan: ConstructionPlan,
    phases: list[LiftingPhase],
    granite: dict[str, Any] | None = None,
    **assumed: Any,
) -> ConstructionPlan:
    return plan.model_copy(
        update={
            "lifting_phases": phases,
            "megalith_plan": plan.megalith_plan.model_copy(update=granite or {}),
            "disputed_assumptions": plan.disputed_assumptions.model_copy(update=assumed),
        }
    )


def _oxen(n: int) -> Any:
    return ENGINEER.disputed_assumptions.draft_animals.model_copy(update={"oxen": n})


def _lock(**update: Any) -> LiftingPhase:
    lock = {
        "edge_type": EdgeType.WATER_LOCK,
        "active_faces": ["south"],
        "lanes_up": 4,
        "lanes_down": 0,
        "lane_width_m": 2.0,
        "grade_tan_theta": 1.0,
        "water_shaft_lined": True,
        "water_source": "nile_manual_lift",
        "parallel_tracks_per_face": 1,
    }
    return EDGE.model_copy(update={**lock, **update})


def test_water_locks_must_fit_the_block_and_are_a_condition() -> None:
    wide, thin = (_run(_plan(ENGINEER, [RAMP, _lock(lane_width_m=w), *UPPER])) for w in (2.0, 0.51))
    assert any("water locks" in c for c in wide.gates["G2"].conditions)
    assert not any("too narrow" in v for v in wide.gates["G2"].violations)
    assert any("too narrow" in v for v in thin.gates["G2"].violations)


def test_every_water_shaft_costs_stone_and_timber() -> None:
    few, many = (_run(_plan(ENGINEER, [RAMP, _lock(lanes_up=n), *UPPER])) for n in (2, 8))
    assert few.engine2_report is not None and many.engine2_report is not None
    assert many.engine2_report.timber_m3_required > few.engine2_report.timber_m3_required + 1_000
    assert many.total_temp_fill_m3 > few.total_temp_fill_m3 + 1_000


@pytest.mark.parametrize("road_m", [26.6, 10.0])
def test_extending_a_ramp_costs_the_difference_between_the_two_ramps(road_m: float) -> None:
    """Gemini's hand calculation: 119,211 m3 for the walled ramp and 29,361 m3 for the solid one."""
    lanes = {"lanes_up": 1, "lanes_down": 0, "lane_width_m": road_m} if road_m == 10.0 else {}
    lower = RAMP.model_copy(update={"course_end": 74, **lanes})
    edge = EDGE.model_copy(update={"course_start": 75})
    ramp = separate_granite_ramp(
        _plan(ENGINEER, [lower, edge, *UPPER], {"corridor_width_m": road_m}), SITE, PRIMS, "central"
    )
    assert ramp is not None
    expected = {26.6: (69_457, 49_754), 10.0: (29_361, 0)}[road_m]
    assert (ramp.extra_stone_m3, ramp.extra_fill_m3) == pytest.approx(expected, rel=0.01, abs=50)


def test_tunnels_and_short_corner_pads_are_noticed() -> None:
    tunnel = EDGE.model_copy(update={"edge_type": EdgeType.INTERNAL_RAMP})
    report = _run(_plan(ENGINEER, [RAMP, tunnel, *UPPER]))
    assert any("roof over the" in c for c in report.gates["G2"].conditions)
    short = UPPER[0].model_copy(update={"corner_turn_pad_m": 2.9})
    report = _run(_plan(ENGINEER, [RAMP, EDGE, short, *UPPER[1:]]))
    assert any("corner turn pad" in v for v in report.gates["G2"].violations)


def test_the_spot_check_looks_at_corners_of_every_phase() -> None:
    tiny = UPPER[0].model_copy(update={"corner_turn_pad_m": 1.5})
    for phases, stuck in (([RAMP, EDGE, *UPPER], False), ([RAMP, EDGE, tiny, *UPPER[1:]], True)):
        audit = _run(_plan(ENGINEER, phases), run_micro_des=True).micro_des_audit
        assert audit is not None
        assert (audit.deadlocks_detected > 0) is stuck


def test_granite_on_its_way_to_a_counterweight_is_checked() -> None:
    lift = {
        "final_lift_mechanism": EdgeType.COUNTERWEIGHT,
        "delivery_mechanism": EdgeType.STRAIGHT_RAMP,
        "handover_elevation_m": 64.5,
        "grade_tan_theta": 0.05,
        "corridor_width_m": 3.0,
        "rope_count": 10,
        "rope_redirection": "rotating_sheave",
    }
    report = _run(_plan(TRADITIONALIST, TRADITIONALIST.lifting_phases, lift))
    for gate in ("G4", "G5"):
        found = [*report.gates[gate].violations, *report.gates[gate].conditions]
        assert any(m.startswith("On the way to the handover point") for m in found)


@pytest.mark.parametrize(("slope", "checked"), [(0.0, True), (0.025, False), (0.08, True)])
def test_a_machine_on_its_own_slope_is_not_charged_twice(slope: float, checked: bool) -> None:
    """Capstans that pull 400 t up their own 2.5% causeway do not also use the blocks' 5% ramp."""
    plan = load_plan(RUNS.parent / "wildcards" / "wildcard-khafre-400t-bronze-age-v1.yaml")
    plan = _plan(plan, plan.lifting_phases, {"grade_tan_theta": slope})
    assert (granite_delivery(plan, load_site(plan.site_id)) is not None) is checked


def test_only_a_stepped_ramp_is_a_stepped_ramp_for_the_granite() -> None:
    for own, granite, separate in (
        (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP, True),
        (EdgeType.HATNUB_RAMP, EdgeType.HATNUB_RAMP, False),
        (EdgeType.HATNUB_RAMP, EdgeType.STRAIGHT_RAMP, False),
    ):
        ramp = RAMP.model_copy(update={"edge_type": own})
        plan = _plan(ENGINEER, [ramp, EDGE, *UPPER], {"final_lift_mechanism": granite})
        assert (separate_granite_ramp_top_m(plan, SITE) > 0.0) is separate


def test_oxen_at_bends_and_on_the_face() -> None:
    team = EDGE.model_copy(update={"haul_unit": "oxen_team"})
    bends = _run(_plan(ENGINEER, [RAMP, team, *UPPER], draft_animals=_oxen(500)))
    assert any("oxen pulling a sledge round a bend" in c for c in bends.gates["G5"].conditions)
    cliff = team.model_copy(
        update={"edge_type": EdgeType.FLANK_TRACK, "grade_tan_theta": 1.27, "rope_redirection": "none"}
    )
    face = _run(_plan(ENGINEER, [RAMP, cliff, *UPPER], draft_animals=_oxen(3_000)))
    assert any("pull on a face" in v for v in face.gates["G5"].violations)


def test_idle_oxen_do_not_speed_up_people() -> None:
    crew = {"peak_workforce": 12_000}
    without, idle = (
        _run(_plan(ENGINEER, [RAMP, _lock(lanes_up=10), *UPPER], draft_animals=_oxen(n), **crew))
        for n in (0, 500)
    )
    assert idle.estimated_years_total == without.estimated_years_total


def test_ballast_crews_work_only_where_a_counterweight_runs() -> None:
    lift = {
        "edge_type": EdgeType.COUNTERWEIGHT,
        "lanes_up": 12,
        "lanes_down": 0,
        "active_faces": ["north", "east", "south", "west"],
        "grade_tan_theta": 0.5,
        "rope_redirection": "rotating_sheave",
    }
    from pyramids.engine1.gates import evaluate_engine1_gates

    work = evaluate_engine1_gates(
        SITE, PRIMS, _plan(ENGINEER, [RAMP, EDGE.model_copy(update=lift), *UPPER])
    ).course_work
    assert all(w.ballast_people == 0 for w in work[: RAMP.course_end])
    assert any(w.ballast_people > 0 for w in work[RAMP.course_end : EDGE.course_end])


def test_filling_a_channel_shares_its_only_lane() -> None:
    def refill(lanes_down: int) -> float:
        channels = [
            p.model_copy(update={"lanes_down": lanes_down})
            if p.edge_type == EdgeType.INTEGRATED_EDGE_RAMP
            else p
            for p in (EDGE, *UPPER)
        ]
        return float(_run(_plan(ENGINEER, [RAMP, *channels])).gates["G6"].details["channel_refill_years"])

    # A channel a third narrower holds less than half the stone, but sharing the lane takes back part of that
    # gain (v4.21: the wider one also shares its last lane, so less than before)
    assert refill(0) > 0.6 * refill(1)


def test_splitting_a_ramp_does_not_hide_a_full_spoil_heap() -> None:
    ramp, *rest = TRADITIONALIST.lifting_phases
    ramp = ramp.model_copy(update={"spoil_sink": "eastern_escarpment_talus"})
    halves = [
        ramp.model_copy(update={"course_end": 62}),
        ramp.model_copy(update={"name": "upper", "course_start": 63}),
    ]
    for phases in ([ramp], halves):
        report = _run(_plan(TRADITIONALIST, [*phases, *rest]))
        assert any("spoil sink" in c for c in report.gates["G1"].conditions)
