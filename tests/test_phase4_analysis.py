"""Phase 4 tests: shadow prices, 3x3 T3 primitive survival, steelmanned baselines & Pareto sweep."""

from __future__ import annotations

from pyramids.analysis.sensitivity import (
    compute_primitive_survival,
    compute_shadow_prices,
    with_face_seating,
    with_lever_top,
    with_step_staging,
)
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

    # 04b runs over its time limit at every primitive corner; the W3 plan, given a lever top, passes at some
    assert compute_primitive_survival(site, prims, plan, supply_mode="coupled") == 0.0
    w3 = load_plan(repo_root() / "plans" / "baselines" / "11-w3-ancient-high-tech-hybrid.yaml")
    w3 = with_lever_top(w3, 190)
    assert compute_primitive_survival(site, prims, w3, supply_mode="coupled") > 0.0


def test_steelmanned_baselines_and_geopolymer_fuel_wall() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    bdir = repo_root() / "plans" / "baselines"
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=50)

    # v4.11: machinery wider than the tip fails G2 as written; other failures are each plan's own
    for fname, failing in (
        ("02-hybrid-external-ramp.yaml", {"G2", "G3", "G6", "G7"}),
        ("04b-houdin-steelman-2shift.yaml", {"G2", "G6", "G7"}),
        ("06b-rosell-roig-steelman.yaml", {"G2"}),
        ("11-w3-ancient-high-tech-hybrid.yaml", {"G2"}),
    ):
        rep = evaluate_plan(site, prims, load_plan(bdir / fname), cfg)
        assert {g for g, r in rep.gates.items() if r.violations} == failing, fname

    for fname in ("09-green-sahara-elephants.yaml", "11-w3-ancient-high-tech-hybrid.yaml"):
        capped = with_lever_top(load_plan(bdir / fname), 190)
        assert evaluate_plan(site, prims, capped, cfg).possible, fname

    # Cast geopolymer core MUST fail G7 on 900 C CaO lime-calcination charcoal fuel!
    rep_geo = evaluate_plan(site, prims, load_plan(bdir / "12-w4-cast-geopolymer-core.yaml"), cfg)
    assert rep_geo.gates["G7"].status == GateStatus.HARD_FAIL
    assert rep_geo.engine2_report is not None
    assert rep_geo.engine2_report.total_biomass_fuel_kt > 140.0
    assert rep_geo.concordance.category.value == "TENSIONED"


def test_pareto_sweep_fast_and_informative() -> None:
    site = load_site("giza-khufu")
    # The sweep must tell feasible from infeasible points
    houdin = load_plan(repo_root() / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml")
    assert run_pareto_sweep(site, houdin, n_points=200).pass_fraction < 0.2
    w1a = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    plan = with_step_staging(with_face_seating(w1a))
    res = run_pareto_sweep(site, plan, n_points=200)
    assert 150 <= res.n_points <= 200
    assert res.elapsed_s < 5.0
    assert 0.0 < res.pass_fraction < 1.0
    assert res.min_years_passing is not None and res.min_years_passing < 25.0
