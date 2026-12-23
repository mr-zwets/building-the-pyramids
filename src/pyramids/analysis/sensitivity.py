"""Finite-difference shadow prices and 3x3 T3 primitive survival box (Phase 4)."""

from __future__ import annotations

from typing import Any, Literal

from pyramids.core.schemas import (
    ConstructionPlan,
    CornerLiteral,
    EdgeType,
    LiftingPhase,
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
    """Fraction of the 3x3 (adverse primitive_corner x bedrock_corner) T3 uncertainty box that stays possible without new conditions."""
    p_corners: tuple[CornerLiteral, ...] = ("optimistic", "central", "pessimistic")
    b_corners: tuple[BedrockCorner, ...] = ("low", "central", "high")
    passed = 0
    total = 0
    base = evaluate_plan(site, primitives, plan, SimulatorConfig(supply_mode=supply_mode))
    for pc in p_corners:
        for bc in b_corners:
            total += 1
            rep = evaluate_plan(
                site,
                primitives,
                plan,
                SimulatorConfig(supply_mode=supply_mode, primitive_corner=pc, bedrock_corner=bc),
            )
            if rep.holds_like(base):
                passed += 1
    return round(passed / max(total, 1), 3)


ENGINE_INTEGER_FIELDS = frozenset({"megalith_haulers_per_file"})


def engine_band_value(bv: Any, u: float, integer: bool = False) -> float:
    """Map u in [0, 1] uniformly onto a field's declared [low, high] band (evidence/engine-constants.yaml).

    For an unclipped +/-25% placeholder band this equals central * U[0.75, 1.25]; for clipped
    placeholders and literature-sourced (T3) bands it samples the declared band itself.
    """
    val = bv.low + min(1.0, max(0.0, u)) * (bv.high - bv.low)
    return float(max(1, int(round(val)))) if integer else float(val)


def compute_engine_constant_pass_rate(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    supply_mode: Literal["infinite_base", "coupled"] = "coupled",
    n_draws: int = 100,
    spread: float = 0.25,
    seed: int = 20261221,
    vary_human_and_rope: bool = False,
) -> float:
    """Joint robustness pass rate: every EngineConstants field drawn independently and uniformly
    from its declared [low, high] band (placeholder +/-25% bands or sourced T3 bands).

    `spread` is kept for call compatibility; the random stream is the same as the earlier
    central * U[1 - spread, 1 + spread] sampler, re-mapped onto the declared band.
    Matches scripts/constant_sensitivity_audit.py --joint.

    Since v4.5 a draw counts if the plan stays possible and gains no new kind of condition.

    ``vary_human_and_rope`` also draws pulling force, sledge friction and rope strength over their bands.
    """
    import random

    if not 0.0 < spread < 1.0:
        raise ValueError("spread must be in (0, 1)")
    rng = random.Random(seed)
    eng = primitives.engine
    field_names = list(type(eng).model_fields.keys())
    int_fields = ENGINE_INTEGER_FIELDS
    cfg = SimulatorConfig(supply_mode=supply_mode, run_micro_des=False, stochastic_runs=0)
    base = evaluate_plan(site, primitives, plan, cfg)
    passed = 0
    for _ in range(n_draws):
        updates = {}
        for fname in field_names:
            bv = getattr(eng, fname)
            mult = rng.uniform(1.0 - spread, 1.0 + spread)
            u = (mult - (1.0 - spread)) / (2.0 * spread)
            val = engine_band_value(bv, u, integer=fname in int_fields)
            updates[fname] = bv.model_copy(update={"central": val})
        p_draw = primitives.model_copy(update={"engine": eng.model_copy(update=updates)})
        if vary_human_and_rope:
            extra = {}
            for fname in ("human_sustained_pull_n", "sledge_mu_k_tafla_sleepers", "rope_tensile_mpa"):
                bv = getattr(primitives, fname)
                extra[fname] = bv.model_copy(update={"central": rng.uniform(bv.low, bv.high)})
            p_draw = p_draw.model_copy(update=extra)
        rep = evaluate_plan(site, p_draw, plan, cfg)
        if rep.holds_like(base):
            passed += 1
    return round(passed / max(n_draws, 1), 3)


def compute_minimum_workforce_cap(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    step: int = 500,
    ceiling: int = 40_000,
) -> tuple[int, float] | None:
    """Lowest ``peak_workforce`` cap (multiple of ``step``) at which the plan passes, with its duration.

    A plan's reported headcount is not a minimum: some crews (apex levers, deck setters) expand to fill the
    workforce available. Returns None if no cap up to ``ceiling`` passes.
    """
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)
    for cap in range(step, ceiling + 1, step):
        da = plan.disputed_assumptions.model_copy(update={"peak_workforce": cap})
        rep = evaluate_plan(site, primitives, plan.model_copy(update={"disputed_assumptions": da}), cfg)
        if rep.possible:
            return cap, rep.estimated_years_total
    return None


def with_lever_top(plan: ConstructionPlan, last_course: int) -> ConstructionPlan:
    """The same plan with its last method stopped at a course and levers finishing the tip.

    Tells a method that cannot work apart from a plan that only runs its machinery too far up.
    """
    last = plan.lifting_phases[-1]
    top = LiftingPhase(
        name="lever_top",
        course_start=last_course + 1,
        course_end=last.course_end,
        edge_type=EdgeType.LEVER_TIER,
        active_faces=["south", "east", "west", "north"],
        lanes_up=1,
        lanes_down=0,
        parallel_tracks_per_face=1,
        lane_width_m=2.0,
        grade_tan_theta=1.0,
        step_staging="what-if: staging assumed, not designed",
    )
    phases = [*plan.lifting_phases[:-1], last.model_copy(update={"course_end": last_course}), top]
    return plan.model_copy(update={"lifting_phases": phases})


def with_step_staging(plan: ConstructionPlan) -> ConstructionPlan:
    """Copy of a plan whose levers have staging for steps too shallow for a block (what-if only)."""
    phases = [
        p.model_copy(update={"step_staging": "what-if: staging assumed, not designed"})
        if p.edge_type == EdgeType.LEVER_TIER
        else p
        for p in plan.lifting_phases
    ]
    return plan.model_copy(update={"lifting_phases": phases})


def with_time_limit(plan: ConstructionPlan, years: float) -> ConstructionPlan:
    """The same plan with another time limit, to look at its other limits apart from its speed."""
    da = plan.disputed_assumptions.model_copy(update={"max_duration_years": years})
    return plan.model_copy(update={"disputed_assumptions": da})


def with_face_seating(plan: ConstructionPlan, cohesion_pa: float = 1.0e5) -> ConstructionPlan:
    """Copy of a plan whose wrap-around ramps are declared as keyed to the face (what-if only).

    No archived plan declares this. It answers "what else would stop the plan if its ramps held?".
    Bare levers on shallow steps still fail; combine with with_step_staging to assume both.
    """
    phases = [
        p.model_copy(
            update={
                "face_interface_cohesion_pa": cohesion_pa,
                "face_interface_mechanism": "what-if: stepped or keyed seating",
            }
        )
        if p.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.ZIGZAG_RAMP)
        else p
        for p in plan.lifting_phases
    ]
    return plan.model_copy(update={"lifting_phases": phases})
