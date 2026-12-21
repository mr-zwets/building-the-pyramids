"""Phase 5 tests: tightening ratchet, assumption slack, and archived Pharaoh Agent runs."""

from __future__ import annotations

from pyramids.benchmark.harness import (
    compute_assumption_slack,
    run_tightening_ratchet,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan


def test_tightening_ratchet_exposes_minimal_assumptions() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    green = load_plan(repo_root() / "plans" / "baselines" / "09-green-sahara-elephants.yaml")

    slack = compute_assumption_slack(green)
    assert slack["deviation_count"] >= 4

    steps = run_tightening_ratchet(site, prims, green, seed=42)
    by_label = {s.tightened_to: s for s in steps}
    # Removing wet Green Sahara climate MUST break 120 elephants on G7 arid forage!
    assert by_label["arid + seasonal Nile"].physics_verdict == "HARD_FAIL"
    assert "G7" in by_label["arid + seasonal Nile"].failing_gates
    # Removing elephants while plan requires elephant_team MUST break G5!
    assert by_label["zero oxen/elephants"].physics_verdict == "HARD_FAIL"
    assert "G5" in by_label["zero oxen/elephants"].failing_gates


def test_archived_pharaoh_agent_runs_all_validate_and_pass() -> None:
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
        assert rep.overall_physics_verdict == "PASS", f"{rdir.name} failed physics: {rep.bottleneck_summary}"
        if plan.worldview_id == "W1a":
            assert rep.overall_worldview_verdict == "PASS"
            assert len(plan.novel_assumptions) == 0


def test_hard_realism_stress_pack_mechanisms() -> None:
    """Verify Aswan granite stall, annual copper smelting, timber budgeting & arid shock drag."""
    site = load_site("giza-khufu")
    prims = load_primitives()
    w1a_plan = load_plan(
        repo_root() / "plans" / "agent-runs" / "2026-12-21-mode-b-strict-w1a-hatnub" / "plan.yaml"
    )

    # Central T3 corner: passes, but annual copper smelting (~7.4 t/yr) is tight against 8.5 t/yr cap
    cfg_central = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=100, seed=42)
    rep_central = evaluate_plan(site, prims, w1a_plan, cfg_central)
    assert rep_central.engine2_report is not None
    assert rep_central.engine2_report.annual_copper_loss_tonnes > 5.0
    assert rep_central.engine2_report.timber_m3_required > 10000.0
    assert rep_central.engine2_report.granite_prep_years > 5.0

    # Pessimistic T3 corner (Stocks low cutting rate = 3 cm3/hr): Aswan granite prep MUST stall Course 50!
    cfg_low = SimulatorConfig(
        supply_mode="coupled",
        primitive_corner="low",
        bedrock_corner="low",
        run_micro_des=False,
        stochastic_runs=0,
    )
    rep_low = evaluate_plan(site, prims, w1a_plan, cfg_low)
    assert rep_low.engine2_report is not None
    assert rep_low.engine2_report.granite_stall_years > 2.0
    assert rep_low.estimated_years_total > rep_central.estimated_years_total + 4.0
