"""v4.11: fixes from the first review by a non-Claude model (docs/ai-workflow/gemini-review-v4.10-response.md)."""

from __future__ import annotations

import math
import re

import pytest

from pyramids.analysis.sensitivity import with_time_limit
from pyramids.bounds.closed_form import compute_straight_ramp_volume
from pyramids.bounds.ground_ramp import abutting_stone_section, ramp_peak_height_m, wall_base_width_m
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, SimulatorConfig
from pyramids.engine1.gate_common import _clinging_wall_height_m, lever_stations
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.quarry import check_quarry_stone, feeds_phase_above, separate_granite_ramp_top_m
from pyramids.engine2.ramp_kinematics import redirection_force_factor

RUNS = repo_root() / "plans/agent-runs"
SITE = load_site("giza-khufu")
PRIMS = load_primitives()
LEVERS = load_plan(RUNS / "2026-12-23-levers-granite-ramp/plan.yaml")
# Too slow since v4.16; more time keeps the other limits visible
ENGINEER = with_time_limit(load_plan(RUNS / "2026-12-22-mode-a-engineer/plan.yaml"), 40.0)
TRADITIONALIST = load_plan(RUNS / "2026-12-22-strict-w1a-traditionalist/plan.yaml")
FACE_TAN = math.tan(math.radians(SITE.slope_deg))


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled"))


def _numeric_squares(top: float, grade: float, n: int = 20_000) -> tuple[float, float]:
    """Peak height and integral of height squared for a ramp ending on the sloping face."""
    run, foot = top / grade, top / grade - top / FACE_TAN
    xs = [(i + 0.5) / n * run for i in range(n)]
    hs = [max(0.0, x * grade - max(0.0, x - foot) * FACE_TAN) for x in xs]
    return max(hs), sum(h * h for h in hs) * run / n


@pytest.mark.parametrize("grade", [0.08, 0.115, 0.22])
def test_ramp_sides_and_walls_match_numerical_integration(grade: float) -> None:
    peak, squares = _numeric_squares(65.0, grade)
    assert ramp_peak_height_m(65.0, grade, FACE_TAN) == pytest.approx(peak, rel=1e-3)
    rv = compute_straight_ramp_volume(SITE, PRIMS, 65.0, grade, 12.0, "south")
    tan_phi = math.tan(math.radians(PRIMS.ramp_angle_of_repose_deg.central))
    assert rv.unretained_volume_m3 - rv.retained_volume_m3 == pytest.approx(squares / tan_phi, rel=1e-3)
    sec = abutting_stone_section(65.0, grade, 200.0, "dressed_stone_retained", SITE, PRIMS, "central")
    base = wall_base_width_m(peak, "dressed_stone_retained", SITE, PRIMS, "central")
    assert not sec.solid
    assert sec.masonry_m3 == pytest.approx(2 * 0.625 * base / peak * squares, rel=2e-3)


def test_a_channel_wider_than_the_tip_is_blocked() -> None:
    channel = ENGINEER.lifting_phases[-2]
    to_tip = channel.model_copy(update={"course_end": 210})
    assert not any("usable face width" in v for v in _run(ENGINEER).gates["G2"].violations)
    rep = _run(ENGINEER.model_copy(update={"lifting_phases": [*ENGINEER.lifting_phases[:-2], to_tip]}))
    assert any("Course 210 usable face width" in v for v in rep.gates["G2"].violations)


def test_granite_ramp_is_counted_everywhere() -> None:
    assert separate_granite_ramp_top_m(LEVERS, SITE) == max(m.elevation_z_m for m in SITE.megaliths)
    # The block ramp already reaches the granite
    assert separate_granite_ramp_top_m(ENGINEER, SITE) == 0.0
    rep = _run(LEVERS)
    assert rep.gates["G1"].details["recycled_temp_fill_m3"] == 0.0  # no reuse is declared for it
    assert any(v.startswith("Granite ramp") for v in rep.gates["G3"].conditions)
    stone = check_quarry_stone(LEVERS, SITE, 1.0, 1.0, 1.0, "central", "central", PRIMS, 0.0, 0.0)
    assert stone is not None
    assert stone.blocked_m3 > 200_000.0  # reported as 0 up to v4.10


def test_ramp_that_feeds_levers_above_it_is_not_reused() -> None:
    ramp = TRADITIONALIST.lifting_phases[0]
    levers = TRADITIONALIST.lifting_phases[-1].model_copy(update={"course_start": ramp.course_end + 1})
    assert levers.edge_type == EdgeType.LEVER_TIER
    assert feeds_phase_above(TRADITIONALIST.model_copy(update={"lifting_phases": [ramp, levers]}), ramp)
    gap = levers.model_copy(update={"course_start": ramp.course_end + 20})
    assert not feeds_phase_above(TRADITIONALIST.model_copy(update={"lifting_phases": [ramp, gap]}), ramp)


def test_wall_of_a_face_ramp_reaches_down_to_the_face() -> None:
    assert _clinging_wall_height_m(100.0, 4.4, FACE_TAN) == pytest.approx(4.4 * FACE_TAN)
    assert _clinging_wall_height_m(3.0, 4.4, FACE_TAN) == 3.0


def test_too_few_lever_people_slow_the_lane() -> None:
    lanes, people, pace = lever_stations(LEVERS.lifting_phases[0], 100, 100.0, 700)
    assert (lanes, people, pace) == (1, 1_400, 0.5)


def test_levers_need_no_strong_ropes() -> None:
    thin = LEVERS.lifting_phases[0].model_copy(update={"rope_diameter_m": 0.015, "rope_count": 1})
    rep = _run(LEVERS.model_copy(update={"lifting_phases": [thin, *LEVERS.lifting_phases[1:]]}))
    assert not any("rope" in v.lower() and thin.name in v for v in rep.gates["G4"].violations)


def test_rope_bends_make_the_crew_pull_harder() -> None:
    assert redirection_force_factor("none", EdgeType.FLANK_TRACK, PRIMS, "central") == 1.0
    mu = PRIMS.rope_capstan_mu_fixed_wood.central
    post = redirection_force_factor("fixed_timber_crossbeam", EdgeType.STRAIGHT_RAMP, PRIMS, "central")
    over_crest = redirection_force_factor("fixed_timber_crossbeam", EdgeType.FLANK_TRACK, PRIMS, "central")
    assert post == pytest.approx(math.exp(mu * math.pi / 2))
    assert over_crest == pytest.approx(post**2)


def test_heave_and_chock_crews_overcome_static_friction() -> None:
    def haulers(burst: bool) -> int:
        mp = LEVERS.megalith_plan.model_copy(update={"burst_heave_and_chock": burst, "rope_count": 1})
        gate = _run(LEVERS.model_copy(update={"megalith_plan": mp})).gates["G5"]
        found = [re.search(r"requires (\d+) haulers", v) for v in gate.violations + gate.conditions]
        return max(int(m.group(1)) for m in found if m)

    # Gemini's hand calculation for this plan's grade: 454 people if only sliding friction counted, 523 in fact
    assert haulers(True) == pytest.approx(523, abs=2)
    assert haulers(False) != haulers(True)


def test_a_lane_narrower_than_one_file_does_not_crash() -> None:
    narrow = ENGINEER.lifting_phases[-2].model_copy(update={"lane_width_m": 0.5})
    phases = [*ENGINEER.lifting_phases[:-2], narrow, ENGINEER.lifting_phases[-1]]
    assert _run(ENGINEER.model_copy(update={"lifting_phases": phases})).gates["G5"]
