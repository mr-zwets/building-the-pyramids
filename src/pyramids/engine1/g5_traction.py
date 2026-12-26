"""Gate G5: Traction, crew and animal density, runaway safety."""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.closed_form import (
    compute_haul_force_bound,
)
from pyramids.bounds.ground_ramp import ABUTTING_RAMPS
from pyramids.core.conditions import soft
from pyramids.core.schemas import (
    EdgeType,
    GateResult,
    GateStatus,
)
from pyramids.engine1.g4_rigging import G4Result
from pyramids.engine1.gate_common import GateContext
from pyramids.engine2.ramp_kinematics import (
    _effective_mu_k,
    _ramp_channels,
    corner_pad_m,
    crew_room,
    footing_factor,
    hauls_directly,
    redirection_force_factor,
    rope_over_block,
    shared_by_rope,
    stepped_lane,
)

BEND_ANGLE_RAD = {
    EdgeType.SPIRAL_RAMP: math.pi / 2,
    EdgeType.INTEGRATED_EDGE_RAMP: math.pi / 2,
    EdgeType.INTERNAL_RAMP: math.pi / 2,
    EdgeType.ZIGZAG_RAMP: math.pi,
}


def _cannot_stand(people: float, body_m2: float, area_m2: float) -> bool:
    """True if the crew does not fit in the area even standing shoulder to shoulder."""
    return people * body_m2 > area_m2


def _crew_room_m(edge_type: EdgeType, top_m: float, grade: float, side_m: float) -> float:
    """Length along which a crew can stand: a straight ramp's own length, elsewhere one side of the pyramid."""
    return top_m / grade if edge_type in ABUTTING_RAMPS and grade > 0.0 and top_m > 0.0 else side_m


@dataclass(frozen=True)
class G5Result:
    """Gate verdict plus the values later gates or the report read."""

    gate_g5: GateResult
    f_hum_sus: float
    gg_extra_strokes_per_meg: dict[str, int]
    meg_ballast_reset_workers: int
    peak_deck_workers: int
    peak_meg_crew_workers: int
    raising_crew: int  # levers under granite that rises with the building, per shift


def evaluate_g5(ctx: GateContext, g4: G4Result) -> G5Result:
    """Traction, crew and animal density, runaway safety."""
    site = ctx.site
    primitives = ctx.primitives
    plan = ctx.plan
    corner = ctx.corner
    ec = ctx.ec
    g = ctx.g
    has_hardened_tech = ctx.has_hardened_tech
    heaviest_meg = ctx.heaviest_meg
    mp = ctx.mp
    local_q_g4 = g4.local_q_g4
    meg_hf = g4.meg_hf
    meg_hfs = g4.meg_hfs
    meg_na_params = g4.meg_na_params

    # =========================================================================
    # GATE G5: Traction, Crew/Animal Density & Runaway Safety
    # =========================================================================
    g5_violations: list[str] = []
    g5_min_margin = 2.0
    g5_worst_z = 0.0
    g5_worst_course = 1
    peak_deck_workers = 0
    body_m2 = primitives.human_body_space_m2.pick(corner)

    f_hum_sus = primitives.human_sustained_pull_n.pick(corner)
    f_ox = primitives.ox_sustained_pull_n.pick(corner)
    f_el = primitives.elephant_sustained_pull_n.pick(corner)

    for phase in plan.lifting_phases:
        c_end = site.courses[phase.course_end - 1]
        if phase.runaway_arrest == "none" and phase.edge_type not in (
            EdgeType.WATER_LOCK,
            EdgeType.LEVER_TIER,
        ):
            g5_violations.append(
                soft(f"Phase '{phase.name}': inclined haulage lacks physical runaway-arrest hardware")
            )

        # Face tracks, and invented lines that are pulled directly without a rope turn above (v4.25)
        shifts = plan.disputed_assumptions.shifts_per_day
        on_face = phase.edge_type in (EdgeType.FLANK_TRACK, EdgeType.ROLLING_CRADLE)
        if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            drive = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params.drive_mode
            on_face = drive == "direct_haul" and phase.rope_redirection == "none"
        if phase.edge_type == EdgeType.FLANK_TRACK and not has_hardened_tech:
            g5_violations.append(
                soft(
                    f"Phase '{phase.name}': no trial of hauling blocks straight up a pyramid's face is known"
                )
            )

        # Check G5 traction against HEAVIEST block in the phase (closes c_end lightest-course loophole!)
        # Geopolymer slurry baskets carry <=300 kg payloads, matching G4!
        # Course 1 is set at z = 0 and never climbs the ramp, so the ramp starts at the next course
        first_lifted = phase.course_start
        if site.courses[first_lifted - 1].z_bottom_m <= 0.0 and phase.course_end > first_lifted:
            first_lifted += 1
        blk_kg = max(
            site.courses[c - 1].typical_block_mass_kg for c in range(first_lifted, phase.course_end + 1)
        )
        if (
            plan.disputed_assumptions.stone_form in ("partial_cast_core", "full_cast_limestone")
            and blk_kg > 300.0
        ):
            blk_kg = 300.0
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
        slips = grade > primitives.masonry_joint_mu.pick(corner)  # nobody stands on a bare slope this steep
        if on_face and slips and phase.edge_type == EdgeType.NOVEL_EDGE and phase.haul_unit == "human_gang":
            g5_violations.append(
                soft(
                    f"Phase '{phase.name}': people work on a slope of {math.degrees(math.atan(grade)):.0f} degrees "
                    f"(the steps or platforms they stand on are not checked)"
                )
            )
        if (
            phase.edge_type in ABUTTING_RAMPS
            and grade > ec.hatnub_max_grade.central
            and not has_hardened_tech
        ):
            g5_violations.append(
                soft(
                    f"Phase '{phase.name}': ground ramp grade {grade:.2f} exceeds engine cap "
                    f"{ec.hatnub_max_grade.central:.2f} (hatnub_max_grade, unsourced)"
                )
            )
        if phase.haul_unit == "human_gang" and footing_factor(phase, grade) < 1.0:
            g5_violations.append(
                soft(
                    f"Phase '{phase.name}': people pull on wet clay without steps on a slope of {grade:.0%} (the "
                    f"grip they lose is charged by a figure nobody has measured)"
                )
            )
        if phase.haul_unit == "human_gang" and phase.edge_type == EdgeType.HATNUB_RAMP:
            room = crew_room(phase, grade, c_end.turning_width_m, ec.hauler_file_pitch_m.central)
            if room.grip < 1.0:
                g5_violations.append(
                    soft(
                        f"Phase '{phase.name}': of {room.files} files of people in a lane {room.on_steps} walk on "
                        f"steps, the rest on the wet strip of the sledge (the grip they lose was never measured)"
                    )
                )
        # v3.2: Loose cylindrical wooden rollers are statically unstable (sin(theta) > mu_r*cos(theta))
        # and cannot stay seated under stones on inclines > 10% (let alone 51.84 deg flanks!)
        if phase.lubricant == "rolling_wood" and grade > 0.10 and not has_hardened_tech:
            g5_min_margin = min(g5_min_margin, (0.10 - grade) / max(grade, 0.10))
            g5_worst_z = c_end.z_top_m
            g5_worst_course = c_end.course
            g5_violations.append(
                soft(
                    f"Phase '{phase.name}': loose rolling_wood rollers are statically unstable on grade {grade:.2f} "
                    f"(> 0.10 rolling-resistance threshold; downhill runaway without captive braked axles)"
                )
            )
        if phase.lubricant == "rolling_wood":
            g5_violations.append(
                soft(
                    f"Phase '{phase.name}': carrying rollers forward is not charged in time or people "
                    f"(in one measured trial this kept a 4 t block to about 1 m per minute)"
                )
            )
        hf = compute_haul_force_bound(blk_kg, grade, mu_k, primitives, corner)
        hf = shared_by_rope(hf, rope_over_block(phase), primitives, corner)
        if phase.lubricant == "rolling_block":
            g5_violations.append(
                soft(
                    f"Phase '{phase.name}': rolling blocks were tried at full size over 15 m, not on a long ramp with "
                    f"other crews behind (stops and strapping are charged by figures nobody has measured)"
                )
            )
        rope_turn = redirection_force_factor(
            phase.rope_redirection,
            phase.edge_type,
            primitives,
            corner,
            hauls_directly(plan, phase.novel_assumption_ref),
        )

        if phase.haul_unit == "oxen_team":
            if phase.edge_type == EdgeType.HATNUB_RAMP:
                g5_violations.append(
                    soft(f"Phase '{phase.name}': oxen teams cannot climb Hatnub flanking rock-cut staircases")
                )
            ox_foot = (
                max(0.40, 1.0 - 4.0 * (grade - 0.12))
                if phase.lubricant == "wetted_tafla_sleepers" and grade > 0.12
                else 1.0
            )
            n_animals = max(1, math.ceil(hf.steady_pull_n * rope_turn / (f_ox * ox_foot)))
            concurrent_ox = n_animals * max(1, phase.lanes_up * _ramp_channels(phase)) * shifts
            if plan.disputed_assumptions.draft_animals.oxen < concurrent_ox:
                g5_violations.append(
                    f"Phase '{phase.name}': requires {concurrent_ox} concurrent oxen "
                    f"({n_animals}/team x {phase.lanes_up * _ramp_channels(phase)} lanes x {shifts} shifts) > "
                    f"{plan.disputed_assumptions.draft_animals.oxen} allocated"
                )
            if n_animals > 24 and grade > 0.05:
                g5_violations.append(
                    soft(
                        f"Phase '{phase.name}': {n_animals} oxen hitched in tandem on {grade:.2f} ramp "
                        f"exceeds 24-ox (12-yoke) multi-yoke coordination limit"
                    )
                )
            if phase.lane_width_m < 2.8:
                g5_violations.append(
                    soft(
                        f"Phase '{phase.name}': lane width {phase.lane_width_m:.1f} m too narrow for oxen team"
                    )
                )
            active_on_deck = n_animals * 2 + 16
        elif phase.haul_unit == "elephant_team":
            n_animals = max(1, math.ceil(hf.steady_pull_n * rope_turn / f_el))
            concurrent_el = n_animals * max(1, phase.lanes_up * _ramp_channels(phase)) * shifts
            if plan.disputed_assumptions.draft_animals.elephants < concurrent_el:
                g5_violations.append(
                    f"Phase '{phase.name}': requires {concurrent_el} elephants ({n_animals}/team x "
                    f"{phase.lanes_up * _ramp_channels(phase)} lanes) but plan allocates "
                    f"{plan.disputed_assumptions.draft_animals.elephants}"
                )
            if phase.lane_width_m < 4.0 or phase.corner_turn_pad_m < 7.0:
                g5_violations.append(
                    soft(f"Phase '{phase.name}': lane/turn pad too tight for elephant haul team")
                )
            active_on_deck = n_animals * 4 + 16
        else:
            haulers_per_block = max(4, hf.human_haulers_steady)
            active_on_deck = min(
                plan.disputed_assumptions.peak_workforce,
                haulers_per_block * phase.lanes_up * _ramp_channels(phase) + 24,
            )

        if phase.haul_unit in ("oxen_team", "elephant_team"):
            animals = phase.haul_unit.replace("_team", "")
            if phase.edge_type in BEND_ANGLE_RAD and n_animals > 2:
                g5_violations.append(
                    soft(
                        f"Phase '{phase.name}': no trial of {n_animals} {animals} pulling a sledge round a bend on a "
                        f"{phase.corner_turn_pad_m:.1f} m pad is known"
                    )
                )
            if on_face and grade > 0.25:
                g5_violations.append(
                    soft(
                        f"Phase '{phase.name}': {animals} would have to pull on a face of "
                        f"{math.degrees(math.atan(grade)):.0f} degrees, or fit on the deck above it (not checked)",
                        hard_if=phase.rope_redirection == "none" and slips,
                    )
                )

        # Realistic summit deck density cap (<= 0.40 workers/m^2, no bogus 12-worker floor on 0.4 m^2 apex!)
        deck_spatial_cap = max(2, int(c_end.area_m2 * 0.40))
        effective_deck_crew = min(active_on_deck, deck_spatial_cap)
        peak_deck_workers = max(peak_deck_workers, effective_deck_crew)

        # Living-climbers gondola carriage packing check (closes 130-human phantom sled loophole!)
        if (
            phase.edge_type == EdgeType.NOVEL_EDGE
            and phase.novel_assumption_ref is not None
            and plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params.ballast_mode
            == "living_climbers"
            and not has_hardened_tech
        ):
            th_g5 = math.atan(grade)
            req_riders = math.ceil(
                (blk_kg * (math.sin(th_g5) + mu_k * math.cos(th_g5)))
                / (70.0 * max(math.sin(th_g5) - mu_k * math.cos(th_g5), 0.05))
            )
            # Practical ~10 m inclined sled holds at most ~20 riders per meter of lane width
            max_riders = max(20, int(phase.lane_width_m * 20.0))
            rider_margin = (max_riders - req_riders) / max(req_riders, 1)
            if rider_margin < g5_min_margin:
                g5_min_margin = rider_margin
                g5_worst_z = site.courses[phase.course_start - 1].z_bottom_m
                g5_worst_course = phase.course_start
            if req_riders > max_riders:
                g5_violations.append(
                    soft(
                        f"Phase '{phase.name}': living-climber ballast needs {req_riders} riders on one "
                        f"{phase.lane_width_m:.1f} m wide sled for {blk_kg / 1e3:.1f} t block (max {max_riders})"
                    )
                )

        # Typed drive_mode check (ZERO prose substring matching!)
        is_counterweight_novel = (
            phase.edge_type == EdgeType.NOVEL_EDGE
            and phase.novel_assumption_ref is not None
            and plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params.drive_mode
            in ("counterweight_funicular", "gantry_crane", "capstan_winch")
        )
        if (
            phase.haul_unit == "human_gang"
            and phase.edge_type not in (EdgeType.COUNTERWEIGHT, EdgeType.WATER_LOCK, EdgeType.LEVER_TIER)
            and not is_counterweight_novel
        ):
            # v3.2: Steep exterior FLANK_TRACK / ROLLING_CRADLE hauler footing & top-deck packing check!
            # Humans cannot walk/pull directly on a 51.84 deg cliff without crest redirection; with crest
            # redirection, ALL concurrent active-face hauling gangs must physically fit on the working deck!
            if phase.edge_type in (EdgeType.FLANK_TRACK, EdgeType.ROLLING_CRADLE) and grade > 0.25:
                if phase.rope_redirection == "none":
                    g5_min_margin = min(g5_min_margin, -0.5)
                    g5_violations.append(
                        soft(
                            f"Phase '{phase.name}': human gang cannot walk/haul directly on {grade:.2f} "
                            f"({math.degrees(math.atan(grade)):.1f} deg) face without crest rope redirection"
                        )
                    )
                else:
                    req_flank_team = max(4, math.ceil(hf.steady_pull_n * rope_turn / f_hum_sus))
                    chk_c = c_end  # the smallest deck of the phase
                    concurrent_deck_haulers = (
                        req_flank_team
                        * phase.lanes_up
                        * phase.parallel_tracks_per_face
                        * len(phase.active_faces)
                    )
                    max_deck_pullers = max(8, int(chk_c.area_m2 * 0.35))
                    # Rope train run length across deck (1.0 m rank pitch across lane_width_m files)
                    files_lane = max(1, int(phase.lane_width_m / ec.hauler_file_pitch_m.central))
                    train_len_m = math.ceil(req_flank_team / files_lane) * ec.hauler_rank_pitch_m.central
                    deck_margin = min(
                        (max_deck_pullers - concurrent_deck_haulers) / max(concurrent_deck_haulers, 1),
                        (chk_c.side_length_m * 0.85 - train_len_m) / max(train_len_m, 1.0),
                    )
                    if deck_margin < g5_min_margin:
                        g5_min_margin = deck_margin
                        g5_worst_z = chk_c.z_top_m
                        g5_worst_course = chk_c.course
                    if concurrent_deck_haulers > max_deck_pullers or train_len_m > chk_c.side_length_m * 0.85:
                        g5_violations.append(
                            soft(
                                f"Phase '{phase.name}': crest-redirected hauling requires {concurrent_deck_haulers} "
                                f"concurrent deck haulers ({train_len_m:.1f} m rope train) exceeding Course "
                                f"{chk_c.course} deck capacity ({max_deck_pullers} workers, {chk_c.side_length_m:.1f} m side)",
                                hard_if=_cannot_stand(concurrent_deck_haulers, body_m2, chk_c.area_m2),
                            )
                        )
            # Wet-tafla barefoot traction degrades on unstepped straight, spiral, zigzag & IER ramps > 12% grade!
            room = crew_room(phase, grade, c_end.turning_width_m, ec.hauler_file_pitch_m.central)
            foot_mult = room.grip
            req_team = max(4, math.ceil(hf.steady_pull_n * rope_turn / (f_hum_sus * foot_mult)))
            # Same packing as for the beams: files side by side, one documented file length per rope
            files_in_lane = min(room.files, max(4, phase.rope_count))
            max_team_in_lane = max(8, int(files_in_lane * ec.megalith_haulers_per_file.central))
            traction_margin = (max_team_in_lane - req_team) / max(req_team, 1)
            if traction_margin < g5_min_margin:
                g5_min_margin = traction_margin
                g5_worst_z = c_end.z_top_m
                g5_worst_course = c_end.course
            if req_team > max_team_in_lane:
                g5_violations.append(
                    soft(
                        f"Phase '{phase.name}': requires {req_team} haulers per block, exceeding "
                        f"approach lane packing capacity ({max_team_in_lane})",
                        hard_if=_cannot_stand(
                            req_team,
                            body_m2,
                            phase.lane_width_m
                            * _crew_room_m(phase.edge_type, c_end.z_top_m, grade, c_end.side_length_m),
                        ),
                    )
                )
            if phase.edge_type in BEND_ANGLE_RAD:
                # Crew length per course: the crew walks ahead of the sledge, so it reaches a bend first
                trains = [
                    (
                        c,
                        math.ceil(
                            compute_haul_force_bound(
                                c.typical_block_mass_kg, grade, mu_k, primitives, corner
                            ).steady_pull_n
                            * rope_turn
                            / (f_hum_sus * foot_mult)
                        ),
                    )
                    for c in site.courses[phase.course_start - 1 : phase.course_end]
                ]
                rank_m = ec.hauler_rank_pitch_m.central
                longest = max(team for _, team in trains)
                sledge_m = ec.sledge_length_m.central
                train_m = sledge_m + math.ceil(longest / files_in_lane) * rank_m  # with its sledge (v4.25)
                if train_m > corner_pad_m(phase):
                    dwell = (
                        ec.ramp_turn_180_dwell_s
                        if phase.edge_type == EdgeType.ZIGZAG_RAMP
                        else ec.ramp_turn_90_dwell_s
                    )
                    turn_min = dwell.central / 60.0
                    post = math.exp(
                        primitives.rope_capstan_mu_fixed_wood.pick(corner) * BEND_ANGLE_RAD[phase.edge_type]
                    )
                    g5_violations.append(
                        soft(
                            f"Phase '{phase.name}': at each bend the crew of {longest} ({train_m:.0f} m long with its sledge) is longer than the "
                            f"{corner_pad_m(phase):.1f} m pad; pulling round a post would take {math.ceil(longest * post)} people "
                            f"(room for {max_team_in_lane}), or levers must finish each turn. No extra people are charged, and "
                            f"the {turn_min:.1f} min allowed per turn was never measured"
                        )
                    )
                wrapped = [
                    c for c, team in trains if math.ceil(team / files_in_lane) * rank_m > c.side_length_m
                ]
                if wrapped:
                    g5_violations.append(
                        soft(
                            f"Phase '{phase.name}': from course {wrapped[0].course} up the crew is longer than a whole side of the "
                            f"pyramid ({wrapped[0].side_length_m:.0f} m), so it would stretch round more than one bend"
                        )
                    )

    if heaviest_meg is not None and mp.runaway_arrest == "none":
        g5_violations.append(soft("Megalith heavy-lift lacks physical runaway-arrest hardware"))

    gg_extra_strokes_per_meg: dict[str, int] = {}
    meg_ballast_reset_workers = 0
    peak_meg_crew_workers = 0
    raising_crew = 0
    meg_rope_turn = redirection_force_factor(
        mp.rope_redirection,
        mp.final_lift_mechanism,
        primitives,
        corner,
        hauls_directly(plan, mp.novel_assumption_ref),
    )
    for meg, steady_pull_n, breakaway_pull_n, m_grade in meg_hfs:
        # v3.3 Whistleblower fix: disallow negative (downhill) megalith grade when quarry sits below monolith!
        if (
            local_q_g4 is not None
            and meg.elevation_z_m + local_q_g4.elevation_below_base_m > 0.5
            and m_grade < 0.0
        ):
            g5_min_margin = min(g5_min_margin, m_grade)
            g5_violations.append(
                f"Megalith '{meg.id}': negative haul grade ({m_grade:.3f}) contradicts uphill quarry-to-monolith "
                f"rise (+{meg.elevation_z_m + local_q_g4.elevation_below_base_m:.1f} m)"
            )
        if mp.lubricant == "rolling_wood" and m_grade > 0.10 and not has_hardened_tech:
            g5_min_margin = min(g5_min_margin, (0.10 - m_grade) / max(m_grade, 0.10))
            g5_violations.append(
                soft(
                    f"Megalith '{meg.id}': loose rolling_wood rollers are statically unstable on grade {m_grade:.2f} (> 0.10)"
                )
            )
        if mp.final_lift_mechanism == EdgeType.COUNTERWEIGHT:
            # Grand Gallery counterweight ballast mass & 46.7 m stroke clearance check (v2.4/v2.5/v3.2!)
            # v3.2: Couple counterweight sled friction to T3 corner (no hardcoded 0.14 at pessimistic T3!)
            if site.has_grand_gallery and not has_hardened_tech:
                gg_th = math.radians(26.2)
                cw_mu = max(0.12, primitives.sledge_mu_k_tafla_sleepers.pick(corner) * 0.85)
                eta_sh = (
                    primitives.rope_sheave_efficiency.pick(corner)
                    if mp.rope_redirection == "rotating_sheave"
                    else 0.65
                )
                m_cw_kg = (steady_pull_n * 1.15 / max(eta_sh, 0.35)) / (
                    g * max(math.sin(gg_th) - cw_mu * math.cos(gg_th), 0.05)
                )
                # Bench-riding ballast trolley (3.8 m^2 cross-section, 2400 kg/m^3 stone/sand)
                trolley_len_m = m_cw_kg / (2400.0 * 3.8)
                max_trolley_m = 0.65 * site.grand_gallery_length_m  # leaves >= 35% (~16 m) stroke!
                cw_margin = (max_trolley_m - trolley_len_m) / max(max_trolley_m, 1.0)
                if cw_margin < g5_min_margin:
                    g5_min_margin = cw_margin
                    g5_worst_z = meg.elevation_z_m
                    g5_worst_course = meg.enclosing_course_min
                if trolley_len_m > max_trolley_m:
                    g5_violations.append(
                        soft(
                            f"Megalith '{meg.id}' Grand Gallery counterweight ({m_cw_kg / 1e3:.0f} t -> "
                            f"{trolley_len_m:.1f} m trolley) exceeds 65% of gallery length ({max_trolley_m:.1f} m)",
                            hard_if=trolley_len_m > max_trolley_m / 0.65,
                        )
                    )
                stroke_m = max(8.0, site.grand_gallery_length_m - trolley_len_m - 4.0)
                dz_m = max(0.0, meg.elevation_z_m - mp.handover_elevation_m)
                lift_len = dz_m / max(math.sin(math.atan(max(m_grade, 0.05))), 0.10)
                gg_extra_strokes_per_meg[meg.id] = max(1, math.ceil(lift_len / stroke_m))
                meg_ballast_reset_workers = max(meg_ballast_reset_workers, max(20, int(m_cw_kg / 1500.0)))
            continue
        if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and meg_na_params is not None:
            if meg_na_params.drive_mode == "rise_with_building":
                n_levers = max(4, int((2.0 * meg.length_m + meg.width_m) / 1.0))
                gain = min(meg_na_params.mechanical_advantage, 8.0) * min(
                    meg_na_params.mechanical_efficiency, 0.85
                )
                need = max(
                    8, math.ceil(steady_pull_n / (primitives.human_peak_pull_n.pick(corner) * max(gain, 1.0)))
                )
                raising_crew = max(raising_crew, need * meg_na_params.parallel_crews)
                rise_margin = (n_levers * 10 - need) / need
                if rise_margin < g5_min_margin:
                    g5_min_margin, g5_worst_z = rise_margin, meg.elevation_z_m
                    g5_worst_course = meg.enclosing_course_min
                if rise_margin < 0.0:
                    g5_violations.append(
                        soft(
                            f"Megalith '{meg.id}': raising it takes {need} people, with room for {n_levers * 10} "
                            f"on {n_levers} levers"
                        )
                    )
                continue
            if meg_na_params.drive_mode == "lever_inching":
                # v3.3 Short-stroke multi-lever inching (Arnold 1991 / Lehner 1997 Khafre basal lever bosses):
                # Physically restricted to low-grade aprons (<= 4%) to prevent uncontrolled slip-back,
                # requires >= 5 m clear pry-beam swing clearance per side, and packs <= 10 men per 1 m
                # perimeter lever slot around flanks + rear!
                if m_grade > 0.04 and not has_hardened_tech:
                    g5_min_margin = min(g5_min_margin, (0.04 - m_grade) / max(m_grade, 0.04))
                    g5_worst_z = meg.elevation_z_m
                    g5_worst_course = meg.enclosing_course_min
                    g5_violations.append(
                        soft(
                            f"Megalith '{meg.id}': short-stroke lever-inching unstable on grade {m_grade:.3f} "
                            f"(exceeds 0.04 level/gentle-apron slip-back limit)"
                        )
                    )
                if mp.corridor_width_m < meg.width_m + 8.0:
                    g5_violations.append(
                        soft(
                            f"Megalith '{meg.id}': lever-inching corridor {mp.corridor_width_m:.1f} m < "
                            f"{meg.width_m + 8.0:.1f} m needed for 4 m pry-beam swing clearance on both flanks",
                            hard_if=mp.corridor_width_m < meg.width_m,
                        )
                    )
                n_levers = max(4, int((2.0 * meg.length_m + meg.width_m) / 1.0))
                raw_lma = min(meg_na_params.mechanical_advantage, 8.0)
                eff_lma = max(1.0, raw_lma * min(meg_na_params.mechanical_efficiency, 0.85))
                f_hum_pk = primitives.human_peak_pull_n.pick(corner)
                max_lever_crew = min(plan.disputed_assumptions.peak_workforce, n_levers * 10)
                req_lever_men = max(8, math.ceil(steady_pull_n / (f_hum_pk * eff_lma)))
                peak_meg_crew_workers = max(peak_meg_crew_workers, req_lever_men)
                lev_margin = (max_lever_crew - req_lever_men) / max(req_lever_men, 1)
                if lev_margin < g5_min_margin:
                    g5_min_margin = lev_margin
                    g5_worst_z = meg.elevation_z_m
                    g5_worst_course = meg.enclosing_course_min
                if req_lever_men > max_lever_crew:
                    g5_violations.append(
                        soft(
                            f"Megalith '{meg.id}' lever-inching requires {req_lever_men} crew "
                            f"(MA_eff={eff_lma:.1f}x), exceeding perimeter slot capacity ({max_lever_crew} across "
                            f"{n_levers} levers)",
                            hard_if=req_lever_men > plan.disputed_assumptions.peak_workforce,
                        )
                    )
                continue
            if meg_na_params.drive_mode == "counterweight_funicular":
                # v2.5 symmetry: check counterweight ballast trolley length & multi-stroke re-rigging!
                if not has_hardened_tech:
                    cw_th = max(math.atan(max(m_grade, 0.10)), math.radians(26.2))
                    cw_mu_n = max(0.12, primitives.sledge_mu_k_tafla_sleepers.pick(corner) * 0.85)
                    eta_sh = (
                        primitives.rope_sheave_efficiency.pick(corner)
                        if mp.rope_redirection == "rotating_sheave"
                        else 0.65
                    )
                    m_cw_kg = (steady_pull_n * 1.15 / max(eta_sh, 0.35)) / (
                        g * max(math.sin(cw_th) - cw_mu_n * math.cos(cw_th), 0.05)
                    )
                    # Wide core-spine ballast track (up to 4.0 m x 2.0 m = 8.0 m^2 cross-section)
                    trolley_cs = (
                        3.8
                        if (site.has_grand_gallery and mp.corridor_width_m <= 4.0)
                        else min(8.0, max(3.5, mp.corridor_width_m * 0.45 * 2.0))
                    )
                    trolley_len_m = m_cw_kg / (2400.0 * trolley_cs)
                    cw_track_len = max(
                        site.grand_gallery_length_m if site.has_grand_gallery else 35.0,
                        min(80.0, (meg.elevation_z_m / max(math.sin(cw_th), 0.15)) * 0.65),
                    )
                    max_trolley_m = 0.65 * cw_track_len
                    cw_margin = (max_trolley_m - trolley_len_m) / max(max_trolley_m, 1.0)
                    if cw_margin < g5_min_margin:
                        g5_min_margin = cw_margin
                        g5_worst_z = meg.elevation_z_m
                        g5_worst_course = meg.enclosing_course_min
                    if trolley_len_m > max_trolley_m:
                        g5_violations.append(
                            soft(
                                f"Megalith '{meg.id}' novel counterweight ({m_cw_kg / 1e3:.0f} t -> "
                                f"{trolley_len_m:.1f} m trolley) exceeds 65% of ballast track ({max_trolley_m:.1f} m)",
                                hard_if=trolley_len_m > max_trolley_m / 0.65,
                            )
                        )
                    stroke_m = max(8.0, cw_track_len - trolley_len_m - 4.0)
                    dz_m = max(0.0, meg.elevation_z_m - mp.handover_elevation_m)
                    lift_len = dz_m / max(math.sin(math.atan(max(m_grade, 0.05))), 0.10)
                    gg_extra_strokes_per_meg[meg.id] = max(1, math.ceil(lift_len / stroke_m))
                    meg_ballast_reset_workers = max(meg_ballast_reset_workers, max(20, int(m_cw_kg / 1500.0)))
                continue
            # Real capstan/polyspaston traction check (Bronze-Age cap MA <= 2.5x without hardened tech!)
            raw_ma = (
                meg_na_params.mechanical_advantage
                if has_hardened_tech
                else min(meg_na_params.mechanical_advantage, 2.5)
            )
            eff_cap_eta = (
                meg_na_params.mechanical_efficiency
                if has_hardened_tech
                else min(meg_na_params.mechanical_efficiency, primitives.rope_sheave_efficiency.pick(corner))
            )
            eff_ma = max(1.0, raw_ma * eff_cap_eta)
            req_capstan_men = max(8, math.ceil(steady_pull_n * meg_rope_turn / (f_hum_sus * eff_ma)))
            peak_meg_crew_workers = max(peak_meg_crew_workers, req_capstan_men)
            # v3.2: Realistic 4.5 m horizontal sweep-bar circle spacing for ground capstans (~96 men across
            # 3 staggered longitudinal rows per 4.5 m lane slice); overhead gantry_crane rigs stack vertically
            # and longitudinally without 4.5 m ground-circle sweep interference.
            if meg_na_params.drive_mode == "gantry_crane":
                max_capstan_men = min(
                    plan.disputed_assumptions.peak_workforce,
                    max(256, int(mp.corridor_width_m / 3.0) * 160),
                )
            else:
                max_capstan_men = min(
                    plan.disputed_assumptions.peak_workforce,
                    max(64, int(mp.corridor_width_m / 4.5) * 96),
                )
            cap_margin = (max_capstan_men - req_capstan_men) / max(req_capstan_men, 1)
            if cap_margin < g5_min_margin:
                g5_min_margin = cap_margin
                g5_worst_z = meg.elevation_z_m
                g5_worst_course = meg.enclosing_course_min
            if req_capstan_men > max_capstan_men:
                g5_violations.append(
                    soft(
                        f"Megalith '{meg.id}' capstan/gantry requires {req_capstan_men} operators "
                        f"(MA={eff_ma:.1f}x), exceeding workyard/workforce capacity ({max_capstan_men})",
                        hard_if=req_capstan_men > plan.disputed_assumptions.peak_workforce,
                    )
                )
            continue

        if mp.haul_unit == "elephant_team":
            req_el = max(1, math.ceil(steady_pull_n * meg_rope_turn / f_el))
            avail_el = plan.disputed_assumptions.draft_animals.elephants
            meg_trac_margin = (avail_el - req_el) / max(req_el, 1)
            if meg_trac_margin < g5_min_margin:
                g5_min_margin = meg_trac_margin
                g5_worst_z = meg.elevation_z_m
                g5_worst_course = meg.enclosing_course_min
            if req_el > avail_el:
                g5_violations.append(
                    f"Megalith '{meg.id}' elephant lift requires {req_el} elephants, exceeding {avail_el}"
                )
        elif mp.haul_unit == "oxen_team":
            if mp.final_lift_mechanism == EdgeType.HATNUB_RAMP:
                g5_violations.append(
                    soft(f"Megalith '{meg.id}': oxen teams cannot climb Hatnub flanking staircases")
                )
            ox_foot_m = (
                max(0.40, 1.0 - 4.0 * (m_grade - 0.12))
                if mp.lubricant == "wetted_tafla_sleepers" and m_grade > 0.12
                else 1.0
            )
            req_ox = max(1, math.ceil(steady_pull_n * meg_rope_turn / (f_ox * ox_foot_m)))
            avail_ox = plan.disputed_assumptions.draft_animals.oxen
            max_yoke_ox = 48 if m_grade <= 0.05 else 32
            eff_ox_cap = min(avail_ox, max_yoke_ox)
            meg_trac_margin = (eff_ox_cap - req_ox) / max(req_ox, 1)
            if meg_trac_margin < g5_min_margin:
                g5_min_margin = meg_trac_margin
                g5_worst_z = meg.elevation_z_m
                g5_worst_course = meg.enclosing_course_min
            if req_ox > avail_ox:
                g5_violations.append(
                    f"Megalith '{meg.id}' oxen lift requires {req_ox} oxen, exceeding {avail_ox}"
                )
            elif req_ox > max_yoke_ox:
                g5_violations.append(
                    soft(
                        f"Megalith '{meg.id}' oxen lift requires {req_ox} linked oxen on grade {m_grade:.2f}, "
                        f"exceeding {max_yoke_ox}-ox multi-yoke harness coordination limit"
                    )
                )
        else:
            if (
                mp.final_lift_mechanism == EdgeType.HATNUB_RAMP
                and m_grade > ec.hatnub_max_grade.central
                and not has_hardened_tech
            ):
                g5_violations.append(
                    soft(
                        f"Megalith '{meg.id}': Hatnub stepped ramp grade {m_grade:.2f} exceeds engine cap "
                        f"{ec.hatnub_max_grade.central:.2f} (hatnub_max_grade, unsourced)"
                    )
                )
            f_per_hauler = (
                primitives.human_peak_pull_n.pick(corner) if mp.burst_heave_and_chock else f_hum_sus
            )
            # Wet-tafla barefoot traction degrades on unstepped straight ramps > 12%
            if (
                mp.final_lift_mechanism == EdgeType.STRAIGHT_RAMP
                and mp.lubricant == "wetted_tafla_sleepers"
                and m_grade > 0.12
            ):
                f_per_hauler *= max(0.45, 1.0 - 3.5 * (m_grade - 0.12))
            side_by_side = max(1, int(mp.corridor_width_m / ec.hauler_file_pitch_m.central))
            if mp.final_lift_mechanism == EdgeType.HATNUB_RAMP:
                # A block ramp has a wet strip in every lane, a ramp for the beams alone has one (v4.27)
                # The beam goes up the stepped ramp at its height, or the last one below it (v4.28)
                stepped = [p for p in plan.lifting_phases if p.edge_type == EdgeType.HATNUB_RAMP]
                reached = [p for p in stepped if p.course_start <= meg.enclosing_course_min]
                lane_m = (
                    (reached or stepped)[-1 if reached else 0].lane_width_m
                    if stepped
                    else mp.corridor_width_m
                )
                lane = stepped_lane(
                    lane_m,
                    max(meg.width_m, site.courses[0].turning_width_m),
                    m_grade,
                    mp.lubricant == "wetted_tafla_sleepers",
                    ec.hauler_file_pitch_m.central,
                )
                side_by_side = max(1, int(mp.corridor_width_m / lane_m + 1e-9)) * lane.files
                f_per_hauler *= lane.grip
            # Every heave starts from rest on the chocks, so it must overcome static friction
            pull_n = breakaway_pull_n if mp.burst_heave_and_chock else steady_pull_n
            pull_n *= meg_rope_turn
            req_meg_haulers = max(1, math.ceil(pull_n / f_per_hauler))
            peak_meg_crew_workers = max(peak_meg_crew_workers, req_meg_haulers)
            # Parallel hauler files cannot exceed rope_count or extreme lateral rope splay (>9 m/side)!
            n_files = min(
                side_by_side,
                max(4, mp.rope_count),
                max(12, int((meg.width_m + 18.0) / ec.hauler_file_pitch_m.central)),
            )
            max_meg_haulers = min(
                plan.disputed_assumptions.peak_workforce,
                max(10, int(n_files * ec.megalith_haulers_per_file.central)),
            )
            meg_trac_margin = (max_meg_haulers - req_meg_haulers) / max(req_meg_haulers, 1)
            if meg_trac_margin < g5_min_margin:
                g5_min_margin = meg_trac_margin
                g5_worst_z = meg.elevation_z_m
                g5_worst_course = meg.enclosing_course_min
            if req_meg_haulers > max_meg_haulers:
                g5_violations.append(
                    soft(
                        f"Megalith '{meg.id}' lift requires {req_meg_haulers} haulers on grade {m_grade:.3f}, "
                        f"exceeding {mp.corridor_width_m:.1f} m / {mp.rope_count}-rope corridor capacity ({max_meg_haulers})",
                        hard_if=req_meg_haulers > plan.disputed_assumptions.peak_workforce
                        or _cannot_stand(
                            req_meg_haulers,
                            body_m2,
                            mp.corridor_width_m
                            * _crew_room_m(
                                mp.final_lift_mechanism,
                                meg.elevation_z_m,
                                m_grade,
                                site.courses[meg.enclosing_course_min - 1].side_length_m,
                            ),
                        ),
                    )
                )
            if mp.has_90deg_turns and mp.final_lift_mechanism in BEND_ANGLE_RAD:
                post = math.exp(
                    primitives.rope_capstan_mu_fixed_wood.pick(corner)
                    * BEND_ANGLE_RAD[mp.final_lift_mechanism]
                )
                at_bend = math.ceil(req_meg_haulers * post)
                if at_bend > max_meg_haulers:
                    g5_violations.append(
                        soft(
                            f"Megalith '{meg.id}': pulling round a post at a bend would take {at_bend} people "
                            f"(room for {max_meg_haulers}); no other way round is designed"
                        )
                    )

    g5_status = (
        GateStatus.HARD_FAIL
        if g5_violations
        else GateStatus.MARGINAL
        if g5_min_margin < 0.15
        else GateStatus.PASS
    )
    gate_g5 = GateResult(
        gate_id="G5",
        name="Traction, Crew/Animal Density & Runaway Safety",
        status=g5_status,
        min_margin=round(g5_min_margin, 4),
        governing_equation="F_pull = k_dyn*m*g*(sin(theta)+mu*cos(theta)) <= F_lane_capacity",
        worst_elevation_m=round(g5_worst_z, 2),
        worst_course=g5_worst_course,
        details={
            "peak_deck_workers": peak_deck_workers,
            "megalith_steady_pull_kn": round(meg_hf.steady_pull_n / 1e3, 1) if meg_hf else 0.0,
        },
        violations=g5_violations,
    )

    return G5Result(
        gate_g5=gate_g5,
        f_hum_sus=f_hum_sus,
        gg_extra_strokes_per_meg=gg_extra_strokes_per_meg,
        meg_ballast_reset_workers=meg_ballast_reset_workers,
        peak_deck_workers=peak_deck_workers,
        peak_meg_crew_workers=peak_meg_crew_workers,
        raising_crew=raising_crew,
    )
