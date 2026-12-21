"""Engine 1 end-to-end plan evaluator and 2x3 concordance classifier."""

from __future__ import annotations

from typing import Literal

from pyramids.bounds.closed_form import compute_gravity_floor
from pyramids.core.invariants import check_mass_conservation, check_precedence
from pyramids.core.loaders import stable_input_hash
from pyramids.core.schemas import (
    ConcordanceCategory,
    ConcordanceReport,
    ConstructionPlan,
    EdgeType,
    FeasibilityReport,
    GateStatus,
    PrimitiveSet,
    SimulatorConfig,
    SiteDossier,
    WorldviewPreset,
)
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine2.supply import evaluate_engine2_supply
from pyramids.micro_des.spot_checker import run_micro_des_audit
from pyramids.micro_des.stochastic import run_stochastic_shocks


def _classify_concordance(plan: ConstructionPlan) -> ConcordanceReport:
    """Place plan into the 2x3 concordance axis (completely separate from physics!)."""
    attested: list[str] = []
    novel: list[str] = []
    tensions: list[str] = []
    traces: list[str] = []

    da = plan.disputed_assumptions
    edge_types = {p.edge_type for p in plan.lifting_phases} | {
        plan.megalith_plan.delivery_mechanism,
        plan.megalith_plan.final_lift_mechanism,
    }

    if EdgeType.STRAIGHT_RAMP in edge_types or EdgeType.SPIRAL_RAMP in edge_types:
        attested.append(
            "External earthen/tafla ramp methods match Old Kingdom ramp archaeology (Lisht/Meidum/Giza)"
        )
    if EdgeType.HATNUB_RAMP in edge_types:
        attested.append(
            "Steep ramp + bollard haulage directly attested at Khufu-dated Hatnub quarry (Gourdon/Enmarch 2018)"
        )
    if EdgeType.INTERNAL_RAMP in edge_types:
        novel.append(
            "Internal spiral ramp tunnel (unconfirmed in ScanPyramids muography; fits 1986 EDF spiral & NE notch)"
        )
        traces.append("High-resolution muon tomography around perimeter corners & NE notch")
    if EdgeType.INTEGRATED_EDGE_RAMP in edge_types:
        novel.append(
            "Integrated 4-channel helical edge-ramp (Rosell Roig 2025/2026; unattested in texts, structurally compatible)"
        )
        traces.append("Check perimeter backing courses for backfilled helical channel seams")
    if EdgeType.COUNTERWEIGHT in edge_types:
        novel.append(
            "Internal/external counterweight trolley (fits Grand Gallery slots & Big Void; unattested in 4th-Dynasty texts)"
        )
        traces.append("Inspect Grand Gallery wear marks & Big Void inclination/flooring")
    if EdgeType.FLANK_TRACK in edge_types:
        novel.append(
            "52-degree external flank wooden rails + fixed turning blocks (unattested in Old Kingdom reliefs)"
        )
    if EdgeType.ROLLING_CRADLE in edge_types:
        novel.append("Wooden rolling cradles (rocker models attested only in New Kingdom, ~1,000 yr later)")
    if EdgeType.WATER_LOCK in edge_types:
        tensions.append(
            "Water-filled masonry locks lack hydraulic bitumen/cement linings or calcified waterlines at Giza (T1/T2)"
        )
    if da.draft_animals.elephants > 0 and da.epoch_bce < 4000:
        tensions.append(
            "Elephants absent from 4th-Dynasty Giza faunal assemblages (Heit el-Ghurab shows cattle/sheep/goat)"
        )
    elif da.draft_animals.elephants > 0:
        novel.append(
            "Atlas/North African elephants plausible in wetter early/mid-Holocene ecology (unattested at Giza)"
        )
    if da.epoch_bce > 3500:
        tensions.append(
            "Older-epoch build (>3500 BCE) requires reconciling ~2850-2550 BCE mortar C-14 dates & Khufu Year-27 Merer papyri"
        )
    if da.stone_form != "solid_quarried":
        tensions.append(
            "Cast limestone hypothesis sits in tension with horizontally bedded nummulite petrography & Giza quarry cuts"
        )
    if (
        "hardened_alloy_mechanical" in da.allowed_tech_tiers
        or "novel_stone_manipulation" in da.allowed_tech_tiers
    ):
        tensions.append(
            "Mechanized/hardened-alloy tooling sits in tension with Giza's Bronze-Age copper-slag & dolerite workshop assemblage"
        )

    for na in plan.novel_assumptions:
        novel.append(f"NovelAssumption '{na.id}': {na.summary}")
        traces.extend(na.predicted_traces)

    if tensions:
        cat = ConcordanceCategory.TENSIONED
    elif novel:
        cat = ConcordanceCategory.NOVEL_COMPATIBLE
    else:
        cat = ConcordanceCategory.ATTESTED

    return ConcordanceReport(
        category=cat,
        attested_matches=attested,
        novel_unattested=novel,
        t1_t2_tensions=tensions,
        predicted_testable_traces=traces,
    )


def _check_worldview_compliance(
    plan: ConstructionPlan, worldview: WorldviewPreset | None
) -> Literal["PASS", "WORLDVIEW_FAIL", "N/A"]:
    if worldview is None or plan.mode == "mode_a_sandbox":
        return "N/A"
    if worldview.allow_novel_assumptions:
        return "PASS"
    if plan.novel_assumptions:
        return "WORLDVIEW_FAIL"
    da = plan.disputed_assumptions
    wv = worldview.disputed_assumptions
    if da.max_duration_years > wv.max_duration_years + 1e-6:
        return "WORLDVIEW_FAIL"
    if da.peak_workforce > wv.peak_workforce:
        return "WORLDVIEW_FAIL"
    if not set(da.allowed_tech_tiers).issubset(set(wv.allowed_tech_tiers)):
        return "WORLDVIEW_FAIL"
    return "PASS"


def evaluate_plan(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    config: SimulatorConfig | None = None,
    worldview: WorldviewPreset | None = None,
) -> FeasibilityReport:
    """Deterministically evaluate a ConstructionPlan through Engine 1 (Gates G1-G6)."""
    cfg = config or SimulatorConfig()
    check_precedence(site, plan)

    grav = compute_gravity_floor(
        site,
        primitives,
        bedrock_corner=cfg.bedrock_corner,
        primitive_corner=cfg.primitive_corner,
    )
    m = evaluate_engine1_gates(
        site,
        primitives,
        plan,
        corner=cfg.primitive_corner,
        bedrock_corner=cfg.bedrock_corner,
    )

    # Runtime mass-conservation invariant on temporary fill
    rho_fill = primitives.ramp_fill_density_kg_m3.pick(cfg.primitive_corner)
    check_mass_conservation(
        sourced_kg=m.total_temp_fill_m3 * rho_fill,
        placed_kg=0.0,
        waste_kg=0.0,
        recycled_kg=m.recycled_temp_fill_m3 * rho_fill,
        disposed_kg=m.disposed_temp_fill_m3 * rho_fill,
    )

    # Optional Phase 2: 2D SimPy + shapely Micro-DES bottleneck spot-checker
    micro_audit = (
        run_micro_des_audit(
            site,
            primitives,
            plan,
            courses=cfg.micro_des_courses,
            seed=cfg.seed,
        )
        if cfg.run_micro_des
        else None
    )
    congestion_pen = micro_audit.congestion_penalty_applied if micro_audit else 1.0

    # Optional Phase 3: Engine 2 coupled upstream supply, consumables, labor regime & fauna
    gates_out = dict(m.gates)
    engine2_rep = None
    effective_bulk_years = m.bulk_stacking_years
    effective_total_years = m.total_years
    bottlenecks_out = list(m.bottleneck_summary)

    if cfg.supply_mode == "coupled":
        engine2_rep, gate_g7 = evaluate_engine2_supply(
            site,
            primitives,
            plan,
            engine1_bulk_years=m.bulk_stacking_years,
            engine1_granite_years=m.granite_campaign_years,
            engine1_temp_finish_years=m.temp_works_and_finishing_years,
            engine1_total_temp_fill_m3=m.total_temp_fill_m3,
            engine1_peak_stack_workers=m.peak_total_stacking_workers,
            corner=cfg.primitive_corner,
            bedrock_corner=cfg.bedrock_corner,
        )
        gates_out["G7"] = gate_g7
        # Coupled schedule cannot outrun quarry extraction, Tura seasonal barges, or Aswan granite prep!
        effective_bulk_years = max(
            m.bulk_stacking_years,
            engine2_rep.quarry_constrained_years,
            engine2_rep.tura_barge_years,
        )
        effective_total_years = (
            effective_bulk_years
            + m.granite_campaign_years
            + engine2_rep.granite_stall_years
            + 0.65 * m.temp_works_and_finishing_years
        )
        if gate_g7.status == GateStatus.HARD_FAIL and gate_g7.violations:
            bottlenecks_out.insert(0, f"G7 (HARD_FAIL): {gate_g7.violations[0]}")

    # Optional Phase 2: Seeded Monte Carlo operational shock engine (P50/P90/P99)
    granite_stall_yr = engine2_rep.granite_stall_years if engine2_rep else 0.0
    stoch_summary = (
        run_stochastic_shocks(
            site,
            primitives,
            plan,
            base_bulk_years=effective_bulk_years,
            base_granite_years=m.granite_campaign_years + granite_stall_yr,
            base_temp_finish_years=m.temp_works_and_finishing_years,
            congestion_penalty=congestion_pen,
            n_runs=cfg.stochastic_runs,
            seed=cfg.seed,
        )
        if cfg.stochastic_runs > 0
        else None
    )

    # Tier-1 Universal Physics Verdict (G1-G7 hard fails + Micro-DES 2D deadlocks)
    any_hard_fail = any(g.status == GateStatus.HARD_FAIL for g in gates_out.values())
    if micro_audit and micro_audit.deadlocks_detected > 0:
        any_hard_fail = True
    physics_verdict: Literal["PASS", "HARD_FAIL"] = "HARD_FAIL" if any_hard_fail else "PASS"
    wv_verdict = _check_worldview_compliance(plan, worldview)

    return FeasibilityReport(
        plan_id=plan.plan_id,
        site_id=site.site_id,
        supply_mode=cfg.supply_mode,
        input_hash=stable_input_hash(site.site_id, plan, cfg),
        overall_physics_verdict=physics_verdict,
        overall_worldview_verdict=wv_verdict,
        gates=gates_out,
        estimated_years_total=round(effective_total_years, 2),
        estimated_years_bulk_stacking=round(effective_bulk_years, 2),
        estimated_years_granite_campaign=round(m.granite_campaign_years, 2),
        estimated_years_temp_works_and_finishing=round(m.temp_works_and_finishing_years, 2),
        peak_deck_workers=m.peak_deck_workers,
        peak_total_stacking_workers=m.peak_total_stacking_workers,
        total_temp_fill_m3=round(m.total_temp_fill_m3, 1),
        embodied_mechanical_energy_tj=round(m.embodied_mechanical_energy_tj, 2),
        gravity_floor_monument_tj=round(grav.e_monument_above_base_tj, 2),
        bottleneck_summary=bottlenecks_out[:4],
        concordance=_classify_concordance(plan),
        micro_des_audit=micro_audit,
        stochastic_summary=stoch_summary,
        engine2_report=engine2_rep,
    )
