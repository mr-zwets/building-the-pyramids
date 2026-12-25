"""Phase 5 tests: tightening ratchet, assumption slack, and archived Pharaoh Agent runs."""

from __future__ import annotations

import pytest

from pyramids.analysis.sensitivity import with_step_staging
from pyramids.benchmark.harness import (
    compute_assumption_slack,
    run_tightening_ratchet,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import FeasibilityReport, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan


def test_tightening_ratchet_exposes_minimal_assumptions() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    green = load_plan(repo_root() / "plans" / "baselines" / "09-green-sahara-elephants.yaml")

    slack = compute_assumption_slack(green)
    assert slack["deviation_count"] >= 4

    steps = run_tightening_ratchet(site, prims, green, seed=42)
    by_label = {s.tightened_to: s for s in steps}
    # Removing elephants while plan requires elephant_team MUST break G5!
    assert by_label["zero oxen/elephants"].physics_verdict == "HARD_FAIL"
    assert "G5" in by_label["zero oxen/elephants"].failing_gates
    # Tightening 80-year multi-generational build to 27-year Khufu reign MUST break G6/G7!
    assert by_label["<=27.0 yr (27 yr)"].physics_verdict == "HARD_FAIL"
    assert (
        "G6" in by_label["<=27.0 yr (27 yr)"].failing_gates
        or "G7" in by_label["<=27.0 yr (27 yr)"].failing_gates
    )


LATE, BLOCKED, OPEN = "BUDGET_EXCEEDED", "PHYSICALLY_BLOCKED", "CONDITIONAL"
# Verdict and failing gates of every archived run at v4.21. New runs must be added here.
ARCHIVED: dict[str, tuple[str, set[str]]] = {
    "2026-12-21-mode-a-blind-funicular-hybrid": (
        BLOCKED,
        {"G2", "G7"},
    ),  # channels overlap; 27k people for 25k
    "2026-12-21-mode-b-strict-w1a-hatnub": (
        BLOCKED,
        {"G2", "G3", "G7"},
    ),  # ramps without seating, bare levers
    "2026-12-21-w6-wildcard-hydro-roll-tower": (BLOCKED, {"G2", "G7"}),  # v4.21: ramp stone makes it late too
    "2026-12-22-mode-a-engineer": (BLOCKED, {"G2", "G6", "G7"}),
    "2026-12-22-strict-w1a-traditionalist": (LATE, {"G7"}),  # v4.21: 27.6 of 27 years, ramp stone on the ramp
    "2026-12-22-w6-wildcard-resonant-swings": (BLOCKED, {"G2"}),  # v4.14: bare levers at the tip
    "2026-12-22-wildcard-inheritor": (BLOCKED, {"G2", "G7"}),  # reuses a ramp its channels still need
    "2026-12-23-dreamer-hide-cushions": (OPEN, set()),
    "2026-12-23-dreamer-ropes-over-the-edge": (BLOCKED, {"G5"}),  # too few oxen for two shifts
    "2026-12-23-engineer-one-steep-ramp": (BLOCKED, {"G2"}),  # v4.26: its road overlaps itself
    "2026-12-23-engineer-one-steep-ramp-repaired": (OPEN, set()),
    "2026-12-23-engineer-staged": (BLOCKED, {"G2", "G6", "G7"}),
    "2026-12-23-leaning-rubble-ramp": (BLOCKED, {"G2"}),  # v4.26: its road overlaps itself
    "2026-12-23-leaning-rubble-ramp-repaired": (OPEN, set()),
    "2026-12-23-levers-granite-ramp": (BLOCKED, {"G2", "G6", "G7"}),
    "2026-12-23-mason-two-stone-ramps": (LATE, {"G6", "G7"}),  # v4.21: levers on the one side blocks reach
    "2026-12-23-minimalist-one-rubble-ramp": (BLOCKED, {"G2"}),  # v4.26: its road overlaps itself
    "2026-12-23-minimalist-one-rubble-ramp-repaired": (OPEN, set()),
    "2026-12-23-sequencer-road-of-missing-stone": (BLOCKED, {"G2"}),  # v4.26: its road overlaps itself
    "2026-12-23-sequencer-road-of-missing-stone-repaired": (LATE, {"G6", "G7"}),  # v4.27
    "2026-12-23-traditionalist-staged": (LATE, {"G7"}),
    "2026-12-25-edge-ramp-rising-granite": (LATE, {"G6", "G7"}),  # v4.29: beams ready before course 1
    "2026-12-25-steep-ramp-rolling-blocks": (LATE, {"G6", "G7"}),  # v4.29: half the speed, with stops
    "2026-12-25-edge-ramp-granite-from-20m": (LATE, {"G6", "G7"}),
    "2026-12-25-edge-ramp-low-ramp-four-lanes": (OPEN, set()),
    "2026-12-25-steep-ramp-two-roads": (OPEN, set()),
    "2026-12-25-engineer-long-channel-repaired": (BLOCKED, {"G2", "G6", "G7"}),  # levers without cribs; late
    "2026-12-25-human-counterweights-repaired": (LATE, {"G6", "G7"}),  # late, and 26k people for 25k
    "2026-12-25-rosell-roig-edge-ramp-repaired": (BLOCKED, {"G2", "G6", "G7"}),  # beams cannot turn; late
}
RUNS = repo_root() / "plans" / "agent-runs"
CFG = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=100, seed=42)


def _archived(name: str, *, staged: bool = False, **engine: float) -> FeasibilityReport:
    prims = load_primitives()
    for constant, value in engine.items():
        bounded = getattr(prims.engine, constant).model_copy(update={"central": value})
        prims = prims.model_copy(update={"engine": prims.engine.model_copy(update={constant: bounded})})
    plan = load_plan(RUNS / name / "plan.yaml")
    worldview = load_worldviews().get(plan.worldview_id) if plan.worldview_id else None
    return evaluate_plan(
        load_site("giza-khufu"), prims, with_step_staging(plan) if staged else plan, CFG, worldview=worldview
    )


def _failing(rep: FeasibilityReport) -> set[str]:
    return {g for g, r in rep.gates.items() if r.violations}


def test_every_archived_run_is_listed() -> None:
    assert {p.parent.name for p in RUNS.glob("*/plan.yaml")} == set(ARCHIVED)


@pytest.mark.parametrize("name", sorted(ARCHIVED))
def test_archived_pharaoh_agent_runs_verdicts(name: str) -> None:
    """Which gates stop each archived run, no deadlocks, and worldview compliance."""
    verdict, gates = ARCHIVED[name]
    rep = _archived(name)
    assert (rep.detailed_verdict, _failing(rep)) == (verdict, gates), rep.bottleneck_summary
    assert rep.micro_des_audit is not None and rep.micro_des_audit.deadlocks_detected == 0
    plan = load_plan(RUNS / name / "plan.yaml")
    if plan.worldview_id == "W1a":
        assert rep.overall_worldview_verdict == "PASS"
        assert compute_assumption_slack(plan)["deviation_count"] == 0
        assert len(plan.novel_assumptions) == 0


def test_archived_runs_fail_for_the_known_reasons() -> None:
    roll = _archived("2026-12-21-w6-wildcard-hydro-roll-tower")
    assert all("tips off" in v for v in roll.gates["G2"].violations)
    hatnub = _archived("2026-12-21-mode-b-strict-w1a-hatnub")
    assert all("slides on the" in v for v in hatnub.gates["G3"].violations)
    inheritor = _archived("2026-12-22-wildcard-inheritor")
    assert any("channel cuts the ramp" in v for v in inheritor.gates["G2"].violations)


def test_staged_levers_lift_the_geometry_failure() -> None:
    """v4.14: bare levers on steps under half a block's depth fail; with staging it is conditional again."""
    assert _archived("2026-12-22-w6-wildcard-resonant-swings", staged=True).detailed_verdict == OPEN
    assert _failing(_archived("2026-12-21-w6-wildcard-hydro-roll-tower", staged=True)) == {"G7"}
    assert _failing(_archived("2026-12-23-levers-granite-ramp", staged=True)) == {"G6", "G7"}
    # v4.16: with quick levers the quarry sets the pace, about 28 years for a limit of 27
    fast = _archived("2026-12-23-levers-granite-ramp", staged=True, lever_step_cycle_s=1200.0)
    assert _failing(fast) == {"G7"}
    assert fast.estimated_years_total < 29.0


def test_two_teams_on_the_engineers_corner_pads() -> None:
    """v4.18: one team turns at a time. With two it would take 28 years (v4.29)."""
    one = _archived("2026-12-23-engineer-staged")
    two = _archived("2026-12-23-engineer-staged", turn_box_margin_m=0.3)
    assert one.estimated_years_total - two.estimated_years_total > 6.0
    assert two.estimated_years_total == pytest.approx(28.1, abs=0.1)


def test_hard_realism_stress_pack_mechanisms() -> None:
    """Verify Aswan granite stall, stockpile+smelting copper, timber budgeting & true adverse T3."""
    site = load_site("giza-khufu")
    prims = load_primitives()
    sound_plan = load_plan(repo_root() / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml")

    cfg_central = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=100, seed=42)
    rep_central = evaluate_plan(site, prims, sound_plan, cfg_central)
    assert rep_central.engine2_report is not None
    assert rep_central.engine2_report.copper_abrasion_loss_tonnes > 80.0
    assert rep_central.engine2_report.timber_m3_required > 10000.0
    assert rep_central.engine2_report.granite_prep_years > 5.0
    assert rep_central.engine2_report.total_biomass_fuel_kt > rep_central.engine2_report.mortar_kiln_fuel_kt

    # True adverse pessimistic corner: slower granite cutting & harder friction MUST sharply slow down!
    cfg_pess = SimulatorConfig(
        supply_mode="coupled",
        primitive_corner="pessimistic",
        bedrock_corner="low",
        run_micro_des=False,
        stochastic_runs=0,
    )
    rep_pess = evaluate_plan(site, prims, sound_plan, cfg_pess)
    assert rep_pess.engine2_report is not None
    assert rep_pess.engine2_report.granite_prep_years > rep_central.engine2_report.granite_prep_years * 2.0
    assert rep_pess.estimated_years_total > rep_central.estimated_years_total + 4.0
