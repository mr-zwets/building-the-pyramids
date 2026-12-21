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


def test_archived_pharaoh_agent_runs_audited_under_v2_physics() -> None:
    """Verify all 3 archived Phase 5 agent runs evaluate cleanly & Simulator v2 catches their real flaws."""
    site = load_site("giza-khufu")
    prims = load_primitives()
    wvs = load_worldviews()
    runs_dir = repo_root() / "plans" / "agent-runs"
    agent_dirs = sorted(p for p in runs_dir.iterdir() if p.is_dir() and (p / "plan.yaml").exists())
    assert len(agent_dirs) >= 3

    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=100, seed=42)
    reports = {}
    for rdir in agent_dirs:
        plan = load_plan(rdir / "plan.yaml")
        wv = wvs.get(plan.worldview_id) if plan.worldview_id else None
        reports[rdir.name] = evaluate_plan(site, prims, plan, cfg, worldview=wv)

    # Agent #1 (Blind v2b): caught on its own max_payload_kg (2500 < 3327 kg)
    r1 = reports["2026-12-21-mode-a-blind-funicular-hybrid"]
    assert r1.gates["G4"].status.value == "HARD_FAIL"
    assert r1.gates["G3"].status.value == "PASS"  # 43 m dressed-stone lower ramp passes real G3!

    # Agent #2 (Wildcard v2): caught on acacia roller crushing, steep anchor pullout & kinematic G6
    r2 = reports["2026-12-21-w6-wildcard-hydro-roll-tower"]
    assert r2.gates["G4"].status.value == "HARD_FAIL"
    assert any("acacia" in v.lower() for v in r2.gates["G4"].violations)
    assert any("anchor" in v.lower() for v in r2.gates["G4"].violations)

    # Agent #3 (Strict W1a v2): caught by 13-axis WORLDVIEW_FAIL + 80.9 m G3 wall + Course 185 zigzag hairpin!
    r3 = reports["2026-12-21-mode-b-strict-w1a-hatnub"]
    assert r3.overall_worldview_verdict == "WORLDVIEW_FAIL"
    assert r3.gates["G2"].status.value == "HARD_FAIL"
    assert r3.gates["G3"].status.value == "HARD_FAIL"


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

    # True adverse pessimistic corner: slower granite cutting & harder friction MUST stall & slow down!
    cfg_pess = SimulatorConfig(
        supply_mode="coupled",
        primitive_corner="pessimistic",
        bedrock_corner="low",
        run_micro_des=False,
        stochastic_runs=0,
    )
    rep_pess = evaluate_plan(site, prims, sound_plan, cfg_pess)
    assert rep_pess.engine2_report is not None
    assert rep_pess.engine2_report.granite_stall_years > 2.0
    assert rep_pess.estimated_years_total > rep_central.estimated_years_total + 4.0
