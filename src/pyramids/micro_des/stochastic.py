"""Seeded Monte Carlo operational shock engine (M_Stochastic_Shocks, Phase 2).

Perturbs friction, lane/equipment availability, seasonal low-Nile droughts,
and granite campaign delays across N seeds to compute P50 / P90 / P99 makespan.
"""

from __future__ import annotations

import numpy as np

from pyramids.core.schemas import (
    ConstructionPlan,
    PrimitiveSet,
    SiteDossier,
    StochasticSummary,
)


def run_stochastic_shocks(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    base_bulk_years: float,
    base_granite_years: float,
    base_temp_finish_years: float,
    congestion_penalty: float = 1.0,
    n_runs: int = 100,
    seed: int = 42,
) -> StochasticSummary:
    """Compute P50 / P90 / P99 completion years under breakdown and Nile-drought shocks."""
    del site, primitives
    rng = np.random.default_rng(seed)

    # Single-lane designs suffer sharper variance when a rope snaps or sledge jams
    min_lanes = min(p.lanes_up * len(p.active_faces) for p in plan.lifting_phases)
    has_single_lane_bidir = any(p.lanes_down == 0 for p in plan.lifting_phases)
    brittleness = 1.35 if (min_lanes == 1 or has_single_lane_bidir) else 1.0

    # Friction & breakdown shock multiplier on bulk stacking
    friction_shock = np.clip(rng.normal(1.03, 0.08 * brittleness, size=n_runs), 0.85, 1.45)
    breakdown_shock = np.clip(rng.lognormal(0.04 * brittleness, 0.09 * brittleness, size=n_runs), 0.90, 1.65)

    # Multi-year low-Nile drought shocks (stronger in seasonal Khufu branch than Green Sahara/canal)
    is_arid = plan.disputed_assumptions.climate_regime == "late_ahp_arid"
    drought_prob = 0.28 if plan.disputed_assumptions.nile_access == "khufu_branch_seasonal" else 0.08
    drought_events = rng.binomial(n=4, p=drought_prob, size=n_runs)
    drought_years = drought_events * rng.uniform(0.30, 0.65, size=n_runs)

    # Hard realism: Khamsin desert sandstorms & extreme summer heatwaves drag bulk hauling
    khamsin_drag = rng.uniform(1.03, 1.09, size=n_runs) if is_arid else rng.uniform(1.00, 1.03, size=n_runs)

    # Hard realism: Rare multi-year national crisis (severe Nile failure / famine / structural redesign)
    crisis_prob = 0.18 if is_arid else 0.08
    crisis_hit = rng.random(size=n_runs) < crisis_prob
    crisis_years = np.where(crisis_hit, rng.uniform(1.5, 3.5, size=n_runs), 0.0)

    # Granite monolith fracture/rigging contingency multiplier
    granite_shock = np.clip(rng.lognormal(0.08, 0.18, size=n_runs), 0.85, 2.0)

    # Earthwork & finishing weather/rework variance
    temp_shock = np.clip(rng.normal(1.05, 0.07, size=n_runs), 0.90, 1.30)

    total_years = (
        base_bulk_years * congestion_penalty * friction_shock * breakdown_shock * khamsin_drag
        + base_granite_years * granite_shock
        + 0.65 * base_temp_finish_years * temp_shock
        + drought_years
        + crisis_years
    )

    p50 = float(np.percentile(total_years, 50))
    p90 = float(np.percentile(total_years, 90))
    p99 = float(np.percentile(total_years, 99))
    max_yr = plan.disputed_assumptions.max_duration_years
    on_time_prob = float(np.mean(total_years <= max_yr))

    return StochasticSummary(
        runs=n_runs,
        seed=seed,
        p50_years=round(p50, 2),
        p90_years=round(p90, 2),
        p99_years=round(p99, 2),
        on_time_probability=round(on_time_prob, 3),
    )
