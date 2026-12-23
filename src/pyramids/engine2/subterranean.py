"""Optional Gate G8 (v3.1 Peer-Reviewed Hard Realism): Subterranean Rock-Cutting, O2/CO2 Gas Trap,
Karst Water-Table Dewatering, Clamped Bedded-Slab Flexure, Muck Hoisting & G7 Resource Coupling.

Enabled via `SimulatorConfig(include_subterranean_works=True)` (or CLI `--subterranean`).
Explicitly propagates `[low, central, high]` BoundedValue uncertainty bands (plus optional
`subterranean_volume_scale` and `subterranean_depth_override_m` stress overrides) to reflect
disputed or unmapped underground extent without modifying site data.
"""

from __future__ import annotations

import math
from typing import Literal

from pyramids.core.conditions import soft
from pyramids.core.schemas import (
    ConstructionPlan,
    GateResult,
    GateStatus,
    PrimitiveSet,
    SiteDossier,
    SubterraneanAudit,
)
from pyramids.engine2.supply import labor_regime_factors

Corner = Literal["low", "central", "high", "optimistic", "pessimistic"]


def evaluate_subterranean_works(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    above_ground_bulk_years: float,
    above_ground_total_years: float,
    corner: Corner = "central",
    bedrock_corner: Corner = "central",
    volume_scale: float = 1.0,
    depth_override_m: float | None = None,
    check_total_schedule_in_g8: bool = True,
) -> tuple[SubterraneanAudit, GateResult] | None:
    """Evaluate Hard-Realism Gate G8 subterranean engineering & return G7 coupling ledger."""
    sw = site.subterranean_works
    if sw is None:
        return None

    da = plan.disputed_assumptions
    sp = plan.subterranean_plan
    profile = labor_regime_factors(da.labor_regime)
    work_days_yr = da.working_days_per_year
    shifts = da.shifts_per_day
    # Underground work is lamp-lit at any hour, so the open-air night penalty behind
    # two_shift_daily_multiplier does not apply. 1.55 is uncited [verify in E3].
    daily_shift_mult = 1.0 if shifts == 1 else 1.55
    has_hardened_tech = "hardened_alloy_mechanical" in da.allowed_tech_tiers
    tech_speed_mult = 3.5 if has_hardened_tech else 1.0

    # Pick bounded subterranean volumes using bedrock_corner (low/pessimistic -> larger underground scope)
    vol_corner: Corner = (
        "high"
        if bedrock_corner in ("low", "pessimistic")
        else "low"
        if bedrock_corner in ("high", "optimistic")
        else "central"
    )
    eff_depth_m = depth_override_m if depth_override_m is not None else sw.crown_pillar_depth_m
    tunnel_len_m = sw.mapped_tunnel_length_m.pick(vol_corner) * volume_scale
    tunnel_vol_m3 = tunnel_len_m * sw.tunnel_cross_section_m2
    cavern_vol_m3 = sw.cavern_volume_m3.pick(vol_corner) * volume_scale
    leveling_vol_m3 = sw.perimeter_leveling_volume_m3.pick(vol_corner)

    # Extra return/ventilation shafts sink real vertical rock volume (~2.5 m^2 shaft x depth)
    n_extra_shafts = sp.extra_vent_shafts if sp.ventilation_strategy == "return_vent_shafts" else 0
    max_spaced_extra_shafts = max(1, int(tunnel_len_m / 40.0))
    vent_shaft_vol_m3 = n_extra_shafts * 2.5 * eff_depth_m

    # Open-cut-and-cover trenching removes rock above tunnel/chamber AND requires roofing/bridging stone
    is_cut_cover = sp.excavation_method == "cut_and_cover_trench"
    is_fire_set = sp.excavation_method == "fire_setting_spalling"
    cut_cover_roof_stone_m3 = 0.0
    if is_cut_cover:
        trench_extra_vol = (tunnel_len_m * 1.5 + sw.max_cavern_span_m * 12.0) * max(2.0, eff_depth_m * 0.55)
        cavern_vol_m3 += trench_extra_vol
        # Roofing slabs / gabled limestone lintels bridging the cut-and-cover trench (~2.0 m thick)
        cut_cover_roof_stone_m3 = (sw.max_cavern_span_m * 14.0 + tunnel_len_m * 1.5) * 2.0

    reused_leveling_m3 = leveling_vol_m3 * sp.reuse_leveling_spoil_fraction
    total_exc_m3 = tunnel_vol_m3 + cavern_vol_m3 + vent_shaft_vol_m3 + leveling_vol_m3

    # 1. Active headings, geometric spacing cap (min 25 m/heading) & O2/CO2 gas trap physics
    total_shafts = sw.parallel_access_headings + n_extra_shafts
    # Single vertical shaft hoist saturates above ~2.5-3 simultaneous branching drifts
    eff_drifts_per_shaft = (
        1.0
        if (total_shafts == 1 and sp.drifts_per_shaft == 1)
        else min(float(sp.drifts_per_shaft), 3.0) * (1.0 - 0.08 * max(0, sp.drifts_per_shaft - 1))
    )
    geom_heading_cap = max(float(sw.parallel_access_headings), tunnel_len_m / 25.0)
    active_headings = min(geom_heading_cap, max(1.0, total_shafts * eff_drifts_per_shaft))
    eff_blind_m = 0.0 if is_cut_cover else (tunnel_len_m / max(1.0, float(total_shafts)))

    # Smooth face-area cutter scaling (no 1.26 vs 1.30 m^2 step cliff)
    cutters_per_heading = (
        min(4.0, max(2.0, sw.tunnel_cross_section_m2 * 1.5))
        if is_cut_cover
        else min(2.2, max(1.0, (sw.tunnel_cross_section_m2 / 0.70) ** 0.75))
    )

    # First-principles O2 extinction & dense CO2 pooling physics in downward dead-end cul-de-sacs!
    # v3.1 fix (Round 5 HN/Physics): iron chisels (has_hardened_tech) do NOT synthesize oxygen!
    if is_cut_cover:
        o2_endurance_hr = 24.0
        vent_eff = 1.0
    else:
        face_air_vol_m3 = 45.0 * max(0.8, sw.tunnel_cross_section_m2 / 1.26)
        usable_o2_m3 = face_air_vol_m3 * 0.049  # 20.9% -> 16.0% oil-lamp extinction threshold
        # Stoichiometric fire-setting O2/smoke demand (~6x crew+lamp rate + CaCO3 -> CaO/CO2 in limestone!)
        smoke_mult = 6.0 if is_fire_set else 1.0
        o2_demand_m3_hr = ((cutters_per_heading * 2.5) * 0.085 + 2.0 * 0.08) * smoke_mult
        # Passive thermal exchange in a cramped downward chute decays with blind_len_m / cross-section
        draft_base = 0.65 * (sw.tunnel_cross_section_m2 / 1.26) * math.exp(-eff_blind_m / 95.0)
        # v3.1 fix (Physics P1-2): loop_bonus applies monotonically whenever >= 6 interconnected shafts exist!
        loop_bonus = 0.34 if total_shafts >= 6 else 0.0
        if sp.ventilation_strategy == "forced_bellows_duct":
            duct_boost = 0.55 if has_hardened_tech else 0.42
            o2_supply_m3_hr = draft_base + max(loop_bonus, duct_boost * math.exp(-eff_blind_m / 450.0))
        elif sp.ventilation_strategy == "return_vent_shafts" and n_extra_shafts >= 1:
            o2_supply_m3_hr = draft_base + max(loop_bonus, 0.55 * math.exp(-eff_blind_m / 300.0))
        else:
            o2_supply_m3_hr = draft_base + loop_bonus

        net_o2_depletion_m3_hr = max(0.01, o2_demand_m3_hr - o2_supply_m3_hr)
        o2_endurance_hr = min(24.0, usable_o2_m3 / net_o2_depletion_m3_hr)
        # Loop-vented multi-shaft labyrinths (like Djoser's 12 interconnected shafts) or return shafts
        # avoid dead-end cul-de-sac air stagnation!
        is_cross_vented = (total_shafts >= 6) or (
            sp.ventilation_strategy == "return_vent_shafts" and n_extra_shafts >= 1
        )
        dist_decay = 0.0008 if is_cross_vented else 0.0028
        vent_eff = min(
            1.0,
            max(0.35, min(o2_endurance_hr / 9.0, 1.0 - dist_decay * max(0.0, eff_blind_m - 20.0))),
        )

    # 2. Confined tunnel cutting + crawlspace single-lane muck traffic slowdown + cavern excavation
    m3_per_worker_day = primitives.limestone_quarry_m3_per_worker_day.pick(corner)
    shift_scale = (da.effective_shift_hours / 8.5) * (0.50 + 0.50 * profile.power_multiplier)
    # Fire-setting requires 12-24 h smoke-clearing purge duty cycle (~1.35x net gain, not 2.1x!)
    method_rate_mult = 2.4 if is_cut_cover else (1.35 if is_fire_set else 1.0)
    muck_flow_mult = (
        1.0 if is_cut_cover else 1.0 / (1.0 + 0.0020 * eff_blind_m / max(sw.tunnel_cross_section_m2, 0.8))
    )
    tunnel_rate_m3_day = max(
        0.05,
        active_headings
        * cutters_per_heading
        * (0.42 * m3_per_worker_day)
        * method_rate_mult
        * shift_scale
        * daily_shift_mult
        * vent_eff
        * muck_flow_mult
        * tech_speed_mult,
    )
    tunnel_years = (tunnel_vol_m3 + vent_shaft_vol_m3) / max(tunnel_rate_m3_day * work_days_yr, 1.0)

    cavern_cutters = max(2, int(sw.max_cavern_span_m * (1.8 if is_cut_cover else 0.9)))
    cavern_headings = max(1, min(total_shafts, 4))
    cavern_rate_m3_day = max(
        0.10,
        cavern_headings
        * cavern_cutters
        * (0.58 * m3_per_worker_day)
        * method_rate_mult
        * shift_scale
        * daily_shift_mult
        * max(0.50, vent_eff)
        * tech_speed_mult,
    )
    cavern_years = cavern_vol_m3 / max(cavern_rate_m3_day * work_days_yr, 1.0)

    # 3. Open-air perimeter bedrock leveling (pre-Course-1 site prep; quadrant-overlapped ~35% serial)
    level_crews = max(
        20,
        min(int(site.base_side_m * 1.6), int(da.peak_workforce * 0.15) // max(1, shifts)),
    )
    level_rate_m3_day = max(
        1.0,
        level_crews * (0.75 * m3_per_worker_day) * shift_scale * daily_shift_mult * tech_speed_mult,
    )
    leveling_years = leveling_vol_m3 / max(level_rate_m3_day * work_days_yr, 1.0)

    # 4. Muck-hoist mechanical energy (lifting all excavated tunnel/cavern rock out of eff_depth_m!)
    g = primitives.gravity_m_s2.pick(corner)
    rho_core = site.core_density_kg_m3.pick(corner)
    ug_rock_vol_m3 = tunnel_vol_m3 + cavern_vol_m3 + vent_shaft_vol_m3
    muck_lift_energy_mj = ((ug_rock_vol_m3 * rho_core * g * (0.65 * eff_depth_m)) / 0.35) / 1e6

    # 5. Karst Water-Table Seepage & Seasonal Akhet Flooding (v3.1 Egyptology P0-1 fix!)
    # Peak Akhet flood submerged the alluvial floodplain by ~1.8 m (arid) / ~4.5 m (Green Sahara wet),
    # NOT +7 m on top of floodplain (7 m is low-river-channel-to-flood amplitude; Bunbury 2019; Sheisha 2022).
    cavern_floor_asl_m = site.plateau.base_elevation_asl_m - eff_depth_m - 3.0
    flood_rise_m = 1.8 if da.climate_regime == "late_ahp_arid" else 4.5
    flood_wt_asl_m = site.plateau.nile_floodplain_asl_m + flood_rise_m
    submergence_m = max(0.0, flood_wt_asl_m - cavern_floor_asl_m)
    if submergence_m > 0.0:
        wetted_area_m2 = max(
            40.0,
            (2.0 * sw.max_cavern_span_m * 14.0 + 4.0 * math.sqrt(sw.tunnel_cross_section_m2) * 35.0)
            * min(2.0, submergence_m / 4.0),
        )
        seep_rate = primitives.karst_seepage_m3_per_m2_day.pick(corner)
        karst_seepage_m3_d = wetted_area_m2 * seep_rate * (0.15 + 0.06 * submergence_m)
    else:
        proximity = max(0.0, 1.0 - (cavern_floor_asl_m - flood_wt_asl_m) / 15.0)
        karst_seepage_m3_d = 3.0 * proximity

    # Dewatering crew & depth-scaled vertical shaft hoisting capacity (v3.1 Physics P0-4 & HN P0-1 fix!)
    p_hum_w = primitives.human_sustained_power_w.pick(corner) * profile.power_multiplier
    daily_lift_j_per_worker = p_hum_w * (da.effective_shift_hours * 3600.0 * 0.80) * 0.40
    seep_lift_j_day = karst_seepage_m3_d * 1000.0 * g * max(5.0, eff_depth_m)
    depth_derate = min(1.0, 15.0 / max(eff_depth_m, 1.0))
    if sp.dewatering_method == "none":
        dewater_cap_m3_d = 0.0
    elif sp.dewatering_method == "bucket_brigade":
        dewater_cap_m3_d = 180.0 * total_shafts * depth_derate
    elif sp.dewatering_method == "rope_hoist_water_bags":
        # Old-Kingdom-attested vertical rope-hoisted leather water-bags / ceramic jars
        dewater_cap_m3_d = 260.0 * total_shafts * depth_derate
    else:  # shaduf_staged_lift (New Kingdom ~1500 BCE; physically infeasible in narrow shafts > 15 m deep)
        dewater_cap_m3_d = (380.0 * total_shafts * depth_derate) if eff_depth_m <= 15.0 else 0.0

    # No 2x * shifts double-count (seep_lift_j_day is total 24 h energy; daily_lift_j_per_worker is 1 shift!)
    dewatering_workers = (
        0
        if (sp.dewatering_method == "none" or karst_seepage_m3_d < 1.0)
        else int(math.ceil(seep_lift_j_day / max(daily_lift_j_per_worker, 1.0)))
    )

    # 6. Parallel vs. serial schedule coupling & North-portal seal-course window
    if total_shafts == 1 and not is_cut_cover:
        total_sub_years = tunnel_years + cavern_years
    else:
        total_sub_years = max(tunnel_years, cavern_years) + 0.35 * min(tunnel_years, cavern_years)

    dewatering_lift_energy_mj = (
        0.0
        if (sp.dewatering_method == "none" or karst_seepage_m3_d < 1.0)
        else (seep_lift_j_day * 365.0 * total_sub_years) / 1e6
    )

    leveling_delay = 0.35 * leveling_years
    excess_over_build = max(0.0, total_sub_years - above_ground_total_years)

    seal_friction = 0.0
    if sw.seal_course is not None and site.courses and not is_cut_cover:
        vol_upto_seal = sum(c.gross_volume_m3 for c in site.courses if c.course <= sw.seal_course)
        seal_frac = min(0.90, max(0.10, vol_upto_seal / max(site.gross_volume_m3, 1.0)))
        seal_window_yr = leveling_delay + seal_frac * above_ground_bulk_years
        if total_sub_years > seal_window_yr:
            north_covers_seal = any(
                "north" in p.active_faces and p.course_start <= sw.seal_course <= p.course_end
                for p in plan.lifting_phases
            )
            seal_coeff = 0.25 if north_covers_seal else 0.08
            seal_friction = seal_coeff * (total_sub_years - seal_window_yr)

    critical_path_delay = leveling_delay + max(excess_over_build, seal_friction)

    # 7. Dual Rock Mechanics: (A) Simplified Rock-Mass Bearing Ratio + (B) Clamped Bedded-Slab Flexural Check (v3.2!)
    sigma_v_mpa = (rho_core * g * (0.60 * site.original_height_m + eff_depth_m)) / 1e6
    arch_ratio = eff_depth_m / max(sw.max_cavern_span_m, 1.0)
    rock_mass_mpa = (primitives.limestone_bearing_mpa.pick(corner) * 0.22) * min(1.0, arch_ratio / 2.2)
    crown_fos = 5.0 if is_cut_cover else (rock_mass_mpa / max(1.8 * sigma_v_mpa, 0.05))

    # Bedded limestone roof slab with Mokattam Member II massive bed thickness (min(depth, 2.0 m)) +
    # horizontal rock-mass clamping when depth/span >= 1.5
    t_bed_m = min(eff_depth_m, 2.0)
    if is_cut_cover:
        roof_bend_mpa = 0.15
        roof_delam_fos = 5.0
    else:
        shallow_surcharge = 1.4 + (0.6 * max(0.0, 1.5 - arch_ratio))
        w_n_m2 = rho_core * g * t_bed_m * shallow_surcharge
        raw_bend_mpa = ((w_n_m2 * (sw.max_cavern_span_m**2)) / (2.0 * (t_bed_m**2))) / 1e6
        # Deep rock-mass horizontal clamping reduces net flexural tension
        sigma_h_clamp = min(0.45, 0.18 * sigma_v_mpa) if arch_ratio >= 1.5 else 0.0
        roof_bend_mpa = max(0.05, raw_bend_mpa - sigma_h_clamp)
        bed_tens_mpa = (
            0.65 if corner in ("low", "pessimistic") else (1.25 if corner in ("high", "optimistic") else 0.95)
        )
        roof_delam_fos = bed_tens_mpa / max(roof_bend_mpa, 0.01)

    # 8. Subterranean consumables & shaft hoist timber (coupled into Engine 2 / G7 in v3.1!)
    cu_scale = 0.10 if has_hardened_tech else 1.0
    ug_cu_rate = 0.028 if is_fire_set else (0.030 if is_cut_cover else 0.045)
    # Note: copper on reused_leveling_m3 is credited in supply.py so there is ZERO double-counting!
    sub_copper_t = (
        cu_scale * (ug_rock_vol_m3 * ug_cu_rate + (leveling_vol_m3 + cut_cover_roof_stone_m3) * 0.025) / 1e3
    )
    # Shaft timber shoring / hoist frames (~120 m^3 per extra shaft + cut-and-cover roof timbering)
    sub_timber_m3 = n_extra_shafts * 120.0 + (180.0 if is_cut_cover else 0.0)

    bellows_crew = 12 * total_shafts if sp.ventilation_strategy == "forced_bellows_duct" else 0
    muck_haulers = int(math.ceil(active_headings * max(4.0, eff_blind_m / 18.0)))
    peak_ug_workers = (
        int(math.ceil(active_headings * (cutters_per_heading * 2 + 2) + muck_haulers))
        + cavern_headings * (cavern_cutters * 2)
        + bellows_crew
    ) * shifts + dewatering_workers

    # Lamp oil (Old Kingdom castor oil, flaxseed/linseed oil, or salted animal tallow; 5x biomass-eq!)
    lamp_oil_wood_eq_kt = (
        0.0 if is_cut_cover else (peak_ug_workers * work_days_yr * total_sub_years * 0.12 * 5.0) / 1e6
    )
    fire_fuel_kt = (ug_rock_vol_m3 * 0.060) / 1e3 if is_fire_set else 0.0

    # 9. Gate G8 Hard-Realism Verdict
    g8_violations: list[str] = []
    max_yr = da.max_duration_years
    eff_total_with_sub = above_ground_total_years + critical_path_delay
    sched_margin = (max_yr - eff_total_with_sub) / max(max_yr, 1.0)
    crown_margin = (crown_fos - 1.20) / 1.20
    roof_margin = (roof_delam_fos - 1.05) / 1.05
    o2_margin = (o2_endurance_hr - 4.0) / 4.0
    sub_cap_margin = (max_yr - total_sub_years) / max(max_yr, 1.0)
    dewater_margin = (
        1.0
        if karst_seepage_m3_d < 5.0
        else (dewater_cap_m3_d - karst_seepage_m3_d) / max(karst_seepage_m3_d, 1.0)
    )

    if is_cut_cover and eff_depth_m > 18.0:
        g8_violations.append(
            soft(
                f"Open cut-and-cover trenching is infeasible at {eff_depth_m:.1f} m depth (> 18.0 m Bronze-Age open-trench ceiling)"
            )
        )
    if is_fire_set and not has_hardened_tech:
        g8_violations.append(
            soft(
                "Fire-setting in sedimentary limestone calcines CaCO3 into caustic quicklime (CaO) + lethal CO2 (valid only in crystalline igneous rock)"
            )
        )
    if n_extra_shafts > max_spaced_extra_shafts:
        g8_violations.append(
            soft(
                f"Declared {n_extra_shafts} extra ventilation shafts along {tunnel_len_m:.0f} m tunnel exceeds "
                f"minimum 40 m surface-portal spacing ({max_spaced_extra_shafts} max)"
            )
        )
    if sp.dewatering_method == "shaduf_staged_lift" and eff_depth_m > 15.0 and karst_seepage_m3_d >= 5.0:
        g8_violations.append(
            soft(
                f"Shaduf counterweighted poles cannot operate inside a {eff_depth_m:.1f} m deep vertical shaft (> 15 m ceiling)"
            )
        )
    if o2_endurance_hr < 4.0:
        g8_violations.append(
            soft(
                f"O2/CO2 gas trap: oil lamps extinguish in {o2_endurance_hr:.2f} h (< 4.0 h min) at "
                f"{eff_blind_m:.0f} m blind heading ({sp.ventilation_strategy}); sink return_vent_shafts or use bellows"
            )
        )
    if karst_seepage_m3_d >= 5.0 and karst_seepage_m3_d > dewater_cap_m3_d:
        g8_violations.append(
            soft(
                f"Karst aquifer flooding: cavern floor ({cavern_floor_asl_m:.1f} m ASL) below flood water table "
                f"({flood_wt_asl_m:.1f} m ASL) draws {karst_seepage_m3_d:.0f} m3/d > {dewater_cap_m3_d:.0f} m3/d "
                f"({sp.dewatering_method}) dewatering capacity"
            )
        )
    if crown_fos < 1.20:
        g8_violations.append(
            soft(
                f"Subterranean crown-pillar rock-mass FoS={crown_fos:.2f} < 1.20 "
                f"(span={sw.max_cavern_span_m:.1f} m at {eff_depth_m:.1f} m cover under {sigma_v_mpa:.2f} MPa)",
                hard_if=crown_fos < 1.0,
            )
        )
    if roof_delam_fos < 1.05:
        g8_violations.append(
            soft(
                f"Bedded limestone roof delamination FoS={roof_delam_fos:.2f} < 1.05 "
                f"(bending {roof_bend_mpa:.2f} MPa across {sw.max_cavern_span_m:.1f} m unpropped span)",
                hard_if=roof_delam_fos < 1.0,
            )
        )
    if total_sub_years > max_yr:
        g8_violations.append(
            f"Confined subterranean rock-cutting ({total_sub_years:.1f} yr across "
            f"{active_headings:.1f} active headings, vent={vent_eff:.2f}) exceeds {max_yr:.1f} yr limit"
        )
    elif check_total_schedule_in_g8 and eff_total_with_sub > max_yr:
        g8_violations.append(
            f"Total schedule including subterranean/leveling prep ({eff_total_with_sub:.1f} yr, "
            f"+{critical_path_delay:.1f} yr delay) exceeds {max_yr:.1f} yr limit"
        )

    margins = [
        (crown_margin, "crown_pillar_rock_stability"),
        (roof_margin, "bedded_roof_delamination"),
        (o2_margin, "o2_co2_ventilation_endurance"),
        (dewater_margin, "karst_aquifer_dewatering"),
        (sub_cap_margin, "confined_tunnel_excavation_duration"),
    ]
    if check_total_schedule_in_g8:
        margins.append((sched_margin, "coupled_schedule_with_subterranean_prep"))
    min_margin, gov_name = min(margins, key=lambda x: x[0])

    g8_status = (
        GateStatus.HARD_FAIL
        if g8_violations
        else GateStatus.MARGINAL
        if min_margin < 0.12
        else GateStatus.PASS
    )

    audit = SubterraneanAudit(
        excavation_method=sp.excavation_method,
        ventilation_strategy=sp.ventilation_strategy,
        tunnel_volume_m3=round(tunnel_vol_m3, 1),
        cavern_volume_m3=round(cavern_vol_m3, 1),
        vent_shaft_volume_m3=round(vent_shaft_vol_m3, 1),
        perimeter_leveling_volume_m3=round(leveling_vol_m3, 1),
        reused_leveling_spoil_m3=round(reused_leveling_m3, 1),
        total_subterranean_excavation_m3=round(total_exc_m3, 1),
        volume_scale_applied=round(volume_scale, 2),
        effective_depth_m=round(eff_depth_m, 1),
        cavern_floor_asl_m=round(cavern_floor_asl_m, 1),
        flood_water_table_asl_m=round(flood_wt_asl_m, 1),
        karst_seepage_m3_per_day=round(karst_seepage_m3_d, 1),
        dewatering_workers=dewatering_workers,
        effective_blind_heading_m=round(eff_blind_m, 1),
        o2_lamp_endurance_hours=round(o2_endurance_hr, 2),
        ventilation_efficiency=round(vent_eff, 3),
        muck_lift_energy_mj=round(muck_lift_energy_mj, 1),
        dewatering_lift_energy_mj=round(dewatering_lift_energy_mj, 1),
        subterranean_timber_m3=round(sub_timber_m3, 1),
        tunnel_excavation_years=round(tunnel_years, 2),
        cavern_excavation_years=round(cavern_years, 2),
        leveling_prep_years=round(leveling_years, 2),
        total_subterranean_years=round(total_sub_years, 2),
        critical_path_delay_years=round(critical_path_delay, 2),
        crown_overburden_mpa=round(sigma_v_mpa, 2),
        crown_pillar_fos=round(crown_fos, 2),
        roof_delamination_mpa=round(roof_bend_mpa, 2),
        roof_delamination_fos=round(roof_delam_fos, 2),
        subterranean_copper_tonnes=round(sub_copper_t, 2),
        subterranean_lamp_oil_wood_eq_kt=round(lamp_oil_wood_eq_kt, 3),
        subterranean_fire_fuel_kt=round(fire_fuel_kt, 3),
        peak_underground_workers=int(math.ceil(peak_ug_workers)),
        governing_underground_constraint=gov_name,
    )
    gate_g8 = GateResult(
        gate_id="G8",
        name="Subterranean Tunneling, O2/CO2 Gas Trap, Karst Dewatering & Roof Stability (Optional Toggle)",
        status=g8_status,
        min_margin=round(min_margin, 4),
        governing_equation="O2_endur>=4h AND Karst_Q<=Dewater_Cap AND Roof/Crown_FoS OK AND T_sub<=T_max",
        worst_elevation_m=round(-eff_depth_m, 2),
        worst_course=0,
        details={
            "tunnel_volume_m3": audit.tunnel_volume_m3,
            "cavern_volume_m3": audit.cavern_volume_m3,
            "total_subterranean_years": audit.total_subterranean_years,
            "critical_path_delay_years": audit.critical_path_delay_years,
            "o2_lamp_endurance_hours": audit.o2_lamp_endurance_hours,
            "karst_seepage_m3_per_day": audit.karst_seepage_m3_per_day,
            "crown_pillar_fos": audit.crown_pillar_fos,
            "roof_delamination_fos": audit.roof_delamination_fos,
            "volume_scale_applied": audit.volume_scale_applied,
        },
        violations=g8_violations,
    )
    return audit, gate_g8
