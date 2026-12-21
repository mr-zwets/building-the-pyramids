"""Phase 4 tests: shadow prices, 3x3 T3 primitive survival, steelmanned baselines & Pareto sweep."""

from __future__ import annotations

from pyramids.analysis.sensitivity import compute_primitive_survival, compute_shadow_prices
from pyramids.analysis.sweeps import run_pareto_sweep
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import GateStatus, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan


def test_shadow_prices_predict_correct_direction_of_makespan() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    plan = load_plan(repo_root() / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml")

    sp = compute_shadow_prices(site, prims, plan, supply_mode="coupled")
    # Increasing shift hours or working days must reduce total years (negative delta)
    assert sp["shift_hours_plus10pct"] < -0.5
    assert sp["working_days_plus10pct"] < -0.5
    # True adverse pessimistic T3 corner MUST slow the build down (never speed it up!)
    assert sp["pessimistic_t3_corner"] > 0.0

    surv = compute_primitive_survival(site, prims, plan, supply_mode="coupled")
    assert 0.5 <= surv <= 1.0


def test_steelmanned_baselines_and_geopolymer_fuel_wall() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    bdir = repo_root() / "plans" / "baselines"
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=50)

    # Under v4.0 physics-derived headways, Houdin 2-shift, Rosell Roig IER+CW, and W3 High-Tech PASS;
    # single-helix 02-hybrid shifts from 26.8 -> 27.5 yr (BUDGET_EXCEEDED, zero physical blockers).
    rep_02 = evaluate_plan(site, prims, load_plan(bdir / "02-hybrid-external-ramp.yaml"), cfg)
    assert rep_02.detailed_verdict == "BUDGET_EXCEEDED"
    for fname in (
        "04b-houdin-steelman-2shift.yaml",
        "06b-rosell-roig-steelman.yaml",
        "11-w3-ancient-high-tech-hybrid.yaml",
    ):
        rep = evaluate_plan(site, prims, load_plan(bdir / fname), cfg)
        assert rep.overall_physics_verdict == "PASS", f"{fname} failed: {rep.bottleneck_summary}"

    # Cast geopolymer core MUST fail G7 on 900 C CaO lime-calcination charcoal fuel!
    rep_geo = evaluate_plan(site, prims, load_plan(bdir / "12-w4-cast-geopolymer-core.yaml"), cfg)
    assert rep_geo.gates["G7"].status == GateStatus.HARD_FAIL
    assert rep_geo.engine2_report is not None
    assert rep_geo.engine2_report.total_biomass_fuel_kt > 140.0
    assert rep_geo.concordance.category.value == "TENSIONED"


def test_pareto_sweep_fast_and_informative() -> None:
    site = load_site("giza-khufu")
    plan = load_plan(repo_root() / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml")
    res = run_pareto_sweep(site, plan, n_points=200)
    assert 150 <= res.n_points <= 200
    assert res.elapsed_s < 5.0
    assert 0.0 < res.pass_fraction < 1.0
    assert res.min_years_passing is not None and res.min_years_passing < 20.0
