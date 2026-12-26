"""Engine 2 coupled upstream supply network, consumables, labor regimes & 365-day fauna (v2).

Simulator v2 upgrades (from 3-agent adversarial red-team audit):
1. Cross-site granite volume & critical-path deadline derived directly from site.megaliths
   (automatically zero for Djoser, Meidum, Red, and limestone-only Baalbek!)
2. Ramp retaining-wall masonry & earthworks labor explicitly charged to quarry, copper & headcount
3. Quarry-to-base haulers, uphill water carriers (tafla wetting + hydration + mortar), and
   rope-makers (plant-fiber fatigue tonnage) included in workforce closure
4. Stockpile + annual smelting copper model (fixes perverse 'slow down to pass' incentive) +
   peak simultaneous Year 1-7 copper burn telemetry
5. Camp baking/cooking/brewing + chisel re-forging charcoal fuel added to biomass fuel budget
   (and mortar volume decoupled from bedrock_corner void uncertainty)
6. Simultaneous Akhet harbor congestion accounting for Tura + granite + grain + gypsum + timber
7. Same 2nd-shift multiplier as Engine 1 (two_shift_daily_multiplier) & timber accounting per unique (rig, face, track).
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import TYPE_CHECKING

from pyramids.core.conditions import soft
from pyramids.core.invariants import check_mass_conservation, check_non_negative
from pyramids.core.schemas import (
    ConstructionPlan,
    CornerLiteral,
    EdgeType,
    Engine2Report,
    GateResult,
    GateStatus,
    PrimitiveSet,
    SiteDossier,
)
from pyramids.engine2.quarry import check_quarry_stone
from pyramids.engine2.schedule import (
    BuildSchedule,
    cut_with_levels_opening,
    level_crew,
    stone_need_by_course,
)

Corner = CornerLiteral

if TYPE_CHECKING:
    from pyramids.engine1.gates import Engine1Metrics


SPARE_BOAT_CREWS = 1  # above the fewest that can ship the casing in time (v4.21, unsourced)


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
        year_round_camp_fraction=0.55,
    )


def evaluate_engine2_supply(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    engine1: Engine1Metrics,
    corner: Corner = "central",
    bedrock_corner: Corner = "central",
    extra_copper_tonnes: float = 0.0,
    extra_biomass_fuel_kt: float = 0.0,
    extra_direct_workers: int = 0,
    reused_leveling_stone_m3: float = 0.0,
    extra_schedule_delay_years: float = 0.0,
    extra_timber_m3: float = 0.0,
) -> tuple[Engine2Report, GateResult, BuildSchedule]:
    """Evaluate coupled upstream quarry, barge, consumables, labor, and fauna closure (Gate G7)."""
    ec = primitives.engine  # uncited engine judgement constants (evidence/engine-constants.yaml)
    da = plan.disputed_assumptions
    profile = labor_regime_factors(da.labor_regime)
    work_days_yr = da.working_days_per_year
    shifts = da.shifts_per_day
    # Open-air quarrying loses the same night efficiency as hauling, so both engines read one constant.
    daily_shift_mult = 1.0 if shifts == 1 else ec.two_shift_daily_multiplier.central
    # v2.7: Decouple novel_stone_manipulation (cast/softened limestone) from hardened_alloy_mechanical!
    has_hardened_tech = "hardened_alloy_mechanical" in da.allowed_tech_tiers

    # 1. Net core, casing, and ramp retaining-wall stone volumes (with rework & kerf waste)
    rho_core = site.core_density_kg_m3.pick(corner)
    rho_casing = site.casing_density_kg_m3.pick(corner)

    v_masonry = site.net_masonry_volume_m3(bedrock_corner, bedrock_corner)
    v_casing = sum(c.casing_volume_m3 for c in site.courses)
    v_core = max(0.0, v_masonry - v_casing)
    rework_mult = 1.0 + profile.breakage_rework_rate
    cast_frac = (
        0.65
        if da.stone_form == "partial_cast_core"
        else 1.0
        if da.stone_form == "full_cast_limestone"
        else 0.0
    )
    # Dressed-stone ramp retaining walls must also be quarried; reused leveling stone offsets local core extraction!
    # and so does ramp stone laid again as upper core (v4.5)
    v_core_net_quarry = max(0.0, v_core - reused_leveling_stone_m3 - engine1.reused_ramp_stone_m3)
    v_core_to_extract = (v_core_net_quarry + engine1.ramp_masonry_volume_m3) * rework_mult
    # v2.7 Modeling Dissent fix (Wildcard #5): soft disaggregated marl/rubble for cast geopolymer digs ~2x faster than ashlar!
    v_core_ashlar_equiv = max(
        0.0,
        (v_core_net_quarry * ((1.0 - cast_frac) + 0.50 * cast_frac) + engine1.ramp_masonry_volume_m3)
        * rework_mult,
    )
    v_casing_to_extract = v_casing * rework_mult
    waste_share = 0.12
    core_waste_m3 = v_core_to_extract * waste_share
    # Stone in a rubble ramp: quarry waste first, the rest is dug at half the labour of blocks (as soft rubble above)
    rubble_rock_m3 = (
        engine1.ramp_rubble_volume_m3
        * primitives.rubble_ramp_stone_fraction.pick(corner)
        * primitives.ramp_fill_density_kg_m3.pick(corner)
        / rho_core
    )
    rubble_dug_m3 = max(0.0, rubble_rock_m3 - core_waste_m3)
    v_core_ashlar_equiv += 0.50 * rubble_dug_m3
    casing_waste_m3 = v_casing_to_extract * waste_share

    check_mass_conservation(
        sourced_kg=(v_core_to_extract + core_waste_m3) * rho_core
        + (v_casing_to_extract + casing_waste_m3) * rho_casing,
        placed_kg=(v_core_net_quarry + engine1.ramp_masonry_volume_m3) * rho_core + v_casing * rho_casing,
        waste_kg=(core_waste_m3 + (v_core_to_extract - (v_core_net_quarry + engine1.ramp_masonry_volume_m3)))
        * rho_core
        + (casing_waste_m3 + (v_casing_to_extract - v_casing)) * rho_casing,
        recycled_kg=0.0,
        disposed_kg=0.0,
    )

    # 2. Local Quarry Linear Working-Face Concurrency (same 2nd-shift multiplier as Engine 1)
    local_q = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    base_face_m = local_q.max_working_face_m if local_q else 900.0
    eff_face_m = base_face_m * (1.0 + ec.extra_bench_face_gain.central * (da.quarry_active_benches - 1))
    max_face_quarrymen_per_shift = int(eff_face_m * ec.quarrymen_per_m_face.central)
    workforce_quarry_cap = max(100, int(da.peak_workforce * 0.30))
    # Total daily quarryman headcount across shifts (2nd shift adds real people!)
    active_quarrymen_per_shift = min(max_face_quarrymen_per_shift, workforce_quarry_cap // shifts)
    active_quarrymen_total = active_quarrymen_per_shift * shifts

    m3_per_worker_day = primitives.limestone_quarry_m3_per_worker_day.pick(corner)
    shift_scale = (da.effective_shift_hours / 8.5) * (0.50 + 0.50 * profile.power_multiplier)
    quarry_m3_per_day = max(
        1.0, active_quarrymen_per_shift * daily_shift_mult * m3_per_worker_day * shift_scale
    )
    full_pace_years = v_core_ashlar_equiv / (quarry_m3_per_day * work_days_yr)
    # A level opens once the one above it has moved back by a working strip (v4.29)
    men_by_levels = [
        min(
            int(base_face_m * (1.0 + ec.extra_bench_face_gain.central * k) * ec.quarrymen_per_m_face.central),
            workforce_quarry_cap // shifts,
        )
        for k in range(da.quarry_active_benches)
    ]
    pace_by_levels = [n / max(active_quarrymen_per_shift, 1) for n in men_by_levels]
    # Its volume is rock, the pace is usable stone (v4.30)
    strip_m3 = base_face_m * ec.quarry_level_width_m.central * ec.quarry_level_height_m.central
    strip_m3 /= 1.0 + waste_share
    level_gap_years = strip_m3 / (pace_by_levels[0] * quarry_m3_per_day * work_days_yr)
    quarry_years = sum(cut_with_levels_opening([full_pace_years], pace_by_levels, level_gap_years))

    # Course order (v4.16): no course is finished before its own stone is cut
    core_by_course = [w.core_m3 for w in engine1.course_work]
    core_scale = v_core / max(sum(core_by_course), 1.0)
    ramp_equiv_m3 = engine1.ramp_masonry_volume_m3 * rework_mult + 0.50 * rubble_dug_m3
    core_equiv = rework_mult * ((1.0 - cast_frac) + 0.50 * cast_frac)
    stone_need = stone_need_by_course(
        [v * core_scale * core_equiv for v in core_by_course],
        engine1.ramp_growth_m3,
        ramp_equiv_m3,
        [(first, m3 * core_equiv) for first, m3 in engine1.reuse_credits],
        reused_leveling_stone_m3 * core_equiv,
    )
    schedule = BuildSchedule(
        lift_years=tuple(w.lift_days / work_days_yr for w in engine1.course_work),
        stone_years=tuple(
            cut_with_levels_opening(
                [v / (quarry_m3_per_day * work_days_yr) for v in stone_need], pace_by_levels, level_gap_years
            )
        ),
        pause_years=engine1.pause_years,
        head_start_years=engine1.serial_ramp_build_years,
    )
    is_quarry_bound = float(schedule.bulk_years()) > engine1.bulk_stacking_years + 0.01
    # Dedicated quarry-to-base overland haulers (v3.2: billed by actual work-energy conservation with
    # 1.7x return-walk/rigging overhead — closes 4x under-billing artifact in Desert Minimalist!)
    # Haulers keep up with the quarry: all core and ramp stone, for as long as it is being cut (v4.16)
    daily_q_vol = (v_core_net_quarry + engine1.ramp_masonry_volume_m3 + rubble_rock_m3) / max(
        full_pace_years * work_days_yr, 1.0
    )
    local_q_s = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    q_dist_m = engine1.quarry_haul_m
    q_rise_m = max(0.0, local_q_s.elevation_below_base_m if local_q_s else 15.0)
    daily_q_work_j = daily_q_vol * rho_core * 9.81 * (q_rise_m + 0.18 * q_dist_m)
    p_hum_q_w = primitives.human_sustained_power_w.pick(corner) * profile.power_multiplier
    shift_net_s_q = (
        da.effective_shift_hours
        * 3600.0
        * (
            ec.shift_productive_frac_1shift.central
            if da.shifts_per_day == 1
            else ec.shift_productive_frac_2shift.central
        )
    )
    energy_q_haulers = int(
        math.ceil((ec.quarry_haul_overhead.central * daily_q_work_j) / max(p_hum_q_w * shift_net_s_q, 1.0e5))
    )
    quarry_haul_workers = max(int(math.ceil(daily_q_vol * 0.45)), energy_q_haulers)
    # Explicit ramp earthworks & masonry wall builders (closes phantom peak_workforce*0.08 cheat!)
    # The same crew that sets the build time in G6 is billed here at its peak
    earthworks_workers = engine1.earthwork_crew
    # Peak headcount: the busiest course at the pace it is really built (v4.16), with the crew kept as even as
    # a small delay allows (v4.17). Quarry crews stay until the last stone is cut, ramp builders until the last
    # ramp stone is laid.
    stone_cutters = int(active_quarrymen_total * 1.30)  # with their helpers
    quarry_people = stone_cutters + quarry_haul_workers
    quarry_end = quarry_years - schedule.head_start_years
    last_ramp_course = max((i for i, v in enumerate(engine1.ramp_growth_m3) if v > 0.0), default=-1)
    stack_pool = int(da.peak_workforce * ec.stack_workforce_frac.central)
    granite_courses = {min(g.enclosing_course_min, len(site.courses)) - 1 for g in site.megaliths}

    rising_granite = plan.granite_rises_with_building
    handover_m = plan.megalith_plan.handover_elevation_m
    rising_top_m = max((m.elevation_z_m for m in site.megaliths), default=0.0) if rising_granite else -1.0

    def stacking_people(i: int, laying_days: float) -> int:
        work = engine1.course_work[i]
        n = work.people(work.n_blocks / laying_days, shifts, stack_pool)
        # Ballast is carried back up only while a counterweight runs, and at its pace (v4.20)
        n += math.ceil(0.60 * work.ballast_people * min(1.0, work.lift_days / laying_days))
        if rising_granite:
            row = site.courses[i]
            at_work = row.z_top_m > handover_m and row.z_bottom_m < rising_top_m
            n += engine1.raising_crew * shifts if at_work else 0
            # The haulers of the delivery ramp work while the beams arrive (v4.30)
            arrives = row.z_top_m > handover_m >= row.z_bottom_m
            return max(n, engine1.granite_crew) if arrives else n
        return max(n + engine1.granite_ballast_people, engine1.granite_crew) if i in granite_courses else n

    def people_at_work(i: int, laying_days: float, start_years: float) -> int:
        return (
            stacking_people(i, laying_days)
            + (quarry_people if start_years < quarry_end else 0)
            + (earthworks_workers if i <= last_ramp_course else 0)
        )

    # 3. Seasonal Nile Barge Network for Tura casing + Aswan granite (auto-scales to 0 if no casing)
    inundation_months = (
        3.5
        if da.nile_access == "khufu_branch_seasonal"
        else 9.0
        if da.nile_access == "year_round_canal"
        else 8.0
    )
    annual_m3_per_phyle = 220.0 * inundation_months
    max_harbor_phyles = 28 if da.nile_access == "khufu_branch_seasonal" else 45

    def barge_fleet(bulk_years: float) -> tuple[float, int, float]:
        """Years aimed for, crews and years needed to ship the casing."""
        aim = max(5.0, min(da.max_duration_years * 0.85, bulk_years))
        if v_casing_to_extract <= 1.0:
            return aim, 0, 0.0
        crews = min(
            max(1, math.ceil(v_casing_to_extract / max(annual_m3_per_phyle * aim, 1.0))) + SPARE_BOAT_CREWS,
            max_harbor_phyles,
        )
        return aim, crews, v_casing_to_extract / max(crews * annual_m3_per_phyle, 1.0)

    granite_megs = [m for m in site.megaliths if "granite" in m.lithology.lower()]
    has_granite = len(granite_megs) > 0
    # 4. Cross-Site Granite Cutting/Dressing & Course-Span Critical-Path Deadline (v2.1!)
    # Uses explicit per-element dressed_face_fraction, saw_fraction, dressing_depth_cm & course span
    # [enclosing_course_min, enclosing_course_max] so casing bands aren't serialized before Course 2.
    saw_rate = primitives.copper_saw_granite_cm3_per_hr.pick(corner) * profile.power_multiplier
    pound_rate = primitives.dolerite_pound_granite_cm3_per_hr.pick(corner) * profile.power_multiplier
    if has_hardened_tech:
        saw_rate *= 10.0
        pound_rate *= 5.0
        cu_loss_g_cm3 = primitives.copper_loss_g_per_cm3_granite.pick(corner) * 0.1
    else:
        cu_loss_g_cm3 = primitives.copper_loss_g_per_cm3_granite.pick(corner)

    granite_saw_cm3 = 0.0
    granite_pound_cm3 = 0.0
    granite_pre_items: list[tuple[int, float]] = []  # (target_course, worker_hrs)
    granite_post_place_hrs = 0.0
    for m in granite_megs:
        sa_m2 = (
            m.count
            * 2.0
            * (m.length_m * m.width_m + m.length_m * m.height_m + m.width_m * m.height_m)
            * m.dressed_face_fraction
        )
        worked_cm3 = sa_m2 * (m.dressing_depth_cm * 1.0e4) * rework_mult
        m_saw = worked_cm3 * m.saw_fraction
        m_pound = worked_cm3 * (1.0 - m.saw_fraction)
        granite_saw_cm3 += m_saw
        granite_pound_cm3 += m_pound
        m_hrs = (m_saw / max(saw_rate, 0.1)) * 2.0 + (m_pound / max(pound_rate, 0.1))
        if m.dressed_top_down_after_placement:
            granite_post_place_hrs += m_hrs
        else:
            target_c = (
                m.enclosing_course_max if m.enclosing_course_max is not None else m.enclosing_course_min
            )
            if rising_granite:  # it must be ready when the building passes the handover height (v4.29)
                joins = next((c.course for c in site.courses if c.z_top_m > handover_m), len(site.courses))
                target_c = min(target_c, joins)
            granite_pre_items.append((target_c, m_hrs))

    granite_pre_place_hrs = sum(h for _, h in granite_pre_items)
    granite_worker_hrs = granite_pre_place_hrs + granite_post_place_hrs
    granite_worker_years = granite_worker_hrs / max(work_days_yr * da.effective_shift_hours, 1.0)
    granite_post_worker_years = granite_post_place_hrs / max(work_days_yr * da.effective_shift_hours, 1.0)

    granite_specialists = 0
    if has_granite:
        max_granite_specialists = 1200 if has_hardened_tech else 450
        # Derive specialist pool from active site scale (prevents free buffs from peak_workforce cap inflation!)
        active_wf_basis = min(da.peak_workforce, max(int(engine1.peak_total_stacking_workers * 1.8), 9000))
        granite_specialists = min(max_granite_specialists, max(80, int(active_wf_basis * 0.05)))
    granite_prep_years = granite_worker_years / max(granite_specialists, 1)

    head_start = schedule.head_start_years

    def granite_stall(ends: list[float]) -> float:
        """Years the build waits for granite, given the end of every course."""
        # Evaluate cumulative granite schedule at each enclosing-course milestone!
        # (Khufu Course 50 King's Chamber beams enforce their Course-50 deadline;
        # Menkaure Courses 1-22 granite casing spans up to Course 22 instead of stalling at Course 2!)
        worst = 0.0
        cum_hrs = 0.0
        for target_c, m_hrs in sorted(granite_pre_items, key=lambda item: item[0]):
            cum_hrs += m_hrs
            cum_yrs = cum_hrs / max(work_days_yr * da.effective_shift_hours * granite_specialists, 1.0)
            # Two years of preparation, the first ramp (v4.30), and the time until laying reaches the course
            worst = max(worst, cum_yrs - 2.0 - head_start - (ends[target_c - 2] if target_c > 1 else 0.0))
        return worst + granite_post_worker_years / max(granite_specialists, 1)

    def whole_build(s: BuildSchedule) -> float:
        bulk = float(s.bulk_years())
        return (
            max(bulk, barge_fleet(bulk)[2])
            + engine1.granite_campaign_years
            + granite_stall(s.plain_course_ends())
            + ec.temp_finish_serial_frac.central * engine1.temp_works_and_finishing_years
            + engine1.transition_years
            + extra_schedule_delay_years
        )

    # Only time to spare is used: nobody misses the deadline to save people. Waiting for granite and barges
    # counts (v4.18). A plan that misses the deadline anyway is reported with the even crew.
    laying_years = float(schedule.bulk_years())
    spare_years = da.max_duration_years - whole_build(schedule)
    levelling_years = ec.levelling_delay_share.central * laying_years
    if spare_years > 0.0:
        levelling_years = min(levelling_years, spare_years)
    schedule, busiest, peak_i = level_crew(schedule, work_days_yr, people_at_work, levelling_years)
    peak_course = engine1.course_work[peak_i].course
    bulk_in_order = float(schedule.bulk_years())
    course_ends = schedule.plain_course_ends()
    peak_start = course_ends[peak_i - 1] if peak_i > 0 else 0.0
    stacking_at_peak = stacking_people(
        peak_i, max((course_ends[peak_i] - peak_start - engine1.pause_years[peak_i]) * work_days_yr, 1e-9)
    )
    # Who is at work in that busiest stretch; the three parts add up to ``busiest``
    cutting_at_peak = peak_start < quarry_end
    ramps_at_peak = peak_i <= last_ramp_course
    laying_at_peak = (
        busiest - (quarry_people if cutting_at_peak else 0) - (earthworks_workers if ramps_at_peak else 0)
    )
    # Quarry and ramp builders at work before the first course (v4.17)
    if schedule.head_start_years > 0.0 and quarry_people + earthworks_workers > busiest:
        busiest = quarry_people + earthworks_workers
        cutting_at_peak, ramps_at_peak, laying_at_peak = True, True, 0

    target_barge_years, deployed_phyles, tura_barge_years = barge_fleet(bulk_in_order)
    barge_workers = deployed_phyles * 40 + (160 if has_granite else 0)

    eff_bulk_pre_stall = max(bulk_in_order, tura_barge_years)
    granite_stall_years = granite_stall(course_ends)

    # Consistent unbundled transition_years + optional subterranean critical-path delay across G7 & report!
    coupled_total_years = whole_build(schedule)

    # 5. Copper Budget: Treasury Stockpile + Annual Smelting Inflow (reused leveling stone NOT double-charged!)
    quarried_limestone_m3 = (
        v_core_net_quarry * (1.0 - cast_frac) + v_casing + engine1.ramp_masonry_volume_m3
    ) * rework_mult
    cu_granite_t = (granite_saw_cm3 * cu_loss_g_cm3) / 1e6
    cu_limestone_t = (quarried_limestone_m3 * 0.025) / 1e3
    copper_loss_tonnes = cu_granite_t + cu_limestone_t + extra_copper_tonnes
    annual_copper_loss_t = copper_loss_tonnes / max(coupled_total_years, 1.0)
    peak_annual_copper_t = (cu_granite_t / max(granite_prep_years, 1.0) if has_granite else 0.0) + (
        cu_limestone_t / max(eff_bulk_pre_stall, 1.0)
    )
    copper_annual_cap = 50.0 if has_hardened_tech else site.regional_copper_annual_ceiling_t
    copper_stockpile = 200.0 if has_hardened_tech else site.regional_copper_stockpile_t
    # Total supply available over 2-yr pre-build + project duration
    copper_budget_limit_t = copper_stockpile + copper_annual_cap * (coupled_total_years + 2.0)

    # 6. Structural Timber Budget (ALL lanes billed, scaled by TRUE ground-to-crest height per face!)
    lower_ramp_z_by_face: dict[str, float] = {}
    for p in plan.lifting_phases:
        if p.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
            z_p_top = site.courses[p.course_end - 1].z_top_m
            for f in p.active_faces:
                lower_ramp_z_by_face[f] = max(lower_ramp_z_by_face.get(f, 0.0), z_p_top)

    unique_rig_tracks: dict[tuple[str, str | None, str, int], float] = {}
    declared_rig_timber_m3 = 0.0
    rig_phase_extensions = 0
    for p in plan.lifting_phases:
        if p.edge_type in (
            EdgeType.NOVEL_EDGE,
            EdgeType.COUNTERWEIGHT,
            EdgeType.ROLLING_CRADLE,
            EdgeType.FLANK_TRACK,
        ):
            n_tracks = max(1, p.parallel_tracks_per_face * p.lanes_up)
            z_top_p = site.courses[p.course_end - 1].z_top_m
            z_bot_p = site.courses[p.course_start - 1].z_bottom_m
            declared = (
                plan.get_novel_assumption(p.novel_assumption_ref).quantitative_params.timber_m3_per_line
                if p.novel_assumption_ref
                else None
            )
            if declared is not None:
                declared_rig_timber_m3 += declared * n_tracks * len(p.active_faces)
                continue
            for face in p.active_faces:
                # Ground-fed tracks on faces without a lower ramp pay full z_top height (v2.4 P0 fix!)
                dh_face = max(z_top_p - z_bot_p, z_top_p - lower_ramp_z_by_face.get(face, 0.0))
                h_scale = min(2.2, max(0.7, dh_face / 65.0))
                for t_idx in range(n_tracks):
                    key = (p.edge_type.value, p.novel_assumption_ref, face, t_idx)
                    if key in unique_rig_tracks:
                        rig_phase_extensions += 1
                        unique_rig_tracks[key] = max(unique_rig_tracks[key], h_scale)
                    else:
                        unique_rig_tracks[key] = h_scale

    # v2.7: Bill timber lock-gate carpentry & caisson shoring on WATER_LOCK phases!
    water_lock_timber: dict[str, float] = {}
    for p in plan.lifting_phases:
        if p.edge_type == EdgeType.WATER_LOCK:
            z_top_p = site.courses[p.course_end - 1].z_top_m
            for face in p.active_faces:
                shafts = max(1, p.lanes_up + p.lanes_down) * p.parallel_tracks_per_face
                timber = 450.0 * min(2.2, max(0.7, z_top_p / 65.0)) * shafts
                water_lock_timber[face] = max(water_lock_timber.get(face, 0.0), timber)
    water_lock_timber_m3 = sum(water_lock_timber.values())

    is_meg_lever_inch = (
        plan.megalith_plan.final_lift_mechanism == EdgeType.NOVEL_EDGE
        and plan.megalith_plan.novel_assumption_ref is not None
        and plan.get_novel_assumption(plan.megalith_plan.novel_assumption_ref).quantitative_params.drive_mode
        in ("lever_inching", "rise_with_building")
    )
    meg_rig_timber_m3 = (
        250.0
        if site.megaliths and is_meg_lever_inch
        else (
            1200.0
            if site.megaliths
            and plan.megalith_plan.final_lift_mechanism in (EdgeType.COUNTERWEIGHT, EdgeType.NOVEL_EDGE)
            else 0.0
        )
    )
    rig_timber_scale = 0.65 if has_hardened_tech else 1.0
    timber_m3_required = (
        v_masonry * 0.004
        + engine1.total_temp_fill_m3 * 0.005
        + extra_timber_m3
        + rig_timber_scale
        * (
            sum(unique_rig_tracks.values()) * 2800.0
            + declared_rig_timber_m3
            + rig_phase_extensions * 700.0
            + meg_rig_timber_m3
            + water_lock_timber_m3
        )
    )
    timber_ceiling_m3 = (
        120000.0 if da.climate_regime == "green_sahara_wet" else site.regional_timber_ceiling_arid_m3
    )

    # 7. Rope Wear & Replacement Tonnage (plant-fiber fatigue; Roman rigs still wear hemp hawsers at 0.5x!)
    rope_wear_scale = 0.50 if has_hardened_tech else 1.0
    rope_wear_tonnes = rope_wear_scale * (engine1.rope_work_km_blocks * 1000.0 * 2.0) / (750.0 * 1000.0)
    rope_maker_workers = int(math.ceil((rope_wear_tonnes / max(coupled_total_years, 1.0)) * 2.2))

    # 8. Workforce Closure: Quarry + Dressing + Granite + Earthworks + Quarry-Haul + Stacking + Barges + Support
    dressing_workers = (
        max(200, int((v_casing_to_extract / max(target_barge_years * work_days_yr, 1.0)) * 22.0))
        if v_casing_to_extract > 1.0
        else 0
    )
    quarry_and_dress_total = (
        active_quarrymen_total
        + dressing_workers
        + granite_specialists
        + quarry_haul_workers
        + int(active_quarrymen_total * 0.30)
    )
    direct_workers = busiest + dressing_workers + granite_specialists + barge_workers + extra_direct_workers

    # Draft animal forage & water (365-day upkeep)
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
    # v3.2: Include pack-donkey drovers (1 drover per 5 donkeys; closes 28-people-for-550-donkeys bug!)
    animal_support_workers = (
        int(math.ceil((daily_forage_t * 1000.0) / 80.0)) + n_el * 2 + n_ox // 4 + math.ceil(n_donk / 5.0)
    )

    # Mortar decoupled from bedrock_corner void uncertainty (fixed 6% of v_core!)
    mortar_m3 = v_core * 0.06
    mortar_kt = (mortar_m3 * 1800.0) / 1e6
    daily_mortar_water_m3 = (mortar_kt * 1000.0 * 0.20) / max(eff_bulk_pre_stall * work_days_yr, 1.0)
    # Uphill tafla ramp wetting water (~4 L/m2/day arid evaporation vs ~1.5 L/m2/day wet)
    evap_l_m2 = 0.004 if da.climate_regime == "late_ahp_arid" else 0.0015
    daily_tafla_water_m3 = engine1.ramp_surface_area_m2 * evap_l_m2

    # Preliminary support + uphill water carriers + rope makers
    water_l_per_day = primitives.human_water_l_per_day.pick(corner)
    prelim_headcount = direct_workers * (1.0 + 0.18 + profile.guard_overseer_fraction)
    daily_human_water_m3_est = (prelim_headcount * water_l_per_day) / 1000.0
    daily_total_water_m3 = (
        daily_human_water_m3_est + daily_animal_water_m3 + daily_tafla_water_m3 + daily_mortar_water_m3
    )
    # Donkeys carry ~120 L/day uphill; remaining water carried by human water-bearers (~300 L/day)
    human_water_m3_to_carry = max(0.0, daily_total_water_m3 - n_donk * 0.12)
    water_carrier_workers = int(math.ceil(human_water_m3_to_carry / 0.30))

    # v3.2: Realistic on-site camp & auxiliary trades support (0.28 covers bakers, brewers, mortar-mixers/
    # porters, track/sledge carpenters, tool-runners & camp logistics — still excludes agricultural hinterland!)
    support_ratio = ec.camp_support_ratio.central + profile.guard_overseer_fraction
    support_and_guards = int(math.ceil(direct_workers * support_ratio))
    total_support = support_and_guards + animal_support_workers + water_carrier_workers + rope_maker_workers
    peak_headcount_required = direct_workers + total_support
    headcount_by_job = {
        "cutting_stone": stone_cutters if cutting_at_peak else 0,
        "hauling_to_the_site": quarry_haul_workers if cutting_at_peak else 0,
        "raising_and_laying": laying_at_peak,
        "building_ramps": earthworks_workers if ramps_at_peak else 0,
        "dressing_casing": dressing_workers,
        "working_granite": granite_specialists,
        "boats": barge_workers,
        "underground": extra_direct_workers,
        "camp_and_guards": support_and_guards,
        "water_ropes_animals": animal_support_workers + water_carrier_workers + rope_maker_workers,
    }

    kcal_per_day = primitives.human_kcal_per_day.pick(corner)
    daily_human_food_mkcal = (peak_headcount_required * kcal_per_day) / 1e6
    daily_human_water_m3 = (peak_headcount_required * water_l_per_day) / 1000.0
    daily_total_water_m3 = (
        daily_human_water_m3 + daily_animal_water_m3 + daily_tafla_water_m3 + daily_mortar_water_m3
    )

    # 9. Total Biomass Fuel Budget: Mortar Kilns + Camp Baking/Cooking + Copper Re-Forging Charcoal
    mortar_kiln_fuel_kt = mortar_kt * 0.45 * 0.16
    if da.stone_form in ("partial_cast_core", "full_cast_limestone"):
        # 900 C CaO lime calcination needs charcoal/hardwood (~1.1 kg dry wood-eq per kg CaO vs 150 C gypsum!)
        cast_mass_kt = (v_core * rho_core * cast_frac) / 1e6
        mortar_kiln_fuel_kt += cast_mass_kt * 0.05 * 1.10

    # Camp cooking/baking/brewing (~0.70 kg dry wood/dung/reeds per camp-worker-day, using year_round_camp_fraction!)
    # v3.2: 2-shift twilight/night illumination bills torch/lamp fuel (~0.18 kg wood-eq per worker-day on 2nd shift)
    night_torch_kg = 0.18 if da.shifts_per_day == 2 else 0.0
    camp_cooking_fuel_kt = (
        peak_headcount_required
        * profile.year_round_camp_fraction
        * 365.0
        * coupled_total_years
        * (0.70 + night_torch_kg)
    ) / 1e6
    # Chisel annealing braziers & smelting charcoal (~0.20 kt dry wood-eq per tonne copper worn)
    copper_forging_fuel_kt = copper_loss_tonnes * 0.20
    # External fuel paid for fuel-powered NOVEL_EDGE rigs (closes free external_fuel_paid loophole!)
    uses_ext_fuel = any(
        na.quantitative_params.energy_reset_mode == "external_fuel_paid" for na in plan.novel_assumptions
    )
    ext_rig_fuel_kt = 25.0 if uses_ext_fuel else 0.0
    camp_and_forging_fuel_kt = (
        camp_cooking_fuel_kt + copper_forging_fuel_kt + ext_rig_fuel_kt + extra_biomass_fuel_kt
    )
    total_biomass_fuel_kt = mortar_kiln_fuel_kt + camp_and_forging_fuel_kt
    fuel_ceiling_kt = site.regional_fuel_ceiling_arid_kt if da.climate_regime == "late_ahp_arid" else 350.0

    # 10. Simultaneous Giza Harbor Akhet Cargo Load (Tura + grain + gypsum + timber + granite)
    annual_tura_kt = (v_casing_to_extract * rho_casing / 1e6) / max(coupled_total_years, 1.0)
    annual_grain_kt = (peak_headcount_required * 1.1 * 365.0) / 1e6 + annual_forage_kt * 0.5
    annual_gypsum_fuel_kt = (mortar_kt * 0.45 + total_biomass_fuel_kt * 0.40) / max(coupled_total_years, 1.0)
    annual_timber_kt = (timber_m3_required * 0.55 / 1000.0) / max(coupled_total_years, 1.0)
    total_harbor_kt_yr = annual_tura_kt + annual_grain_kt + annual_gypsum_fuel_kt + annual_timber_kt
    kt_per_phyle_yr = (550.0 * inundation_months) / 1000.0
    harbor_phyle_equivalents = total_harbor_kt_yr / max(kt_per_phyle_yr, 0.1)

    check_non_negative(
        quarry_m3_per_day=quarry_m3_per_day,
        mortar_kt=mortar_kt,
        copper_loss_tonnes=copper_loss_tonnes,
        daily_forage_t=daily_forage_t,
    )

    # 11. Evaluate Gate G7
    g7_violations: list[str] = []
    margins: list[tuple[float, str]] = []

    q_margin = (da.max_duration_years - quarry_years) / max(da.max_duration_years, 1.0)
    margins.append((q_margin, "giza_quarry_working_face"))
    if quarry_years > da.max_duration_years:
        g7_violations.append(
            f"Local quarry ({quarry_m3_per_day:.0f} m3/day across {da.quarry_active_benches} benches, "
            f"incl. {engine1.ramp_masonry_volume_m3:,.0f} m3 ramp masonry) needs {quarry_years:.1f} yr "
            f"> {da.max_duration_years:.1f} yr limit"
        )

    if tura_barge_years > 0.0:
        b_margin = (da.max_duration_years - tura_barge_years) / max(da.max_duration_years, 1.0)
        margins.append((b_margin, "tura_seasonal_barge_fleet"))
        if tura_barge_years > da.max_duration_years:
            g7_violations.append(
                f"Casing barge fleet ({deployed_phyles} phyles x {inundation_months:.1f} mo/yr) "
                f"needs {tura_barge_years:.1f} yr > {da.max_duration_years:.1f} yr limit"
            )

    if v_casing_to_extract > 1.0:
        hb_margin = (max_harbor_phyles - harbor_phyle_equivalents) / max_harbor_phyles
        margins.append((hb_margin, "akhet_harbor_berth_congestion"))
        if harbor_phyle_equivalents > max_harbor_phyles:
            g7_violations.append(
                soft(
                    f"Total Akhet harbor cargo ({total_harbor_kt_yr:.1f} kt/yr = {harbor_phyle_equivalents:.1f} "
                    f"phyle-eq) exceeds harbor berth ceiling ({max_harbor_phyles})"
                )
            )

    wf_margin = (da.peak_workforce - peak_headcount_required) / max(da.peak_workforce, 1)
    margins.append((wf_margin, "total_site_workforce_cap"))
    if peak_headcount_required > da.peak_workforce:
        g7_violations.append(
            f"Coupled headcount ({peak_headcount_required:,} incl. {earthworks_workers:,} earthworks & "
            f"{total_support:,} support/water/guards) exceeds peak_workforce cap ({da.peak_workforce:,})"
        )

    forage_ceiling_kt = 40.0 if da.climate_regime == "green_sahara_wet" else site.regional_forage_ceiling_kt
    if annual_forage_kt > 0.1:
        f_margin = (forage_ceiling_kt - annual_forage_kt) / forage_ceiling_kt
        margins.append((f_margin, "365day_animal_forage_supply"))
        if annual_forage_kt > forage_ceiling_kt:
            g7_violations.append(
                soft(
                    f"365-day draft-animal forage ({annual_forage_kt:.1f} kt/yr) exceeds "
                    f"{da.climate_regime} local supply ceiling ({forage_ceiling_kt:.1f} kt/yr)"
                )
            )

    fuel_margin = (fuel_ceiling_kt - total_biomass_fuel_kt) / fuel_ceiling_kt
    margins.append((fuel_margin, "total_biomass_fuel_supply"))
    if total_biomass_fuel_kt > fuel_ceiling_kt:
        g7_violations.append(
            soft(
                f"Total biomass fuel ({total_biomass_fuel_kt:.1f} kt: {mortar_kiln_fuel_kt:.1f} kt mortar + "
                f"{camp_and_forging_fuel_kt:.1f} kt camp/forging) exceeds {da.climate_regime} ceiling ({fuel_ceiling_kt:.1f} kt)"
            )
        )

    cu_margin = (copper_budget_limit_t - copper_loss_tonnes) / max(copper_budget_limit_t, 1.0)
    margins.append((cu_margin, "copper_stockpile_and_smelting"))
    if copper_loss_tonnes > copper_budget_limit_t:
        g7_violations.append(
            soft(
                f"Irrecoverable copper wear ({copper_loss_tonnes:.1f} t, peak {peak_annual_copper_t:.1f} t/yr) "
                f"exceeds stockpile+smelting budget ({copper_budget_limit_t:.1f} t)"
            )
        )

    timber_margin = (timber_ceiling_m3 - timber_m3_required) / timber_ceiling_m3
    margins.append((timber_margin, "structural_timber_supply"))
    if timber_m3_required > timber_ceiling_m3:
        g7_violations.append(
            soft(
                f"Structural timber demand ({timber_m3_required:,.0f} m3) exceeds "
                f"{da.climate_regime} supply ceiling ({timber_ceiling_m3:,.0f} m3)"
            )
        )

    coupled_margin = (da.max_duration_years - coupled_total_years) / max(da.max_duration_years, 1.0)
    margins.append((coupled_margin, "coupled_schedule_closure"))
    if coupled_total_years > da.max_duration_years:
        g7_violations.append(
            f"Coupled schedule ({coupled_total_years:.1f} yr incl. {granite_stall_years:.1f} yr granite "
            f"stall & {engine1.transition_years:.1f} yr transitions) exceeds {da.max_duration_years:.1f} yr limit"
        )

    stone = check_quarry_stone(
        plan,
        site,
        v_core_net_quarry,
        engine1.ramp_masonry_volume_m3,
        rework_mult,
        corner,
        bedrock_corner,
        primitives,
        rubble_dug_m3,
        engine1.reused_ramp_stone_m3,
    )
    local = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    if stone is None and local is not None:  # v4.25
        g7_violations.append(
            soft(f"Main quarry '{local.id}': its volume was never measured, so its stone was not checked")
        )
    if stone is not None:
        # Short of the central volume is a warning; short of the high end fails
        stone_margin = stone.central_margin if stone.central_margin >= 0.0 else min(stone.high_margin, 0.0)
        margins.append((stone_margin, "main_quarry_stone_volume"))
        if stone.central_margin < 0.0 <= stone.high_margin:
            g7_violations.append(
                soft(
                    f"Main quarry: the stone needed is {-stone.central_margin * 100:.0f}% more than the measured "
                    f"volume can give; it fits only within the uncertainty of that measurement"
                )
            )
        if stone.high_margin < 0.0:
            g7_violations.append(
                soft(
                    f"Main quarry too small: {stone.need_standing_m3:,.0f} m3 needed while the south ramp blocks "
                    f"{stone.blocked_m3:,.0f} m3, {stone.need_total_m3:,.0f} m3 in total, "
                    f"exceeding {stone.high_m3:,.0f} m3"
                )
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
        name="Coupled Upstream Supply, Consumables & Macro-Logistics",
        status=g7_status,
        min_margin=round(worst_margin, 4),
        governing_equation="Coupled schedule, quarry+ramp masonry, stockpile+smelting Cu, timber, fuel & harbor closure",
        worst_elevation_m=0.0,
        worst_course=1,
        details={
            "quarry_m3_per_day": round(quarry_m3_per_day, 1),
            "quarry_years": round(quarry_years, 2),
            "is_quarry_bound": is_quarry_bound,
            "bulk_years_in_course_order": round(bulk_in_order, 2),
            "peak_headcount_course": peak_course,
            "tura_barge_years": round(tura_barge_years, 2),
            "granite_prep_years": round(granite_prep_years, 2),
            "granite_stall_years": round(granite_stall_years, 2),
            "peak_headcount_required": peak_headcount_required,
            "earthworks_workers": earthworks_workers,
            "copper_loss_tonnes": round(copper_loss_tonnes, 1),
            "copper_budget_limit_tonnes": round(copper_budget_limit_t, 1),
            "peak_annual_copper_loss_tonnes": round(peak_annual_copper_t, 2),
            "timber_m3_required": round(timber_m3_required, 0),
            "rope_wear_tonnes": round(rope_wear_tonnes, 1),
            "total_biomass_fuel_kt": round(total_biomass_fuel_kt, 1),
            "harbor_phyle_equivalents": round(harbor_phyle_equivalents, 1),
            "annual_animal_forage_kt": round(annual_forage_kt, 2),
            **(
                {
                    "south_ramp_foot_from_base_m": round(stone.ramp_foot_from_base_m, 0),
                    "rubble_dug_from_quarry_m3": round(rubble_dug_m3, 0),
                    "ramp_over_quarry_m": round(stone.overlap_m, 0),
                    "quarry_rock_under_ramp_m3": round(stone.blocked_m3, 0),
                    "quarry_stone_needed_with_ramp_m3": round(stone.need_standing_m3, 0),
                    "quarry_stone_needed_total_m3": round(stone.need_total_m3, 0),
                    "quarry_stone_margin_central": round(stone.central_margin, 3),
                }
                if stone is not None
                else {}
            ),
        },
        violations=g7_violations,
    )

    report = Engine2Report(
        quarry_core_m3_per_day=round(quarry_m3_per_day, 1),
        quarry_constrained_years=round(quarry_years, 2),
        is_quarry_bound=is_quarry_bound,
        bulk_years_in_course_order=round(bulk_in_order, 2),
        coupled_total_years=round(coupled_total_years, 4),
        tura_barge_crews_required=deployed_phyles,
        tura_barge_years=round(tura_barge_years, 2),
        granite_cutting_worker_years=round(granite_worker_years, 1),
        granite_prep_years=round(granite_prep_years, 2),
        granite_stall_years=round(granite_stall_years, 2),
        mortar_total_kt=round(mortar_kt, 1),
        mortar_kiln_fuel_kt=round(mortar_kiln_fuel_kt, 1),
        camp_and_forging_fuel_kt=round(camp_and_forging_fuel_kt, 1),
        total_biomass_fuel_kt=round(total_biomass_fuel_kt, 1),
        copper_abrasion_loss_tonnes=round(copper_loss_tonnes, 1),
        annual_copper_loss_tonnes=round(annual_copper_loss_t, 2),
        peak_annual_copper_loss_tonnes=round(peak_annual_copper_t, 2),
        copper_budget_limit_tonnes=round(copper_budget_limit_t, 1),
        timber_m3_required=round(timber_m3_required, 0),
        rope_wear_tonnes=round(rope_wear_tonnes, 1),
        ramp_masonry_volume_m3=round(engine1.ramp_masonry_volume_m3, 1),
        earthworks_workers=earthworks_workers,
        daily_total_water_m3=round(daily_total_water_m3, 1),
        harbor_phyle_equivalents=round(harbor_phyle_equivalents, 1),
        peak_total_headcount_required=peak_headcount_required,
        headcount_by_job=headcount_by_job,
        quarry_and_dressing_workers=quarry_and_dress_total,
        stacking_workers=stacking_at_peak,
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
    return report, gate_g7, schedule
