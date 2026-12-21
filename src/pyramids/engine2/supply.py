"""Engine 2 coupled upstream supply network, consumables, labor regimes & 365-day fauna.

Tests:
1. Giza Main Quarry linear working-face cap (Dubray & Choi 2026 quarry-bound claim)
2. Seasonal Nile Akhet barge throughput (calibrated to Tallet 2017 Diary of Merer)
3. Hidden consumables iceberg: ~400-500 kt gypsum-mortar kiln fuel + Stocks (2003) copper wear
4. Human labor_regime (permanent_professionals | rotating_corvee_plus_pros | coerced_slaves)
   + shifts_per_day + caloric/water/support/guard headcount closure
5. 365-day draft-animal forage & water upkeep (donkeys, oxen, Atlas elephants)
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from pyramids.core.invariants import check_mass_conservation, check_non_negative
from pyramids.core.schemas import (
    ConstructionPlan,
    Engine2Report,
    GateResult,
    GateStatus,
    PrimitiveSet,
    SiteDossier,
)

Corner = Literal["low", "central", "high"]


@dataclass(frozen=True)
class LaborRegimeProfile:
    power_multiplier: float
    breakage_rework_rate: float
    availability_multiplier: float
    guard_overseer_fraction: float
    year_round_camp_fraction: float


def labor_regime_factors(regime: str) -> LaborRegimeProfile:
    """Translate social/organizational labor model into explicit physical parameters."""
    if regime == "permanent_professionals":
        return LaborRegimeProfile(
            power_multiplier=1.08,
            breakage_rework_rate=0.025,
            availability_multiplier=1.02,
            guard_overseer_fraction=0.06,
            year_round_camp_fraction=1.00,
        )
    if regime == "coerced_slaves":
        return LaborRegimeProfile(
            power_multiplier=0.68,
            breakage_rework_rate=0.12,
            availability_multiplier=0.84,
            guard_overseer_fraction=0.22,
            year_round_camp_fraction=1.00,
        )
    # Default: rotating_corvee_plus_pros (permanent skilled artisans + seasonal Akhet phyles)
    return LaborRegimeProfile(
        power_multiplier=1.00,
        breakage_rework_rate=0.045,
        availability_multiplier=0.98,
        guard_overseer_fraction=0.08,
        year_round_camp_fraction=0.50,
    )


def evaluate_engine2_supply(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    engine1_bulk_years: float,
    engine1_granite_years: float,
    engine1_temp_finish_years: float,
    engine1_total_temp_fill_m3: float,
    engine1_peak_stack_workers: int,
    corner: Corner = "central",
    bedrock_corner: Corner = "central",
) -> tuple[Engine2Report, GateResult]:
    """Evaluate coupled upstream quarry, barge, consumables, labor, and fauna closure (Gate G7)."""
    da = plan.disputed_assumptions
    profile = labor_regime_factors(da.labor_regime)
    work_days_yr = da.working_days_per_year
    shifts = da.shifts_per_day

    # 1. Net core, casing, and granite volumes/masses (with rework/breakage loss)
    f_void = site.internal_void_and_porosity_fraction.pick(bedrock_corner)
    rho_core = site.core_density_kg_m3.pick(corner)
    rho_casing = site.casing_density_kg_m3.pick(corner)

    v_gross = site.gross_volume_m3
    v_masonry = site.net_masonry_volume_m3(bedrock_corner, bedrock_corner)
    v_casing = sum(c.casing_volume_m3 for c in site.courses)
    v_core = max(0.0, v_masonry - v_casing)
    # Account for quarry extraction kerf waste (~12%) + breakage/rejection rework
    rework_mult = 1.0 + profile.breakage_rework_rate
    v_core_to_extract = v_core * rework_mult
    v_casing_to_extract = v_casing * rework_mult
    core_waste_m3 = v_core_to_extract * 0.12
    casing_waste_m3 = v_casing_to_extract * 0.12

    # Mass conservation check on core + casing stone extraction
    check_mass_conservation(
        sourced_kg=(v_core_to_extract + core_waste_m3) * rho_core
        + (v_casing_to_extract + casing_waste_m3) * rho_casing,
        placed_kg=v_core * rho_core + v_casing * rho_casing,
        waste_kg=(core_waste_m3 + (v_core_to_extract - v_core)) * rho_core
        + (casing_waste_m3 + (v_casing_to_extract - v_casing)) * rho_casing,
        recycled_kg=0.0,
        disposed_kg=0.0,
    )

    # 2. Giza Main Quarry linear working-face concurrency (Dubray & Choi 2026 test!)
    local_q = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    base_face_m = local_q.max_working_face_m if local_q else 900.0
    # Stepped quarry benches multiply active face (diminishing returns due to haul-road clearance)
    eff_face_m = base_face_m * (1.0 + 0.55 * (da.quarry_active_benches - 1))
    # ~1.0 active quarryman per linear meter of face per shift (rest are chip-clearers/tool-runners)
    max_face_quarrymen_per_shift = int(eff_face_m * 1.05)
    # Allocate up to ~35% of total workforce to quarrying + dressing
    workforce_quarry_cap = max(100, int(da.peak_workforce * 0.30))
    active_quarrymen_day = min(max_face_quarrymen_per_shift * shifts, workforce_quarry_cap)

    m3_per_worker_day = primitives.limestone_quarry_m3_per_worker_day.pick(corner)
    # Scale by shift hours relative to 8.5 h baseline and labor regime productivity
    shift_scale = (da.effective_shift_hours / 8.5) * (0.85 + 0.15 * profile.power_multiplier)
    quarry_m3_per_day = max(1.0, active_quarrymen_day * m3_per_worker_day * shift_scale)
    quarry_years = v_core_to_extract / (quarry_m3_per_day * work_days_yr)
    is_quarry_bound = quarry_years > engine1_bulk_years

    # 3. Seasonal Nile Barge Network for Tura casing + Aswan granite (Tallet 2017 Diary of Merer)
    # Merer logbook: 40-man phyle moves ~550 t/month (~220 m3/month) during inundation
    inundation_months = (
        3.5
        if da.nile_access == "khufu_branch_seasonal"
        else 9.0
        if da.nile_access == "year_round_canal"
        else 8.0  # Green Sahara sustained high river
    )
    annual_m3_per_phyle = 220.0 * inundation_months
    # Harbor berth cap: Giza harbor basins handle ~18-24 active Tura phyles (~720-960 boatmen)
    max_harbor_phyles = 22 if da.nile_access == "khufu_branch_seasonal" else 35
    target_barge_years = max(5.0, min(da.max_duration_years * 0.85, max(engine1_bulk_years, quarry_years)))
    req_phyles = max(1, math.ceil(v_casing_to_extract / max(annual_m3_per_phyle * target_barge_years, 1.0)))
    deployed_phyles = min(req_phyles, max_harbor_phyles)
    tura_barge_years = v_casing_to_extract / max(deployed_phyles * annual_m3_per_phyle, 1.0)
    barge_workers = deployed_phyles * 40 + 160  # +4 heavy Aswan granite crews

    # 4. Granite Cutting/Dressing, Aswan Critical-Path Deadline & Copper Abrasion Loss (Stocks 2003)
    # ~43 ceiling beams + King's walls + sarcophagus -> ~1,800 m2 precision granite dressing/kerfs
    # Assume average 3.5 cm removed/sawed kerf across ~1,800 m2 -> ~6.3e7 cm3 granite worked
    granite_worked_cm3 = 6.3e7 * rework_mult
    saw_rate = primitives.copper_saw_granite_cm3_per_hr.pick(corner)
    pound_rate = primitives.dolerite_pound_granite_cm3_per_hr.pick(corner)
    # ~35% sawed/drilled with copper+sand, ~65% dressed with dolerite pounders
    granite_saw_cm3 = granite_worked_cm3 * 0.35
    granite_pound_cm3 = granite_worked_cm3 * 0.65
    # Novel/hardened tooling speeds granite cutting 10x and reduces copper loss
    has_hardened_tech = (
        "hardened_alloy_mechanical" in da.allowed_tech_tiers
        or "novel_stone_manipulation" in da.allowed_tech_tiers
    )
    if has_hardened_tech:
        saw_rate *= 10.0
        pound_rate *= 5.0
        cu_loss_g_cm3 = primitives.copper_loss_g_per_cm3_granite.pick(corner) * 0.1
    else:
        cu_loss_g_cm3 = primitives.copper_loss_g_per_cm3_granite.pick(corner)

    granite_worker_hrs = (granite_saw_cm3 / saw_rate) * 2.0 + (granite_pound_cm3 / pound_rate)
    granite_worker_years = granite_worker_hrs / (work_days_yr * da.effective_shift_hours)

    # Hard realism: Aswan granite quarry & King's Chamber dressing workshop concurrency cap
    max_granite_specialists = 1200 if has_hardened_tech else 450
    granite_specialists = min(
        max_granite_specialists,
        max(80, int(da.peak_workforce * 0.05)),
    )
    granite_prep_years = granite_worker_years / max(granite_specialists, 1)
    # King's Chamber floor sits at z~43 m (Course 50 = ~65% of monument volume).
    # Assuming a 2.0 yr head start at Aswan before Giza stacking starts, granite prep must finish
    # before stacking reaches Course 50 — otherwise King's Chamber stalls the critical path!
    eff_bulk_pre_stall = max(engine1_bulk_years, quarry_years, tura_barge_years)
    course50_deadline_years = 2.0 + 0.65 * eff_bulk_pre_stall
    granite_stall_years = max(0.0, granite_prep_years - course50_deadline_years)

    coupled_total_years = (
        eff_bulk_pre_stall + engine1_granite_years + granite_stall_years + 0.65 * engine1_temp_finish_years
    )

    # Copper lost to granite sawing + limestone chiseling (~0.025 kg Cu lost per m3 limestone dressed)
    cu_granite_t = (granite_saw_cm3 * cu_loss_g_cm3) / 1e6
    cu_limestone_t = ((v_core + v_casing) * 0.025) / 1e3
    copper_loss_tonnes = cu_granite_t + cu_limestone_t
    annual_copper_loss_t = copper_loss_tonnes / max(coupled_total_years, 1.0)
    # Early Bronze Age Sinai/Eastern Desert irrecoverable copper replacement ceiling (~8.5 t/yr)
    copper_annual_ceiling_t = 50.0 if has_hardened_tech else 8.5

    # Imported Lebanese cedar + local acacia structural timber budget
    # Deduplicate by (edge_type, novel_ref, face) so extending the same flank rig upward
    # does not double-count a brand-new machine (vertical extension adds +25% wear/cribbing).
    from pyramids.core.schemas import EdgeType

    unique_rig_installs: set[tuple[str, str | None, str]] = set()
    rig_phase_extensions = 0
    for p in plan.lifting_phases:
        if p.edge_type in (EdgeType.NOVEL_EDGE, EdgeType.COUNTERWEIGHT, EdgeType.ROLLING_CRADLE):
            for face in p.active_faces:
                key = (p.edge_type.value, p.novel_assumption_ref, face)
                if key in unique_rig_installs:
                    rig_phase_extensions += 1
                else:
                    unique_rig_installs.add(key)

    timber_m3_required = (
        v_masonry * 0.004
        + engine1_total_temp_fill_m3 * 0.005
        + (0.0 if has_hardened_tech else len(unique_rig_installs) * 4500.0 + rig_phase_extensions * 1125.0)
    )
    timber_ceiling_m3 = 120000.0 if da.climate_regime == "green_sahara_wet" else 35000.0

    # 5. Hidden Consumables Iceberg: Gypsum-Lime Mortar & Kiln Fuel (plus CaO lime fuel if cast geopolymer!)
    # Mortar fills ~5-8% of gross core volume (~300-500 kt for Khufu)
    mortar_m3 = v_gross * (f_void * 0.85)
    mortar_kt = (mortar_m3 * 1800.0) / 1e6  # ~1.8 t/m3 cured gypsum-sand mortar
    # ~45% binder is calcined gypsum (~150 C) requiring ~0.16 kg dry wood/brush fuel per kg binder
    mortar_kiln_fuel_kt = mortar_kt * 0.45 * 0.16
    if da.stone_form in ("partial_cast_core", "full_cast_limestone"):
        # Casting limestone slurry requires ~5% CaO lime calcined at ~900 C (~0.35 kg fuel/kg CaO)
        cast_frac = 0.65 if da.stone_form == "partial_cast_core" else 1.0
        cast_mass_kt = (v_core * rho_core * cast_frac) / 1e6
        mortar_kiln_fuel_kt += cast_mass_kt * 0.05 * 0.35
    # Arid Old Kingdom kiln fuel ceiling ~45-65 kt over 20-27 yr (~2-3 kt/yr brush/wood/dung);
    # wetter Green Sahara has abundant timber (~200+ kt)
    fuel_ceiling_kt = 65.0 if da.climate_regime == "late_ahp_arid" else 250.0

    # 6. Workforce Closure: Quarry + Dressing + Granite Specialists + Stacking + Barges + Support/Guards
    dressing_workers = max(
        300, int((v_casing_to_extract / max(target_barge_years * work_days_yr, 1.0)) * 22.0)
    )
    quarry_and_dress_total = (
        active_quarrymen_day + dressing_workers + granite_specialists + int(active_quarrymen_day * 0.35)
    )
    direct_workers = quarry_and_dress_total + engine1_peak_stack_workers + barge_workers

    # Support staff: bakers, water carriers, coppersmiths, rope/carpentry (~18% of direct workers)
    # Plus guard/overseer overhead from labor_regime!
    support_ratio = 0.18 + profile.guard_overseer_fraction
    support_and_guards = int(math.ceil(direct_workers * support_ratio))

    # Animal handlers & forage gatherers (365-day upkeep!)
    n_donk = da.draft_animals.donkeys
    n_ox = da.draft_animals.oxen
    n_el = da.draft_animals.elephants
    daily_forage_t = (
        n_donk * 4.0
        + n_ox * primitives.ox_fodder_kg_per_day.pick(corner)
        + n_el * primitives.elephant_forage_kg_per_day.pick(corner)
    ) / 1000.0
    daily_animal_water_m3 = (
        n_donk * 15.0
        + n_ox * primitives.ox_water_l_per_day.pick(corner)
        + n_el * primitives.elephant_water_l_per_day.pick(corner)
    ) / 1000.0
    annual_forage_kt = (daily_forage_t * 365.0) / 1000.0
    # Forage collection & animal care requires ~1 worker per 80 kg dry forage/day + 2 handlers/elephant
    animal_support_workers = int(math.ceil((daily_forage_t * 1000.0) / 80.0)) + n_el * 2 + n_ox // 4
    total_support = support_and_guards + animal_support_workers

    peak_headcount_required = direct_workers + total_support

    # Human food & water budgets
    kcal_per_day = primitives.human_kcal_per_day.pick(corner)
    water_l_per_day = primitives.human_water_l_per_day.pick(corner)
    daily_human_food_mkcal = (peak_headcount_required * kcal_per_day) / 1e6
    daily_human_water_m3 = (peak_headcount_required * water_l_per_day) / 1000.0

    check_non_negative(
        quarry_m3_per_day=quarry_m3_per_day,
        mortar_kt=mortar_kt,
        copper_loss_tonnes=copper_loss_tonnes,
        daily_forage_t=daily_forage_t,
    )

    # 7. Evaluate Gate G7 (Upstream Supply, Consumables & Fauna Closure)
    g7_violations: list[str] = []
    margins: list[tuple[float, str]] = []

    # (a) Quarry-constrained schedule vs max_duration_years
    q_margin = (da.max_duration_years - quarry_years) / max(da.max_duration_years, 1.0)
    margins.append((q_margin, "giza_quarry_working_face"))
    if quarry_years > da.max_duration_years:
        g7_violations.append(
            f"Giza Main Quarry ({quarry_m3_per_day:.0f} m3/day across {da.quarry_active_benches} benches) "
            f"needs {quarry_years:.1f} yr > {da.max_duration_years:.1f} yr limit (quarry-bound!)"
        )

    # (b) Tura seasonal barge schedule vs max_duration_years
    b_margin = (da.max_duration_years - tura_barge_years) / max(da.max_duration_years, 1.0)
    margins.append((b_margin, "tura_seasonal_barge_fleet"))
    if tura_barge_years > da.max_duration_years:
        g7_violations.append(
            f"Tura seasonal barge fleet ({deployed_phyles} phyles x {inundation_months:.1f} mo/yr) "
            f"needs {tura_barge_years:.1f} yr > {da.max_duration_years:.1f} yr limit"
        )

    # (c) Peak total headcount vs peak_workforce ceiling
    wf_margin = (da.peak_workforce - peak_headcount_required) / max(da.peak_workforce, 1)
    margins.append((wf_margin, "total_site_workforce_cap"))
    if peak_headcount_required > da.peak_workforce:
        g7_violations.append(
            f"Coupled headcount ({peak_headcount_required:,} incl. {total_support:,} support/guards/forage) "
            f"exceeds peak_workforce cap ({da.peak_workforce:,})"
        )

    # (d) Arid-climate 365-day elephant/livestock forage ceiling (~6 kt/yr sustainable around arid Giza vs 40 kt/yr Green Sahara)
    forage_ceiling_kt = 6.0 if da.climate_regime == "late_ahp_arid" else 40.0
    if annual_forage_kt > 0.1:
        f_margin = (forage_ceiling_kt - annual_forage_kt) / forage_ceiling_kt
        margins.append((f_margin, "365day_animal_forage_supply"))
        if annual_forage_kt > forage_ceiling_kt:
            g7_violations.append(
                f"365-day draft-animal forage ({annual_forage_kt:.1f} kt/yr, {daily_forage_t:.1f} t/day) "
                f"exceeds {da.climate_regime} local supply ceiling ({forage_ceiling_kt:.1f} kt/yr)"
            )

    # (e) Mortar kiln fuel budget
    fuel_margin = (fuel_ceiling_kt - mortar_kiln_fuel_kt) / fuel_ceiling_kt
    margins.append((fuel_margin, "mortar_kiln_fuel_supply"))
    if mortar_kiln_fuel_kt > fuel_ceiling_kt:
        g7_violations.append(
            f"Gypsum mortar kiln fuel ({mortar_kiln_fuel_kt:.1f} kt) exceeds {da.climate_regime} "
            f"fuel ceiling ({fuel_ceiling_kt:.1f} kt)"
        )

    # (f) Annual irrecoverable copper-mining replacement rate (Sinai / Eastern Desert smelting cap)
    cu_margin = (copper_annual_ceiling_t - annual_copper_loss_t) / copper_annual_ceiling_t
    margins.append((cu_margin, "annual_copper_smelting_rate"))
    if annual_copper_loss_t > copper_annual_ceiling_t:
        g7_violations.append(
            f"Annual irrecoverable copper wear ({annual_copper_loss_t:.1f} t/yr) exceeds "
            f"Bronze-Age Sinai smelting replacement ceiling ({copper_annual_ceiling_t:.1f} t/yr)"
        )

    # (g) Imported Lebanese cedar / structural timber ceiling
    timber_margin = (timber_ceiling_m3 - timber_m3_required) / timber_ceiling_m3
    margins.append((timber_margin, "structural_timber_supply"))
    if timber_m3_required > timber_ceiling_m3:
        g7_violations.append(
            f"Structural timber demand ({timber_m3_required:,.0f} m3) exceeds "
            f"{da.climate_regime} Byblos/acacia supply ceiling ({timber_ceiling_m3:,.0f} m3)"
        )

    # (h) Coupled makespan closure including quarry, barges & Aswan granite critical-path stall
    coupled_margin = (da.max_duration_years - coupled_total_years) / max(da.max_duration_years, 1.0)
    margins.append((coupled_margin, "coupled_schedule_closure"))
    if coupled_total_years > da.max_duration_years:
        g7_violations.append(
            f"Coupled schedule ({coupled_total_years:.1f} yr incl. {granite_stall_years:.1f} yr Aswan "
            f"granite stall) exceeds max_duration_years ({da.max_duration_years:.1f} yr)"
        )

    worst_margin, worst_driver = min(margins, key=lambda x: x[0])
    g7_status = (
        GateStatus.HARD_FAIL
        if g7_violations
        else GateStatus.MARGINAL
        if worst_margin < 0.12
        else GateStatus.PASS
    )

    gate_g7 = GateResult(
        gate_id="G7",
        name="Coupled Upstream Supply, Consumables & Fauna Closure",
        status=g7_status,
        min_margin=round(worst_margin, 4),
        governing_equation="max(T_quarry, T_barge) <= T_max; N_total <= N_cap; F_forage & F_fuel <= ceilings",
        worst_elevation_m=0.0,
        worst_course=1,
        details={
            "quarry_m3_per_day": round(quarry_m3_per_day, 1),
            "quarry_years": round(quarry_years, 2),
            "is_quarry_bound": is_quarry_bound,
            "tura_barge_years": round(tura_barge_years, 2),
            "granite_prep_years": round(granite_prep_years, 2),
            "granite_stall_years": round(granite_stall_years, 2),
            "peak_headcount_required": peak_headcount_required,
            "copper_loss_tonnes": round(copper_loss_tonnes, 1),
            "annual_copper_loss_tonnes": round(annual_copper_loss_t, 2),
            "timber_m3_required": round(timber_m3_required, 0),
            "mortar_kiln_fuel_kt": round(mortar_kiln_fuel_kt, 1),
            "annual_animal_forage_kt": round(annual_forage_kt, 2),
        },
        violations=g7_violations,
    )

    report = Engine2Report(
        quarry_core_m3_per_day=round(quarry_m3_per_day, 1),
        quarry_constrained_years=round(quarry_years, 2),
        is_quarry_bound=is_quarry_bound,
        tura_barge_crews_required=deployed_phyles,
        tura_barge_years=round(tura_barge_years, 2),
        granite_cutting_worker_years=round(granite_worker_years, 1),
        granite_prep_years=round(granite_prep_years, 2),
        granite_stall_years=round(granite_stall_years, 2),
        mortar_total_kt=round(mortar_kt, 1),
        mortar_kiln_fuel_kt=round(mortar_kiln_fuel_kt, 1),
        copper_abrasion_loss_tonnes=round(copper_loss_tonnes, 1),
        annual_copper_loss_tonnes=round(annual_copper_loss_t, 2),
        timber_m3_required=round(timber_m3_required, 0),
        peak_total_headcount_required=peak_headcount_required,
        quarry_and_dressing_workers=quarry_and_dress_total,
        stacking_workers=engine1_peak_stack_workers,
        support_and_guard_workers=total_support,
        daily_human_food_mkcal=round(daily_human_food_mkcal, 2),
        daily_human_water_m3=round(daily_human_water_m3, 1),
        daily_animal_forage_tonnes=round(daily_forage_t, 2),
        daily_animal_water_m3=round(daily_animal_water_m3, 1),
        annual_animal_forage_kt=round(annual_forage_kt, 2),
        labor_regime=da.labor_regime,
        shifts_per_day=shifts,
        governing_upstream_bottleneck=worst_driver,
    )
    return report, gate_g7
