"""v4.25: fixes from the third round of design agents (docs/ai-workflow/v4.25-decisions.md)."""

from __future__ import annotations

import functools
from typing import Any

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType, FeasibilityReport, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

PLANS = repo_root() / "plans"
PRIMS = load_primitives()
CFG = SimulatorConfig(supply_mode="coupled", run_micro_des=True)


def _plan(name: str) -> ConstructionPlan:
    return load_plan(PLANS / name / "plan.yaml")


MINIMALIST = _plan("agent-runs/2026-12-23-minimalist-one-rubble-ramp-repaired")
DRAWN = _plan("agent-runs/2026-12-23-minimalist-one-rubble-ramp")
ROPES = _plan("agent-runs/2026-12-23-dreamer-ropes-over-the-edge")
RED = _plan("red-pyramid/2026-12-23-one-stone-ramp")
RED_ROADS = _plan("red-pyramid/2026-12-23-four-open-roads")


@functools.cache
def _load(site_id: str) -> Any:
    return load_site(site_id)


def _run(plan: ConstructionPlan, **sim: Any) -> FeasibilityReport:
    return evaluate_plan(_load(plan.site_id), PRIMS, plan, CFG.model_copy(update=sim))


def _phase(plan: ConstructionPlan, i: int, **update: Any) -> ConstructionPlan:
    phases = list(plan.lifting_phases)
    phases[i] = phases[i].model_copy(update=update)
    return plan.model_copy(update={"lifting_phases": phases})


def _herd(plan: ConstructionPlan, oxen: int) -> ConstructionPlan:
    da = plan.disputed_assumptions
    herd = da.draft_animals.model_copy(update={"oxen": oxen})
    return plan.model_copy(update={"disputed_assumptions": da.model_copy(update={"draft_animals": herd})})


def _messages(report: FeasibilityReport) -> list[str]:
    return [*report.conditions, *(v for g in report.gates.values() for v in g.violations)]


def test_the_agents_plans() -> None:
    few = _run(MINIMALIST)
    assert (few.detailed_verdict, len(few.conditions)) == ("CONDITIONAL", 11)
    assert few.estimated_years_total == pytest.approx(23.4, abs=0.1)  # 22.1 before v4.29, 23.5 before v4.30
    red = _run(RED)
    assert red.detailed_verdict == "CONDITIONAL"
    assert red.estimated_years_total == pytest.approx(14.5, abs=0.1)  # 13.1 before v4.29
    assert _run(RED_ROADS).detailed_verdict == "PHYSICALLY_BLOCKED"


def test_pads_must_clear_the_channel_above() -> None:
    assert not any("channels overlap" in m for m in _messages(_run(MINIMALIST)))
    wide = _run(_phase(MINIMALIST, 1, corner_turn_pad_m=18.6))
    assert any("channels overlap" in v for v in wide.gates["G2"].violations)


@pytest.mark.parametrize(("lane_m", "collides"), [(3.0, False), (5.0, True)])
def test_opposite_roads_are_compared_with_one_side_named(lane_m: float, collides: bool) -> None:
    top = DRAWN.lifting_phases[2]
    assert len(top.active_faces) == 1
    # A road of 15 m or 25 m at course 174, where a side is about 38 m
    plan = _phase(DRAWN, 1, lane_width_m=lane_m, lanes_up=3, lanes_down=2)
    assert any("opposite-face" in m for m in _messages(_run(plan))) is collides


def test_the_sledge_counts_on_the_corner_pad() -> None:
    assert sum("long with its sledge" in m for m in _run(MINIMALIST).conditions) == 2


def test_rubble_and_walled_ramps_are_not_fully_checked() -> None:
    assert any("only the side slope of a rubble ramp" in c for c in _run(MINIMALIST).conditions)


def test_a_steep_ramp_is_steep_under_any_name() -> None:
    for kind in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
        report = _run(_phase(MINIMALIST, 0, grade_tan_theta=0.35, edge_type=kind))
        assert any("ground ramp grade 0.35" in m for m in _messages(report))


def test_every_shift_needs_its_own_oxen() -> None:
    assert ROPES.disputed_assumptions.shifts_per_day == 2
    assert any("x 2 shifts" in v for v in _run(ROPES).gates["G5"].violations)
    assert _run(_herd(ROPES, 3300)).detailed_verdict == "CONDITIONAL"


def test_oxen_cannot_climb_the_bare_face_of_an_invented_track() -> None:
    climbing = _herd(ROPES, 9000)
    for i in range(5):
        climbing = _phase(climbing, i, rope_redirection="none")
    assert any("oxen would have to pull on a face" in v for v in _run(climbing).gates["G5"].violations)


def test_an_unmeasured_quarry_is_named() -> None:
    assert any("volume was never measured" in c for c in _run(RED).conditions)
    assert not any("volume was never measured" in c for c in _run(MINIMALIST).conditions)


def test_one_narrow_lane_at_the_top_is_a_small_risk() -> None:
    runs = {"stochastic_runs": 2000, "seed": 1}
    drawn = _run(MINIMALIST, **runs)
    narrow_below = _run(_phase(MINIMALIST, 0, lanes_down=0), **runs)

    def spread(r: FeasibilityReport) -> float:
        assert r.stochastic_summary is not None
        return r.stochastic_summary.p90_years / r.estimated_years_total

    assert spread(drawn) < spread(narrow_below)
