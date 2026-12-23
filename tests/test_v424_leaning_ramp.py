"""v4.24: a rubble ramp that leans on the pyramid but stands on the ground (docs/ai-workflow/v4.24-decisions.md)."""

from __future__ import annotations

import math
from typing import Any

import pytest

from pyramids.bounds.leaning_ramp import (
    WEDGE_FOS,
    LeaningRamp,
    is_round_trip_order,
    leaning_ramp,
    leaning_section,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, FeasibilityReport, LiftingPhase, SimulatorConfig
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan

SITE = load_site()
PRIMS = load_primitives()
PLAN = load_plan(
    repo_root() / "plans" / "agent-runs" / "2026-12-23-leaning-rubble-ramp-repaired" / "plan.yaml"
)
RAMP = PLAN.lifting_phases[1]


def _with_ramp(**update: Any) -> ConstructionPlan:
    first, ramp, *rest = PLAN.lifting_phases
    return PLAN.model_copy(update={"lifting_phases": [first, ramp.model_copy(update=update), *rest]})


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(SITE, PRIMS, plan, SimulatorConfig(supply_mode="coupled", run_micro_des=True))


def _body(ramp: LiftingPhase = RAMP, mid: bool = True) -> LeaningRamp:
    return leaning_ramp(ramp, SITE, PRIMS, "central", mid)


def test_section_by_hand() -> None:
    """A 45 degree face, side slope 1:2, road 10 m wide at 20 m: the foot lies 30 m out."""
    s = leaning_section(20.0, 10.0, 1.0, 2.0, 0.6)
    assert s.foot_m == pytest.approx(30.0)
    assert s.area_m2 == pytest.approx(0.5 * 20.0 * (10.0 + 30.0))
    # The part outside the base is a triangle 30 m wide and 15 m high; the rest pushes on it
    lower, upper = 225.0, 175.0
    m = 0.6 / s.fos
    assert upper * (1.0 - m) / (1.0 + m) == pytest.approx(m * lower, rel=1e-6)


def test_no_foot_means_no_support() -> None:
    assert leaning_section(50.0, 5.0, 1.27, 0.5, 0.6).fos == 0.0


def test_the_ramp_stands_without_a_joint() -> None:
    assert RAMP.face_interface_cohesion_pa == 0.0
    assert _body().fos >= WEDGE_FOS - 1e-6
    report = _run(PLAN)
    assert report.detailed_verdict == "CONDITIONAL"
    assert not any("slides on the" in c for c in report.conditions)
    assert any("two sliding wedges" in c for c in report.conditions)


@pytest.mark.parametrize("cohesion", [0.0, 14_000.0, 50_000.0])
def test_the_foot_widens_until_it_holds(cohesion: float) -> None:
    fill = PRIMS.rubble_ramp_cohesion_pa.model_copy(update={"central": cohesion})
    prims = PRIMS.model_copy(update={"rubble_ramp_cohesion_pa": fill})
    narrow = RAMP.model_copy(update={"lanes_up": 1, "lanes_down": 1})
    assert leaning_ramp(narrow, SITE, prims, "central", True).fos >= WEDGE_FOS - 1e-6


def test_volume_grows_with_the_section() -> None:
    body = _body()
    tan = math.tan(math.radians(SITE.slope_deg))
    z = SITE.courses[RAMP.course_end - 1].z_top_m
    biggest = 0.5 * z * (18.0 + body.foot_by_face["east"])
    length = (z - SITE.courses[RAMP.course_start - 1].z_bottom_m) / RAMP.grade_tan_theta
    assert 0.5 * biggest * length < body.volume_m3 < 3.0 * biggest * length
    assert body.foot_by_face["east"] > 0.4 * z / tan
    assert body.above_start_m3 < 0.1 * body.volume_m3


def test_all_rubble_is_carried_by_some_ramp() -> None:
    from pyramids.engine1 import gates

    seen = []

    def spy(ctx: Any) -> Any:
        g1 = original(ctx)
        seen.append(g1)
        return g1

    original = gates.evaluate_g1
    with pytest.MonkeyPatch.context() as patch:
        patch.setattr(gates, "evaluate_g1", spy)
        evaluate_engine1_gates(SITE, PRIMS, PLAN)
        evaluate_engine1_gates(SITE, PRIMS, _with_ramp(lanes_up=1))
    wide, narrow = seen
    rho = PRIMS.ramp_fill_density_kg_m3.central
    extra = wide.leaning_ramps[RAMP.name].volume_m3 - narrow.leaning_ramps[RAMP.name].volume_m3
    assert sum(wide.ramp_stone_on_lanes_kg) - sum(narrow.ramp_stone_on_lanes_kg) == pytest.approx(
        extra * rho, rel=1e-6
    )
    assert sum(wide.ramp_growth_m3) - sum(narrow.ramp_growth_m3) == pytest.approx(extra, rel=1e-6)


def test_room_on_the_plateau_and_on_the_sides() -> None:
    north = _with_ramp(active_faces=["south", "east", "north"], course_end=130)
    phases = list(north.lifting_phases)
    phases[2] = phases[2].model_copy(update={"course_start": 131})
    report = _run(north.model_copy(update={"lifting_phases": phases}))
    assert report.detailed_verdict == "PHYSICALLY_BLOCKED"
    assert any("past the edge of the plateau" in v for v in report.gates["G2"].violations)
    short = _run(_with_ramp(active_faces=["south"]))
    assert any("do not fit on the sides given" in v for v in short.gates["G2"].violations)


def test_order_of_the_sides() -> None:
    assert is_round_trip_order(["south", "east", "north"])
    assert is_round_trip_order(["west", "north"])
    assert not is_round_trip_order(["south", "north"])
    assert not is_round_trip_order(["south", "east", "south"])


def test_only_one_rubble_road_can_stand_on_the_ground() -> None:
    for update in ({"parallel_tracks_per_face": 2}, {"retaining_wall_type": "dressed_stone_retained"}):
        with pytest.raises(ValueError, match="stands_on_ground"):
            LiftingPhase.model_validate({**RAMP.model_dump(), **update})
