"""v4.12: gaps Gemini found in the v4.11 fixes (docs/ai-workflow/gemini-review-v4.11-response.md)."""

from __future__ import annotations

import math
import re
from typing import Any

import pytest

from pyramids.bounds.closed_form import compute_straight_ramp_volume
from pyramids.bounds.ground_ramp import side_width_m
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, SimulatorConfig
from pyramids.engine1.gate_common import _phase_temp_volume_and_masonry
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import separate_granite_ramp_top_m
from pyramids.engine2.ramp_kinematics import redirection_force_factor

RUNS = repo_root() / "plans/agent-runs"
SITE = load_site("giza-khufu")
PRIMS = load_primitives()
LEVERS = load_plan(RUNS / "2026-12-23-levers-granite-ramp/plan.yaml")
ENGINEER = load_plan(RUNS / "2026-12-22-mode-a-engineer/plan.yaml")
TRADITIONALIST = load_plan(RUNS / "2026-12-22-strict-w1a-traditionalist/plan.yaml")


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled"))


def _first(plan: ConstructionPlan, **changes: Any) -> ConstructionPlan:
    phases = [plan.lifting_phases[0].model_copy(update=changes), *plan.lifting_phases[1:]]
    return plan.model_copy(update={"lifting_phases": phases})


def _granite(plan: ConstructionPlan, **changes: Any) -> ConstructionPlan:
    return plan.model_copy(update={"megalith_plan": plan.megalith_plan.model_copy(update=changes)})


def test_levers_need_no_return_lane() -> None:
    one_way, two_way = (_run(_first(LEVERS, lanes_down=n)).estimated_years_total for n in (0, 1))
    assert one_way == two_way


def test_dry_granite_ramp_is_not_wetted() -> None:
    dry, wet = (
        _run(_granite(LEVERS, lubricant=x)).engine2_report for x in ("dry_sand", "wetted_tafla_sleepers")
    )
    assert dry is not None and wet is not None
    assert wet.daily_total_water_m3 > dry.daily_total_water_m3 + 30.0


def test_oxen_pull_harder_round_a_post() -> None:
    da = ENGINEER.disputed_assumptions
    herd = da.model_copy(update={"draft_animals": da.draft_animals.model_copy(update={"oxen": 25})})
    plan = ENGINEER.model_copy(update={"disputed_assumptions": herd})
    for rope, blocked in (("none", False), ("fixed_wood_bollard", True)):
        rep = _run(_first(plan, haul_unit="oxen_team", lanes_up=1, lanes_down=1, rope_redirection=rope))
        hits = [v for v in rep.gates["G5"].violations if "requires 38 concurrent oxen" in v]
        assert bool(hits) is blocked


def test_novel_machine_pulled_by_people_pays_rope_friction() -> None:
    def factor(direct: bool) -> float:
        return redirection_force_factor(
            "fixed_wood_bollard", EdgeType.NOVEL_EDGE, PRIMS, "central", direct_haul=direct
        )

    assert factor(False) == 1.0
    assert factor(True) == pytest.approx(math.exp(PRIMS.rope_capstan_mu_fixed_wood.central * math.pi))


def test_only_a_south_ramp_can_carry_the_granite() -> None:
    assert separate_granite_ramp_top_m(ENGINEER, SITE) == 0.0
    east = _first(ENGINEER, active_faces=["east"])
    assert separate_granite_ramp_top_m(east, SITE) == max(m.elevation_z_m for m in SITE.megaliths)


def test_novel_granite_ramp_stands_on_the_ground_up_to_the_face() -> None:
    novel = _granite(LEVERS, final_lift_mechanism=EdgeType.NOVEL_EDGE)
    top, full = separate_granite_ramp_top_m(novel, SITE), separate_granite_ramp_top_m(LEVERS, SITE)
    assert 0.0 < top < full
    # Where it enters the face, both lines are at the same height
    face_tan = math.tan(math.radians(SITE.slope_deg))
    x = (SITE.original_height_m - top) / face_tan
    assert top + LEVERS.megalith_plan.grade_tan_theta * x == pytest.approx(full, rel=1e-3)


def test_loose_sides_have_one_slope_in_volume_and_width() -> None:
    width = 20.0
    plan = _first(ENGINEER, retaining_wall_type="none_unretained")
    phase = plan.lifting_phases[0]
    top = SITE.courses[phase.course_end - 1].z_top_m
    rv = compute_straight_ramp_volume(SITE, PRIMS, top, phase.grade_tan_theta, width, "south")
    phi = math.radians(PRIMS.ramp_angle_of_repose_deg.central)
    cot = side_width_m(1.0, "none_unretained", False, SITE, PRIMS, "central")
    sides = (rv.unretained_volume_m3 - rv.retained_volume_m3) * cot * math.tan(phi)
    road = (phase.lanes_up + phase.lanes_down) * phase.lane_width_m * phase.parallel_tracks_per_face
    fill = rv.retained_volume_m3 * road / width + sides
    volume = _phase_temp_volume_and_masonry(phase, SITE, PRIMS, "central", {})[0]
    assert volume == pytest.approx(fill, rel=1e-6)


def test_rope_posts_in_loose_fill_are_a_condition() -> None:
    # Its south ramp is now cheaper as two stone walls with fill than as solid stone
    assert any("bollards anchored in loose fill" in v for v in _run(TRADITIONALIST).gates["G3"].conditions)


def test_rope_thickness_is_not_judged_for_levers() -> None:
    rep = _run(_first(LEVERS, rope_diameter_m=0.12))
    assert not any("rope diameter" in v for v in rep.gates["G4"].conditions)
    assert not any("120 mm" in v for v in rep.concordance.novel_unattested)


def test_novel_granite_machine_pulled_by_people_pays_rope_friction() -> None:
    """v4.13: Gemini's example, 60 t beams on a 0.115 grade: 1,436 people straight, 4,312 round a post."""
    swings = load_plan(RUNS / "2026-12-22-w6-wildcard-resonant-swings/plan.yaml")
    ref = swings.megalith_plan.novel_assumption_ref
    machine = next(n for n in swings.novel_assumptions if n.id == ref)
    pulled = machine.quantitative_params.model_copy(
        update={"drive_mode": "direct_haul", "mechanical_advantage": 1.0, "effective_friction_mu_k": 0.18}
    )
    plan = ENGINEER.model_copy(
        update={"novel_assumptions": [machine.model_copy(update={"quantitative_params": pulled})]}
    )

    def operators(rope: str) -> int:
        rep = _run(
            _granite(
                plan,
                final_lift_mechanism=EdgeType.NOVEL_EDGE,
                novel_assumption_ref=ref,
                grade_tan_theta=0.115,
                rope_redirection=rope,
                corridor_width_m=5.0,
            )
        )
        gate = rep.gates["G5"]
        found = [re.search(r"requires (\d+) operators", v) for v in gate.violations + gate.conditions]
        return max(int(m.group(1)) for m in found if m)

    straight = operators("none")
    assert operators("fixed_wood_bollard") == pytest.approx(straight * math.exp(0.35 * math.pi), rel=1e-3)
