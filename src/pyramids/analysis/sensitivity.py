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
