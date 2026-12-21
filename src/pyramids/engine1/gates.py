"""Engine 1 six fail-fast physics gates (G1-G6) and TransportEdge mechanics.

Every lifting archetype (ramps, internal/edge ramps, Hatnub steep ramps,
counterweights, flank tracks, water locks, levers, rolling cradles, hybrids,
and agent-defined NovelEdge mechanisms) passes through the exact same equations.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from pyramids.bounds.closed_form import (
    compute_haul_force_bound,
    compute_hydrostatic_bound,
    compute_straight_ramp_volume,
    min_corner_turn_pad_m,
)
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    GateResult,
    GateStatus,
    LiftingPhase,
    MegalithElement,
    PrimitiveSet,
    SiteDossier,
)
from pyramids.engine2.supply import labor_regime_factors

Corner = Literal["low", "central", "high"]


@dataclass(frozen=True)
class Engine1Metrics:
    gates: dict[str, GateResult]
    total_temp_fill_m3: float
    recycled_temp_fill_m3: float
    disposed_temp_fill_m3: float
    embodied_mechanical_energy_tj: float
    bulk_stacking_years: float
    granite_campaign_years: float
    temp_works_and_finishing_years: float
    total_years: float
    peak_deck_workers: int
    peak_total_stacking_workers: int
    bottleneck_summary: list[str]


def _effective_mu_k(
    lubricant: str,
    edge_type: EdgeType,
    plan: ConstructionPlan,
    novel_ref: str | None,
    primitives: PrimitiveSet,
    corner: Corner,
) -> float:
    if edge_type == EdgeType.NOVEL_EDGE and novel_ref:
        return plan.get_novel_assumption(novel_ref).quantitative_params.effective_friction_mu_k
    if edge_type == EdgeType.ROLLING_CRADLE or lubricant == "rolling_wood":
        return 0.08 if corner == "low" else 0.11 if corner == "central" else 0.15
    if lubricant == "dry_sand":
        return primitives.sledge_mu_k_dry_sand.pick(corner)
    if lubricant == "wetted_sand":
        return primitives.sledge_mu_k_wet_sand.pick(corner)
    return primitives.sledge_mu_k_tafla_sleepers.pick(corner)


def _rope_capstan_multiplier(
    redirection: str,
    primitives: PrimitiveSet,
    corner: Corner,
    wrap_angle_rad: float = math.pi / 2.0,
) -> float:
    """Force loss factor T_in / T_out >= 1 due to rope redirection friction."""
    if redirection == "none":
        return 1.0
    if redirection == "rotating_sheave":
        eta = primitives.rope_sheave_efficiency.pick(corner)
        return 1.0 / max(eta, 0.2)
    # Fixed wooden/stone bollard or log: Euler-Eytelwein capstan equation T2 = T1 * exp(mu * theta)
    mu_cap = primitives.rope_capstan_mu_fixed_wood.pick(corner)
    return math.exp(mu_cap * wrap_angle_rad)


def _phase_temp_volume_m3(
    phase: LiftingPhase,
    site: SiteDossier,
    primitives: PrimitiveSet,
    corner: Corner,
) -> tuple[float, float, bool]:
    """Return (temp_fill_volume_m3, max_run_m, fits_plateau_boundary)."""
    c_start = site.courses[phase.course_start - 1]
    c_end = site.courses[phase.course_end - 1]
    z_top = c_end.z_top_m
    z_bot = c_start.z_bottom_m
    total_width = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
    face = phase.active_faces[0]

    if phase.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
        rv = compute_straight_ramp_volume(
            site, primitives, z_top, phase.grade_tan_theta, total_width, face, corner
        )
        vol = (
            rv.unretained_volume_m3
            if phase.retaining_wall_type == "none_unretained"
            else rv.retained_volume_m3 + 0.20 * (rv.unretained_volume_m3 - rv.retained_volume_m3)
        )
        return vol, rv.run_length_m, rv.fits_face_run_limit

    if phase.edge_type == EdgeType.SPIRAL_RAMP:
        # Clinging wrap-around ramp along perimeter: width * triangular fill wedge along path
        avg_perim = 4.0 * 0.5 * (c_start.side_length_m + c_end.side_length_m)
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        # Effective clinging fill cross-section ~0.5 * w^2 * tan(51.8 deg) + retaining crib
        tan_pyr = math.tan(math.radians(site.slope_deg))
        cross_sec = 0.5 * (total_width**2) * min(tan_pyr, 1.3)
        vol = path_len * cross_sec
        return vol, min(path_len, avg_perim), True

    if phase.edge_type == EdgeType.ZIGZAG_RAMP:
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        # Single-face terraced embankment
        avg_h = 0.5 * (z_bot + z_top)
        vol = 0.35 * path_len * total_width * min(avg_h, 18.0)
        return vol, c_start.side_length_m, True

    if phase.edge_type in (EdgeType.INTERNAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
        # Built inside pyramid footprint; temporary fill is mainly backfill/plugging ~2-4%
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        vol = path_len * total_width * 2.5 * 0.15
        return vol, 0.0, True

    if phase.edge_type == EdgeType.WATER_LOCK:
        # Shaft containment masonry + clay/gypsum/bitumen liner volume
        shaft_area = 25.0  # 5m x 5m minimum lock footprint per track
        wall_vol = (z_top - z_bot) * 4.0 * 5.0 * 3.0  # 3m thick collar wall
        return wall_vol + shaft_area * 2.0, 0.0, True

    # Levers, cradles, counterweights, flank tracks, novel edges: minimal earthen fill
    return 5000.0, 0.0, True


def _phase_for_course(plan: ConstructionPlan, course_num: int) -> LiftingPhase:
    for p in plan.lifting_phases:
        if p.course_start <= course_num <= p.course_end:
            return p
    raise KeyError(f"No lifting phase covers course {course_num}")


def _megalith_mass(meg: MegalithElement, corner: Corner) -> float:
    if corner == "low":
        return meg.unit_mass_low_kg
    if corner == "high":
        return meg.unit_mass_high_kg
    return meg.unit_mass_central_kg


def evaluate_engine1_gates(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    corner: Corner = "central",
    bedrock_corner: Corner = "central",
) -> Engine1Metrics:
    """Run Gates G1-G6 across all courses and the 80-tonne granite gauntlet."""
    g = primitives.gravity_m_s2.pick(corner)
    rho_core = site.core_density_kg_m3.pick(corner)
    rho_casing = site.casing_density_kg_m3.pick(corner)
    rho_fill = primitives.ramp_fill_density_kg_m3.pick(corner)
    f_bed = site.bedrock_volume_fraction.pick(bedrock_corner)
    f_void = site.internal_void_and_porosity_fraction.pick(bedrock_corner)
    phi_rad = math.radians(primitives.ramp_angle_of_repose_deg.pick(corner))
    has_hardened_tech = (
        "hardened_alloy_mechanical" in plan.disputed_assumptions.allowed_tech_tiers
        or "novel_stone_manipulation" in plan.disputed_assumptions.allowed_tech_tiers
    )

    # =========================================================================
    # GATE G1: Mass, Volume, Parasitic Work & Spoil-Sink Closure
    # =========================================================================
    total_temp_vol = 0.0
    recycled_vol = 0.0
    disposed_vol = 0.0
    g1_violations: list[str] = []
    g1_worst_z = 0.0
    g1_worst_course = 1
    g1_min_margin = 1.0
    temp_lift_energy_j = 0.0

    # Account for dedicated megalith straight ramp if different from lower bulk phase
    phase_runs: dict[str, tuple[float, float, bool]] = {}
    for phase in plan.lifting_phases:
        vol, run_m, fits_plateau = _phase_temp_volume_m3(phase, site, primitives, corner)
        phase_runs[phase.name] = (vol, run_m, fits_plateau)
        total_temp_vol += vol
        rec = vol * phase.recycle_into_upper_core_fraction
        disp = vol - rec
        recycled_vol += rec
        disposed_vol += disp

        c_end = site.courses[phase.course_end - 1]
        # Gravity work to lift temp fill to centroid (~H/3 for ramp prism)
        temp_lift_energy_j += vol * rho_fill * g * (c_end.z_top_m / 3.0)

        sink_cap = site.plateau.spoil_sinks_m3.get(phase.spoil_sink, 0.0)
        if disp > 1000.0:
            margin = (sink_cap - disp) / max(sink_cap, 1.0)
            if margin < g1_min_margin:
                g1_min_margin = margin
                g1_worst_z = c_end.z_top_m
                g1_worst_course = c_end.course
            if disp > sink_cap:
                g1_violations.append(
                    f"Phase '{phase.name}': disposed temp fill {disp:,.0f} m3 exceeds "
                    f"spoil sink '{phase.spoil_sink}' capacity ({sink_cap:,.0f} m3)"
                )

    # Also check ratio of temp fill to net masonry (>1.5x is extreme mass explosion)
    net_masonry_v = site.net_masonry_volume_m3(bedrock_corner, bedrock_corner)
    total_sink_cap = sum(site.plateau.spoil_sinks_m3.values())
    if disposed_vol > total_sink_cap:
        margin_tot = (total_sink_cap - disposed_vol) / max(total_sink_cap, 1.0)
        g1_min_margin = min(g1_min_margin, margin_tot)
        g1_violations.append(
            f"Total disposed spoil {disposed_vol:,.0f} m3 exceeds all Giza sinks ({total_sink_cap:,.0f} m3)"
        )

    g1_status = (
        GateStatus.HARD_FAIL
        if g1_violations
        else GateStatus.MARGINAL
        if g1_min_margin < 0.15
        else GateStatus.PASS
    )
    gate_g1 = GateResult(
        gate_id="G1",
        name="Mass, Volume & Spoil-Sink Closure",
        status=g1_status,
        min_margin=round(g1_min_margin, 4),
        governing_equation="V_disposed = V_temp * (1 - f_recycle) <= V_spoil_sink",
        worst_elevation_m=round(g1_worst_z, 2),
        worst_course=g1_worst_course,
        details={
            "net_masonry_volume_m3": round(net_masonry_v, 1),
            "total_temp_fill_m3": round(total_temp_vol, 1),
            "recycled_temp_fill_m3": round(recycled_vol, 1),
            "disposed_temp_fill_m3": round(disposed_vol, 1),
            "temp_to_masonry_ratio": round(total_temp_vol / max(net_masonry_v, 1.0), 3),
        },
        violations=g1_violations,
    )

    # =========================================================================
    # GATE G2: 3D Geometric Clearance, Taper Crunch & Deck Bridging
    # =========================================================================
    g2_violations: list[str] = []
    g2_min_margin = 5.0
    g2_worst_z = 0.0
    g2_worst_course = 1

    for phase in plan.lifting_phases:
        _, run_m, fits_plateau = phase_runs[phase.name]
        c_end = site.courses[phase.course_end - 1]
        face = phase.active_faces[0]
        max_run = site.plateau.max_ramp_run_by_face_m[face]

        if phase.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
            run_margin = (max_run - run_m) / max(max_run, 1.0)
            if run_margin < g2_min_margin:
                g2_min_margin = run_margin
                g2_worst_z = c_end.z_top_m
                g2_worst_course = c_end.course
            if not fits_plateau:
                g2_violations.append(
                    f"Phase '{phase.name}': straight ramp run {run_m:.0f} m overflows "
                    f"{face} plateau boundary ({max_run:.0f} m)"
                )

        # Swept-path 90-deg corner clearance for 2.5 t bulk sledge (~2.2m x 1.3m)
        if phase.edge_type in (
            EdgeType.SPIRAL_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.INTERNAL_RAMP,
            EdgeType.INTEGRATED_EDGE_RAMP,
        ):
            req_pad = min_corner_turn_pad_m(2.2, 1.3, margin_m=0.45)
            pad_margin = (phase.corner_turn_pad_m - req_pad) / req_pad
            if pad_margin < g2_min_margin:
                g2_min_margin = pad_margin
                g2_worst_z = c_end.z_top_m
                g2_worst_course = c_end.course
            if phase.corner_turn_pad_m < req_pad:
                g2_violations.append(
                    f"Phase '{phase.name}': corner turn pad {phase.corner_turn_pad_m:.2f} m "
                    f"< required {req_pad:.2f} m for standard sledge"
                )

        # Check shrinking summit perimeter/area vs ramp/track footprint at top of phase
        top_side = c_end.side_length_m
        req_width = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
        if (
            phase.edge_type
            in (
                EdgeType.STRAIGHT_RAMP,
                EdgeType.HATNUB_RAMP,
                EdgeType.ZIGZAG_RAMP,
            )
            and req_width > top_side * 0.9
        ):
            width_margin = (top_side * 0.9 - req_width) / max(req_width, 1.0)
            g2_min_margin = min(g2_min_margin, width_margin)
            g2_worst_z = c_end.z_top_m
            g2_worst_course = c_end.course
            g2_violations.append(
                f"Phase '{phase.name}': ramp top width {req_width:.1f} m exceeds "
                f"course {c_end.course} face width {top_side:.1f} m"
            )

        # Ledge depth check for step-by-step levers on upper courses
        if phase.edge_type == EdgeType.LEVER_TIER:
            # Horizontal step width = course_height / tan(51.84 deg)
            tan_pyr = math.tan(math.radians(site.slope_deg))
            min_step_w = min(
                site.courses[c - 1].height_m / tan_pyr
                for c in range(phase.course_start, phase.course_end + 1)
            )
            # Need >= 0.45 m ledge or temporary timber crib extension to seat lever + block
            if min_step_w < 0.35:
                g2_violations.append(
                    f"Phase '{phase.name}': upper course step width {min_step_w:.2f} m too narrow "
                    f"for unshored step-lever staging"
                )

    # Megalith 8m granite beam swept-path corner check
    mp = plan.megalith_plan
    heaviest_meg = max(site.megaliths, key=lambda m: _megalith_mass(m, corner))
    if mp.has_90deg_turns:
        req_meg_pad = min_corner_turn_pad_m(heaviest_meg.length_m, heaviest_meg.width_m, 0.75)
        meg_pad_margin = (mp.turn_pad_width_m - req_meg_pad) / req_meg_pad
        if meg_pad_margin < g2_min_margin:
            g2_min_margin = meg_pad_margin
            g2_worst_z = heaviest_meg.elevation_z_m
            g2_worst_course = heaviest_meg.enclosing_course_min
        if mp.turn_pad_width_m < req_meg_pad:
            g2_violations.append(
                f"Megalith 90-deg turn pad {mp.turn_pad_width_m:.2f} m < required "
                f"{req_meg_pad:.2f} m for {heaviest_meg.length_m:.1f} m granite beam"
            )
    if mp.corridor_width_m < heaviest_meg.width_m + 1.0:
        g2_violations.append(
            f"Megalith corridor width {mp.corridor_width_m:.2f} m too tight for "
            f"{heaviest_meg.width_m:.2f} m wide granite beam + clearance"
        )

    # Bridging over Grand Gallery trench (z=21-43 m)
    if not mp.bridging_over_grand_gallery:
        g2_violations.append(
            "Plan omits temporary bridging/shoring across open Grand Gallery trench (z=21-43 m)"
        )

    # Surveying sightline check: full 4-face occlusion with 0 exposed corners & no internal lines
    sf = plan.surveying_and_finishing
    if sf.corners_kept_exposed == 0 and not sf.has_internal_or_notched_sightlines:
        g2_violations.append(
            "All 4 pyramid corners occluded with no notched or internal surveying sightline protocol"
        )

    g2_status = (
        GateStatus.HARD_FAIL
        if g2_violations
        else GateStatus.MARGINAL
        if g2_min_margin < 0.12
        else GateStatus.PASS
    )
    gate_g2 = GateResult(
        gate_id="G2",
        name="3D Geometric Clearance, Taper Crunch & Sightlines",
        status=g2_status,
        min_margin=round(g2_min_margin, 4),
        governing_equation="L_run <= L_plateau; W_pad >= sqrt(L^2 + W^2) + 2*c; sightlines_ok",
        worst_elevation_m=round(g2_worst_z, 2),
        worst_course=g2_worst_course,
        details={
            "heaviest_megalith_length_m": heaviest_meg.length_m,
            "megalith_has_turns": mp.has_90deg_turns,
            "corners_exposed": sf.corners_kept_exposed,
        },
        violations=g2_violations,
    )

    # =========================================================================
    # GATE G3: Geotechnical & Earthworks Stability
    # =========================================================================
    g3_violations: list[str] = []
    g3_min_fos = 5.0
    g3_worst_z = 0.0
    g3_worst_course = 1

    # Rankine active earth pressure coefficient Ka = tan^2(45 - phi/2)
    ka = math.tan(math.pi / 4.0 - phi_rad / 2.0) ** 2
    limestone_bear_pa = primitives.limestone_bearing_mpa.pick(corner) * 1e6

    for phase in plan.lifting_phases:
        c_end = site.courses[phase.course_end - 1]
        h_ramp = c_end.z_top_m

        if phase.edge_type in (
            EdgeType.STRAIGHT_RAMP,
            EdgeType.SPIRAL_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.HATNUB_RAMP,
        ):
            # Active lateral pressure at toe + haul surcharge (~15 kPa)
            surcharge_pa = 15_000.0
            p_active_pa = ka * (rho_fill * g * h_ramp + surcharge_pa)
            # Mudbrick/tafla cellular retaining walls handle moderate heights;
            # unretained earthen ramps stable at phi (FoS ~1.35)
            if phase.retaining_wall_type == "none_unretained":
                fos_wall = 1.35
            elif phase.retaining_wall_type == "tafla_mudbrick_cellular":
                # Cellular mudbrick wall resisting capacity scales with effective wall base ~0.35*H
                # but mudbrick compressive/shear degrades above ~65-75 m without stone buttressing
                wall_cap_pa = 420_000.0
                fos_wall = wall_cap_pa / max(p_active_pa, 1.0)
            else:
                wall_cap_pa = 1_200_000.0
                fos_wall = wall_cap_pa / max(p_active_pa, 1.0)

            # Hatnub steep earthen ramp bollard pull-out check
            if (
                phase.edge_type == EdgeType.HATNUB_RAMP
                and phase.retaining_wall_type != "dressed_stone_retained"
            ):
                # Bedrock-cut bollards hold; earthen fill bollards pull out under heavy tension
                fos_wall = min(fos_wall, 0.85)
                g3_violations.append(
                    f"Phase '{phase.name}': Hatnub steep-ramp bollards anchored in earthen fill "
                    f"rather than dressed stone/bedrock risk pull-out shear failure"
                )

            if fos_wall < g3_min_fos:
                g3_min_fos = fos_wall
                g3_worst_z = h_ramp
                g3_worst_course = c_end.course
            if fos_wall < 1.2:
                g3_violations.append(
                    f"Phase '{phase.name}': retaining wall active earth pressure FoS={fos_wall:.2f} "
                    f"< 1.20 at z={h_ramp:.1f} m (p_a={p_active_pa / 1e3:.0f} kPa)"
                )

            # Subgrade bearing under ramp toe (allowable on plateau ~limestone_bear_pa * 0.5)
            toe_stress_pa = rho_fill * g * h_ramp
            fos_bear = (0.5 * limestone_bear_pa) / max(toe_stress_pa, 1.0)
            g3_min_fos = min(g3_min_fos, fos_bear)
            if fos_bear < 1.5:
                g3_violations.append(
                    f"Phase '{phase.name}': ramp toe bearing stress {toe_stress_pa / 1e6:.2f} MPa "
                    f"exceeds subgrade safe limit (FoS={fos_bear:.2f})"
                )

    # Sledge runner contact pressure under heaviest granite beam (~70 t on 2 runners 8m x 0.25m)
    meg_mass = _megalith_mass(heaviest_meg, corner)
    runner_area_m2 = 2.0 * heaviest_meg.length_m * 0.25
    runner_stress_pa = (meg_mass * g) / runner_area_m2
    # Compacted tafla + timber sleepers allowable bearing ~1.5 MPa
    fos_runner = 1_500_000.0 / max(runner_stress_pa, 1.0)
    g3_min_fos = min(g3_min_fos, fos_runner)
    if fos_runner < 1.2:
        g3_violations.append(
            f"Heavy granite sledge runner contact pressure {runner_stress_pa / 1e6:.2f} MPa "
            f"exceeds timber/tafla track rutting limit (FoS={fos_runner:.2f})"
        )

    g3_margin = g3_min_fos - 1.2
    g3_status = (
        GateStatus.HARD_FAIL
        if g3_violations
        else GateStatus.MARGINAL
        if g3_min_fos < 1.4
        else GateStatus.PASS
    )
    gate_g3 = GateResult(
        gate_id="G3",
        name="Geotechnical & Earthworks Stability",
        status=g3_status,
        min_margin=round(g3_margin, 4),
        governing_equation="FoS_wall >= 1.20 against K_a*(rho*g*H + q); runner_p <= 1.5 MPa",
        worst_elevation_m=round(g3_worst_z, 2),
        worst_course=g3_worst_course,
        details={
            "min_fos": round(g3_min_fos, 3),
            "rankine_ka": round(ka, 3),
            "granite_runner_stress_mpa": round(runner_stress_pa / 1e6, 3),
        },
        violations=g3_violations,
    )

    # =========================================================================
    # GATE G4: Structural, Masonry, Rigging & Hydraulic Integrity
    # =========================================================================
    g4_violations: list[str] = []
    g4_min_fos = 5.0
    g4_worst_z = 0.0
    g4_worst_course = 1
    rope_ult_pa = primitives.rope_tensile_mpa.pick(corner) * 1e6
    cedar_ult_pa = primitives.cedar_bending_mpa.pick(corner) * 1e6
    water_lift_extra_j = 0.0

    for phase in plan.lifting_phases:
        c_end = site.courses[phase.course_end - 1]
        c_start = site.courses[phase.course_start - 1]
        max_blk_kg = max(
            site.courses[c - 1].typical_block_mass_kg for c in range(phase.course_start, phase.course_end + 1)
        )
        mu_k = _effective_mu_k(
            phase.lubricant, phase.edge_type, plan, phase.novel_assumption_ref, primitives, corner
        )
        # Hard realism: wood-on-wood/limestone rolling friction on dusty ramps >= 0.055 without metal bearings
        if not has_hardened_tech and mu_k < 0.055:
            mu_k = 0.055

        # Rope stress + capstan loss check
        grade = (
            math.tan(math.radians(site.slope_deg))
            if phase.edge_type == EdgeType.FLANK_TRACK
            else phase.grade_tan_theta
        )
        hf = compute_haul_force_bound(max_blk_kg, grade, mu_k, primitives, corner)
        wrap_rad = (
            math.pi
            if phase.edge_type in (EdgeType.FLANK_TRACK, EdgeType.COUNTERWEIGHT)
            else (math.pi / 2.0 if phase.rope_redirection != "none" else 0.0)
        )
        cap_mult = _rope_capstan_multiplier(phase.rope_redirection, primitives, corner, wrap_rad)
        total_rope_tension_n = hf.design_pull_n * cap_mult
        rope_area_m2 = phase.rope_count * (math.pi * (phase.rope_diameter_m / 2.0) ** 2)
        rope_fos = (rope_ult_pa * rope_area_m2) / max(total_rope_tension_n, 1.0)
        if rope_fos < g4_min_fos:
            g4_min_fos = rope_fos
            g4_worst_z = c_end.z_top_m
            g4_worst_course = c_end.course
        if rope_fos < 1.5:
            g4_violations.append(
                f"Phase '{phase.name}': rope FoS={rope_fos:.2f} < 1.50 "
                f"(capstan mult={cap_mult:.2f}x, design tension={total_rope_tension_n / 1e3:.1f} kN)"
            )

        # Timber bending stress check for levers / rolling cradles
        if phase.edge_type in (EdgeType.LEVER_TIER, EdgeType.ROLLING_CRADLE):
            # 2 lever beams, 0.20m x 0.20m cedar section, 1.2m lever arm under 0.5*W each
            section_mod_m3 = 2.0 * (0.20 * (0.20**2) / 6.0)
            moment_nm = (0.5 * max_blk_kg * g * 1.25) * 0.9
            bend_stress_pa = moment_nm / section_mod_m3
            timber_fos = cedar_ult_pa / max(bend_stress_pa, 1.0)
            if timber_fos < g4_min_fos:
                g4_min_fos = timber_fos
                g4_worst_z = c_start.z_bottom_m
                g4_worst_course = c_start.course
            if timber_fos < 1.5:
                g4_violations.append(
                    f"Phase '{phase.name}': timber lever/cradle bending FoS={timber_fos:.2f} < 1.50 "
                    f"on {max_blk_kg / 1e3:.1f} t blocks"
                )

        # Hydraulic hydrostatic burst & karstic seepage gate
        if phase.edge_type == EdgeType.WATER_LOCK:
            # Evaluate stepped lock stage height (assume 15 m chambers unless full single shaft)
            head_m = min(c_end.z_top_m - c_start.z_bottom_m, 35.0)
            hb = compute_hydrostatic_bound(
                head_m, wall_thickness_m=4.0, site=site, primitives=primitives, primitive_corner=corner
            )
            if hb.unreinforced_masonry_sliding_fos < g4_min_fos:
                g4_min_fos = hb.unreinforced_masonry_sliding_fos
                g4_worst_z = c_end.z_top_m
                g4_worst_course = c_end.course
            if hb.unreinforced_masonry_sliding_fos < 1.5:
                g4_violations.append(
                    f"Phase '{phase.name}': hydrostatic pressure {hb.pressure_mpa:.2f} MPa "
                    f"at {head_m:.1f} m head breaches unreinforced masonry sliding stability "
                    f"(FoS={hb.unreinforced_masonry_sliding_fos:.2f} < 1.50)"
                )
            if not phase.water_shaft_lined:
                g4_violations.append(
                    f"Phase '{phase.name}': unlined water shaft in karstic Mokattam limestone "
                    f"suffers catastrophic seepage loss"
                )
            # Energy to pump/carry makeup water (lock volume + seepage) if manual from Nile
            if phase.water_source == "nile_manual_lift":
                # Estimate ~5 m3 makeup water per block lifted across lock losses + evaporation
                n_blks = sum(
                    (site.courses[c - 1].core_volume_m3 + site.courses[c - 1].casing_volume_m3)
                    * rho_core
                    / site.courses[c - 1].typical_block_mass_kg
                    for c in range(phase.course_start, phase.course_end + 1)
                )
                water_m3 = n_blks * 5.0
                water_lift_extra_j += (water_m3 / 1000.0) * hb.water_lift_energy_mj_per_1000m3 * 1e6 / 0.40

    # Megalith 60-70 t granite beam rigging / lever / hydraulic check
    meg_mu = _effective_mu_k(
        mp.lubricant, mp.final_lift_mechanism, plan, mp.novel_assumption_ref, primitives, corner
    )
    # Hard realism: non-alloy rolling/sliding wood on dusty limestone cannot hold mu_k < 0.055
    if not has_hardened_tech and meg_mu < 0.055:
        meg_mu = 0.055
    meg_grade = (
        math.tan(math.radians(site.slope_deg))
        if mp.final_lift_mechanism == EdgeType.FLANK_TRACK
        else mp.grade_tan_theta
    )
    meg_hf = compute_haul_force_bound(meg_mass, meg_grade, meg_mu, primitives, corner)
    meg_wrap = (
        math.pi
        if mp.final_lift_mechanism in (EdgeType.COUNTERWEIGHT, EdgeType.FLANK_TRACK)
        else (math.pi / 2.0 if mp.rope_redirection != "none" else 0.0)
    )
    meg_cap = _rope_capstan_multiplier(mp.rope_redirection, primitives, corner, meg_wrap)
    meg_tension_n = meg_hf.design_pull_n * meg_cap
    meg_rope_area = mp.rope_count * (math.pi * (mp.rope_diameter_m / 2.0) ** 2)
    meg_rope_fos = (rope_ult_pa * meg_rope_area) / max(meg_tension_n, 1.0)
    if meg_rope_fos < g4_min_fos:
        g4_min_fos = meg_rope_fos
        g4_worst_z = heaviest_meg.elevation_z_m
        g4_worst_course = heaviest_meg.enclosing_course_min
    if meg_rope_fos < 1.5:
        g4_violations.append(
            f"Megalith 60-70 t granite lift rope FoS={meg_rope_fos:.2f} < 1.50 "
            f"(tension={meg_tension_n / 1e3:.0f} kN, capstan={meg_cap:.2f}x across {mp.rope_count} ropes)"
        )
    if mp.final_lift_mechanism in (EdgeType.LEVER_TIER, EdgeType.ROLLING_CRADLE):
        g4_violations.append(
            f"Megalith lift uses {mp.final_lift_mechanism.value}: cedar levers/cradles fail "
            f"in bending/crushing under {meg_mass / 1e3:.0f} t Aswan granite beams"
        )
    if mp.final_lift_mechanism == EdgeType.WATER_LOCK:
        g4_violations.append(
            f"Megalith lift uses water_lock: {meg_mass / 1e3:.0f} t granite beam requires "
            f">{meg_mass / 1000.0:.0f} m3 submerged pontoon displacement in sealed 60 m head lock"
        )

    g4_margin = g4_min_fos - 1.5
    g4_status = (
        GateStatus.HARD_FAIL
        if g4_violations
        else GateStatus.MARGINAL
        if g4_min_fos < 1.8
        else GateStatus.PASS
    )
    gate_g4 = GateResult(
        gate_id="G4",
        name="Structural, Masonry, Rigging & Hydraulic Integrity",
        status=g4_status,
        min_margin=round(g4_margin, 4),
        governing_equation="FoS_rope/timber/masonry >= 1.50; T2 = T1*exp(mu*theta); p = rho*g*h",
        worst_elevation_m=round(g4_worst_z, 2),
        worst_course=g4_worst_course,
        details={
            "min_fos": round(g4_min_fos, 3),
            "megalith_rope_fos": round(meg_rope_fos, 3),
            "megalith_design_tension_kn": round(meg_tension_n / 1e3, 1),
        },
        violations=g4_violations,
    )

    # =========================================================================
    # GATE G5: Traction, Crew/Animal Density & Runaway Safety
    # =========================================================================
    g5_violations: list[str] = []
    g5_min_margin = 2.0
    g5_worst_z = 0.0
    g5_worst_course = 1
    peak_deck_workers = 0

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
                f"Phase '{phase.name}': inclined haulage lacks physical runaway-arrest hardware"
            )

        # Evaluate traction crew packing on top course of phase
        blk_kg = c_end.typical_block_mass_kg
        mu_k = _effective_mu_k(
            phase.lubricant, phase.edge_type, plan, phase.novel_assumption_ref, primitives, corner
        )
        # Hard realism: wood-on-wood/limestone rolling friction on dusty ramps >= 0.055 without metal bearings
        if not has_hardened_tech and mu_k < 0.055:
            mu_k = 0.055
        # Manure fouling friction penalty when animals haul on earthen/tafla ramps
        if phase.haul_unit in ("oxen_team", "elephant_team"):
            mu_k += 0.04

        grade = (
            math.tan(math.radians(site.slope_deg))
            if phase.edge_type == EdgeType.FLANK_TRACK
            else phase.grade_tan_theta
        )
        hf = compute_haul_force_bound(blk_kg, grade, mu_k, primitives, corner)

        if phase.haul_unit == "oxen_team":
            n_animals = max(1, math.ceil(hf.steady_pull_n / f_ox))
            if plan.disputed_assumptions.draft_animals.oxen < n_animals:
                g5_violations.append(
                    f"Phase '{phase.name}': requires {n_animals} oxen per team but plan allocates "
                    f"{plan.disputed_assumptions.draft_animals.oxen}"
                )
            if phase.lane_width_m < 2.8:
                g5_violations.append(
                    f"Phase '{phase.name}': lane width {phase.lane_width_m:.1f} m too narrow for oxen team"
                )
            active_on_deck = n_animals * 2 + 16
        elif phase.haul_unit == "elephant_team":
            n_animals = max(1, math.ceil(hf.steady_pull_n / f_el))
            if plan.disputed_assumptions.draft_animals.elephants < n_animals:
                g5_violations.append(
                    f"Phase '{phase.name}': requires {n_animals} elephants per team but plan allocates "
                    f"{plan.disputed_assumptions.draft_animals.elephants}"
                )
            if phase.lane_width_m < 4.0 or phase.corner_turn_pad_m < 7.0:
                g5_violations.append(f"Phase '{phase.name}': lane/turn pad too tight for elephant haul team")
            active_on_deck = n_animals * 4 + 16
        else:
            haulers_per_block = max(4, hf.human_haulers_steady)
            active_on_deck = min(
                plan.disputed_assumptions.peak_workforce,
                haulers_per_block * phase.lanes_up * len(phase.active_faces) + 24,
            )

        # Hard spatial density limit on active summit deck: <= 0.50 workers/m^2
        # On very top courses (<100 m^2), crew naturally scales down to small summit team (~12-20)
        effective_deck_crew = min(active_on_deck, max(12, int(c_end.area_m2 * 0.40)))
        peak_deck_workers = max(peak_deck_workers, effective_deck_crew)
        # Check whether even ONE haul team fits on the approach lane/deck at top of phase
        if phase.haul_unit == "human_gang" and phase.edge_type not in (
            EdgeType.COUNTERWEIGHT,
            EdgeType.WATER_LOCK,
            EdgeType.NOVEL_EDGE,
        ):
            # Each pair needs ~1.2 m along rope; max haulers fitting on 40 m approach = ~66
            req_team = hf.human_haulers_steady
            max_team_in_lane = max(8, int((phase.lane_width_m / 1.0) * 28))
            traction_margin = (max_team_in_lane - req_team) / max(req_team, 1)
            if traction_margin < g5_min_margin:
                g5_min_margin = traction_margin
                g5_worst_z = c_end.z_top_m
                g5_worst_course = c_end.course
            if req_team > max_team_in_lane:
                g5_violations.append(
                    f"Phase '{phase.name}': requires {req_team} haulers per block, exceeding "
                    f"approach lane packing capacity ({max_team_in_lane})"
                )

    if mp.runaway_arrest == "none":
        g5_violations.append("Megalith heavy-lift lacks physical runaway-arrest hardware")

    # Check whether enough haulers/animals fit in megalith corridor for 60-70 t granite beam
    if mp.final_lift_mechanism not in (EdgeType.COUNTERWEIGHT, EdgeType.NOVEL_EDGE):
        if mp.haul_unit == "elephant_team":
            req_el = max(1, math.ceil(meg_hf.steady_pull_n / f_el))
            avail_el = plan.disputed_assumptions.draft_animals.elephants
            meg_trac_margin = (avail_el - req_el) / max(req_el, 1)
            if meg_trac_margin < g5_min_margin:
                g5_min_margin = meg_trac_margin
                g5_worst_z = heaviest_meg.elevation_z_m
                g5_worst_course = heaviest_meg.enclosing_course_min
            if req_el > avail_el:
                g5_violations.append(
                    f"Megalith elephant lift requires {req_el} elephants, exceeding allocated {avail_el}"
                )
        elif mp.haul_unit == "oxen_team":
            req_ox = max(1, math.ceil(meg_hf.steady_pull_n / f_ox))
            avail_ox = plan.disputed_assumptions.draft_animals.oxen
            meg_trac_margin = (avail_ox - req_ox) / max(req_ox, 1)
            if meg_trac_margin < g5_min_margin:
                g5_min_margin = meg_trac_margin
                g5_worst_z = heaviest_meg.elevation_z_m
                g5_worst_course = heaviest_meg.enclosing_course_min
            if req_ox > avail_ox:
                g5_violations.append(
                    f"Megalith oxen lift requires {req_ox} oxen, exceeding allocated {avail_ox}"
                )
        else:
            f_per_hauler = (
                primitives.human_peak_pull_n.pick(corner) if mp.burst_heave_and_chock else f_hum_sus
            )
            req_meg_haulers = max(1, math.ceil(meg_hf.steady_pull_n / f_per_hauler))
            # Corridor width allows floor(W / 0.85) parallel rope files x ~45 m lead (~38 ranks)
            max_meg_haulers = max(10, int(mp.corridor_width_m / 0.85) * 38)
            meg_trac_margin = (max_meg_haulers - req_meg_haulers) / max(req_meg_haulers, 1)
            if meg_trac_margin < g5_min_margin:
                g5_min_margin = meg_trac_margin
                g5_worst_z = heaviest_meg.elevation_z_m
                g5_worst_course = heaviest_meg.enclosing_course_min
            if req_meg_haulers > max_meg_haulers:
                g5_violations.append(
                    f"Megalith lift requires {req_meg_haulers} haulers on grade {meg_grade:.2f}, "
                    f"exceeding {mp.corridor_width_m:.1f} m corridor capacity ({max_meg_haulers})"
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
            "megalith_steady_pull_kn": round(meg_hf.steady_pull_n / 1e3, 1),
        },
        violations=g5_violations,
    )

    # =========================================================================
    # GATE G6: Course-by-Course Throughput, Congestion & Granite Gauntlet
    # =========================================================================
    labor_prof = labor_regime_factors(plan.disputed_assumptions.labor_regime)
    work_days_yr = plan.disputed_assumptions.working_days_per_year
    shift_hrs = plan.disputed_assumptions.effective_shift_hours
    shifts_day = plan.disputed_assumptions.shifts_per_day
    # Hard realism: without artificial lighting, a 2nd shift faces midday heat/twilight &
    # shift-changeover friction (~1.50x net daily throughput vs 1 shift, not 1.88x)
    shift_heat_factor = 0.85 if shifts_day == 1 else 0.82
    daily_shift_mult = 1.0 if shifts_day == 1 else 1.55
    net_shift_s = shift_hrs * 3600.0 * shift_heat_factor * daily_shift_mult

    low_band_vol = sum(c.core_volume_m3 for c in site.courses if c.z_top_m <= 14.0)
    v_bedrock = site.gross_volume_m3 * f_bed
    bedrock_frac_in_low = min(0.85, v_bedrock / max(low_band_vol, 1.0))

    total_bulk_days = 0.0
    total_mech_energy_j = temp_lift_energy_j + water_lift_extra_j
    peak_stack_workers = 0
    phase_days: dict[str, float] = {}
    worst_course_util = 0.0
    g6_worst_z = 0.0
    g6_worst_course = 1

    for c in site.courses:
        phase = _phase_for_course(plan, c.course)
        z_mid = 0.5 * (c.z_bottom_m + c.z_top_m)

        core_v = c.core_volume_m3 * (1.0 - f_void)
        if c.z_top_m <= 14.0:
            core_v *= 1.0 - bedrock_frac_in_low
        casing_v = c.casing_volume_m3
        course_mass_kg = core_v * rho_core + casing_v * rho_casing
        n_blocks = max(1.0, course_mass_kg / c.typical_block_mass_kg)

        mu_k = _effective_mu_k(
            phase.lubricant, phase.edge_type, plan, phase.novel_assumption_ref, primitives, corner
        )
        # Hard realism: wood-on-wood/limestone rolling friction on dusty ramps >= 0.055 without metal bearings
        if not has_hardened_tech and mu_k < 0.055:
            mu_k = 0.055
        grade = (
            math.tan(math.radians(site.slope_deg))
            if phase.edge_type == EdgeType.FLANK_TRACK
            else phase.grade_tan_theta
        )
        theta = math.atan(grade)
        # Mechanical work for this course (gravity + friction; counterweights still pay reset work)
        path_len = max(z_mid / max(math.sin(theta), 0.05), 10.0)
        course_work_j = course_mass_kg * g * (z_mid + mu_k * path_len * math.cos(theta))
        if phase.edge_type == EdgeType.COUNTERWEIGHT:
            # Explicit ballast reset work (carrying ballast/workers uphill, ~1.25x gravity floor)
            course_work_j = max(course_work_j, course_mass_kg * g * z_mid * 1.35)
        elif phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            na = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params
            course_work_j = (course_mass_kg * g * z_mid) / na.mechanical_efficiency
        total_mech_energy_j += course_work_j

        # Per-lane throughput (blocks/day) accounting for return traffic, corners, availability
        n_faces = len(phase.active_faces)
        lanes = phase.lanes_up * n_faces * phase.parallel_tracks_per_face
        # Single-lane bidirectional penalty when lanes_down == 0
        bidir_factor = 0.42 if phase.lanes_down == 0 else 1.0

        if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            na = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params
            headway_s = na.cycle_time_s
        elif phase.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
            # Sledge platoon headway ~180 s on open straight ramp
            headway_s = 180.0
        elif phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
            # 90-deg corner pivot dwell adds serial delay (~280 s effective headway)
            headway_s = 280.0
        elif phase.edge_type == EdgeType.INTERNAL_RAMP:
            # Narrow 1.6 m tunnel + corner crane pivot (~420 s effective headway)
            headway_s = 420.0
        elif phase.edge_type == EdgeType.ZIGZAG_RAMP:
            # 180-deg hairpin switchbacks (~360 s headway)
            headway_s = 360.0
        elif phase.edge_type == EdgeType.COUNTERWEIGHT:
            # Load + hoist + unload + ballast reset cycle (~420 s per track)
            headway_s = 420.0
        elif phase.edge_type == EdgeType.FLANK_TRACK:
            headway_s = 240.0
        elif phase.edge_type == EdgeType.WATER_LOCK:
            # Lock fill + float + unload + drain (~900 s per lock cycle)
            headway_s = 900.0
        elif phase.edge_type == EdgeType.LEVER_TIER:
            # Experimental archaeology (Isler/NOVA/Crozat): ~30 min (1800 s) per course lift,
            # ~14 workers/tier station (lifting + lateral sliding + crib shifting), ~16 m perimeter slot
            perim_slots = max(1, int((4.0 * c.side_length_m) / 16.0))
            avail_stack_workers_tmp = int(plan.disputed_assumptions.peak_workforce * 0.55)
            max_staffed_lanes = max(1, avail_stack_workers_tmp // max(1, c.course * 14))
            lanes = min(perim_slots, max_staffed_lanes)
            headway_s = 1800.0
        else:  # ROLLING_CRADLE
            headway_s = 260.0

        # Summit deck area cap: each active placement crew needs ~45 m^2 on deck, 20 min/block
        max_deck_crews = max(1, int(c.area_m2 / 45.0))
        deck_cap_blocks_day = max_deck_crews * (net_shift_s / 1200.0)

        # Corridor throughput cap (modulated by labor_regime availability & rework breakage)
        eff_avail = min(1.0, phase.availability * labor_prof.availability_multiplier)
        # Hard realism: unproven mechanical/roller NOVEL_EDGE timber rigs suffer dust, alignment,
        # and bearing wear downtime unless backed by hardened metal alloys
        if phase.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech:
            eff_avail = min(eff_avail, 0.78)
        rework_div = 1.0 + labor_prof.breakage_rework_rate
        lane_blocks_day = (lanes * bidir_factor * eff_avail * (net_shift_s / headway_s)) / rework_div

        # Workforce energy/hauling cap (Engine 1 stacking crew budget = ~55% of peak_workforce)
        avail_stack_workers = int(plan.disputed_assumptions.peak_workforce * 0.55)
        p_hum_w = primitives.human_sustained_power_w.pick(corner) * labor_prof.power_multiplier
        # Average mechanical power capacity across stacking crew (include draft animals if used)
        animal_w = (
            plan.disputed_assumptions.draft_animals.oxen * 450.0
            + plan.disputed_assumptions.draft_animals.elephants * 1800.0
        )
        daily_mech_cap_j = (avail_stack_workers * p_hum_w + animal_w) * net_shift_s
        work_per_block_j = course_work_j / n_blocks
        power_blocks_day = daily_mech_cap_j / max(work_per_block_j, 1.0)

        eff_blocks_day = max(0.5, min(lane_blocks_day, deck_cap_blocks_day, power_blocks_day))
        c_days = n_blocks / eff_blocks_day
        total_bulk_days += c_days
        phase_days[phase.name] = phase_days.get(phase.name, 0.0) + c_days

        # Track workers actually active on this course
        course_workers = min(
            avail_stack_workers,
            max(20, int((eff_blocks_day * work_per_block_j) / max(p_hum_w * net_shift_s, 1.0))),
        )
        peak_stack_workers = max(peak_stack_workers, course_workers)

        util = eff_blocks_day / max(min(lane_blocks_day, deck_cap_blocks_day), 1.0)
        if util > worst_course_util:
            worst_course_util = util
            g6_worst_z = z_mid
            g6_worst_course = c.course

    # Granite monolith campaign duration (43 beams + walls + chevrons)
    total_granite_pieces = sum(m.count for m in site.megaliths)
    days_per_megalith = 2.5 if not mp.has_90deg_turns else 5.5
    if mp.burst_heave_and_chock:
        days_per_megalith *= 1.6  # slower intermittent heave-chock-rest cadence
    granite_days = total_granite_pieces * days_per_megalith

    # Parasitic temp-works construction + dismantling + phase-transition downtime + top-down casing dressing
    # Assume ~1,200 m^3/day earthwork build+teardown rate scaled by crew
    earthwork_rate_m3_day = max(400.0, plan.disputed_assumptions.peak_workforce * 0.08)
    temp_work_days = (total_temp_vol + disposed_vol) / earthwork_rate_m3_day

    # Hard realism: architectural transitions between lifting phases (ramp junction re-grading,
    # bollard/anchorage shifting, or hoisting-tower erection & relocation) add real downtime
    transition_years = 0.0
    for prev_p, next_p in zip(plan.lifting_phases, plan.lifting_phases[1:], strict=False):
        if prev_p.edge_type != next_p.edge_type or prev_p.novel_assumption_ref != next_p.novel_assumption_ref:
            is_novel_rig = (next_p.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech) or (
                prev_p.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech
            )
            transition_years += 0.60 if is_novel_rig else 0.35
        elif prev_p.active_faces != next_p.active_faces:
            transition_years += 0.25

    # Precision optical top-down Tura casing dressing (~85,500 m2 exterior for Khufu;
    # ~1.1 yr sequential tail for pros, slower for coerced labor)
    casing_dress_days = (320.0 / max(labor_prof.power_multiplier, 0.5)) * (
        1.0 + labor_prof.breakage_rework_rate
    )

    bulk_years = total_bulk_days / work_days_yr
    granite_years = granite_days / work_days_yr
    temp_fin_years = (temp_work_days + casing_dress_days) / work_days_yr + transition_years
    # Temp works overlap ~50% with bulk stacking; phase transitions & final dismantling/dressing are sequential
    total_years = (
        bulk_years
        + granite_years
        + 0.65 * ((temp_work_days + casing_dress_days) / work_days_yr)
        + transition_years
    )

    max_years = plan.disputed_assumptions.max_duration_years
    g6_margin = (max_years - total_years) / max(max_years, 1.0)
    g6_violations: list[str] = []
    if total_years > max_years:
        g6_violations.append(
            f"Total stacking + granite + ramp build/teardown duration ({total_years:.1f} yr) "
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
        name="Discrete-Event Throughput & 80-Tonne Granite Gauntlet",
        status=g6_status,
        min_margin=round(g6_margin, 4),
        governing_equation="T_total = T_bulk + T_granite + 0.65*T_temp_finish <= T_max",
        worst_elevation_m=round(g6_worst_z, 2),
        worst_course=g6_worst_course,
        details={
            "bulk_stacking_years": round(bulk_years, 2),
            "granite_campaign_years": round(granite_years, 2),
            "temp_works_and_finishing_years": round(temp_fin_years, 2),
            "total_years": round(total_years, 2),
        },
        violations=g6_violations,
    )

    gates = {
        "G1": gate_g1,
        "G2": gate_g2,
        "G3": gate_g3,
        "G4": gate_g4,
        "G5": gate_g5,
        "G6": gate_g6,
    }

    # Rank top 3 bottlenecks by worst margin / failure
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
        total_temp_fill_m3=total_temp_vol,
        recycled_temp_fill_m3=recycled_vol,
        disposed_temp_fill_m3=disposed_vol,
        embodied_mechanical_energy_tj=total_mech_energy_j / 1e12,
        bulk_stacking_years=bulk_years,
        granite_campaign_years=granite_years,
        temp_works_and_finishing_years=temp_fin_years,
        total_years=total_years,
        peak_deck_workers=peak_deck_workers,
        peak_total_stacking_workers=peak_stack_workers,
        bottleneck_summary=bottlenecks,
    )
