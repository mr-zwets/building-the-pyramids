"""Rules added or corrected after the 2026-12-22 design runs, each checked on both sides of its limit."""

from __future__ import annotations

import math
from typing import Any

import pytest

from pyramids.analysis.sensitivity import with_step_staging
from pyramids.bounds.ground_ramp import stone_ramp_section
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, FeasibilityReport, PrimitiveSet, SimulatorConfig
from pyramids.engine1.gate_common import channel_notch_m3, solid_ramp_stability
from pyramids.engine1.simulator import evaluate_plan

RUNS = repo_root() / "plans/agent-runs"
TRADITIONALIST = RUNS / "2026-12-22-strict-w1a-traditionalist/plan.yaml"
ENGINEER = RUNS / "2026-12-22-mode-a-engineer/plan.yaml"
INHERITOR = RUNS / "2026-12-22-wildcard-inheritor/plan.yaml"
SWINGS = RUNS / "2026-12-22-w6-wildcard-resonant-swings/plan.yaml"
SITE = load_site("giza-khufu")
PRIMS = load_primitives()


def _run(plan: ConstructionPlan, prims: PrimitiveSet = PRIMS) -> FeasibilityReport:
    return evaluate_plan(SITE, prims, plan, SimulatorConfig(supply_mode="coupled"))


def _with_phase(plan: ConstructionPlan, index: int, **changes: Any) -> ConstructionPlan:
    phases = list(plan.lifting_phases)
    phases[index] = phases[index].model_copy(update=changes)
    return plan.model_copy(update={"lifting_phases": phases})


def _hits(rep: FeasibilityReport, text: str) -> list[str]:
    return [v for g in rep.gates.values() for v in [*g.violations, *g.conditions] if text in v]


def test_ramp_side_walls_must_fit_on_the_face() -> None:
    plan = load_plan(ENGINEER)
    ramp = plan.lifting_phases[0]
    face = 0.90 * SITE.courses[ramp.course_end - 1].side_length_m
    lanes = (ramp.lanes_up + ramp.lanes_down) * ramp.parallel_tracks_per_face
    # Fill between battered walls: the walls add width beyond the road itself
    fits = _with_phase(plan, 0, lane_width_m=face / lanes * 0.60)
    too_wide = _with_phase(plan, 0, lane_width_m=face / lanes * 1.02)
    assert not _hits(_run(fits), "wider than the usable face")
    assert _hits(_run(too_wide), "wider than the usable face")


def test_tall_stone_ramp_is_never_charged_more_than_a_solid_one() -> None:
    args = {"road_width_m": 20.0, "wall_base_m": 34.0, "primitives": PRIMS, "corner": "central"}
    run = 65.0 / 0.115
    tall = stone_ramp_section(peak_m=65.0, run_m=run, road_fill_m3=0.5 * 20 * 65 * run, **args)  # type: ignore[arg-type]
    assert tall.solid and tall.fill_m3 == 0.0
    assert tall.masonry_m3 == pytest.approx(0.5 * 20 * 65 * run + run * 0.10 * 65**2 / 3)
    args["wall_base_m"] = 2.0
    low = stone_ramp_section(peak_m=5.0, run_m=50.0, road_fill_m3=0.5 * 20 * 5 * 50, **args)  # type: ignore[arg-type]
    assert not low.solid and low.fill_m3 > low.masonry_m3


def test_solid_ramp_gets_less_stable_as_it_gets_thinner() -> None:
    wide, _ = solid_ramp_stability(65.0, 20.0, 2400.0, 9.81, 0.10)
    thin, _ = solid_ramp_stability(65.0, 1.0, 2400.0, 9.81, 0.10)
    assert wide == pytest.approx((0.5 * 33.0) / (0.10 * 32.5))
    assert wide > thin
    # With no sideways load the base would carry the average pressure
    _, toe = solid_ramp_stability(10.0, 100.0, 2400.0, 9.81, 0.10)
    assert 2400 * 9.81 * 10 / 1e6 * 0.98 < toe < 2400 * 9.81 * 10 / 1e6 * 1.05


def test_ground_zigzag_leans_on_the_face_too() -> None:
    """A hairpin ramp that starts at Course 1 used to skip the sliding check."""
    plan = load_plan(TRADITIONALIST)
    zigzag = next(p for p in plan.lifting_phases if p.edge_type.value == "zigzag_ramp")
    unseated = zigzag.model_copy(
        update={
            "course_start": 1,
            "course_end": 60,
            "face_interface_cohesion_pa": 0.0,
            "face_interface_mechanism": "",
        }
    )
    seated = zigzag.model_copy(update={"course_start": 1, "course_end": 60})
    rest = plan.lifting_phases[-1].model_copy(update={"course_start": 61})
    for phase, slides in ((unseated, True), (seated, False)):
        rep = _run(plan.model_copy(update={"lifting_phases": [phase, rest]}))
        assert bool([v for v in _hits(rep, "slides on the") if phase.name in v]) is slides


def test_hairpin_legs_need_room_for_the_ramp_body() -> None:
    plan = load_plan(TRADITIONALIST)
    i = next(i for i, p in enumerate(plan.lifting_phases) if p.edge_type.value == "zigzag_ramp")
    phase = plan.lifting_phases[i]
    assert not _hits(_run(plan), "stacked legs overlap")
    flatter = _with_phase(plan, i, grade_tan_theta=phase.grade_tan_theta * 0.25)
    assert _hits(_run(flatter), "stacked legs overlap")


def test_reusing_a_ramp_that_is_still_needed_is_caught() -> None:
    plan = load_plan(INHERITOR)
    assert _hits(_run(plan), "channel cuts the ramp")
    kept = with_step_staging(_with_phase(plan, 0, recycle_into_upper_core_fraction=0.0))
    rep = _run(kept)
    assert not _hits(rep, "channel cuts the ramp")
    # v4.3: kept standing, the ramp blocks too much of the quarry
    # v4.21: its top levers get blocks on one side only, so it is late too
    assert all(
        ("exceeds" in v and "yr" in v) or "channels overlap" in v
        for r in rep.gates.values()
        for v in r.violations
    )
    assert _hits(rep, "Main quarry too small")


def test_open_channels_are_filled_in_at_the_end() -> None:
    assert channel_notch_m3(100.0, 4.0, 1.25, 2) == pytest.approx(100 * 0.5 * 16 * 1.25 * 2)
    with_channel, without = _run(load_plan(ENGINEER)), _run(load_plan(TRADITIONALIST))
    assert with_channel.gates["G6"].details["channel_refill_years"] > 0.3
    assert without.gates["G6"].details["channel_refill_years"] == 0.0


def test_machines_need_their_own_width() -> None:
    plan = load_plan(SWINGS)
    width = plan.lifting_phases[0].lane_width_m
    assert not _hits(_run(plan), "neighbouring stations collide")
    assert _hits(_run(_with_phase(plan, 0, lane_width_m=0.95 * width)), "neighbouring stations collide")


def test_declared_timber_replaces_the_flat_charge() -> None:
    plan = load_plan(SWINGS)

    def timber(per_line: float) -> float:
        novel = [
            n.model_copy(
                update={
                    "quantitative_params": n.quantitative_params.model_copy(
                        update={"timber_m3_per_line": per_line}
                    )
                }
            )
            for n in plan.novel_assumptions
        ]
        e2 = _run(plan.model_copy(update={"novel_assumptions": novel})).engine2_report
        assert e2 is not None
        return e2.timber_m3_required

    lines = sum(
        p.lanes_up * p.parallel_tracks_per_face * len(p.active_faces)
        for p in plan.lifting_phases
        if p.novel_assumption_ref
    )
    assert timber(300.0) - timber(200.0) == pytest.approx(100.0 * lines, rel=0.02)
    flat = _run(plan).engine2_report
    assert flat is not None and flat.timber_m3_required > 3 * timber(300.0)


def test_earthworks_time_follows_the_crew() -> None:
    plan = load_plan(ENGINEER)
    eng = PRIMS.engine

    def temp_years(frac: float) -> tuple[float, int]:
        bv = eng.earthwork_crew_frac.model_copy(update={"central": frac})
        prims = PRIMS.model_copy(update={"engine": eng.model_copy(update={"earthwork_crew_frac": bv})})
        rep = _run(plan, prims)
        assert rep.engine2_report is not None
        crew = int(rep.gates["G6"].details["earthwork_crew"])
        assert rep.engine2_report.earthworks_workers == crew  # G6 and G7 use the same people
        return rep.estimated_years_temp_works_and_finishing, crew

    slow, few = temp_years(0.05)
    fast, many = temp_years(0.10)
    assert many == pytest.approx(2 * few, abs=2)
    assert slow > fast


def test_pull_band_reaches_the_sourced_continuous_value() -> None:
    pull = PRIMS.human_sustained_pull_n
    assert (pull.low, pull.central, pull.high) == (110.0, 120.0, 196.0)  # v4.6: median of nine sources
    # Harder pulls are slower: speed comes from the same sustained power
    assert PRIMS.human_sustained_power_w.central / pull.high < 0.61


def test_declared_face_joint_is_reported_as_unattested() -> None:
    assert any("keyed or seated" in x for x in _run(load_plan(TRADITIONALIST)).concordance.novel_unattested)
    assert not any("keyed or seated" in x for x in _run(load_plan(ENGINEER)).concordance.novel_unattested)
    assert math.isfinite(PRIMS.engine.earthwork_m2_per_worker.central)
