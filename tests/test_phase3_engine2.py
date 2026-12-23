"""Phase 3 tests: Engine 2 coupled supply, quarry concurrency, labor regimes & 365-day fauna."""

from __future__ import annotations

import pytest

from pyramids.analysis.sensitivity import (
    compute_minimum_workforce_cap,
    with_face_seating,
    with_step_staging,
    with_time_limit,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import DraftAnimalConfig, GateStatus, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan


def test_engine2_quarry_bound_vs_multi_bench_switching() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    base = load_plan(repo_root() / "plans" / "baselines" / "06b-rosell-roig-steelman.yaml")
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # Single-bench quarry (~900 m face -> ~330 m3/d, testing Dubray & Choi 2026) is quarry-bound
    p_1bench = base.model_copy(
        update={
            "disputed_assumptions": base.disputed_assumptions.model_copy(update={"quarry_active_benches": 1})
        }
    )
    r1 = evaluate_plan(site, prims, p_1bench, cfg)
    assert r1.engine2_report is not None
    assert r1.engine2_report.is_quarry_bound
    assert r1.engine2_report.quarry_constrained_years > 18.0

    # 3 stepped benches expand working face and shift bottleneck back toward lifting
    p_3bench = base.model_copy(
        update={
            "disputed_assumptions": base.disputed_assumptions.model_copy(update={"quarry_active_benches": 3})
        }
    )
    r3 = evaluate_plan(site, prims, p_3bench, cfg)
    assert r3.engine2_report is not None
    assert r3.engine2_report.quarry_core_m3_per_day > r1.engine2_report.quarry_core_m3_per_day * 1.8
    assert r3.engine2_report.quarry_constrained_years < r1.engine2_report.quarry_constrained_years


def test_engine2_labor_regime_pros_vs_slaves_and_two_shifts() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    base = load_plan(repo_root() / "plans" / "baselines" / "10-wildcard-novel-cradle.yaml")
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=100)

    p_slaves = base.model_copy(
        update={
            "disputed_assumptions": base.disputed_assumptions.model_copy(
                update={"labor_regime": "coerced_slaves", "shifts_per_day": 1, "peak_workforce": 30000}
            )
        }
    )
    p_pros = base.model_copy(
        update={
            "disputed_assumptions": base.disputed_assumptions.model_copy(
                update={
                    "labor_regime": "permanent_professionals",
                    "shifts_per_day": 1,
                    "peak_workforce": 30000,
                }
            )
        }
    )
    p_pros_2s = base.model_copy(
        update={
            "disputed_assumptions": base.disputed_assumptions.model_copy(
                update={
                    "labor_regime": "permanent_professionals",
                    "shifts_per_day": 2,
                    "peak_workforce": 30000,
                }
            )
        }
    )

    r_slaves = evaluate_plan(site, prims, p_slaves, cfg)
    r_pros = evaluate_plan(site, prims, p_pros, cfg)
    r_pros_2s = evaluate_plan(site, prims, p_pros_2s, cfg)

    assert r_slaves.engine2_report is not None and r_pros.engine2_report is not None
    # Coerced slaves require higher guard/overseer overhead and take longer than professionals
    assert r_slaves.engine2_report.support_and_guard_workers > r_pros.engine2_report.support_and_guard_workers
    assert r_slaves.estimated_years_total > r_pros.estimated_years_total
    # 2 staggered shifts significantly accelerate completion (v3.2 twilight/night-shift overhead: 1.35x)
    assert r_pros_2s.estimated_years_total < r_pros.estimated_years_total * 0.85


def test_engine2_365day_elephant_forage_trap_arid_vs_green_sahara() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    green_plan = load_plan(repo_root() / "plans" / "baselines" / "09-green-sahara-elephants.yaml")
    cfg = SimulatorConfig(supply_mode="coupled")

    # In Green Sahara wet climate, 120 elephants (~8.8 kt/yr forage) stay inside wet-epoch ceiling (40 kt/yr)
    r_green = evaluate_plan(site, prims, green_plan, cfg)
    assert r_green.engine2_report is not None
    assert r_green.engine2_report.annual_animal_forage_kt > 8.0
    assert r_green.gates["G7"].status != GateStatus.HARD_FAIL

    # Large elephant herd (250 elephants -> ~18.3 kt/yr) in arid Giza MUST exceed local plateau forage ceiling (15 kt/yr)!
    arid_elephants = green_plan.model_copy(
        update={
            "disputed_assumptions": green_plan.disputed_assumptions.model_copy(
                update={
                    "epoch_bce": 2560,
                    "climate_regime": "late_ahp_arid",
                    "draft_animals": DraftAnimalConfig(donkeys=400, oxen=200, elephants=250),
                }
            )
        }
    )
    r_arid = evaluate_plan(site, prims, arid_elephants, cfg)
    assert r_arid.gates["G7"].conditions
    assert any("forage" in v.lower() for v in r_arid.gates["G7"].conditions)


def test_engine2_consumables_copper_and_mortar_fuel_nonzero_and_realistic() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    plan = load_plan(repo_root() / "plans" / "baselines" / "02-hybrid-external-ramp.yaml")
    r = evaluate_plan(site, prims, plan, SimulatorConfig(supply_mode="coupled"))
    assert r.engine2_report is not None
    # ~200-350 kt gypsum mortar, ~14-35 kt kiln fuel, >50 kt total biomass (incl. camp/forging), >80 t copper
    assert 200.0 < r.engine2_report.mortar_total_kt < 350.0
    assert 14.0 < r.engine2_report.mortar_kiln_fuel_kt < 35.0
    assert r.engine2_report.total_biomass_fuel_kt > r.engine2_report.mortar_kiln_fuel_kt * 2.5
    assert 50.0 < r.engine2_report.copper_abrasion_loss_tonnes < 200.0


def test_two_shift_multiplier_is_shared_by_lifting_and_quarrying() -> None:
    """Quarry output must follow two_shift_daily_multiplier, not a private copy of it."""
    prims = load_primitives()
    site = load_site("giza-khufu")
    plan = load_plan(repo_root() / "plans/baselines/04b-houdin-steelman-2shift.yaml")
    cfg = SimulatorConfig(supply_mode="coupled")
    mult = prims.engine.two_shift_daily_multiplier

    def quarry_rate(value: float) -> float:
        eng = prims.engine.model_copy(
            update={"two_shift_daily_multiplier": mult.model_copy(update={"central": value})}
        )
        rep = evaluate_plan(site, prims.model_copy(update={"engine": eng}), plan, cfg)
        assert rep.engine2_report is not None
        return rep.engine2_report.quarry_core_m3_per_day

    assert quarry_rate(1.5) / quarry_rate(1.2) == pytest.approx(1.5 / 1.2, rel=1e-3)


def test_reported_headcount_is_not_a_minimum() -> None:
    """Strict W1a (ramps assumed to hold) uses ~14.3k people at its 35k cap but works with a lower cap."""
    prims = load_primitives()
    site = load_site("giza-khufu")
    plan = with_face_seating(
        load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    )
    plan = with_time_limit(with_step_staging(plan), 35.0)  # needs 27.4 years since v4.16
    rep = evaluate_plan(site, prims, plan, SimulatorConfig(supply_mode="coupled"))
    found = compute_minimum_workforce_cap(site, prims, plan)
    assert rep.engine2_report is not None and found is not None
    assert found[0] < rep.engine2_report.peak_total_headcount_required
    # v4.2: the ramp-building crew shrinks with the cap, so the smaller workforce takes a little longer
    assert rep.estimated_years_total <= found[1] < rep.estimated_years_total + 1.0
