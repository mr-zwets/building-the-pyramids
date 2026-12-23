"""Engine 1 + Engine 2 end-to-end plan evaluator, strict 13-axis worldview compliance & 2x3 concordance."""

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
from pyramids.engine2.subterranean import evaluate_subterranean_works
from pyramids.engine2.supply import evaluate_engine2_supply
from pyramids.micro_des.spot_checker import run_micro_des_audit
from pyramids.micro_des.stochastic import run_stochastic_shocks

# Minimum required tech tier per EdgeType (enforces worldview tech discipline!)
_EDGE_REQUIRED_TIER: dict[EdgeType, str] = {
    EdgeType.STRAIGHT_RAMP: "old_kingdom_attested",
    EdgeType.SPIRAL_RAMP: "old_kingdom_attested",
    EdgeType.ZIGZAG_RAMP: "old_kingdom_attested",
    EdgeType.HATNUB_RAMP: "old_kingdom_attested",
    EdgeType.LEVER_TIER: "old_kingdom_attested",
    EdgeType.INTERNAL_RAMP: "unpreserved_bronze_age_wood_rope",
    EdgeType.INTEGRATED_EDGE_RAMP: "unpreserved_bronze_age_wood_rope",
    EdgeType.COUNTERWEIGHT: "unpreserved_bronze_age_wood_rope",
    EdgeType.FLANK_TRACK: "unpreserved_bronze_age_wood_rope",
    EdgeType.ROLLING_CRADLE: "unpreserved_bronze_age_wood_rope",
    EdgeType.WATER_LOCK: "hydraulic_internal",
}


def _classify_concordance(plan: ConstructionPlan, rope_thickest_find_m: float) -> ConcordanceReport:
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
    if any(p.face_interface_cohesion_pa > 0.0 for p in plan.lifting_phases):
        novel.append("Ramps keyed or seated into the sloping face (no such joint is reported at Giza)")
        traces.append("Look for ledges, sockets or gypsum bedding on casing backs and backing stones")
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

    # v3.1 Round 5 Peer Review: classify SubterraneanPlan concordance honestly (no silent New Kingdom anachronisms!)
    sp = plan.subterranean_plan
    if sp.dewatering_method == "shaduf_staged_lift" and da.epoch_bce > 1600:
        tensions.append(
            "Counterweighted shaduf dewatering is unattested in Old Kingdom Egypt (first appears ~1500 BCE New Kingdom)"
        )
    if sp.ventilation_strategy == "forced_bellows_duct" and da.epoch_bce > 1600:
        tensions.append(
            "Leather bellows ventilation ducts are unattested in Old Kingdom Egypt (Old Kingdom used reed blowpipes)"
        )
    if sp.excavation_method == "fire_setting_spalling":
        tensions.append(
            "Fire-setting in sedimentary limestone calcines CaCO3 -> CaO + CO2 (attested only in hard igneous/quartz rock)"
        )
    if sp.ventilation_strategy == "return_vent_shafts" and sp.extra_vent_shafts > 0:
        if sp.extra_vent_shafts > 2:
            tensions.append(
                f"{sp.extra_vent_shafts} extra unmapped bedrock ventilation shafts lack T1 archaeological traces"
            )
        else:
            novel.append(
                f"Temporary backfilled subterranean return ventilation shaft(s) ({sp.extra_vent_shafts})"
            )

    rope_d = {
        f"phase '{p.name}'": p.rope_diameter_m
        for p in plan.lifting_phases
        if p.edge_type not in (EdgeType.LEVER_TIER, EdgeType.WATER_LOCK)  # no haul ropes
    }
    if plan.megalith_plan.rope_redirection != "none" or plan.megalith_plan.haul_unit == "human_gang":
        rope_d["megalith plan"] = plan.megalith_plan.rope_diameter_m
    rope_d |= {f"'{na.id}'": na.quantitative_params.rope_diameter_m for na in plan.novel_assumptions}
    where, thickest = max(rope_d.items(), key=lambda kv: kv[1], default=("", 0.0))
    if thickest > rope_thickest_find_m:
        novel.append(
            f"Rope {thickest * 1e3:.0f} mm thick ({where}): unattested, thicker than the thickest reported "
            f"Egyptian rope ({rope_thickest_find_m * 1e3:.0f} mm)"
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
    """Enforce ALL 13 disputed-assumption axes + EdgeType tech-tier discipline."""
    if worldview is None or plan.mode == "mode_a_sandbox":
        return "N/A"
    da = plan.disputed_assumptions
    wv = worldview.disputed_assumptions

    # Even Wildcard W6 must obey its own declared duration & workforce ceilings!
    if da.max_duration_years > wv.max_duration_years + 1e-6:
        return "WORLDVIEW_FAIL"
    if da.peak_workforce > wv.peak_workforce:
        return "WORLDVIEW_FAIL"

    if worldview.allow_novel_assumptions:
        return "PASS"

    # Strict Mode B worldviews: enforce every axis!
    if plan.novel_assumptions:
        return "WORLDVIEW_FAIL"
    if abs(da.epoch_bce - wv.epoch_bce) > 600:
        return "WORLDVIEW_FAIL"
    if da.climate_regime != wv.climate_regime:
        return "WORLDVIEW_FAIL"
    if da.nile_access != wv.nile_access:
        return "WORLDVIEW_FAIL"
    if da.stone_form != wv.stone_form:
        return "WORLDVIEW_FAIL"
    if da.working_days_per_year > wv.working_days_per_year:
        return "WORLDVIEW_FAIL"
    if da.effective_shift_hours > wv.effective_shift_hours + 1e-6:
        return "WORLDVIEW_FAIL"
    if da.shifts_per_day > wv.shifts_per_day:
        return "WORLDVIEW_FAIL"
    if da.quarry_active_benches > wv.quarry_active_benches:
        return "WORLDVIEW_FAIL"
    if da.draft_animals.donkeys > wv.draft_animals.donkeys:
        return "WORLDVIEW_FAIL"
    if da.draft_animals.oxen > wv.draft_animals.oxen:
        return "WORLDVIEW_FAIL"
    if da.draft_animals.elephants > wv.draft_animals.elephants:
        return "WORLDVIEW_FAIL"

    allowed = set(wv.allowed_tech_tiers)
    plan_tiers = set(da.allowed_tech_tiers)
    if not plan_tiers.issubset(allowed):
        return "WORLDVIEW_FAIL"

    # Enforce EdgeType and rotating_sheave compliance against BOTH worldview & declared plan tech tiers
    for p in plan.lifting_phases:
        req_tier = _EDGE_REQUIRED_TIER.get(p.edge_type)
        if req_tier and (req_tier not in allowed or req_tier not in plan_tiers):
            return "WORLDVIEW_FAIL"
        if p.rope_redirection == "rotating_sheave" and (
            "unpreserved_bronze_age_wood_rope" not in allowed
            or "unpreserved_bronze_age_wood_rope" not in plan_tiers
        ):
            return "WORLDVIEW_FAIL"
    for meg_mech in (plan.megalith_plan.delivery_mechanism, plan.megalith_plan.final_lift_mechanism):
        req_m_tier = _EDGE_REQUIRED_TIER.get(meg_mech)
        if req_m_tier and (req_m_tier not in allowed or req_m_tier not in plan_tiers):
            return "WORLDVIEW_FAIL"
    if plan.megalith_plan.rope_redirection == "rotating_sheave" and (
        "unpreserved_bronze_age_wood_rope" not in allowed
        or "unpreserved_bronze_age_wood_rope" not in plan_tiers
    ):
        return "WORLDVIEW_FAIL"

    # v3.1 Round 5 Peer Review: enforce Old Kingdom discipline on SubterraneanPlan under strict worldviews!
    sp = plan.subterranean_plan
    strict_old_kingdom = (
        "unpreserved_bronze_age_wood_rope" not in allowed and "hardened_alloy_mechanical" not in allowed
    )
    if strict_old_kingdom:
        if sp.dewatering_method == "shaduf_staged_lift":
            return "WORLDVIEW_FAIL"
        if sp.ventilation_strategy in ("forced_bellows_duct", "return_vent_shafts"):
            return "WORLDVIEW_FAIL"
        if sp.extra_vent_shafts > 0 or sp.excavation_method == "fire_setting_spalling":
            return "WORLDVIEW_FAIL"

    return "PASS"


def evaluate_plan(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    config: SimulatorConfig | None = None,
    worldview: WorldviewPreset | None = None,
) -> FeasibilityReport:
    """Deterministically evaluate a ConstructionPlan through Engine 1 & Engine 2 (Simulator v2)."""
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

    rho_fill = primitives.ramp_fill_density_kg_m3.pick(cfg.primitive_corner)
    check_mass_conservation(
        sourced_kg=m.total_temp_fill_m3 * rho_fill,
        placed_kg=0.0,
        waste_kg=0.0,
        recycled_kg=m.recycled_temp_fill_m3 * rho_fill,
        disposed_kg=m.disposed_temp_fill_m3 * rho_fill,
    )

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

    gates_out = dict(m.gates)
    engine2_rep = None
    effective_bulk_years = m.bulk_stacking_years
    effective_total_years = m.total_years
    quarry_years_for_stoch = 0.0
    barge_years_for_stoch = 0.0

    # Evaluate Engine 2 (first pass) & optional Gate G8 (then couple G8 consumables/crew into G7 in v3.0!)
    sub_audit = None
    if cfg.supply_mode == "coupled":
        engine2_rep, gate_g7 = evaluate_engine2_supply(
            site,
            primitives,
            plan,
            engine1_bulk_years=m.bulk_stacking_years,
            engine1_granite_years=m.granite_campaign_years,
            engine1_temp_finish_years=m.temp_works_and_finishing_years,
            engine1_transition_years=m.transition_years,
            engine1_total_temp_fill_m3=m.total_temp_fill_m3,
            engine1_ramp_masonry_volume_m3=m.ramp_masonry_volume_m3,
            engine1_ramp_rubble_volume_m3=m.ramp_rubble_volume_m3,
            engine1_reused_ramp_stone_m3=m.reused_ramp_stone_m3,
            engine1_ramp_surface_area_m2=m.ramp_surface_area_m2,
            engine1_rope_work_km_blocks=m.rope_work_km_blocks,
            engine1_peak_stack_workers=m.peak_total_stacking_workers,
            engine1_earthwork_crew=m.earthwork_crew,
            corner=cfg.primitive_corner,
            bedrock_corner=cfg.bedrock_corner,
        )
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
            + m.transition_years
        )
        if cfg.include_subterranean_works:
            sub_res = evaluate_subterranean_works(
                site,
                primitives,
                plan,
                above_ground_bulk_years=effective_bulk_years,
                above_ground_total_years=effective_total_years,
                corner=cfg.primitive_corner,
                bedrock_corner=cfg.bedrock_corner,
                volume_scale=cfg.subterranean_volume_scale,
                depth_override_m=cfg.subterranean_depth_override_m,
                check_total_schedule_in_g8=False,  # Pass-2 G7 enforces unified total coupled schedule!
            )
            if sub_res is not None:
                sub_audit, gate_g8 = sub_res
                gates_out["G8"] = gate_g8
                # Two-way v3.1 coupling: Pass-2 G7 receives subterranean copper, fuel, crew, timber, reused stone & delay!
                engine2_rep, gate_g7 = evaluate_engine2_supply(
                    site,
                    primitives,
                    plan,
                    engine1_bulk_years=m.bulk_stacking_years,
                    engine1_granite_years=m.granite_campaign_years,
                    engine1_temp_finish_years=m.temp_works_and_finishing_years,
                    engine1_transition_years=m.transition_years,
                    engine1_total_temp_fill_m3=m.total_temp_fill_m3,
                    engine1_ramp_masonry_volume_m3=m.ramp_masonry_volume_m3,
                    engine1_ramp_rubble_volume_m3=m.ramp_rubble_volume_m3,
                    engine1_reused_ramp_stone_m3=m.reused_ramp_stone_m3,
                    engine1_ramp_surface_area_m2=m.ramp_surface_area_m2,
                    engine1_rope_work_km_blocks=m.rope_work_km_blocks,
                    engine1_peak_stack_workers=m.peak_total_stacking_workers,
                    engine1_earthwork_crew=m.earthwork_crew,
                    corner=cfg.primitive_corner,
                    bedrock_corner=cfg.bedrock_corner,
                    extra_copper_tonnes=sub_audit.subterranean_copper_tonnes,
                    extra_biomass_fuel_kt=(
                        sub_audit.subterranean_lamp_oil_wood_eq_kt + sub_audit.subterranean_fire_fuel_kt
                    ),
                    extra_direct_workers=sub_audit.peak_underground_workers,
                    reused_leveling_stone_m3=sub_audit.reused_leveling_spoil_m3,
                    extra_schedule_delay_years=sub_audit.critical_path_delay_years,
                    extra_timber_m3=sub_audit.subterranean_timber_m3,
                )
        gates_out["G7"] = gate_g7
        quarry_years_for_stoch = engine2_rep.quarry_constrained_years
        barge_years_for_stoch = engine2_rep.tura_barge_years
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
            + m.transition_years
            + (sub_audit.critical_path_delay_years if sub_audit else 0.0)
        )
    elif cfg.include_subterranean_works:
        sub_res = evaluate_subterranean_works(
            site,
            primitives,
            plan,
            above_ground_bulk_years=effective_bulk_years,
            above_ground_total_years=effective_total_years,
            corner=cfg.primitive_corner,
            bedrock_corner=cfg.bedrock_corner,
            volume_scale=cfg.subterranean_volume_scale,
            depth_override_m=cfg.subterranean_depth_override_m,
        )
        if sub_res is not None:
            sub_audit, gate_g8 = sub_res
            gates_out["G8"] = gate_g8
            effective_total_years += sub_audit.critical_path_delay_years

    # Re-rank bottleneck summary across ALL gates G1-G7 (never hides MARGINAL G7!)
    ranked_all = sorted(
        gates_out.values(),
        key=lambda r: (0 if r.status == GateStatus.HARD_FAIL else 1, r.min_margin),
    )
    bottlenecks_out = [
        f"{r.gate_id} ({r.status.value}, margin={r.min_margin:+.2f} at z={r.worst_elevation_m:.0f} m): "
        + (r.violations or r.conditions or [r.name])[0]
        for r in ranked_all[:4]
    ]

    granite_stall_yr = engine2_rep.granite_stall_years if engine2_rep else 0.0
    sub_delay_yr = sub_audit.critical_path_delay_years if sub_audit else 0.0
    stoch_summary = (
        run_stochastic_shocks(
            site,
            primitives,
            plan,
            base_stack_years=m.bulk_stacking_years,
            base_quarry_years=quarry_years_for_stoch,
            base_barge_years=barge_years_for_stoch,
            base_granite_years=m.granite_campaign_years + granite_stall_yr,
            base_temp_finish_years=m.temp_works_and_finishing_years,
            base_transition_years=m.transition_years + sub_delay_yr,
            congestion_penalty=congestion_pen,
            n_runs=cfg.stochastic_runs,
            seed=cfg.seed,
        )
        if cfg.stochastic_runs > 0
        else None
    )

    any_hard_fail = any(g.status == GateStatus.HARD_FAIL for g in gates_out.values())
    if micro_audit and micro_audit.deadlocks_detected > 0:
        any_hard_fail = True
    # v4.5: a broken limit without a decisive basis makes the plan depend on it, it does not fail the plan
    any_condition = any(g.conditions for g in gates_out.values())
    physics_verdict: Literal["PASS", "CONDITIONAL", "HARD_FAIL"] = (
        "HARD_FAIL" if any_hard_fail else "CONDITIONAL" if any_condition else "PASS"
    )

    # v4.0 commit B: Split HARD_FAIL into PHYSICALLY_BLOCKED (categorical physics/geometry/mechanics
    # failure in G1-G5, Micro-DES deadlocks, or physical G8 checks) vs BUDGET_EXCEEDED (physically
    # feasible, exceeding only time/resource caps in G6, G7, or G8 schedule limit).
    if not any_hard_fail:
        detailed_verdict: Literal["PASS", "CONDITIONAL", "BUDGET_EXCEEDED", "PHYSICALLY_BLOCKED"] = (
            "CONDITIONAL" if any_condition else "PASS"
        )
    else:
        physical_gates_failed = any(
            gates_out[gid].status == GateStatus.HARD_FAIL
            for gid in ("G1", "G2", "G3", "G4", "G5")
            if gid in gates_out
        )
        des_deadlock = bool(micro_audit and micro_audit.deadlocks_detected > 0)
        g8_physical_fail = False
        if "G8" in gates_out and gates_out["G8"].status == GateStatus.HARD_FAIL:
            g8_physical_fail = any(
                "yr limit" not in v.lower() and "duration" not in v.lower()
                for v in gates_out["G8"].violations
            )
        detailed_verdict = (
            "PHYSICALLY_BLOCKED"
            if (physical_gates_failed or des_deadlock or g8_physical_fail)
            else "BUDGET_EXCEEDED"
        )
    wv_verdict = _check_worldview_compliance(plan, worldview)

    return FeasibilityReport(
        plan_id=plan.plan_id,
        site_id=site.site_id,
        supply_mode=cfg.supply_mode,
        input_hash=stable_input_hash(site.site_id, plan, cfg),
        overall_physics_verdict=physics_verdict,
        detailed_verdict=detailed_verdict,
        overall_worldview_verdict=wv_verdict,
        gates=gates_out,
        estimated_years_total=round(effective_total_years, 2),
        estimated_years_bulk_stacking=round(effective_bulk_years, 2),
        estimated_years_granite_campaign=round(m.granite_campaign_years, 2),
        estimated_years_temp_works_and_finishing=round(m.temp_works_and_finishing_years, 2),
        peak_deck_workers=m.peak_deck_workers,
        peak_total_stacking_workers=m.peak_total_stacking_workers,
        total_temp_fill_m3=round(m.total_temp_fill_m3, 1),
        embodied_mechanical_energy_tj=round(
            m.embodied_mechanical_energy_tj
            + (
                (sub_audit.muck_lift_energy_mj + sub_audit.dewatering_lift_energy_mj) / 1e6
                if sub_audit is not None
                else 0.0
            ),
            2,
        ),
        gravity_floor_monument_tj=round(grav.e_monument_above_base_tj, 2),
        bottleneck_summary=bottlenecks_out,
        concordance=_classify_concordance(plan, primitives.rope_thickest_find_m.central),
        micro_des_audit=micro_audit,
        stochastic_summary=stoch_summary,
        engine2_report=engine2_rep,
        subterranean_audit=sub_audit,
    )
