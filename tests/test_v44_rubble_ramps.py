"""Ramps of rubble and clay: side slopes, stone supply and the limits on their use."""

from __future__ import annotations

import math

import pytest
from pydantic import ValidationError

from pyramids.analysis.sensitivity import with_time_limit
from pyramids.bounds.slope_stability import critical_stability_number, side_slope_cot
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import FeasibilityReport, LiftingPhase, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

RUNS = repo_root() / "plans/agent-runs"
PRIMS = load_primitives()


def _rubble_engineer(cohesion_pa: float) -> FeasibilityReport:
    plan = with_time_limit(load_plan(RUNS / "2026-12-22-mode-a-engineer/plan.yaml"), 40.0)
    ramp = plan.lifting_phases[0].model_copy(
        update={"retaining_wall_type": "rubble_clay_embankment", "recycle_into_upper_core_fraction": 0.0}
    )
    band = PRIMS.rubble_ramp_cohesion_pa.model_copy(update={"central": cohesion_pa})
    return evaluate_plan(
        load_site("giza-khufu"),
        PRIMS.model_copy(update={"rubble_ramp_cohesion_pa": band}),
        plan.model_copy(update={"lifting_phases": [ramp, *plan.lifting_phases[1:]]}),
        SimulatorConfig(supply_mode="coupled"),
    )


@pytest.mark.parametrize(
    ("beta", "phi", "number"), [(90, 0.01, 3.83), (90, 20, 5.50), (45, 20, 16.16), (60, 30, 16.04)]
)
def test_slip_surface_matches_the_standard_stability_numbers(beta: float, phi: float, number: float) -> None:
    assert critical_stability_number(math.radians(beta), math.radians(phi)) == pytest.approx(number, rel=0.01)


def test_side_slope_flattens_with_height_and_steepens_with_cohesion() -> None:
    def cot(height: float, cohesion: float) -> float:
        return side_slope_cot(height, cohesion, math.radians(35), 18_000.0, 15_000.0, 1.3)

    friction_only = 1.3 / math.tan(math.radians(35))
    assert cot(10, 0) == cot(65, 0) == pytest.approx(friction_only)
    assert cot(10, 14_000) < cot(65, 14_000) < friction_only
    assert cot(65, 50_000) < cot(65, 14_000)
    assert cot(3, 50_000) == 0.0  # a low, strong bank can stand upright


def test_rubble_uses_quarry_waste_first_and_digs_the_rest() -> None:
    weak, strong = _rubble_engineer(0.0), _rubble_engineer(50_000.0)
    assert weak.total_temp_fill_m3 > strong.total_temp_fill_m3
    for rep in (weak, strong):
        supply = rep.gates["G7"].details
        rock = rep.total_temp_fill_m3 * 0.69 * 1850 / load_site("giza-khufu").core_density_kg_m3.central
        assert 0 < float(supply["rubble_dug_from_quarry_m3"]) < rock
        assert rep.engine2_report is not None and rep.engine2_report.ramp_masonry_volume_m3 < 10_000


def test_verdict_depends_on_the_strength_of_the_rubble() -> None:
    strong = _rubble_engineer(50_000.0)
    weak = _rubble_engineer(14_000.0)
    # v4.21 also reports a shortage that fits within the uncertainty of the measured quarry
    assert not any("too small" in c for c in strong.gates["G7"].conditions)
    assert any("too small" in c for c in weak.gates["G7"].conditions)


def test_rubble_ramps_stand_on_the_ground_and_are_not_reused() -> None:
    base = {"name": "r", "course_start": 1, "course_end": 5, "retaining_wall_type": "rubble_clay_embankment"}
    LiftingPhase.model_validate({**base, "edge_type": "straight_ramp"})
    with pytest.raises(ValidationError, match="ramp on the ground"):
        LiftingPhase.model_validate({**base, "edge_type": "spiral_ramp"})
    with pytest.raises(ValidationError, match="reused"):
        LiftingPhase.model_validate(
            {**base, "edge_type": "straight_ramp", "recycle_into_upper_core_fraction": 0.2}
        )
