"""Engine 1 six fail-fast physics gates (G1-G6) and TransportEdge mechanics (Simulator v2).

Every lifting archetype (ramps, internal/edge ramps, Hatnub steep ramps,
counterweights, flank tracks, water locks, levers, rolling cradles, hybrids,
and agent-defined NovelEdge mechanisms) passes through the exact same equations.

Simulator v2 upgrades (from 3-agent adversarial red-team audit):
- Real Rankine gravity-wall sliding, overturning & fractured-rock toe-bearing equilibrium (G3)
- Plant-fiber rope derating (splice/bend/wear/uneven load-sharing) + rope self-weight (G4)
- Perpendicular-to-grain acacia/cedar roller Hertzian contact, sheave axle charring & masonry
  anchor pullout checks (G4)
- Multi-face & parallel_tracks_per_face closure across G1/G2/G6 + zigzag hairpin geometry (G2)
- All 12 NovelAssumptionParams enforced: payload limit, breakaway mu_s, kinematic cycle floor,
  physics-bounded efficiency, timber section, and human ballast-reset stair physics (G4/G5/G6)
- Cross-site readiness: guards empty site.megaliths, scales casing dressing & megalith duration,
  fixes LEVER_TIER G5 bug, unbundles transition_years, and counts true 2-shift stacking headcount.

Each gate lives in its own module (``g1_mass`` ... ``g6_throughput``); this module runs them in order
and assembles the report metrics.
"""

from __future__ import annotations

from dataclasses import dataclass, replace

from pyramids.core.schemas import ConstructionPlan, GateResult, GateStatus, PrimitiveSet, SiteDossier
from pyramids.engine1.g1_mass import evaluate_g1
from pyramids.engine1.g2_geometry import evaluate_g2, granite_delivery
from pyramids.engine1.g3_geotech import evaluate_g3
from pyramids.engine1.g4_rigging import G4Result, evaluate_g4
from pyramids.engine1.g5_traction import G5Result, evaluate_g5
from pyramids.engine1.g6_throughput import evaluate_g6
from pyramids.engine1.gate_common import Corner, GateContext, build_gate_context
from pyramids.engine2.schedule import CourseWork

DELIVERY_PREFIX = "On the way to the handover point: "


@dataclass(frozen=True)
class Engine1Metrics:
    gates: dict[str, GateResult]
    total_temp_fill_m3: float
    recycled_temp_fill_m3: float
    disposed_temp_fill_m3: float
    ramp_masonry_volume_m3: float
    ramp_rubble_volume_m3: float
    reused_ramp_stone_m3: float
    reuse_credits: tuple[tuple[int, float], ...]
    ramp_surface_area_m2: float
    rope_work_km_blocks: float
    embodied_mechanical_energy_tj: float
    bulk_stacking_years: float
    granite_campaign_years: float
    temp_works_and_finishing_years: float
    transition_years: float
    channel_refill_years: float
    total_years: float
    peak_deck_workers: int
    peak_total_stacking_workers: int
    peak_ballast_reset_workers: int
    earthwork_crew: int
    bottleneck_summary: list[str]
    course_work: tuple[CourseWork, ...]
    pause_years: tuple[float, ...]
    serial_ramp_build_years: float
    ramp_growth_m3: list[float]
    quarry_haul_m: float
    granite_crew: int
    raising_crew: int
    granite_ballast_people: int


def _check_granite_delivery(ctx: GateContext, g4: G4Result, g5: G5Result) -> tuple[G4Result, G5Result]:
    """Add the rope and pulling checks for the granite's trip to a counterweight or machine (v4.20)."""
    delivery = granite_delivery(ctx.plan, ctx.site)
    if delivery is None:
        return g4, g5
    mechanism, grade, road_m = delivery
    mp = ctx.mp.model_copy(
        update={
            "final_lift_mechanism": mechanism,
            "grade_tan_theta": grade,
            "corridor_width_m": road_m,
            "novel_assumption_ref": None,
            "rope_redirection": "none",  # people pull directly; the pulley belongs to the machine
        }
    )
    trip = replace(ctx, mp=mp, plan=ctx.plan.model_copy(update={"megalith_plan": mp}))
    trip_g4 = evaluate_g4(trip)
    trip_g5 = evaluate_g5(trip, trip_g4)

    def merged(gate: GateResult, of_trip: GateResult) -> GateResult:
        def new(messages: list[str]) -> list[str]:
            return [f"{DELIVERY_PREFIX}{m}" for m in messages if m.startswith("Megalith '")]

        blocked, open_points = new(of_trip.violations), new(of_trip.conditions)
        if not blocked and not open_points:
            return gate
        status = gate.status if gate.status == GateStatus.HARD_FAIL else GateStatus.MARGINAL
        return gate.model_copy(
            update={
                "status": GateStatus.HARD_FAIL if blocked else status,
                "violations": [*gate.violations, *blocked],
                "conditions": [*gate.conditions, *open_points],
                "min_margin": min(gate.min_margin, of_trip.min_margin),
            }
        )

    return (
        replace(g4, gate_g4=merged(g4.gate_g4, trip_g4.gate_g4)),
        replace(
            g5,
            gate_g5=merged(g5.gate_g5, trip_g5.gate_g5),
            peak_meg_crew_workers=max(g5.peak_meg_crew_workers, trip_g5.peak_meg_crew_workers),
        ),
    )


def evaluate_engine1_gates(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    corner: Corner = "central",
    bedrock_corner: Corner = "central",
) -> Engine1Metrics:
    """Run Gates G1-G6 across all courses and any site megaliths (Simulator v2)."""
    ctx = build_gate_context(site, primitives, plan, corner, bedrock_corner)
    g1 = evaluate_g1(ctx)
    g2 = evaluate_g2(ctx, g1)
    g3 = evaluate_g3(ctx, g1)
    g4 = evaluate_g4(ctx)
    g5 = evaluate_g5(ctx, g4)
    g4, g5 = _check_granite_delivery(ctx, g4, g5)
    g6 = evaluate_g6(ctx, g1, g4, g5)

    gates = {
        "G1": g1.gate_g1,
        "G2": g2.gate_g2,
        "G3": g3.gate_g3,
        "G4": g4.gate_g4,
        "G5": g5.gate_g5,
        "G6": g6.gate_g6,
    }
    ranked = sorted(
        gates.values(), key=lambda r: (0 if r.status == GateStatus.HARD_FAIL else 1, r.min_margin)
    )
    bottlenecks = [
        f"{r.gate_id} ({r.status.value}, margin={r.min_margin:+.2f} at z={r.worst_elevation_m:.0f} m): "
        + (r.violations[0] if r.violations else r.name)
        for r in ranked[:3]
    ]

    return Engine1Metrics(
        gates=gates,
        total_temp_fill_m3=g1.total_temp_vol,
        recycled_temp_fill_m3=g1.recycled_vol,
        disposed_temp_fill_m3=g1.disposed_vol,
        ramp_masonry_volume_m3=g1.ramp_masonry_vol,
        ramp_rubble_volume_m3=g1.ramp_rubble_vol,
        reused_ramp_stone_m3=g1.reused_ramp_stone,
        reuse_credits=g1.reuse_credits,
        ramp_surface_area_m2=g1.ramp_surface_area_m2,
        rope_work_km_blocks=g6.rope_work_km_blocks,
        embodied_mechanical_energy_tj=g6.total_mech_energy_j / 1e12,
        bulk_stacking_years=g6.bulk_years,
        granite_campaign_years=g6.granite_years,
        temp_works_and_finishing_years=g6.temp_fin_years,
        transition_years=g6.transition_years,
        channel_refill_years=g6.channel_refill_years,
        total_years=g6.total_years,
        peak_deck_workers=g5.peak_deck_workers,
        peak_total_stacking_workers=max(
            g6.peak_stack_workers + int(0.60 * g6.peak_ballast_reset_workers) + g5.meg_ballast_reset_workers,
            g5.peak_meg_crew_workers,
        ),
        peak_ballast_reset_workers=g6.peak_ballast_reset_workers + g5.meg_ballast_reset_workers,
        earthwork_crew=g6.earthwork_crew,
        bottleneck_summary=bottlenecks,
        course_work=g6.course_work,
        quarry_haul_m=g6.quarry_haul_m,
        pause_years=g6.pause_years,
        serial_ramp_build_years=g6.serial_ramp_build_years,
        ramp_growth_m3=g1.ramp_growth_m3,
        granite_crew=g5.peak_meg_crew_workers,
        raising_crew=g5.raising_crew,
        granite_ballast_people=g5.meg_ballast_reset_workers,
    )
