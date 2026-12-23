"""A limit without a decisive basis makes a plan conditional; impossible things still fail it."""

from __future__ import annotations

from typing import Any

from pyramids.core.conditions import Condition, soft
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, FeasibilityReport, GateResult, GateStatus, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

ENGINEER = load_plan(repo_root() / "plans/agent-runs/2026-12-22-mode-a-engineer/plan.yaml")


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(
        load_site("giza-khufu"), load_primitives(), plan, SimulatorConfig(supply_mode="coupled")
    )


def _ramp(**changes: Any) -> ConstructionPlan:
    first, *rest = ENGINEER.lifting_phases
    return ENGINEER.model_copy(update={"lifting_phases": [first.model_copy(update=changes), *rest]})


def _gate(*messages: str) -> GateResult:
    return GateResult(
        gate_id="G0",
        name="test",
        status=GateStatus.HARD_FAIL if messages else GateStatus.PASS,
        min_margin=0.0,
        governing_equation="",
        worst_elevation_m=0.0,
        worst_course=1,
        violations=list(messages),
    )


def test_gate_files_conditions_apart_from_violations() -> None:
    only_soft = _gate(soft("chosen number"))
    assert (only_soft.status, only_soft.violations, only_soft.conditions) == (
        GateStatus.MARGINAL,
        [],
        ["chosen number"],
    )
    both = _gate(soft("chosen number"), "impossible")
    assert both.status is GateStatus.HARD_FAIL and both.violations == ["impossible"]
    assert _gate().status is GateStatus.PASS
    assert not isinstance(soft("too weak", hard_if=True), Condition)


def test_verdict_is_conditional_then_blocked_as_the_ropes_get_weaker() -> None:
    gates = {d: _run(_ramp(rope_count=1, rope_diameter_m=d)) for d in (0.06, 0.024, 0.012)}
    found = [
        "blocked" if r.gates["G4"].violations else "conditional" if r.gates["G4"].conditions else "fine"
        for r in gates.values()
    ]
    assert found[0] == "fine" and found[-1] == "blocked"
    assert gates[0.012].overall_physics_verdict == "HARD_FAIL"


def test_reused_ramp_stone_is_not_quarried_twice() -> None:
    reuse, keep = _run(ENGINEER), _run(_ramp(recycle_into_upper_core_fraction=0.0))
    saved = float(reuse.gates["G1"].details["reused_ramp_stone_m3"])
    need = [float(r.gates["G7"].details["quarry_stone_needed_total_m3"]) for r in (reuse, keep)]
    assert saved > 50_000  # walls with fill since v4.16: slower quarrying makes solid stone the dearer choice
    assert 1.12 * saved < need[1] - need[0] < 1.3 * saved  # waste and breakage are saved as well


def test_loose_ramp_fill_counts_as_stone() -> None:
    def rubble(wall: str) -> float:
        rep = _run(_ramp(retaining_wall_type=wall, recycle_into_upper_core_fraction=0.0))
        return float(rep.gates["G1"].details["ramp_rubble_volume_m3"])

    assert rubble("none_unretained") > rubble("dressed_stone_retained") > 100_000


def test_block_crews_are_packed_like_beam_crews() -> None:
    def messages(width: float) -> list[str]:
        gate = _run(_ramp(lane_width_m=width)).gates["G5"]
        return [c for c in gate.conditions if "haulers per block, exceeding" in c]

    assert messages(0.9) and not messages(3.8)


def test_a_crew_that_cannot_stand_in_its_corridor_fails_the_plan() -> None:
    levers = load_plan(repo_root() / "plans/baselines/07-herodotus-levers-only.yaml")
    assert any("4086 haulers" in v for v in _run(levers).gates["G5"].violations)
    wide = levers.megalith_plan.model_copy(update={"corridor_width_m": 12.0})
    roomy = _run(levers.model_copy(update={"megalith_plan": wide})).gates["G5"]
    assert not any("4086 haulers" in v for v in roomy.violations)
    assert any("4086 haulers" in c for c in roomy.conditions)


def test_a_crew_longer_than_the_turning_pad_is_a_condition() -> None:
    def bends(pad: float) -> list[str]:
        first, lower, *rest = ENGINEER.lifting_phases
        phases = [first, lower.model_copy(update={"corner_turn_pad_m": pad}), *rest]
        conditions = _run(ENGINEER.model_copy(update={"lifting_phases": phases})).gates["G5"].conditions
        return [c for c in conditions if "at each bend" in c and lower.name in c]

    assert bends(8.0) and not bends(40.0)
