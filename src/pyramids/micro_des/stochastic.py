"""Seeded Monte Carlo operational shock engine (M_Stochastic_Shocks, Simulator v2).

Upgrades from red-team audit:
- Correlated Nile-flood latent factor perturbing barge window, drought delay & labor together
- Separate subsystem draws (stacking vs quarry vs barges) so ramp friction never distorts
  quarry-bound or barge-bound schedules
- Discrete monolith-drop / hoist-accident cliff (p = 0.08 -> +1.2-2.2 yr replacement jump)
- Unbundled transition_years added at 1.0x (never discounted by 0.65).
"""

from __future__ import annotations

from collections.abc import Sequence

import numpy as np

from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    PrimitiveSet,
    SiteDossier,
    StochasticSummary,
)
from pyramids.engine2.ramp_kinematics import KINEMATIC_RAMPS, _ramp_channels
from pyramids.engine2.schedule import BuildSchedule

# P90 of 100 runs moved by about 0.7 years with the seed
DEFAULT_SHOCK_RUNS = 10_000


def run_stochastic_shocks(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    base_stack_years: float,
    schedule: BuildSchedule | None,
    base_barge_years: float,
    base_granite_years: float,
    base_temp_finish_years: float,
    base_transition_years: float = 0.0,
    base_refill_years: float = 0.0,
    congestion_penalty: float = 1.0,
    n_runs: int = DEFAULT_SHOCK_RUNS,
    seed: int = 42,
    lift_days: Sequence[float] | None = None,
) -> StochasticSummary:
    """Compute P50 / P90 / P99 completion years under correlated operational & climate shocks."""
    rng = np.random.default_rng(seed)

    # Levers and water locks send no sledges back, so their lane settings say nothing about jams (v4.21)
    hauling = [
        p for p in plan.lifting_phases if p.edge_type not in (EdgeType.LEVER_TIER, EdgeType.WATER_LOCK)
    ]
    shared = [p for p in hauling if p.edge_type in KINEMATIC_RAMPS]  # tracks pay for up and back (v4.23)
    one_lane = [
        p for p in hauling if p.lanes_up * _ramp_channels(p) == 1 or (p in shared and not p.lanes_down)
    ]
    # Only for the share of the lifting that depends on such lanes (v4.25)
    work = lift_days or [c.gross_volume_m3 for c in site.courses]
    on_one_lane = sum(sum(work[p.course_start - 1 : p.course_end]) for p in one_lane)
    brittleness = 1.0 + 0.35 * min(1.0, on_one_lane / max(sum(work), 1e-9))

    is_arid = plan.disputed_assumptions.climate_regime == "late_ahp_arid"

    # Shared correlated Nile-flood / climate stress factor (>1.0 = bad low-Nile/famine years)
    nile_stress = np.clip(rng.normal(1.0, 0.14 if is_arid else 0.06, size=n_runs), 0.78, 1.48)

    # Stacking shocks: friction, breakdowns, khamsin sandstorms + correlated labor dip on bad Nile
    friction_shock = np.clip(rng.normal(1.03, 0.08 * brittleness, size=n_runs), 0.85, 1.45)
    breakdown_shock = np.clip(rng.lognormal(0.04 * brittleness, 0.09 * brittleness, size=n_runs), 0.90, 1.65)
    khamsin_drag = rng.uniform(1.03, 1.09, size=n_runs) if is_arid else rng.uniform(1.00, 1.03, size=n_runs)
    stack_factor = (
        congestion_penalty * friction_shock * breakdown_shock * khamsin_drag * (0.75 + 0.25 * nile_stress)
    )

    # Quarry & barge subsystem draws (correlated with Nile flood, NOT ramp friction!)
    quarry_factor = np.clip(rng.normal(1.02, 0.08, size=n_runs), 0.85, 1.35) * (0.80 + 0.20 * nile_stress)
    barge_sim = base_barge_years * np.clip(nile_stress**1.35, 0.85, 1.75)

    laying_sim = (
        base_stack_years * stack_factor
        if schedule is None
        else schedule.bulk_years(stack_factor, quarry_factor)
    )
    eff_bulk_sim = np.maximum(laying_sim, barge_sim)

    # Multi-year low-Nile drought & rare national famine/redesign crisis
    drought_prob = 0.28 if plan.disputed_assumptions.nile_access == "khufu_branch_seasonal" else 0.08
    drought_events = rng.binomial(n=4, p=drought_prob, size=n_runs)
    drought_years = drought_events * rng.uniform(0.25, 0.55, size=n_runs)

    crisis_prob = 0.18 if is_arid else 0.08
    crisis_hit = (rng.random(size=n_runs) < crisis_prob) | (nile_stress > 1.32)
    crisis_years = np.where(crisis_hit, rng.uniform(1.4, 3.2, size=n_runs), 0.0)

    # Granite monolith shock + discrete beam-drop / hoist-collapse replacement cliff
    granite_shock = np.clip(rng.lognormal(0.08, 0.18, size=n_runs), 0.85, 2.0)
    beam_drop_years = (
        np.where(rng.random(size=n_runs) < 0.08, rng.uniform(1.2, 2.2, size=n_runs), 0.0)
        if site.megaliths
        else np.zeros(n_runs)
    )

    temp_shock = np.clip(rng.normal(1.05, 0.07, size=n_runs), 0.90, 1.30)

    total_years = (
        eff_bulk_sim
        + base_granite_years * granite_shock
        + beam_drop_years
        + primitives.engine.temp_finish_serial_frac.central * base_temp_finish_years * temp_shock
        + base_transition_years
        + base_refill_years * stack_factor / congestion_penalty  # hauling like any other (v4.26)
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
