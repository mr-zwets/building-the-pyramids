"""Phase 5 tests: tightening ratchet, assumption slack, and archived Pharaoh Agent runs."""

from __future__ import annotations

from pyramids.analysis.sensitivity import with_step_staging
from pyramids.benchmark.harness import (
    compute_assumption_slack,
    run_tightening_ratchet,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import GateStatus, SimulatorConfig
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


PASSING_V42 = {
    "2026-12-22-strict-w1a-traditionalist",
    "2026-12-22-w6-wildcard-resonant-swings",
    "2026-12-23-traditionalist-staged",
}


def test_archived_pharaoh_agent_runs_verdicts() -> None:
    """Archived agent runs: which gates stop each one, 0 deadlocks, worldview compliance."""
    site = load_site("giza-khufu")
    prims = load_primitives()
    wvs = load_worldviews()
    runs_dir = repo_root() / "plans" / "agent-runs"
    agent_dirs = sorted(p for p in runs_dir.iterdir() if p.is_dir() and (p / "plan.yaml").exists())
    assert len(agent_dirs) >= 3

    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=100, seed=42)
    for rdir in agent_dirs:
        plan = load_plan(rdir / "plan.yaml")
        wv = wvs.get(plan.worldview_id) if plan.worldview_id else None
        rep = evaluate_plan(site, prims, plan, cfg, worldview=wv)
        if rdir.name == "2026-12-21-w6-wildcard-hydro-roll-tower":
            # v3.2 cold-read audit fix: unshored step-levering from Course 145 (0.43 m tread) + 2-shift fuel
            # now triggers PHYSICALLY_BLOCKED on the archived Round 3 w6 plan!
            # v4.5: the tread limit has no source, so it is a condition
            # v4.14: bare levers on steps under half a block's depth fail; with staging it is conditional again
            assert {g for g, r in rep.gates.items() if r.violations} == {"G2"}
            assert all("tips off" in v for v in rep.gates["G2"].violations)
            staged = evaluate_plan(site, prims, with_step_staging(plan), cfg, worldview=wv)
            assert staged.detailed_verdict == "CONDITIONAL"
            continue
        if rdir.name == "2026-12-21-mode-a-blind-funicular-hybrid":
            # v4.1: its upper open edge channels also overlap (G2)
            # Its stacking crews push the headcount to 27.5k, over its cap of 25k (G7)
            assert {g for g, r in rep.gates.items() if r.violations} == {"G2", "G7"}
            assert rep.micro_des_audit is not None and rep.micro_des_audit.deadlocks_detected == 0
            continue
        if "engineer" in rdir.name:
            # v4.18: one sledge team at a time turns on its 8 m corner pads. With less room to the sides two
            # would fit, and it would be on time
            assert {g for g, r in rep.gates.items() if r.violations} == {"G7"}
            assert rep.detailed_verdict == "BUDGET_EXCEEDED"
            narrow = prims.engine.turn_box_margin_m.model_copy(update={"central": 0.3})
            engine = prims.engine.model_copy(update={"turn_box_margin_m": narrow})
            two = evaluate_plan(site, prims.model_copy(update={"engine": engine}), plan, cfg, worldview=wv)
            assert two.detailed_verdict == "CONDITIONAL"
            continue
        if rdir.name in PASSING_V42:
            if "resonant-swings" in rdir.name:  # v4.14: bare levers at the tip
                assert {g for g, r in rep.gates.items() if r.violations} == {"G2"}
                rep = evaluate_plan(site, prims, with_step_staging(plan), cfg, worldview=wv)
            assert rep.detailed_verdict == "CONDITIONAL", rep.bottleneck_summary
            continue
        if rdir.name == "2026-12-22-wildcard-inheritor":
            # v4.2: reuses the stone of a ramp that its own channels still need
            assert {g for g, r in rep.gates.items() if r.violations} == {"G2"}
            assert any("channel cuts the ramp" in v for v in rep.gates["G2"].violations)
            continue
        if rdir.name == "2026-12-23-levers-granite-ramp":
            # v4.14: bare levers fail. With staging it is only too slow at 45 min per step, a judgement
            assert "G2" in {g for g, r in rep.gates.items() if r.violations}
            plan = with_step_staging(plan)
            rep = evaluate_plan(site, prims, plan, cfg, worldview=wv)
            assert rep.detailed_verdict == "BUDGET_EXCEEDED"
            assert {g for g, r in rep.gates.items() if r.violations} == {"G6", "G7"}
            quick = prims.engine.lever_step_cycle_s.model_copy(update={"central": 1200.0})
            engine = prims.engine.model_copy(update={"lever_step_cycle_s": quick})
            fast = evaluate_plan(site, prims.model_copy(update={"engine": engine}), plan, cfg, worldview=wv)
            # v4.16: the quarry then sets the pace, 28.1 years for a limit of 27
            assert {g for g, r in fast.gates.items() if r.violations} == {"G7"}
            assert fast.gates["G6"].status != GateStatus.HARD_FAIL
            assert fast.estimated_years_total < 29.0
            continue
        # v4.1: its wrap-around ramps declare no seating on the face; v4.14: nor do its levers declare staging
        # v4.18: 27.6 of 27 years (G7), three sledges turn on its 15 m pads for four lanes
        assert {g for g, r in rep.gates.items() if r.violations} == {"G2", "G3", "G7"}, rep.bottleneck_summary
        assert all("slides on the" in v for v in rep.gates["G3"].violations)
        assert rep.micro_des_audit is not None and rep.micro_des_audit.deadlocks_detected == 0
        if plan.worldview_id == "W1a":
            # Must pass ALL 13 strict W1a axes with ZERO assumption slack!
            assert rep.overall_worldview_verdict == "PASS"
            assert compute_assumption_slack(plan)["deviation_count"] == 0
            assert len(plan.novel_assumptions) == 0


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
