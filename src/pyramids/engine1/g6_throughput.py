"""Gate G6: Course-by-course throughput, kinematics and ballast-reset closure."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from pyramids.bounds.ground_ramp import ABUTTING_RAMPS
from pyramids.core.schemas import (
    EdgeType,
    GateResult,
    GateStatus,
    LiftingPhase,
)
from pyramids.engine1.g1_mass import G1Result
from pyramids.engine1.g2_geometry import CARRYING_RAMPS
from pyramids.engine1.g4_rigging import G4Result
from pyramids.engine1.g5_traction import G5Result
from pyramids.engine1.gate_common import (
    GateContext,
    _megalith_mass,
    _phase_for_course,
    channel_notch_m3,
    ground_fed_channel_rise_m,
    lever_faces,
    lever_run_start,
    lever_stations,
)
from pyramids.engine1.winding_road import (
    RECESSED_ROADS,
    SHORTEST_CLIMB_M,
    free_deck_m2,
    pads_notch_m3,
)
from pyramids.engine2.quarry import quarry_haul_distance_m
from pyramids.engine2.ramp_kinematics import (
    KINEMATIC_RAMPS,
    _effective_mu_k,
    _ramp_channels,
    _ramp_headway_parts_s,
    corner_pad_m,
    face_track_headway_s,
    haul_trip,
    hauls_directly,
    redirection_force_factor,
)
from pyramids.engine2.schedule import CourseWork
from pyramids.engine2.supply import labor_regime_factors

# Machines and crews that pull directly, when the plan declares no ballast (direct haul since v4.25)
UNBALLASTED_DRIVES = ("capstan_winch", "gantry_crane", "direct_haul")


@dataclass(frozen=True)
class G6Result:
    """Gate verdict plus the values later gates or the report read."""

    gate_g6: GateResult
    bulk_years: float
    granite_years: float
    peak_ballast_reset_workers: int
    peak_stack_workers: int
    rope_work_km_blocks: float
    temp_fin_years: float
    earthwork_crew: int
    channel_refill_years: float
    total_mech_energy_j: float
    total_years: float
    transition_years: float
    course_work: tuple[CourseWork, ...]
    quarry_haul_m: float  # level distance to the ramp in use, weighted by stone
    pause_years: tuple[float, ...]  # granite and changes of method, by course
    serial_ramp_build_years: float


def _notch_share(phase: LiftingPhase, ctx: GateContext, face_tan: float) -> float:
    """Share of a phase's stone left out for its open channel."""
    if phase.edge_type != EdgeType.INTEGRATED_EDGE_RAMP:
        return 0.0
    courses = ctx.site.courses[phase.course_start - 1 : phase.course_end]
    path_m = (courses[-1].z_top_m - courses[0].z_bottom_m) / phase.grade_tan_theta
    width_m = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
    notch = channel_notch_m3(path_m, width_m, face_tan, _ramp_channels(phase))
    notch += pads_notch_m3(phase, ctx.site, face_tan)
    return min(0.9, notch / max(sum(c.gross_volume_m3 for c in courses), 1.0))


def evaluate_g6(ctx: GateContext, g1: G1Result, g4: G4Result, g5: G5Result) -> G6Result:
    """Course-by-course throughput, kinematics and ballast-reset closure."""
    site = ctx.site
    primitives = ctx.primitives
    plan = ctx.plan
    corner = ctx.corner
    ec = ctx.ec
    f_bed = ctx.f_bed
    f_void = ctx.f_void
    g = ctx.g
    has_hardened_tech = ctx.has_hardened_tech
    mp = ctx.mp
    rho_casing = ctx.rho_casing
    rho_core = ctx.rho_core
    disposed_vol = g1.disposed_vol
    ramp_masonry_vol = g1.ramp_masonry_vol
    temp_lift_energy_j = g1.temp_lift_energy_j
    total_temp_vol = g1.total_temp_vol
    meg_na_params = g4.meg_na_params
    meg_rope_work_km_blocks = g4.meg_rope_work_km_blocks
    water_lift_extra_j = g4.water_lift_extra_j
    gg_extra_strokes_per_meg = g5.gg_extra_strokes_per_meg

    # =========================================================================
    # GATE G6: Course-by-Course Throughput, Kinematics & Ballast-Reset Closure
    # =========================================================================
    labor_prof = labor_regime_factors(plan.disputed_assumptions.labor_regime)
    work_days_yr = plan.disputed_assumptions.working_days_per_year
    shift_hrs = plan.disputed_assumptions.effective_shift_hours
    shifts_day = plan.disputed_assumptions.shifts_per_day
    shift_heat_factor = (
        ec.shift_productive_frac_1shift.central
        if shifts_day == 1
        else ec.shift_productive_frac_2shift.central
    )
    # v3.2: 2-shift operation in 2560 BCE incurs real twilight/night-hauling efficiency penalty (1.35x vs 1.55x)
    daily_shift_mult = 1.0 if shifts_day == 1 else ec.two_shift_daily_multiplier.central
    single_shift_net_s = shift_hrs * 3600.0 * shift_heat_factor
    net_daily_s = single_shift_net_s * daily_shift_mult

    knoll_z = site.bedrock_knoll_max_z_m
    low_band_vol = sum(c.core_volume_m3 for c in site.courses if c.z_top_m <= knoll_z)
    v_bedrock = site.gross_volume_m3 * f_bed
    bedrock_frac_in_low = min(0.85, v_bedrock / max(low_band_vol, 1.0))

    total_bulk_days = 0.0
    total_mech_energy_j = temp_lift_energy_j + water_lift_extra_j
    rope_work_km_blocks = meg_rope_work_km_blocks
    peak_stack_workers = 0
    peak_ballast_reset_workers = 0
    worst_course_util = 0.0
    g6_worst_z = 0.0
    g6_worst_course = 1

    # Add quarry-to-base overland drag work (from closed_form geometry)
    local_q = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    q_depth_m = max(0.0, local_q.elevation_below_base_m) if local_q else 15.0
    q_mu = primitives.sledge_mu_k_tafla_sleepers.pick(corner)
    # Temporary works: worker-days to lay the ramp stone, place the fill and clear it all away, divided by a
    # crew limited by the workforce share, by room on the ramps, and to at least one working year.
    loose_fill_v = max(0.0, total_temp_vol - ramp_masonry_vol)
    build_worker_days = (
        ramp_masonry_vol / ec.earthwork_masonry_m3_per_worker_day.central
        + loose_fill_v / ec.earthwork_loose_m3_per_worker_day.central
    ) / max(labor_prof.power_multiplier, 0.1)
    earthwork_worker_days = build_worker_days + (
        disposed_vol / ec.earthwork_loose_m3_per_worker_day.central
    ) / max(labor_prof.power_multiplier, 0.1)
    crew_limits = [
        plan.disputed_assumptions.peak_workforce * ec.earthwork_crew_frac.central,
        earthwork_worker_days
        / work_days_yr,  # a small job is spread over a year instead of hiring a big crew
    ]
    if g1.ramp_work_area_m2 > 0.0:
        crew_limits.append(g1.ramp_work_area_m2 / ec.earthwork_m2_per_worker.central)
    earthwork_crew = max(50, math.ceil(min(crew_limits)))
    temp_work_days = earthwork_worker_days / earthwork_crew

    serial_ramp_build_days = ec.temp_finish_serial_frac.central * build_worker_days / earthwork_crew
    # The share of that time that goes into the ramps for the blocks, not the granite's own (v4.22)
    granite_worker_days = 0.0
    if g1.granite_ramp is not None:
        granite_worker_days = (
            g1.granite_ramp.extra_stone_m3 / ec.earthwork_masonry_m3_per_worker_day.central
            + g1.granite_ramp.extra_fill_m3 / ec.earthwork_loose_m3_per_worker_day.central
        ) / max(labor_prof.power_multiplier, 0.1)
    block_ramp_share = max(0.0, 1.0 - granite_worker_days / max(build_worker_days, 1.0))
    ramp_stone_kg = max(g1.block_ramps_kg, 1.0)
    haul_m_weighted = 0.0
    ramp_stone_days = 0.0
    course_work: list[CourseWork] = []
    top_lane_rate: dict[str, float] = {}  # blocks a day each phase can bring at the last course so far
    # Stone left out for an open channel is lifted later, as refill, not with its course
    refilled_later = {p.name: _notch_share(p, ctx, g1.tan_pyr_site) for p in plan.lifting_phases}

    for c in site.courses:
        phase = _phase_for_course(plan, c.course)
        z_mid = 0.5 * (c.z_bottom_m + c.z_top_m)

        core_v = c.core_volume_m3 * (1.0 - f_void)
        if c.z_top_m <= knoll_z:
            core_v *= 1.0 - bedrock_frac_in_low
        casing_v = c.casing_volume_m3
        course_mass_kg = core_v * rho_core + casing_v * rho_casing
        n_blocks = max(1.0, course_mass_kg / c.typical_block_mass_kg)

        mu_k = _effective_mu_k(
            phase.lubricant, phase.edge_type, plan, phase.novel_assumption_ref, primitives, corner
        )
        if not has_hardened_tech and mu_k < 0.055:
            mu_k = 0.055
        if phase.haul_unit in ("oxen_team", "elephant_team"):
            mu_k += 0.04
        grade = (
            math.tan(math.radians(min(site.slope_deg, 80.0)))
            if phase.edge_type in (EdgeType.FLANK_TRACK, EdgeType.ROLLING_CRADLE)
            else phase.grade_tan_theta
        )
        theta = math.atan(grade)
        path_len = max(z_mid / max(math.sin(theta), 0.05), 10.0)
        d_mass_scale = (phase.rope_diameter_m / 0.055) ** 2
        if phase.edge_type not in (EdgeType.LEVER_TIER, EdgeType.WATER_LOCK):  # these haul without ropes
            rope_work_km_blocks += (n_blocks * path_len * phase.rope_count * d_mass_scale) / 1000.0

        # Physical mechanical work: slope lift + horizontal deck drag + quarry overland drag
        slope_work_j = course_mass_kg * g * (z_mid + mu_k * path_len * math.cos(theta))
        slope_work_j *= redirection_force_factor(
            phase.rope_redirection,
            phase.edge_type,
            primitives,
            corner,
            hauls_directly(plan, phase.novel_assumption_ref),
        )
        n_faces = len(phase.active_faces)
        avg_deck_drag_m = c.side_length_m * (0.48 if n_faces == 1 else 0.28)
        deck_drag_work_j = course_mass_kg * g * (0.28 * avg_deck_drag_m)
        q_dist_m = quarry_haul_distance_m(plan, site, phase, c.z_top_m)
        haul_m_weighted += q_dist_m * core_v
        quarry_haul_work_j = (core_v * rho_core) * g * (q_depth_m + q_mu * q_dist_m)

        if phase.edge_type == EdgeType.COUNTERWEIGHT:
            slope_work_j = max(slope_work_j, course_mass_kg * g * z_mid * 1.45)
        elif phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            na_obj = plan.get_novel_assumption(phase.novel_assumption_ref)
            na = na_obj.quantitative_params
            eta_sheave = (
                primitives.rope_sheave_efficiency.pick(corner)
                if phase.rope_redirection == "rotating_sheave"
                else 1.0
            )
            # Physics upper bound on mechanical efficiency (closes perpetual-motion loophole!)
            if has_hardened_tech:
                eta_phys_max = min(na.mechanical_efficiency, 0.85)
            elif na.energy_reset_mode == "human_reset_paid":
                # v2.9 Modeling Dissent fix (Wildcard #9): continuous capstan/treadwheel crews (ballast_mode=none)
                # walk inside drums without hauling stone ballast up stairs!
                if na.drive_mode in UNBALLASTED_DRIVES and na.ballast_mode == "none":
                    eta_phys_max = min(na.mechanical_efficiency, 0.72)
                else:
                    # Typed ballast_mode check (ZERO prose substring matching!)
                    is_living_weight = na.ballast_mode == "living_climbers"
                    cw_ratio = (math.sin(theta) + mu_k * math.cos(theta)) / max(
                        eta_sheave * max(math.sin(theta) - mu_k * math.cos(theta), 0.05), 0.05
                    )
                    eta_hoist = min(0.76, 1.0 / max(cw_ratio, 1.15))
                    eta_phys_max = eta_hoist if is_living_weight else eta_hoist * 0.34
            elif na.energy_reset_mode == "rubble_gravity_recycled":
                # Rubble ballast still requires quarrying/staging & friction losses (no free perpetual energy!)
                eta_phys_max = min(na.mechanical_efficiency, 0.55)
            elif na.energy_reset_mode == "water_pumped_paid":
                # v2.9 Whistleblower fix (Wildcard #9): manual pumping losses prevent free 0.78 efficiency!
                eta_phys_max = min(na.mechanical_efficiency, 0.35)
            else:
                eta_phys_max = min(na.mechanical_efficiency, 0.78)
            eff_eta = min(na.mechanical_efficiency, max(0.18, eta_phys_max))
            slope_work_j = max(slope_work_j, (course_mass_kg * g * z_mid) / eff_eta)

        course_work_j = slope_work_j + deck_drag_work_j
        # v2.7: Manual Nile-pumped water locks bill real side-pond lockage pumping work into course_work_j!
        if phase.edge_type == EdgeType.WATER_LOCK and phase.water_source == "nile_manual_lift":
            escarpment_m = max(0.0, site.plateau.base_elevation_asl_m - site.plateau.nile_floodplain_asl_m)
            lift_h_m = escarpment_m + z_mid
            course_pump_j = (n_blocks * 35.0 * 1000.0 * g * lift_h_m) / 0.40
            course_work_j += course_pump_j
        total_mech_energy_j += course_work_j + quarry_haul_work_j

        # Per-lane throughput with kinematic floor for NOVEL_EDGE!
        lanes = phase.lanes_up * _ramp_channels(phase)
        lever_relay_staff = 0
        lever_one_lane = 0
        haul_people_s = 0.0  # person-seconds per block, only where people pull directly up a ramp
        # Empty sledges share the lane on ramps only; tracks up the face already pay for up and back (v4.23)
        returns_empty = phase.edge_type in KINEMATIC_RAMPS
        bidir_factor = 0.42 if phase.lanes_down == 0 and returns_empty else 1.0

        p_hum_w = primitives.human_sustained_power_w.pick(corner) * labor_prof.power_multiplier
        is_kinematic_ramp = phase.edge_type in KINEMATIC_RAMPS
        if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            na = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params
            # Realistic Bronze-Age vertical hoist speed <= 0.18 m/s (scaled by labor regime power!)
            if has_hardened_tech:
                v_max_ms = 1.5
            else:
                v_max_ms = min(0.45, 0.18 / max(math.sin(theta), 0.15)) * labor_prof.power_multiplier
            t_board = 90.0
            if not has_hardened_tech and na.ballast_mode == "living_climbers":
                n_r_c = math.ceil(
                    (c.typical_block_mass_kg * (math.sin(theta) + mu_k * math.cos(theta)))
                    / (70.0 * max(math.sin(theta) - mu_k * math.cos(theta), 0.05))
                )
                t_board = 60.0 + 2.0 * n_r_c
            t_kinematic = t_board + (2.0 * path_len) / max(v_max_ms, 0.08)
            headway_s = max(na.cycle_time_s, t_kinematic)
        elif is_kinematic_ramp:
            # v4.0 commit C: headway from hauling speed, rope-train spacing and corner occupancy
            headway_s = max(_ramp_headway_parts_s(primitives, plan, phase, c, mu_k, corner))
            if phase.haul_unit == "human_gang":
                trip = haul_trip(primitives, plan, phase, c, mu_k, corner)
                # Legs get shorter with height, so bends are added up course by course (v4.17)
                pads_m = 0.0
                if phase.edge_type == EdgeType.ZIGZAG_RAMP:
                    pads_m = 2.0 * phase.corner_turn_pad_m
                elif phase.edge_type in RECESSED_ROADS:
                    pads_m = 2.0 * corner_pad_m(phase)  # level, so no height is gained there (v4.26)
                bends = (
                    sum(
                        b.height_m
                        / grade
                        / max(
                            SHORTEST_CLIMB_M if phase.edge_type in RECESSED_ROADS else 12.0,
                            b.side_length_m - pads_m,
                        )
                        for b in site.courses[phase.course_start - 1 : c.course]
                    )
                    if trip.turn_s > 0.0
                    else 0.0
                )
                haul_people_s = trip.crew * (
                    path_len / trip.speed_m_s
                    + bends * trip.turn_s
                    + path_len / ec.walk_back_speed_m_s.central
                )
                if phase.lubricant == "rolling_block":
                    haul_people_s += ec.rolling_fit_person_s.central
        elif phase.edge_type == EdgeType.COUNTERWEIGHT:
            headway_s = max(420.0, 90.0 + (2.0 * path_len) / 0.40)
        elif phase.edge_type == EdgeType.FLANK_TRACK:
            headway_s = face_track_headway_s(
                path_len, theta, has_hardened_tech, labor_prof.power_multiplier, 240.0
            )
        elif phase.edge_type == EdgeType.WATER_LOCK:
            headway_s = 900.0
        elif phase.edge_type == EdgeType.LEVER_TIER:
            avail_stack_tmp = max(
                20,
                int(plan.disputed_assumptions.peak_workforce * ec.stack_workforce_frac.central) // shifts_day,
            )
            lanes, people_per_lane, pace = lever_stations(
                phase,
                c.course,
                c.side_length_m,
                avail_stack_tmp,
                lever_run_start(plan, phase),
                lever_faces(plan, phase),
            )
            lever_relay_staff = min(avail_stack_tmp, lanes * people_per_lane)
            lever_one_lane = min(avail_stack_tmp, people_per_lane)
            headway_s = ec.lever_step_cycle_s.central / pace
        else:  # ROLLING_CRADLE
            headway_s = face_track_headway_s(
                path_len, theta, has_hardened_tech, labor_prof.power_multiplier, 260.0
            )

        # Weakly couple non-kinematic headway_s to T3 friction & effective human power
        # (kinematic ramps above already incorporate p_hum_w, f_hum_sus, mu_k, and grade directly!)
        if phase.edge_type != EdgeType.WATER_LOCK and not is_kinematic_ramp and not has_hardened_tech:
            p_ratio = primitives.human_sustained_power_w.central / max(p_hum_w, 20.0)
            if phase.edge_type == EdgeType.LEVER_TIER:
                t3_pace_mult = min(1.65, max(0.80, 0.65 + 0.35 * p_ratio))
            else:
                ref_drag = math.sin(theta) + ec.pace_reference_mu_k.central * math.cos(theta)
                act_drag = math.sin(theta) + mu_k * math.cos(theta)
                t3_pace_mult = min(1.65, max(0.80, 0.65 + 0.35 * (act_drag / max(ref_drag, 0.05)) * p_ratio))
            headway_s *= t3_pace_mult

        # Deck placement cap (realistic 25 min avg dwell incl. horizontal drag & mortar bedding)
        # The open road takes room as well (v4.25); overlaps count once (v4.26)
        free_m2 = c.area_m2
        if phase.edge_type == EdgeType.INTEGRATED_EDGE_RAMP:
            free_m2 = free_deck_m2(phase, c.side_length_m, c.area_m2, g1.tan_pyr_site)
        max_deck_crews = max(
            1, min(int(free_m2 / 45.0), int(plan.disputed_assumptions.peak_workforce * 0.08))
        )
        deck_cap_blocks_day = max_deck_crews * (net_daily_s / 1500.0)

        eff_avail = min(1.0, phase.availability * labor_prof.availability_multiplier)
        if phase.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech:
            eff_avail = min(eff_avail, 0.78)
        rework_div = 1.0 + labor_prof.breakage_rework_rate
        lane_blocks_day = (lanes * bidir_factor * eff_avail * (net_daily_s / headway_s)) / rework_div
        if (
            phase.edge_type == EdgeType.LEVER_TIER
        ):  # levers get no more blocks than the way below brings (v4.23)
            feeder = [p for p in plan.lifting_phases if p.course_end < lever_run_start(plan, phase)]
            if feeder:
                lane_blocks_day = min(lane_blocks_day, top_lane_rate[feeder[-1].name])
        top_lane_rate[phase.name] = lane_blocks_day

        # Workforce energy/hauling cap (properly distinguishes single-shift vs 2-shift headcount!)
        avail_stack_workers_total = int(
            plan.disputed_assumptions.peak_workforce * ec.stack_workforce_frac.central
        )
        avail_per_shift = max(20, avail_stack_workers_total // shifts_day)
        animal_w = (
            plan.disputed_assumptions.draft_animals.oxen * 450.0
            + plan.disputed_assumptions.draft_animals.elephants * 1800.0
        ) / shifts_day  # each animal works one shift (v4.25)
        # Mechanical power delivered across all shifts (each worker works 1 shift = single_shift_net_s!)
        uses_animals = phase.haul_unit in ("oxen_team", "elephant_team")
        daily_mech_cap_j = (avail_per_shift * p_hum_w + (animal_w if uses_animals else 0.0)) * net_daily_s
        work_per_block_j = course_work_j / n_blocks
        power_blocks_day = daily_mech_cap_j / max(work_per_block_j, 1.0)
        if haul_people_s > 0.0:
            haul_people_s += 1.70 * deck_drag_work_j / n_blocks / p_hum_w
            power_blocks_day = avail_per_shift * net_daily_s / haul_people_s

        eff_blocks_day = max(0.5, min(lane_blocks_day, deck_cap_blocks_day, power_blocks_day))
        c_blocks = n_blocks * (1.0 - refilled_later[phase.name])
        c_days = c_blocks / eff_blocks_day
        ramp_blocks = g1.ramp_stone_on_lanes_kg[c.course - 1] / c.typical_block_mass_kg
        load = 1.0  # work on the ramp per block laid
        if ramp_blocks > 0.0:
            # The ramp's own stone comes up its lanes: half the way on the ground, all the way on the face, where
            # the ramp grows at its end. The years charged for ramp building in series already hold part (v4.21)
            half_way = phase.edge_type in ABUTTING_RAMPS or (
                phase.stands_on_ground and phase.course_start == 1
            )
            way = 0.5 if half_way else 1.0
            with_ramp = max(
                (c_blocks + ramp_blocks) / lane_blocks_day,
                c_blocks / deck_cap_blocks_day,
                (c_blocks + way * ramp_blocks) / power_blocks_day,
                c_days,
            )
            in_series = (
                serial_ramp_build_days
                * block_ramp_share
                * g1.ramp_stone_on_lanes_kg[c.course - 1]
                / ramp_stone_kg
            )
            charged = max(c_days, with_ramp - in_series)
            uncovered = (charged - c_days) / (with_ramp - c_days) if with_ramp > c_days else 1.0
            load += way * ramp_blocks * uncovered / c_blocks
            ramp_stone_days += charged - c_days
            c_days = charged
        total_bulk_days += c_days

        # Stacking people over all shifts. Crews on ramps are counted from the round trip (loaded at the
        # ramp's own speed, walking back); elsewhere from energy with 1.7x for the return and rigging.
        # Animals are credited, levers are staffed on every step at once.
        # Their pull counts on the ramp only; people drag the blocks over the deck (v4.20)
        animal_credit_j = (
            min(animal_w * net_daily_s, eff_blocks_day * slope_work_j / n_blocks) if uses_animals else 0.0
        )
        hum_work_j = max(0.0, eff_blocks_day * work_per_block_j - animal_credit_j)
        work = CourseWork(
            course=c.course,
            n_blocks=c_blocks,
            lift_days=c_days,
            core_m3=core_v,
            haul_people_per_daily_block=load
            * (
                haul_people_s / net_daily_s
                if haul_people_s > 0.0
                else 1.70 * hum_work_j / max(p_hum_w * net_daily_s, 1.0) / eff_blocks_day
            ),
            relay_people=lever_relay_staff,
            relay_people_min=lever_one_lane,
            max_deck_crews=max_deck_crews,
            blocks_per_deck_crew_day=net_daily_s / 1500.0,
        )
        course_work.append(work)
        peak_stack_workers = max(
            peak_stack_workers, work.people(c_blocks / c_days, shifts_day, avail_stack_workers_total)
        )

        # Little's Law stair-climbing ballast-reset crew for human_reset_paid counterweights
        # (v2.9 Dissent fix: skip when drive_mode is direct capstan_winch/gantry_crane with ballast_mode=none!)
        needs_ballast_reset = False
        if phase.edge_type == EdgeType.COUNTERWEIGHT:
            needs_ballast_reset = True
        elif phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            na_b = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params
            if na_b.energy_reset_mode == "human_reset_paid" and not (
                na_b.drive_mode in UNBALLASTED_DRIVES and na_b.ballast_mode == "none"
            ):
                needs_ballast_reset = True
        if needs_ballast_reset and not has_hardened_tech:
            # Each climber outputs p_hum_w on vertical ascent; 1.8x round-trip/loading cycle overhead
            ballast_per_shift = int(
                ((eff_blocks_day * (slope_work_j / n_blocks)) / max(p_hum_w * net_daily_s, 1.0)) * 1.80
            )
            peak_ballast_reset_workers = max(peak_ballast_reset_workers, ballast_per_shift * shifts_day)
            course_work[-1] = replace(work, ballast_people=ballast_per_shift * shifts_day)

        util = eff_blocks_day / max(min(lane_blocks_day, deck_cap_blocks_day), 1.0)
        if util > worst_course_util:
            worst_course_util = util
            g6_worst_z = z_mid
            g6_worst_course = c.course

    # Megalith campaign duration: heavy monoliths (>=25 t) move serially; smaller granite casing
    # blocks (<25 t, e.g. Menkaure's ~3,500 7 t blocks) place concurrently along the perimeter!
    granite_days = 0.0
    pause_days = [0.0] * len(site.courses)
    by_ramp_first = mp.delivery_mechanism in CARRYING_RAMPS and mp.handover_elevation_m > 0.0
    arrives = next((i for i, c in enumerate(site.courses) if c.z_top_m > mp.handover_elevation_m), 0)
    for meg in site.megaliths:
        days_before = granite_days
        m_kg = _megalith_mass(meg, corner)
        mass_scale = max(0.35, (m_kg / 60_000.0) ** 0.70)
        if m_kg < 25_000.0:
            granite_days += meg.count * 0.08 * (1.2 if mp.has_90deg_turns else 1.0)
        elif meg_na_params is not None and meg_na_params.drive_mode == "rise_with_building":
            granite_days += meg.count * ec.rising_beam_setting_days.central
            if by_ramp_first:  # the trip to the handover height, at the pace of any other ramp (v4.30)
                trip_d = (5.5 if mp.has_90deg_turns else 2.5) * (1.6 if mp.burst_heave_and_chock else 1.0)
                granite_days += meg.count * trip_d * mass_scale
                pause_days[arrives] += meg.count * trip_d * mass_scale
                days_before += meg.count * trip_d * mass_scale
        elif meg_na_params is not None and meg_na_params.drive_mode == "lever_inching":
            # v3.3 Realistic short-stroke lever-inching speed (~35 m/day = ~5 cm/42 s cycle x 8.5 h!)
            inch_dist_m = local_q.distance_m if local_q else 200.0
            days_per_blk = max(2.0, inch_dist_m / 35.0) * (1.0 + 10.0 * max(0.0, mp.grade_tan_theta))
            granite_days += meg.count * days_per_blk
        else:
            base_d = 2.5 if not mp.has_90deg_turns else 5.5
            if mp.burst_heave_and_chock:
                base_d *= 1.6
            extra_strokes = max(0, gg_extra_strokes_per_meg.get(meg.id, 1) - 1)
            base_d += 0.8 * extra_strokes
            days_per_beam = base_d * mass_scale
            if meg_na_params is not None:  # a machine is never faster than its own cycle (v4.21)
                cycles = 1
                if meg_na_params.cycle_rise_m is not None:
                    # A ramp must bring the beam to the handover point, or the machine starts at the ground (v4.23)
                    handed_over = (
                        mp.delivery_mechanism in CARRYING_RAMPS
                        and mp.handover_elevation_m < meg.elevation_z_m
                    )
                    from_m = mp.handover_elevation_m if handed_over else 0.0
                    cycles = max(1, math.ceil((meg.elevation_z_m - from_m) / meg_na_params.cycle_rise_m))
                days_per_beam = max(days_per_beam, cycles * meg_na_params.cycle_time_s / net_daily_s)
            granite_days += meg.count * days_per_beam
        pause_days[min(meg.enclosing_course_min, len(pause_days)) - 1] += granite_days - days_before

    if meg_na_params is not None and meg_na_params.drive_mode == "rise_with_building":
        # Raising goes on beside the laying; a course waits only for what its own days cannot hold (v4.29)
        for i, (row, work) in enumerate(zip(site.courses, course_work, strict=True)):
            rising = [
                (m.count, math.ceil(up_m / (meg_na_params.cycle_rise_m or 0.05) - 1e-9))
                for m in site.megaliths
                if (up_m := min(row.z_top_m, m.elevation_z_m) - max(row.z_bottom_m, mp.handover_elevation_m))
                > 0.0
            ]
            bites = sum(n * each for n, each in rising)
            crews = max(1, min(meg_na_params.parallel_crews, sum(n for n, _ in rising)))  # one beam each
            raising_days = bites * meg_na_params.cycle_time_s / net_daily_s / crews
            waits = max(0.0, raising_days - work.lift_days)
            granite_days += waits
            pause_days[i] += waits

    # Architectural phase transitions (unbundled — NEVER discounted by 0.65!)
    transition_years = 0.0
    for prev_p, next_p in zip(plan.lifting_phases, plan.lifting_phases[1:], strict=False):
        years_before = transition_years
        if prev_p.edge_type != next_p.edge_type or prev_p.novel_assumption_ref != next_p.novel_assumption_ref:
            is_novel_rig = (next_p.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech) or (
                prev_p.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech
            )
            transition_years += 0.60 if is_novel_rig else 0.35
        elif prev_p.active_faces != next_p.active_faces:
            transition_years += 0.25
        elif prev_p.lanes_up != next_p.lanes_up:
            transition_years += 0.20
        pause_days[next_p.course_start - 1] += (transition_years - years_before) * work_days_yr

    # Cross-site optical outer-casing dressing tail (scaled by actual site casing volume vs Khufu!)
    total_casing_v = sum(c.casing_volume_m3 for c in site.courses)
    casing_scale = total_casing_v / 84_876.0 if total_casing_v > 0.0 else 0.0
    casing_dress_days = (320.0 * casing_scale / max(labor_prof.power_multiplier, 0.5)) * (
        1.0 + labor_prof.breakage_rework_rate
    )

    # Open edge channels are filled from the top down after the last course, through the channel itself
    refill_days = 0.0
    lower_rise_m = ground_fed_channel_rise_m(plan, site)
    for phase in plan.lifting_phases:
        if phase.edge_type != EdgeType.INTEGRATED_EDGE_RAMP:
            continue
        c_top = site.courses[phase.course_end - 1]
        rise_m = c_top.z_top_m - site.courses[phase.course_start - 1].z_bottom_m + lower_rise_m
        lower_rise_m = 0.0  # only the first channel phase carries the stretch below the old ramp top
        n_ch = _ramp_channels(phase)
        path_m = rise_m / phase.grade_tan_theta
        mu_k = _effective_mu_k(phase.lubricant, phase.edge_type, plan, None, primitives, corner)
        works = min(1.0, phase.availability * labor_prof.availability_multiplier)
        # The channel is filled over its whole height, so with the average block (v4.25)
        rows = site.courses[phase.course_start - 1 : phase.course_end]
        loads_per_kg = sum(c.height_m / c.typical_block_mass_kg for c in rows) / sum(c.height_m for c in rows)
        c_fill = c_top.model_copy(update={"typical_block_mass_kg": 1.0 / loads_per_kg})
        # From the inside outward, one lane width at a time. A fill of full width would stand higher than the
        # road it is fed from and close it. Only the lanes outside the strip still carry stone (v4.21)
        for lanes in range(max(1, phase.lanes_up + phase.lanes_down), 0, -1):
            strip_m3 = channel_notch_m3(
                path_m, lanes * phase.lane_width_m, g1.tan_pyr_site, n_ch
            ) - channel_notch_m3(path_m, (lanes - 1) * phase.lane_width_m, g1.tan_pyr_site, n_ch)
            # The corner above a pad is filled with them, strip by strip (v4.27). What lies beyond the road
            # goes first, while all lanes are open (v4.28)
            own_rise_m = c_top.z_top_m - site.courses[phase.course_start - 1].z_bottom_m
            all_lanes = max(1, phase.lanes_up + phase.lanes_down)
            pad_full_m = corner_pad_m(phase)
            outer_m = pad_full_m if lanes == all_lanes else lanes * phase.lane_width_m
            strip_share = (outer_m**3 - ((lanes - 1) * phase.lane_width_m) ** 3) / pad_full_m**3
            strip_m3 += pads_notch_m3(phase, site, g1.tan_pyr_site) * strip_share * rise_m / own_rise_m
            up = max(1, lanes - 2)
            down = 1 if lanes >= 3 else 0  # one lane left, or none: a single shared lane
            pad_m = min(phase.corner_turn_pad_m, max(1, lanes - 1) * phase.lane_width_m)  # v4.22
            still_open = phase.model_copy(
                update={"lanes_up": up, "lanes_down": down, "corner_turn_pad_m": pad_m}
            )
            gap_s = max(_ramp_headway_parts_s(primitives, plan, still_open, c_fill, mu_k, corner))
            per_day = up * n_ch * (1.0 if down else 0.42) * works * net_daily_s / gap_s
            per_day /= 1.0 + labor_prof.breakage_rework_rate
            refill_days += strip_m3 * rho_core / c_fill.typical_block_mass_kg / max(per_day, 1.0)
    channel_refill_years = refill_days / work_days_yr

    bulk_years = total_bulk_days / work_days_yr
    granite_years = granite_days / work_days_yr
    temp_fin_years = (temp_work_days + casing_dress_days) / work_days_yr
    transition_years += channel_refill_years  # strictly after the last course
    # Temp ramp build overlaps ~35%, teardown & dressing sequential; transition_years 100% sequential!
    total_years = (
        bulk_years + granite_years + ec.temp_finish_serial_frac.central * temp_fin_years + transition_years
    )

    max_years = plan.disputed_assumptions.max_duration_years
    g6_margin = (max_years - total_years) / max(max_years, 1.0)
    g6_violations: list[str] = []
    if total_years > max_years:
        g6_violations.append(
            f"Total stacking + monolith + temp-works + transition duration ({total_years:.1f} yr) "
            f"exceeds plan limit ({max_years:.1f} yr)"
        )

    g6_status = (
        GateStatus.HARD_FAIL
        if g6_violations
        else GateStatus.MARGINAL
        if g6_margin < 0.10
        else GateStatus.PASS
    )
    gate_g6 = GateResult(
        gate_id="G6",
        name="Discrete-Event Throughput, Kinematics & Monolith Gauntlet",
        status=g6_status,
        min_margin=round(g6_margin, 4),
        governing_equation="T_total = T_bulk + T_monolith + 0.65*T_temp_finish + T_transitions <= T_max",
        worst_elevation_m=round(g6_worst_z, 2),
        worst_course=g6_worst_course,
        details={
            "bulk_stacking_years": round(bulk_years, 2),
            "granite_campaign_years": round(granite_years, 2),
            "temp_works_and_finishing_years": round(temp_fin_years, 2),
            "transition_years": round(transition_years, 2),
            "channel_refill_years": round(channel_refill_years, 2),
            "ramp_stone_on_lanes_years": round(ramp_stone_days / work_days_yr, 2),
            "earthwork_crew": earthwork_crew,
            "total_years": round(total_years, 2),
        },
        violations=g6_violations,
    )

    return G6Result(
        gate_g6=gate_g6,
        bulk_years=bulk_years,
        granite_years=granite_years,
        peak_ballast_reset_workers=peak_ballast_reset_workers,
        peak_stack_workers=peak_stack_workers,
        rope_work_km_blocks=rope_work_km_blocks,
        temp_fin_years=temp_fin_years,
        earthwork_crew=earthwork_crew,
        channel_refill_years=channel_refill_years,
        total_mech_energy_j=total_mech_energy_j,
        total_years=total_years,
        transition_years=transition_years,
        course_work=tuple(course_work),
        quarry_haul_m=haul_m_weighted / max(sum(w.core_m3 for w in course_work), 1.0),
        pause_years=tuple(d / work_days_yr for d in pause_days),
        serial_ramp_build_years=(serial_ramp_build_days / work_days_yr),
    )
