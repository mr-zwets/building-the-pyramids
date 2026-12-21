"""Optional Gate G8: Subterranean Rock-Cutting, Ventilation, Bedrock Leveling & Crown-Pillar Stability.

Enabled via `SimulatorConfig(include_subterranean_works=True)` (or CLI `--subterranean`).
Explicitly propagates `[low, central, high]` BoundedValue uncertainty bands (plus optional
`subterranean_volume_scale` stress multiplier) to reflect disputed or unmapped underground extent.
"""

from __future__ import annotations

import math
from typing import Literal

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
) -> tuple[SubterraneanAudit, GateResult] | None:
    """Evaluate subterranean tunneling, bedrock leveling, ventilation & rock-mass crown stability (Gate G8)."""
    sw = site.subterranean_works
    if sw is None:
        return None

    da = plan.disputed_assumptions
    profile = labor_regime_factors(da.labor_regime)
    work_days_yr = da.working_days_per_year
    shifts = da.shifts_per_day
    daily_shift_mult = 1.0 if shifts == 1 else 1.55
    has_hardened_tech = "hardened_alloy_mechanical" in da.allowed_tech_tiers
    tech_speed_mult = 3.5 if has_hardened_tech else 1.0

    # Pick bounded subterranean volumes using bedrock_corner (inverted so low/pessimistic -> larger scope)
    vol_corner: Corner = (
        "high"
        if bedrock_corner in ("low", "pessimistic")
        else "low"
        if bedrock_corner in ("high", "optimistic")
        else "central"
    )
    tunnel_len_m = sw.mapped_tunnel_length_m.pick(vol_corner) * volume_scale
    tunnel_vol_m3 = tunnel_len_m * sw.tunnel_cross_section_m2
    cavern_vol_m3 = sw.cavern_volume_m3.pick(vol_corner) * volume_scale
    leveling_vol_m3 = sw.perimeter_leveling_volume_m3.pick(vol_corner)
    total_exc_m3 = tunnel_vol_m3 + cavern_vol_m3 + leveling_vol_m3

    # 1. Confined-face tunnel heading rate & ventilation/oil-lamp CO2 degradation
    # v2.9 Modeling Dissent fix (Wildcard #8): smooth face-area cutter scaling eliminates 1.26 vs 1.30 m^2 step cliff!
    m3_per_worker_day = primitives.limestone_quarry_m3_per_worker_day.pick(corner)
    shift_scale = (da.effective_shift_hours / 8.5) * (0.50 + 0.50 * profile.power_multiplier)
    cutters_per_heading = min(2.2, max(1.0, (sw.tunnel_cross_section_m2 / 0.70) ** 0.75))
    mean_heading_len_m = tunnel_len_m / max(1, sw.parallel_access_headings)
    # Beyond ~20 m without cross-ventilation, lamp smoke/CO2 & uphill crawlspace mucking degrade pace
    vent_eff = 1.0 if has_hardened_tech else max(0.42, 1.0 - 0.0045 * max(0.0, mean_heading_len_m - 20.0))
    tunnel_rate_m3_day = max(
        0.05,
        sw.parallel_access_headings
        * cutters_per_heading
        * (0.42 * m3_per_worker_day)
        * shift_scale
        * daily_shift_mult
        * vent_eff
        * tech_speed_mult,
    )
    tunnel_years = tunnel_vol_m3 / max(tunnel_rate_m3_day * work_days_yr, 1.0)

    # 2. Wider subterranean cavern / burial-shaft excavation
    cavern_cutters = max(2, int(sw.max_cavern_span_m * 0.9))
    cavern_headings = max(1, min(sw.parallel_access_headings, 4))
    cavern_rate_m3_day = max(
        0.10,
        cavern_headings
        * cavern_cutters
        * (0.58 * m3_per_worker_day)
        * shift_scale
        * daily_shift_mult
        * max(0.55, vent_eff)
        * tech_speed_mult,
    )
    cavern_years = cavern_vol_m3 / max(cavern_rate_m3_day * work_days_yr, 1.0)

    # 3. Open-air perimeter bedrock leveling & pavement dressing (pre-Course-1 site prep)
    level_crews = max(
        20,
        min(int(site.base_side_m * 1.6), int(da.peak_workforce * 0.15) // max(1, shifts)),
    )
    level_rate_m3_day = max(
        1.0,
        level_crews * (0.75 * m3_per_worker_day) * shift_scale * daily_shift_mult * tech_speed_mult,
    )
    leveling_years = leveling_vol_m3 / max(level_rate_m3_day * work_days_yr, 1.0)

    # 4. Parallel vs. serial schedule coupling & seal-course entrance window
    if sw.parallel_access_headings == 1:
        # Single-entry descending tunnel must reach chamber before cavern excavation starts
        total_sub_years = tunnel_years + cavern_years
    else:
        total_sub_years = max(tunnel_years, cavern_years) + 0.35 * min(tunnel_years, cavern_years)

    # Perimeter leveling overlaps ~50% with early quarry mobilization; remaining 50% is true Year-0 prep
    leveling_delay = 0.50 * leveling_years
    excess_over_build = max(0.0, total_sub_years - above_ground_total_years)

    seal_friction = 0.0
    if sw.seal_course is not None and site.courses:
        vol_upto_seal = sum(c.gross_volume_m3 for c in site.courses if c.course <= sw.seal_course)
        seal_frac = min(0.90, max(0.10, vol_upto_seal / max(site.gross_volume_m3, 1.0)))
        seal_window_yr = leveling_delay + seal_frac * above_ground_bulk_years
        if total_sub_years > seal_window_yr:
            # v2.9 Modeling Dissent fix (Wildcard #8): full bridging drag applies if a North ramp crosses seal_course!
            north_covers_seal = any(
                "north" in p.active_faces and p.course_start <= sw.seal_course <= p.course_end
                for p in plan.lifting_phases
            )
            seal_coeff = 0.25 if north_covers_seal else 0.08
            seal_friction = seal_coeff * (total_sub_years - seal_window_yr)

    critical_path_delay = leveling_delay + max(excess_over_build, seal_friction)

    # 5. Rock-mechanics crown-pillar & Hoek-Brown jointed sidewall check under full monument weight (v2.9!)
    g = primitives.gravity_m_s2.pick(corner)
    rho_core = site.core_density_kg_m3.pick(corner)
    # Pyramid center overburden (~0.60x peak height) + crown cover, with 1.8x Kirsch cavern sidewall concentration
    sigma_v_mpa = (rho_core * g * (0.60 * site.original_height_m + sw.crown_pillar_depth_m)) / 1e6
    arch_ratio = sw.crown_pillar_depth_m / max(sw.max_cavern_span_m, 1.0)
    # Hoek-Brown fractured limestone rock-mass strength (GSI ~ 50 -> ~0.22x intact bearing, derated if depth/span < 2.2)
    rock_mass_mpa = (primitives.limestone_bearing_mpa.pick(corner) * 0.22) * min(1.0, arch_ratio / 2.2)
    crown_fos = rock_mass_mpa / max(1.8 * sigma_v_mpa, 0.05)

    # 6. Subterranean consumables & crew (confined chiseling wears copper ~1.8x faster than open quarry)
    cu_scale = 0.10 if has_hardened_tech else 1.0
    sub_copper_t = cu_scale * ((tunnel_vol_m3 + cavern_vol_m3) * 0.045 + leveling_vol_m3 * 0.025) / 1e3
    peak_ug_workers = (
        sw.parallel_access_headings * (cutters_per_heading * 4 + 6) + cavern_headings * (cavern_cutters * 3)
    ) * shifts
    # Oil/tallow lamps + underground support (~0.35 kg oil/wood-eq per worker-day)
    sub_lamp_fuel_kt = (peak_ug_workers * work_days_yr * total_sub_years * 0.35) / 1e6

    # 7. Gate G8 verdict
    g8_violations: list[str] = []
    max_yr = da.max_duration_years
    eff_total_with_sub = above_ground_total_years + critical_path_delay
    sched_margin = (max_yr - eff_total_with_sub) / max(max_yr, 1.0)
    crown_margin = (crown_fos - 1.20) / 1.20
    sub_cap_margin = (max_yr - total_sub_years) / max(max_yr, 1.0)

    if crown_fos < 1.20:
        g8_violations.append(
            f"Subterranean crown-pillar rock-mass FoS={crown_fos:.2f} < 1.20 "
            f"(span={sw.max_cavern_span_m:.1f} m at {sw.crown_pillar_depth_m:.1f} m cover "
            f"under {sigma_v_mpa:.2f} MPa overburden)"
        )
    if total_sub_years > max_yr:
        g8_violations.append(
            f"Confined subterranean rock-cutting ({total_sub_years:.1f} yr across "
            f"{sw.parallel_access_headings} heading(s), vent={vent_eff:.2f}) exceeds {max_yr:.1f} yr limit"
        )
    elif eff_total_with_sub > max_yr:
        g8_violations.append(
            f"Total schedule including subterranean/leveling prep ({eff_total_with_sub:.1f} yr, "
            f"+{critical_path_delay:.1f} yr delay) exceeds {max_yr:.1f} yr limit"
        )

    margins = [
        (crown_margin, "crown_pillar_rock_stability"),
        (sub_cap_margin, "confined_tunnel_excavation_duration"),
        (sched_margin, "coupled_schedule_with_subterranean_prep"),
    ]
    min_margin, gov_name = min(margins, key=lambda x: x[0])

    g8_status = (
        GateStatus.HARD_FAIL
        if g8_violations
        else GateStatus.MARGINAL
        if min_margin < 0.12
        else GateStatus.PASS
    )

    audit = SubterraneanAudit(
        tunnel_volume_m3=round(tunnel_vol_m3, 1),
        cavern_volume_m3=round(cavern_vol_m3, 1),
        perimeter_leveling_volume_m3=round(leveling_vol_m3, 1),
        total_subterranean_excavation_m3=round(total_exc_m3, 1),
        volume_scale_applied=round(volume_scale, 2),
        ventilation_efficiency=round(vent_eff, 3),
        tunnel_excavation_years=round(tunnel_years, 2),
        cavern_excavation_years=round(cavern_years, 2),
        leveling_prep_years=round(leveling_years, 2),
        total_subterranean_years=round(total_sub_years, 2),
        critical_path_delay_years=round(critical_path_delay, 2),
        crown_overburden_mpa=round(sigma_v_mpa, 2),
        crown_pillar_fos=round(crown_fos, 2),
        subterranean_copper_tonnes=round(sub_copper_t, 2),
        subterranean_lamp_fuel_kt=round(sub_lamp_fuel_kt, 3),
        peak_underground_workers=int(math.ceil(peak_ug_workers)),
        governing_underground_constraint=gov_name,
    )
    gate_g8 = GateResult(
        gate_id="G8",
        name="Subterranean Tunneling, Bedrock Leveling & Crown-Pillar Stability (Optional Toggle)",
        status=g8_status,
        min_margin=round(min_margin, 4),
        governing_equation="T_sub(headings, vent) + T_level <= T_max AND Crown_Pillar_FoS >= 1.20",
        worst_elevation_m=round(-sw.crown_pillar_depth_m, 2),
        worst_course=0,
        details={
            "tunnel_volume_m3": audit.tunnel_volume_m3,
            "cavern_volume_m3": audit.cavern_volume_m3,
            "total_subterranean_years": audit.total_subterranean_years,
            "leveling_prep_years": audit.leveling_prep_years,
            "critical_path_delay_years": audit.critical_path_delay_years,
            "ventilation_efficiency": audit.ventilation_efficiency,
            "crown_pillar_fos": audit.crown_pillar_fos,
            "volume_scale_applied": audit.volume_scale_applied,
        },
        violations=g8_violations,
    )
    return audit, gate_g8
