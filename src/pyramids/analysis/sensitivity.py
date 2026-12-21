"""Finite-difference shadow prices and 3x3 T3 primitive survival box (Phase 4)."""

from __future__ import annotations

from typing import Literal

from pyramids.core.schemas import (
    ConstructionPlan,
    CornerLiteral,
    PrimitiveSet,
    SimulatorConfig,
    SiteDossier,
)
from pyramids.engine1.simulator import evaluate_plan

BedrockCorner = Literal["low", "central", "high"]
AdverseCorner = Literal["optimistic", "central", "pessimistic"]


def compute_shadow_prices(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    supply_mode: Literal["infinite_base", "coupled"] = "coupled",
) -> dict[str, float]:
    """Local finite-difference sensitivities: delta total years per +10% (or +1 unit) shift.

    Provides Pharaoh Agents with a quantitative engineering gradient showing
    which design lever reduces completion time fastest.
    """
    cfg = SimulatorConfig(supply_mode=supply_mode, run_micro_des=False, stochastic_runs=0)
    base_rep = evaluate_plan(site, primitives, plan, cfg)
    base_y = base_rep.estimated_years_total

    da = plan.disputed_assumptions
    prices: dict[str, float] = {}

    # 1. +10% effective shift hours
    p_hrs = plan.model_copy(
        update={
            "disputed_assumptions": da.model_copy(
                update={"effective_shift_hours": min(16.0, da.effective_shift_hours * 1.10)}
            )
        }
    )
    prices["shift_hours_plus10pct"] = round(
        evaluate_plan(site, primitives, p_hrs, cfg).estimated_years_total - base_y, 3
    )

    # 2. +10% working days/year
    p_days = plan.model_copy(
        update={
            "disputed_assumptions": da.model_copy(
                update={"working_days_per_year": min(365, int(round(da.working_days_per_year * 1.10)))}
            )
        }
    )
    prices["working_days_plus10pct"] = round(
        evaluate_plan(site, primitives, p_days, cfg).estimated_years_total - base_y, 3
    )

    # 3. +10% peak workforce
    p_wf = plan.model_copy(
        update={
            "disputed_assumptions": da.model_copy(
                update={"peak_workforce": int(round(da.peak_workforce * 1.10))}
            )
        }
    )
    prices["peak_workforce_plus10pct"] = round(
        evaluate_plan(site, primitives, p_wf, cfg).estimated_years_total - base_y, 3
    )

    # 4. +1 quarry active bench (up to 5)
    p_qb = plan.model_copy(
        update={
            "disputed_assumptions": da.model_copy(
                update={"quarry_active_benches": min(5, da.quarry_active_benches + 1)}
            )
        }
    )
    prices["quarry_benches_plus1"] = round(
        evaluate_plan(site, primitives, p_qb, cfg).estimated_years_total - base_y, 3
    )

    # 5. +1 uphill lane on the first lifting phase
    ph0 = plan.lifting_phases[0]
    p_lane = plan.model_copy(
        update={
            "lifting_phases": [
                ph0.model_copy(update={"lanes_up": ph0.lanes_up + 1}),
                *plan.lifting_phases[1:],
            ]
        }
    )
    prices["phase0_lanes_up_plus1"] = round(
        evaluate_plan(site, primitives, p_lane, cfg).estimated_years_total - base_y, 3
    )

    # 6. True pessimistic vs central T3 primitive corner (worst loads + worst material resistances!)
    p_pess = evaluate_plan(
        site,
        primitives,
        plan,
        SimulatorConfig(supply_mode=supply_mode, primitive_corner="pessimistic", bedrock_corner="low"),
    )
    prices["pessimistic_t3_corner"] = round(p_pess.estimated_years_total - base_y, 3)

    return prices


def compute_primitive_survival(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    supply_mode: Literal["infinite_base", "coupled"] = "coupled",
) -> float:
    """Fraction of the 3x3 (adverse primitive_corner x bedrock_corner) T3 uncertainty box that passes."""
    p_corners: tuple[CornerLiteral, ...] = ("optimistic", "central", "pessimistic")
    b_corners: tuple[BedrockCorner, ...] = ("low", "central", "high")
    passed = 0
    total = 0
    for pc in p_corners:
        for bc in b_corners:
            total += 1
            rep = evaluate_plan(
                site,
                primitives,
                plan,
                SimulatorConfig(supply_mode=supply_mode, primitive_corner=pc, bedrock_corner=bc),
            )
            if rep.overall_physics_verdict == "PASS":
                passed += 1
    return round(passed / max(total, 1), 3)


def compute_engine_constant_pass_rate(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    supply_mode: Literal["infinite_base", "coupled"] = "coupled",
    n_draws: int = 100,
    spread: float = 0.25,
    seed: int = 20261221,
) -> float:
    """Joint robustness pass rate under independent +/-spread scaling of all EngineConstants fields.

    Uses the same placeholder +/-25% band as scripts/constant_sensitivity_audit.py so every PASS
    verdict can be reported alongside its robustness to uncited engine judgement constants.
    """
    import random

    rng = random.Random(seed)
    eng = primitives.engine
    field_names = list(type(eng).model_fields.keys())
    int_fields = {"bulk_haulers_per_m_lane", "megalith_haulers_per_file"}
    unit_cap_fields = {
        "rope_splice_efficiency",
        "rope_bend_efficiency_redirected",
        "rope_bend_efficiency_straight",
        "rope_wear_efficiency",
        "summit_cap_height_frac",
        "upper_check_height_frac",
        "gallery_sheave_width_frac",
        "shift_productive_frac_1shift",
        "shift_productive_frac_2shift",
        "stack_workforce_frac",
        "temp_finish_serial_frac",
    }
    cfg = SimulatorConfig(supply_mode=supply_mode, run_micro_des=False, stochastic_runs=0)
    passed = 0
    for _ in range(n_draws):
        updates = {}
        for fname in field_names:
            bv = getattr(eng, fname)
            mult = rng.uniform(1.0 - spread, 1.0 + spread)
            val = bv.central * mult
            if fname in int_fields:
                val = float(max(1, int(round(val))))
            elif fname in unit_cap_fields:
                val = min(1.0, max(0.05, val))
            else:
                val = max(1e-6, val)
            updates[fname] = bv.model_copy(update={"central": val})
        p_draw = primitives.model_copy(update={"engine": eng.model_copy(update=updates)})
        rep = evaluate_plan(site, p_draw, plan, cfg)
        if rep.overall_physics_verdict == "PASS":
            passed += 1
    return round(passed / max(n_draws, 1), 3)
