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
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.closed_form import (
    compute_gravity_wall_equilibrium,
    compute_haul_force_bound,
    compute_hydrostatic_bound,
    compute_straight_ramp_volume,
    min_corner_turn_pad_m,
)
from pyramids.core.schemas import (
    ConstructionPlan,
    CornerLiteral,
    EdgeType,
    EngineConstantSet,
    GateResult,
    GateStatus,
    LiftingPhase,
    MegalithElement,
    PrimitiveSet,
    SiteDossier,
)
from pyramids.engine2.supply import labor_regime_factors

Corner = CornerLiteral


@dataclass(frozen=True)
class Engine1Metrics:
    gates: dict[str, GateResult]
    total_temp_fill_m3: float
    recycled_temp_fill_m3: float
    disposed_temp_fill_m3: float
    ramp_masonry_volume_m3: float
    ramp_surface_area_m2: float
    rope_work_km_blocks: float
    embodied_mechanical_energy_tj: float
    bulk_stacking_years: float
    granite_campaign_years: float
    temp_works_and_finishing_years: float
    transition_years: float
    total_years: float
    peak_deck_workers: int
    peak_total_stacking_workers: int
    peak_ballast_reset_workers: int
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
        na_p = plan.get_novel_assumption(novel_ref).quantitative_params
        has_hard = "hardened_alloy_mechanical" in plan.disputed_assumptions.allowed_tech_tiers
        # v2.7/v3.3: Clamp Bronze-Age flat_sledge floor BEFORE scaling across T3 corners
        # (prevents under-floor mu_k=0.105 from erasing pessimistic T3 friction uncertainty!)
        base_mu = na_p.effective_friction_mu_k
        if not has_hard and na_p.contact_type == "flat_sledge":
            base_mu = max(base_mu, primitives.sledge_mu_k_tafla_sleepers.low)
        t3_mu_scale = primitives.sledge_mu_k_tafla_sleepers.pick(corner) / max(
            primitives.sledge_mu_k_tafla_sleepers.central, 0.05
        )
        return base_mu * t3_mu_scale
    if edge_type == EdgeType.ROLLING_CRADLE or lubricant == "rolling_wood":
        if corner in ("low", "optimistic"):
            return 0.08
        if corner in ("high", "pessimistic"):
            return 0.15
        return 0.11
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


def _rope_derating_factor(
    n_ropes: int,
    redirection: str,
    has_hardened_tech: bool,
    ec: EngineConstantSet,
) -> float:
    """Effective tensile capacity derating for Bronze-Age plant-fiber rigging.

    Accounts for eye-splice efficiency (~0.80), bend-over-sheave fatigue (~0.75 if redirected),
    dust/UV in-service wear (~0.82), and uneven multi-rope load sharing (1 + 0.04*(N-1)).
    """
    if has_hardened_tech:
        return 0.85
    k_splice = ec.rope_splice_efficiency.central
    k_bend = (
        ec.rope_bend_efficiency_redirected.central
        if redirection != "none"
        else ec.rope_bend_efficiency_straight.central
    )
    k_wear = ec.rope_wear_efficiency.central
    # Paired timber spreader bars reduce uneven sharing vs raw knots, capped at 1.75x
    k_uneven = min(1.75, 1.0 + 0.032 * max(0, n_ropes - 1))
    return (k_splice * k_bend * k_wear) / k_uneven


def _phase_temp_volume_and_masonry(
    phase: LiftingPhase,
    site: SiteDossier,
    primitives: PrimitiveSet,
    corner: Corner,
    lower_ramp_z_by_face: dict[str, float] | None = None,
) -> tuple[float, float, float, float, bool]:
    """Return (total_temp_vol_m3, ramp_masonry_vol_m3, surface_area_m2, max_run_m, fits_all_faces)."""
    c_start = site.courses[phase.course_start - 1]
    c_end = site.courses[phase.course_end - 1]
    z_top = c_end.z_top_m
    z_bot = c_start.z_bottom_m
    n_faces = len(phase.active_faces)
    total_width = (
        max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m * phase.parallel_tracks_per_face
    )
    phi_rad = math.radians(primitives.ramp_angle_of_repose_deg.pick(corner))
    rho_fill = primitives.ramp_fill_density_kg_m3.pick(corner)
    rho_wall = site.core_density_kg_m3.pick(corner)
    mu_joint = primitives.masonry_joint_mu.pick(corner)
    g = primitives.gravity_m_s2.pick(corner)

    if phase.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
        vol_sum = 0.0
        masonry_sum = 0.0
        area_sum = 0.0
        max_run = 0.0
        fits_all = True
        gw = compute_gravity_wall_equilibrium(
            z_top, phase.retaining_wall_type, rho_fill, rho_wall, phi_rad, mu_joint, g
        )
        for face in phase.active_faces:
            rv = compute_straight_ramp_volume(
                site, primitives, z_top, phase.grade_tan_theta, total_width, face, corner
            )
            max_run = max(max_run, rv.run_length_m)
            fits_all = fits_all and rv.fits_face_run_limit
            area_sum += total_width * rv.run_length_m
            if phase.retaining_wall_type == "none_unretained":
                # Flattened side slope to maintain FoS ~ 1.25 adds ~25% side-prism fill
                vol_face = rv.retained_volume_m3 + 1.25 * (rv.unretained_volume_m3 - rv.retained_volume_m3)
                vol_sum += vol_face
            elif phase.retaining_wall_type == "dressed_stone_retained":
                # Two flanking trapezoidal gravity walls integrated along triangular ramp profile:
                # V_walls = 2 * (1/3) * (0.625 * B_actual) * H * L_run (approx ~0.42*B*H*L_run)
                wall_vol = 2.0 * (1.0 / 3.0) * 0.625 * gw.actual_wall_base_m * z_top * rv.run_length_m
                vol_sum += rv.retained_volume_m3 + wall_vol
                masonry_sum += wall_vol
            else:
                # Cellular mudbrick/tafla walls coupled to Rankine base width gw.actual_wall_base_m (v3.2!)
                mb_wall_vol = 2.0 * (1.0 / 3.0) * 0.625 * gw.actual_wall_base_m * z_top * rv.run_length_m
                vol_sum += rv.retained_volume_m3 + mb_wall_vol
        return vol_sum, masonry_sum, area_sum, max_run, fits_all

    if phase.edge_type == EdgeType.SPIRAL_RAMP:
        avg_perim = 4.0 * 0.5 * (c_start.side_length_m + c_end.side_length_m)
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        tan_pyr = math.tan(math.radians(min(site.slope_deg, 80.0)))
        n_helices = max(1, phase.parallel_tracks_per_face)
        single_w = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
        cross_sec = 0.5 * (single_w**2) * min(tan_pyr, 1.3)
        # Volume, masonry & wetted surface scale with n_helices (1 continuous 4-face wrap = 1 helix!)
        vol = path_len * cross_sec * n_helices
        masonry_v = vol * 0.30 if phase.retaining_wall_type == "dressed_stone_retained" else 0.0
        return vol, masonry_v, path_len * single_w * n_helices, min(path_len, avg_perim), True

    if phase.edge_type == EdgeType.ZIGZAG_RAMP:
        # Stacked hairpin embankment on each active face (no artificial 18 m height cap!)
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        avg_h = 0.5 * (z_bot + z_top)
        vol_per_face = 0.35 * path_len * total_width * min(avg_h, 45.0)
        vol = vol_per_face * n_faces
        masonry_v = vol * 0.32 if phase.retaining_wall_type == "dressed_stone_retained" else 0.0
        return vol, masonry_v, path_len * total_width * n_faces, c_start.side_length_m, True

    if phase.edge_type in (EdgeType.INTERNAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        vol = path_len * total_width * 2.5 * 0.15 * n_faces
        return vol, 0.0, path_len * total_width * n_faces, 0.0, True

    if phase.edge_type == EdgeType.WATER_LOCK:
        shaft_area = 25.0
        wall_vol = (z_top - z_bot) * 4.0 * 5.0 * 3.0 * n_faces
        return wall_vol + shaft_area * 2.0, wall_vol * 0.5, 0.0, 0.0, True

    if phase.edge_type == EdgeType.NOVEL_EDGE:
        # Any novel incline flatter than the monument face projects outward & needs real cribbing/trestle!
        # Ground-fed tracks on faces without a lower ramp pay full z_top wetting area (v2.4 P0 fix!).
        tan_pyr = math.tan(math.radians(min(site.slope_deg, 80.0)))
        sin_g = max(math.sin(math.atan(phase.grade_tan_theta)), 0.08)
        dh_n = z_top - z_bot
        lmap = lower_ramp_z_by_face or {}
        tafla_area = 0.0
        if phase.lubricant == "wetted_tafla_sleepers":
            for f in phase.active_faces:
                dh_face = max(dh_n, z_top - lmap.get(f, 0.0))
                tafla_area += (dh_face / sin_g) * total_width
        if phase.grade_tan_theta < tan_pyr - 0.02:
            proj_m = max(0.0, dh_n * (1.0 / phase.grade_tan_theta - 1.0 / tan_pyr))
            run_check = dh_n / phase.grade_tan_theta if phase.grade_tan_theta < 0.8 else proj_m
            fits_all = all(run_check <= site.plateau.max_ramp_run_by_face_m[f] for f in phase.active_faces)
            crib_vol = (
                0.5 * proj_m * dh_n * total_width * n_faces * (0.25 if phase.grade_tan_theta >= 0.8 else 0.35)
            )
            return (
                max(5000.0 * n_faces, crib_vol),
                0.0,
                max(tafla_area, total_width * proj_m * n_faces),
                run_check,
                fits_all,
            )
        return 5000.0 * n_faces, 0.0, tafla_area, 0.0, True

    # Levers, cradles, counterweights, flank tracks: earthen cribbing scaled to phase volume (v2.9 Dissent fix!)
    phase_gross_v = sum(
        site.courses[c - 1].gross_volume_m3 for c in range(phase.course_start, phase.course_end + 1)
    )
    crib_per_face = min(5000.0, max(500.0, phase_gross_v * 0.08))
    return crib_per_face * n_faces, 0.0, 0.0, 0.0, True


def _phase_for_course(plan: ConstructionPlan, course_num: int) -> LiftingPhase:
    for p in plan.lifting_phases:
        if p.course_start <= course_num <= p.course_end:
            return p
    raise KeyError(f"No lifting phase covers course {course_num}")


def _megalith_mass(meg: MegalithElement, corner: Corner) -> float:
    if corner in ("low", "optimistic"):
        return meg.unit_mass_low_kg
    if corner in ("high", "pessimistic"):
        return meg.unit_mass_high_kg
    return meg.unit_mass_central_kg


def evaluate_engine1_gates(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    corner: Corner = "central",
    bedrock_corner: Corner = "central",
) -> Engine1Metrics:
    """Run Gates G1-G6 across all courses and any site megaliths (Simulator v2)."""
    ec = primitives.engine  # uncited engine judgement constants (evidence/engine-constants.yaml)
    g = primitives.gravity_m_s2.pick(corner)
    rho_core = site.core_density_kg_m3.pick(corner)
    rho_casing = site.casing_density_kg_m3.pick(corner)
    rho_fill = primitives.ramp_fill_density_kg_m3.pick(corner)
    f_bed = site.bedrock_volume_fraction.pick(bedrock_corner)
    f_void = site.internal_void_and_porosity_fraction.pick(bedrock_corner)
    phi_rad = math.radians(primitives.ramp_angle_of_repose_deg.pick(corner))
    mu_joint = primitives.masonry_joint_mu.pick(corner)
    # v2.7: Decouple novel_stone_manipulation (cast/softened limestone) from hardened_alloy_mechanical!
    has_hardened_tech = "hardened_alloy_mechanical" in plan.disputed_assumptions.allowed_tech_tiers
    mp = plan.megalith_plan
    heaviest_meg: MegalithElement | None = (
        max(site.megaliths, key=lambda m: _megalith_mass(m, corner)) if site.megaliths else None
    )

    # =========================================================================
    # GATE G1: Mass, Volume, Parasitic Work & Spoil-Sink Closure
    # =========================================================================
    total_temp_vol = 0.0
    recycled_vol = 0.0
    disposed_vol = 0.0
    ramp_masonry_vol = 0.0
    ramp_surface_area_m2 = 0.0
    g1_violations: list[str] = []
    g1_worst_z = 0.0
    g1_worst_course = 1
    g1_min_margin = 1.0
    temp_lift_energy_j = 0.0

    lower_ramp_z_by_face: dict[str, float] = {}
    for p in plan.lifting_phases:
        if p.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
            z_p_top = site.courses[p.course_end - 1].z_top_m
            for f in p.active_faces:
                lower_ramp_z_by_face[f] = max(lower_ramp_z_by_face.get(f, 0.0), z_p_top)

    phase_runs: dict[str, tuple[float, float, float, float, bool]] = {}
    for phase in plan.lifting_phases:
        vol, mas_v, surf_a, run_m, fits_plateau = _phase_temp_volume_and_masonry(
            phase, site, primitives, corner, lower_ramp_z_by_face
        )
        phase_runs[phase.name] = (vol, mas_v, surf_a, run_m, fits_plateau)
        total_temp_vol += vol
        ramp_masonry_vol += mas_v
        # v2.7 Modeling Dissent fix (Wildcard #7): dry wooden rollerways / dry sand do not evaporate wet tafla!
        if phase.lubricant in ("wetted_tafla_sleepers", "wetted_sand"):
            ramp_surface_area_m2 += surf_a
        # Cap fill recycling by actual remaining upper core masonry above course_end (0 at apex!)
        rem_upper_core = sum(c.core_volume_m3 for c in site.courses if c.course > phase.course_end) * (
            1.0 - f_void
        )
        rec = min(vol * phase.recycle_into_upper_core_fraction, rem_upper_core * 0.30)
        disp = vol - rec
        recycled_vol += rec
        disposed_vol += disp

        c_end = site.courses[phase.course_end - 1]
        temp_lift_energy_j += vol * rho_fill * g * (c_end.z_top_m / 3.0)

        sink_cap = site.plateau.spoil_sinks_m3.get(
            phase.spoil_sink, sum(site.plateau.spoil_sinks_m3.values())
        )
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

    # Dedicated megalith ramp fill + Rankine retaining-wall masonry whenever megalith_plan uses
    # STRAIGHT_RAMP, HATNUB_RAMP, or an inclined NOVEL_EDGE projecting outside the monument face!
    tan_pyr_site = math.tan(math.radians(min(site.slope_deg, 80.0)))
    is_meg_incline = mp.final_lift_mechanism in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP) or (
        mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and mp.grade_tan_theta < tan_pyr_site - 0.02
    )
    meg_ext_wall_z = 0.0
    if heaviest_meg is not None and is_meg_incline and mp.grade_tan_theta > 0.0:
        max_meg_z_g1 = max(m.elevation_z_m for m in site.megaliths)
        meg_phase = _phase_for_course(plan, heaviest_meg.enclosing_course_min)
        bulk_w = (
            max(1, meg_phase.lanes_up + meg_phase.lanes_down)
            * meg_phase.lane_width_m
            * meg_phase.parallel_tracks_per_face
        )
        straight_phases = [
            p for p in plan.lifting_phases if p.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP)
        ]
        straight_max_z = max(
            (site.courses[p.course_end - 1].z_top_m for p in straight_phases),
            default=0.0,
        )
        # Only subtract existing dressed-stone wall volume from phases that ACTUALLY built stone walls!
        stone_straight = [p for p in straight_phases if p.retaining_wall_type == "dressed_stone_retained"]
        stone_lo_p = (
            max(stone_straight, key=lambda p: site.courses[p.course_end - 1].z_top_m)
            if stone_straight
            else None
        )
        stone_lo_z = site.courses[stone_lo_p.course_end - 1].z_top_m if stone_lo_p is not None else 0.0
        stone_lo_grade = stone_lo_p.grade_tan_theta if stone_lo_p is not None else mp.grade_tan_theta

        # For NOVEL_EDGE recessed core spines, compute exact elevation where spine exits the pyramid face
        if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE:
            x_int = max(
                0.0,
                (site.original_height_m - max_meg_z_g1) / max(tan_pyr_site - mp.grade_tan_theta, 0.05),
            )
            z_ext_target = max(0.0, max_meg_z_g1 - mp.grade_tan_theta * x_int)
        else:
            z_ext_target = max_meg_z_g1

        if z_ext_target > straight_max_z + 1.0:
            meg_ext_wall_z = z_ext_target
            rv_hi = compute_straight_ramp_volume(
                site, primitives, z_ext_target, mp.grade_tan_theta, mp.corridor_width_m, "south", corner
            )
            rv_lo = (
                compute_straight_ramp_volume(
                    site, primitives, straight_max_z, mp.grade_tan_theta, mp.corridor_width_m, "south", corner
                )
                if straight_max_z > 0.5
                else None
            )
            extra_fill = max(0.0, rv_hi.retained_volume_m3 - (rv_lo.retained_volume_m3 if rv_lo else 0.0))
            # Charge real uncapped Rankine dressed-stone retaining walls for ALL projecting megalith ramps!
            gw_hi = compute_gravity_wall_equilibrium(
                z_ext_target, "dressed_stone_retained", rho_fill, rho_core, phi_rad, mu_joint, g
            )
            wall_hi = 2.0 * (1.0 / 3.0) * 0.625 * gw_hi.actual_wall_base_m * z_ext_target * rv_hi.run_length_m
            if stone_lo_z > 0.5:
                rv_stone_lo = compute_straight_ramp_volume(
                    site, primitives, stone_lo_z, stone_lo_grade, mp.corridor_width_m, "south", corner
                )
                gw_lo = compute_gravity_wall_equilibrium(
                    stone_lo_z, "dressed_stone_retained", rho_fill, rho_core, phi_rad, mu_joint, g
                )
                wall_lo = (
                    2.0
                    * (1.0 / 3.0)
                    * 0.625
                    * gw_lo.actual_wall_base_m
                    * stone_lo_z
                    * rv_stone_lo.run_length_m
                )
            else:
                wall_lo = 0.0
            extra_wall = max(0.0, wall_hi - wall_lo)
            extra_tot = extra_fill + extra_wall
            total_temp_vol += extra_tot
            ramp_masonry_vol += extra_wall
            ramp_surface_area_m2 += rv_hi.run_length_m * mp.corridor_width_m
            rem_meg_core = sum(c.core_volume_m3 for c in site.courses if c.z_bottom_m >= z_ext_target) * (
                1.0 - f_void
            )
            meg_rec = min(extra_tot * 0.30, rem_meg_core * 0.25)
            recycled_vol += meg_rec
            disposed_vol += extra_tot - meg_rec
        elif mp.corridor_width_m > bulk_w + 1.0:
            extra_w = mp.corridor_width_m - bulk_w
            rv_extra = compute_straight_ramp_volume(
                site,
                primitives,
                z_ext_target,
                mp.grade_tan_theta,
                extra_w,
                "south",
                corner,
            )
            total_temp_vol += rv_extra.retained_volume_m3
            disposed_vol += rv_extra.retained_volume_m3

    net_masonry_v = site.net_masonry_volume_m3(bedrock_corner, bedrock_corner)
    total_sink_cap = sum(site.plateau.spoil_sinks_m3.values())
    if disposed_vol > total_sink_cap:
        margin_tot = (total_sink_cap - disposed_vol) / max(total_sink_cap, 1.0)
        g1_min_margin = min(g1_min_margin, margin_tot)
        g1_violations.append(
            f"Total disposed spoil {disposed_vol:,.0f} m3 exceeds all site sinks ({total_sink_cap:,.0f} m3)"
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
            "ramp_masonry_volume_m3": round(ramp_masonry_vol, 1),
            "recycled_temp_fill_m3": round(recycled_vol, 1),
            "disposed_temp_fill_m3": round(disposed_vol, 1),
            "temp_to_masonry_ratio": round(total_temp_vol / max(net_masonry_v, 1.0), 3),
        },
        violations=g1_violations,
    )

    # =========================================================================
    # GATE G2: 3D Geometric Clearance, Taper Crunch & Sightlines
    # =========================================================================
    g2_violations: list[str] = []
    g2_min_margin = 5.0
    g2_worst_z = 0.0
    g2_worst_course = 1

    for phase in plan.lifting_phases:
        _, _, _, run_m, fits_plateau = phase_runs[phase.name]
        c_start = site.courses[phase.course_start - 1]
        c_end = site.courses[phase.course_end - 1]

        # Check plateau run boundary on EVERY active face (closes multi-face cliff exploit!)
        if phase.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP) or (
            phase.edge_type == EdgeType.NOVEL_EDGE and phase.grade_tan_theta < 0.8
        ):
            for face in phase.active_faces:
                max_run = site.plateau.max_ramp_run_by_face_m[face]
                run_margin = (max_run - run_m) / max(max_run, 1.0)
                if run_margin < g2_min_margin:
                    g2_min_margin = run_margin
                    g2_worst_z = c_end.z_top_m
                    g2_worst_course = c_end.course
                if run_m > max_run:
                    g2_violations.append(
                        f"Phase '{phase.name}': ramp/track run {run_m:.0f} m overflows "
                        f"{face} plateau boundary ({max_run:.0f} m)"
                    )

        # Swept-path 90-deg/180-deg corner clearance using site course block dimensions
        blk_l = c_start.typical_block_length_m
        blk_w = c_start.typical_block_width_m
        if phase.edge_type in (
            EdgeType.SPIRAL_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.INTERNAL_RAMP,
            EdgeType.INTEGRATED_EDGE_RAMP,
        ):
            req_pad = min_corner_turn_pad_m(blk_l, blk_w, margin_m=0.45)
            pad_margin = (phase.corner_turn_pad_m - req_pad) / req_pad
            if pad_margin < g2_min_margin:
                g2_min_margin = pad_margin
                g2_worst_z = c_end.z_top_m
                g2_worst_course = c_end.course
            if phase.corner_turn_pad_m < req_pad:
                g2_violations.append(
                    f"Phase '{phase.name}': corner turn pad {phase.corner_turn_pad_m:.2f} m "
                    f"< required {req_pad:.2f} m for {blk_l:.1f}x{blk_w:.1f} m sledge"
                )

        # ZIGZAG_RAMP hairpin feasibility: face width minus TWO turn pads must leave >= 12 m straight run
        top_side = c_end.side_length_m
        if phase.edge_type == EdgeType.ZIGZAG_RAMP:
            avail_straight = top_side - 2.0 * phase.corner_turn_pad_m
            zz_margin = (avail_straight - 12.0) / 12.0
            if zz_margin < g2_min_margin:
                g2_min_margin = zz_margin
                g2_worst_z = c_end.z_top_m
                g2_worst_course = c_end.course
            if avail_straight < 12.0:
                g2_violations.append(
                    f"Phase '{phase.name}': zigzag hairpin collapse at Course {c_end.course} "
                    f"(face {top_side:.1f} m - 2x{phase.corner_turn_pad_m:.1f} m pads = "
                    f"{avail_straight:.1f} m < 12.0 m minimum straight ramp)"
                )

        # SPIRAL_RAMP topology & multi-helix vertical clearance (v2.4):
        # Continuous 90-deg spiral MUST wrap all 4 faces (open-face requires zigzag_ramp 180-deg hairpins!)
        if phase.edge_type == EdgeType.SPIRAL_RAMP and len(phase.active_faces) < 4:
            g2_violations.append(
                f"Phase '{phase.name}': continuous 90-deg spiral_ramp requires all 4 faces "
                f"(got {len(phase.active_faces)}; use zigzag_ramp for open-face 180-deg switchbacks)"
            )

        # Summit taper width & helical wrap vertical-pitch check (v2.7: WATER_LOCK no longer exempted!)
        req_width = (
            max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m * phase.parallel_tracks_per_face
        )
        if phase.edge_type not in (EdgeType.LEVER_TIER, EdgeType.INTERNAL_RAMP):
            is_abutting_ramp = phase.edge_type in (
                EdgeType.STRAIGHT_RAMP,
                EdgeType.HATNUB_RAMP,
                EdgeType.ZIGZAG_RAMP,
                EdgeType.WATER_LOCK,
            )
            check_course_idx = (
                phase.course_end - 1
                if is_abutting_ramp
                else min(
                    phase.course_end - 1,
                    max(0, int(len(site.courses) * ec.upper_check_height_frac.central) - 1),
                )
            )
            check_c = site.courses[check_course_idx]
            width_cap = check_c.side_length_m * 0.90
            width_margin = (width_cap - req_width) / max(req_width, 1.0)
            if width_margin < g2_min_margin:
                g2_min_margin = width_margin
                g2_worst_z = check_c.z_top_m
                g2_worst_course = check_c.course
            if req_width > width_cap:
                g2_violations.append(
                    f"Phase '{phase.name}': track/ramp width {req_width:.1f} m exceeds "
                    f"Course {check_c.course} usable face width {width_cap:.1f} m"
                )
            if phase.edge_type == EdgeType.SPIRAL_RAMP:
                n_helices = max(1, phase.parallel_tracks_per_face)
                single_w = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
                vert_pitch = (4.0 * check_c.side_length_m * phase.grade_tan_theta) / n_helices
                req_pitch = single_w * tan_pyr_site
                pitch_margin = (vert_pitch - req_pitch) / max(req_pitch, 1.0)
                if pitch_margin < g2_min_margin:
                    g2_min_margin = pitch_margin
                    g2_worst_z = check_c.z_top_m
                    g2_worst_course = check_c.course
                if vert_pitch < req_pitch:
                    g2_violations.append(
                        f"Phase '{phase.name}': clinging spiral vertical wrap pitch {vert_pitch:.2f} m "
                        f"at Course {check_c.course} < required {req_pitch:.2f} m (helical wrap collision)"
                    )
            elif phase.edge_type == EdgeType.INTEGRATED_EDGE_RAMP:
                n_helices = max(1, len(phase.active_faces) * phase.parallel_tracks_per_face)
                vert_pitch = (4.0 * check_c.side_length_m * phase.grade_tan_theta) / n_helices
                if vert_pitch < ec.ier_min_vertical_pitch_m.central:
                    g2_violations.append(
                        f"Phase '{phase.name}': recessed IER vertical pitch {vert_pitch:.2f} m "
                        f"at Course {check_c.course} < 2.50 m minimum headroom"
                    )
                # v2.7: Opposite recessed IER channels cannot overlap across the pyramid core!
                if len(phase.active_faces) >= 3 and 2.0 * req_width > check_c.side_length_m:
                    g2_violations.append(
                        f"Phase '{phase.name}': opposite-face IER channels (2 x {req_width:.1f} m = "
                        f"{2.0 * req_width:.1f} m) collide across Course {check_c.course} core width "
                        f"({check_c.side_length_m:.1f} m)"
                    )

        # Ledge depth check for step-by-step levers (v3.2: enforce real step-tread width vs block depth
        # + crew footing below the top 20% summit cap; short summit caps allow temporary apex cribbing!)
        if phase.edge_type == EdgeType.LEVER_TIER:
            tan_pyr = math.tan(math.radians(min(site.slope_deg, 80.0)))
            min_step_w = min(
                site.courses[c - 1].height_m / tan_pyr
                for c in range(phase.course_start, phase.course_end + 1)
            )
            c_bot_z = site.courses[phase.course_start - 1].z_bottom_m
            is_summit_cap = c_bot_z >= ec.summit_cap_height_frac.central * site.original_height_m
            if not is_summit_cap:
                max_blk_d = max(
                    (site.courses[c - 1].typical_block_mass_kg / rho_core) ** (1.0 / 3.0)
                    for c in range(phase.course_start, phase.course_end + 1)
                )
                req_ledge_m = max(1.05, max_blk_d * 0.90)
                if min_step_w < req_ledge_m:
                    g2_violations.append(
                        f"Phase '{phase.name}': bulk step-lever tread width {min_step_w:.2f} m "
                        f"< {req_ledge_m:.2f} m required for {max_blk_d:.2f} m block + lever crew footing "
                        f"(unshored step-levering requires wide-stepped faces, not {site.slope_deg:.1f} deg slope)"
                    )
            elif min_step_w < ec.summit_min_step_width_m.central:
                g2_violations.append(
                    f"Phase '{phase.name}': upper course step width {min_step_w:.2f} m too narrow "
                    f"for summit lever staging"
                )

    # Megalith swept-path corner, corridor & elevation-coverage checks across ALL site.megaliths
    for meg in site.megaliths:
        if mp.has_90deg_turns:
            req_meg_pad = min_corner_turn_pad_m(meg.length_m, meg.width_m, 0.75)
            meg_pad_margin = (mp.turn_pad_width_m - req_meg_pad) / req_meg_pad
            if meg_pad_margin < g2_min_margin:
                g2_min_margin = meg_pad_margin
                g2_worst_z = meg.elevation_z_m
                g2_worst_course = meg.enclosing_course_min
            if mp.turn_pad_width_m < req_meg_pad:
                g2_violations.append(
                    f"Megalith '{meg.id}' 90-deg turn pad {mp.turn_pad_width_m:.2f} m < required "
                    f"{req_meg_pad:.2f} m for {meg.length_m:.1f} m monolith"
                )
        if mp.corridor_width_m < meg.width_m + 1.0:
            g2_violations.append(
                f"Megalith '{meg.id}' corridor width {mp.corridor_width_m:.2f} m too tight for "
                f"{meg.width_m:.2f} m wide monolith + clearance"
            )
        meg_face_w = site.deck_side_m(meg.elevation_z_m)
        if meg_face_w > 0.0 and mp.corridor_width_m > meg_face_w * 0.85:
            g2_violations.append(
                f"Megalith '{meg.id}' corridor width {mp.corridor_width_m:.1f} m exceeds usable face "
                f"width {meg_face_w * 0.85:.1f} m at z={meg.elevation_z_m:.1f} m"
            )
        # Check megalith incline plateau run boundary on South face (closes free megalith ramp G2!)
        if is_meg_incline and mp.grade_tan_theta > 0.0:
            meg_run_m = meg.elevation_z_m / mp.grade_tan_theta
            south_cap = site.plateau.max_ramp_run_by_face_m["south"]
            if meg_run_m > south_cap:
                g2_violations.append(
                    f"Megalith '{meg.id}' incline run ({meg_run_m:.0f} m at z={meg.elevation_z_m:.1f} m) "
                    f"overflows south plateau boundary ({south_cap:.0f} m)"
                )
        # Internal counterweight slipway geometry check (v2.4/v2.5):
        # 1) Handover elevation cannot float above the delivering straight/Hatnub ramp!
        # 2) A straight internal slipway from handover_elevation_m can rise at most half_deck * grade to center!
        if (
            mp.final_lift_mechanism == EdgeType.COUNTERWEIGHT
            and mp.delivery_mechanism in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP)
            and mp.handover_elevation_m > 1.0
        ):
            deliv_max_z = max(
                (
                    site.courses[p.course_end - 1].z_top_m
                    for p in plan.lifting_phases
                    if p.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP)
                ),
                default=0.0,
            )
            if mp.handover_elevation_m > deliv_max_z + 1.0:
                g2_violations.append(
                    f"Megalith '{meg.id}' counterweight handover z={mp.handover_elevation_m:.1f} m "
                    f"exceeds delivering straight/Hatnub ramp top (z={deliv_max_z:.1f} m)"
                )
        if (
            mp.final_lift_mechanism == EdgeType.COUNTERWEIGHT
            and meg.elevation_z_m > mp.handover_elevation_m + 1.0
            and mp.grade_tan_theta > 0.0
        ):
            # v3.2 3D Grand Gallery orientation & termination check (Cold-Read Egyptologist & Engineer fix!):
            # Khufu's Grand Gallery starts north of center at z ~ 21.3 m (fed from the North face), rises
            # southward at 26.2 deg, and TERMINATES at z = 42.9 m (King's Chamber floor). A South external
            # ramp handing over below z = 41.5 m cannot run straight up through the Grand Gallery to z = 64.5 m
            # without colliding with the counterweight corridor or leaving a 21.6 m gap above its termination!
            if site.has_grand_gallery and meg.elevation_z_m > 45.0 and mp.handover_elevation_m < 41.5:
                g2_violations.append(
                    f"Megalith '{meg.id}' Grand Gallery counterweight handover z={mp.handover_elevation_m:.1f} m "
                    f"< 41.5 m: real Grand Gallery begins north of center (z=21.3 m), rises southward at 26.2 deg, "
                    f"and terminates at z=42.9 m (21.6 m below Campbell's chevrons); cannot couple a low South "
                    f"ramp straight through the gallery without spatial collision or internal core tunneling"
                )
            half_deck_h = 0.5 * site.deck_side_m(mp.handover_elevation_m)
            z_center_max = mp.handover_elevation_m + half_deck_h * mp.grade_tan_theta
            if z_center_max < meg.elevation_z_m - 0.5:
                req_g = (meg.elevation_z_m - mp.handover_elevation_m) / max(half_deck_h, 1.0)
                g2_violations.append(
                    f"Megalith '{meg.id}' internal counterweight slipway (grade={mp.grade_tan_theta:.2f} "
                    f"from handover z={mp.handover_elevation_m:.1f} m) reaches only z={z_center_max:.1f} m "
                    f"at pyramid center (< {meg.elevation_z_m:.1f} m; need grade >= {req_g:.2f})"
                )
        # v3.3: Block level (0%) lever-inching vertical elevation teleportation above handover_elevation_m!
        if (
            mp.final_lift_mechanism == EdgeType.NOVEL_EDGE
            and mp.novel_assumption_ref is not None
            and plan.get_novel_assumption(mp.novel_assumption_ref).quantitative_params.drive_mode
            == "lever_inching"
            and meg.elevation_z_m > mp.handover_elevation_m + 1.0
            and mp.grade_tan_theta <= 0.0
        ):
            g2_violations.append(
                f"Megalith '{meg.id}' at z={meg.elevation_z_m:.1f} m cannot be lifted vertically above "
                f"handover z={mp.handover_elevation_m:.1f} m via grade={mp.grade_tan_theta:.3f} lever-inching"
            )
        # Check elevation coverage: if a straight/Hatnub megalith ramp stops below an upper monolith,
        # the covering upper phase must be geometrically able to turn/carry that monolith!
        if meg.elevation_z_m > mp.handover_elevation_m + 1.5 and mp.final_lift_mechanism in (
            EdgeType.STRAIGHT_RAMP,
            EdgeType.HATNUB_RAMP,
        ):
            cov_phase = _phase_for_course(plan, meg.enclosing_course_min)
            if cov_phase.edge_type in (
                EdgeType.ZIGZAG_RAMP,
                EdgeType.SPIRAL_RAMP,
                EdgeType.INTERNAL_RAMP,
                EdgeType.INTEGRATED_EDGE_RAMP,
            ):
                req_cov_pad = min_corner_turn_pad_m(meg.length_m, meg.width_m, 0.75)
                if cov_phase.corner_turn_pad_m < req_cov_pad:
                    g2_violations.append(
                        f"Upper monolith '{meg.id}' at z={meg.elevation_z_m:.1f} m sits above "
                        f"megalith handover ({mp.handover_elevation_m:.1f} m) and cannot navigate "
                        f"phase '{cov_phase.name}' turn pad ({cov_phase.corner_turn_pad_m:.2f} m < "
                        f"{req_cov_pad:.2f} m required)"
                    )

    # Bridging over Grand Gallery trench (only on sites that have one!)
    if site.has_grand_gallery and not mp.bridging_over_grand_gallery:
        g2_violations.append("Plan omits temporary bridging/shoring across open Grand Gallery trench")

    sf = plan.surveying_and_finishing
    if sf.corners_kept_exposed == 0 and not sf.has_internal_or_notched_sightlines:
        g2_violations.append(
            "All 4 monument corners occluded with no notched or internal surveying sightline protocol"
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
        governing_equation="L_run <= L_plateau (all faces); W_req <= 0.9*L_side; zigzag_run >= 12 m",
        worst_elevation_m=round(g2_worst_z, 2),
        worst_course=g2_worst_course,
        details={
            "heaviest_megalith_length_m": heaviest_meg.length_m if heaviest_meg else 0.0,
            "megalith_has_turns": mp.has_90deg_turns,
            "corners_exposed": sf.corners_kept_exposed,
        },
        violations=g2_violations,
    )

    # =========================================================================
    # GATE G3: Real Gravity-Wall Geotechnics & Runner Subgrade Stability
    # =========================================================================
    g3_violations: list[str] = []
    g3_min_fos = 5.0
    g3_worst_z = 0.0
    g3_worst_course = 1

    ka = math.tan(math.pi / 4.0 - phi_rad / 2.0) ** 2
    # Fractured/karstic rock-mass allowable bearing is ~15% of intact lab core UCS (~8.25 MPa)
    rockmass_allow_mpa = primitives.limestone_bearing_mpa.pick(corner) * 0.15

    for phase in plan.lifting_phases:
        c_end = site.courses[phase.course_end - 1]
        h_ramp = c_end.z_top_m

        if phase.edge_type in (
            EdgeType.STRAIGHT_RAMP,
            EdgeType.SPIRAL_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.HATNUB_RAMP,
        ):
            if phase.retaining_wall_type == "none_unretained":
                # Flattened side slope (~0.80 * phi) gives FoS = tan(phi)/tan(0.80*phi) ~ 1.31
                fos_wall = math.tan(phi_rad) / math.tan(0.80 * phi_rad)
                toe_mpa = (rho_fill * g * h_ramp) / 1e6
            else:
                # Clinging spiral ramps lean against the 51.84 deg masonry face (local fill depth ~12-18 m),
                # stacked zigzags build terraced faces up to ~35 m; straight/Hatnub ramps stand full H!
                total_w = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
                h_eff = (
                    min(h_ramp, max(12.0, total_w * 1.5))
                    if phase.edge_type == EdgeType.SPIRAL_RAMP
                    else min(h_ramp, 35.0)
                    if phase.edge_type == EdgeType.ZIGZAG_RAMP
                    else h_ramp
                )
                gw = compute_gravity_wall_equilibrium(
                    h_eff, phase.retaining_wall_type, rho_fill, rho_core, phi_rad, mu_joint, g
                )
                fos_wall = gw.min_fos
                toe_mpa = gw.toe_bearing_mpa

            # Hatnub bollard pullout check: earthen/mudbrick fill fails under heavy bollard tension
            if (
                phase.edge_type == EdgeType.HATNUB_RAMP
                and phase.retaining_wall_type != "dressed_stone_retained"
            ):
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
                    f"Phase '{phase.name}': gravity retaining wall fails sliding/overturning "
                    f"equilibrium (FoS={fos_wall:.2f} < 1.20 at z={h_ramp:.1f} m)"
                )

            # Rock-mass eccentric toe bearing check
            fos_bear = rockmass_allow_mpa / max(toe_mpa, 0.01)
            if fos_bear < g3_min_fos:
                g3_min_fos = fos_bear
                g3_worst_z = h_ramp
                g3_worst_course = c_end.course
            if fos_bear < 1.2:
                g3_violations.append(
                    f"Phase '{phase.name}': eccentric ramp toe bearing {toe_mpa:.2f} MPa exceeds "
                    f"fractured rock-mass limit {rockmass_allow_mpa:.1f} MPa (FoS={fos_bear:.2f})"
                )

    # Also evaluate G3 gravity-wall & rock-mass toe bearing on ALL projecting megalith ramp extensions!
    if heaviest_meg is not None and is_meg_incline and mp.grade_tan_theta > 0.0:
        z_g3_meg = (
            meg_ext_wall_z
            if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE
            else max(m.elevation_z_m for m in site.megaliths)
        )
        if z_g3_meg > 1.0:
            gw_meg = compute_gravity_wall_equilibrium(
                z_g3_meg, "dressed_stone_retained", rho_fill, rho_core, phi_rad, mu_joint, g
            )
            fos_meg_bear = rockmass_allow_mpa / max(gw_meg.toe_bearing_mpa, 0.01)
            g3_min_fos = min(g3_min_fos, gw_meg.min_fos, fos_meg_bear)
            if gw_meg.min_fos < 1.2 or fos_meg_bear < 1.2:
                g3_violations.append(
                    f"Megalith ramp wall at z={z_g3_meg:.1f} m fails stability/toe bearing "
                    f"(wall FoS={gw_meg.min_fos:.2f}, toe FoS={fos_meg_bear:.2f})"
                )

    # Non-uniform contact concentration (3.0x on uneven sleepers) across ALL site.megaliths
    runner_stress_mpa = 0.0
    for meg in site.megaliths:
        meg_mass_g3 = _megalith_mass(meg, corner)
        n_runners = max(2, int(math.ceil(meg.width_m / 1.0)))
        runner_area_m2 = n_runners * meg.length_m * 0.25
        m_runner_mpa = (3.0 * meg_mass_g3 * g) / (runner_area_m2 * 1e6)
        runner_stress_mpa = max(runner_stress_mpa, m_runner_mpa)
        allow_runner_mpa = 2.5 if has_hardened_tech else 1.5
        fos_runner = allow_runner_mpa / max(m_runner_mpa, 0.01)
        if fos_runner < g3_min_fos:
            g3_min_fos = fos_runner
            g3_worst_z = meg.elevation_z_m
            g3_worst_course = meg.enclosing_course_min
        if fos_runner < 1.2:
            g3_violations.append(
                f"Monolith '{meg.id}' non-uniform runner contact stress {m_runner_mpa:.2f} MPa "
                f"exceeds sleeper/tafla track limit {allow_runner_mpa:.1f} MPa (FoS={fos_runner:.2f})"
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
        name="Geotechnical & Gravity-Wall Stability",
        status=g3_status,
        min_margin=round(g3_margin, 4),
        governing_equation="min(FoS_slide, FoS_overturn, FoS_toe_bear, FoS_runner) >= 1.20",
        worst_elevation_m=round(g3_worst_z, 2),
        worst_course=g3_worst_course,
        details={
            "min_fos": round(g3_min_fos, 3),
            "rankine_ka": round(ka, 3),
            "granite_runner_stress_mpa": round(runner_stress_mpa, 3),
        },
        violations=g3_violations,
    )

    # =========================================================================
    # GATE G4: Structural, Rope Derating/Weight, Wood Bearing & Anchor Pullout
    # =========================================================================
    g4_violations: list[str] = []
    g4_min_fos = 5.0
    g4_worst_z = 0.0
    g4_worst_course = 1
    rope_ult_pa = primitives.rope_tensile_mpa.pick(corner) * 1e6
    # Structural grading + load-duration derating on clear-wood cedar MOR (0.45x)
    cedar_struct_pa = primitives.cedar_bending_mpa.pick(corner) * 1e6 * 0.45
    acacia_perp_pa = primitives.acacia_perp_bearing_mpa.pick(corner) * 1e6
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
        if not has_hardened_tech and mu_k < 0.055:
            mu_k = 0.055

        # Wire NovelAssumptionParams checks (closes dead-field loophole; handles cast-slurry batches!)
        mu_s_override: float | None = None
        if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            na = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params
            mu_s_override = max(mu_k, na.breakaway_friction_mu_s)
            eff_payload_req_kg = (
                300.0
                if plan.disputed_assumptions.stone_form in ("partial_cast_core", "full_cast_limestone")
                else max_blk_kg
            )
            if na.max_payload_kg < eff_payload_req_kg:
                g4_min_fos = min(g4_min_fos, na.max_payload_kg / eff_payload_req_kg)
                g4_worst_z = c_start.z_bottom_m
                g4_worst_course = c_start.course
                g4_violations.append(
                    f"Phase '{phase.name}': NovelAssumption max_payload_kg ({na.max_payload_kg:.0f} kg) "
                    f"< heaviest course payload ({eff_payload_req_kg:.0f} kg)"
                )
            if (
                na.energy_reset_mode == "green_sahara_gravity_catchment"
                and plan.disputed_assumptions.climate_regime != "green_sahara_wet"
            ):
                g4_min_fos = min(g4_min_fos, 0.5)
                g4_violations.append(
                    f"Phase '{phase.name}': energy_reset_mode='green_sahara_gravity_catchment' "
                    f"cannot operate under climate_regime='{plan.disputed_assumptions.climate_regime}'"
                )

        # Rope stress + capstan loss + self-weight + Bronze-Age derating
        grade = (
            math.tan(math.radians(min(site.slope_deg, 80.0)))
            if phase.edge_type in (EdgeType.FLANK_TRACK, EdgeType.ROLLING_CRADLE)
            else phase.grade_tan_theta
        )
        theta_p = math.atan(grade)
        hf = compute_haul_force_bound(max_blk_kg, grade, mu_k, primitives, corner, mu_s_override)
        # Rope self-weight along slope (plant fiber rho ~ 800 kg/m3)
        slope_len_m = min(c_end.z_top_m / max(math.sin(theta_p), 0.08), 300.0)
        rope_area_m2 = phase.rope_count * (math.pi * (phase.rope_diameter_m / 2.0) ** 2)
        rope_self_weight_n = rope_area_m2 * slope_len_m * 800.0 * g * math.sin(theta_p)
        wrap_rad = (
            math.pi
            if phase.edge_type in (EdgeType.FLANK_TRACK, EdgeType.COUNTERWEIGHT, EdgeType.NOVEL_EDGE)
            and phase.rope_redirection != "none"
            else (math.pi / 2.0 if phase.rope_redirection != "none" else 0.0)
        )
        cap_mult = _rope_capstan_multiplier(phase.rope_redirection, primitives, corner, wrap_rad)
        total_rope_tension_n = (hf.design_pull_n + rope_self_weight_n) * cap_mult
        derate = _rope_derating_factor(phase.rope_count, phase.rope_redirection, has_hardened_tech, ec)
        rope_fos = (rope_ult_pa * derate * rope_area_m2) / max(total_rope_tension_n, 1.0)
        if rope_fos < g4_min_fos:
            g4_min_fos = rope_fos
            g4_worst_z = c_end.z_top_m
            g4_worst_course = c_end.course
        if rope_fos < 1.5:
            g4_violations.append(
                f"Phase '{phase.name}': derated rope FoS={rope_fos:.2f} < 1.50 "
                f"(tension={total_rope_tension_n / 1e3:.1f} kN incl. {rope_self_weight_n / 1e3:.1f} kN "
                f"rope weight, derate={derate:.2f}x)"
            )
        # v3.2 Single-rope failure redundancy on steep inclines (> 15%): N-1 ropes must hold static load!
        if (
            not has_hardened_tech
            and grade > 0.15
            and phase.edge_type not in (EdgeType.LEVER_TIER, EdgeType.WATER_LOCK)
            and phase.rope_count >= 1
        ):
            surviving_area = max(0, phase.rope_count - 1) * (math.pi * (phase.rope_diameter_m / 2.0) ** 2)
            n_minus_1_fos = (rope_ult_pa * derate * surviving_area) / max(
                (hf.steady_pull_n + rope_self_weight_n) * cap_mult, 1.0
            )
            if n_minus_1_fos < 1.0:
                g4_min_fos = min(g4_min_fos, n_minus_1_fos)
                g4_violations.append(
                    f"Phase '{phase.name}': steep incline ({grade:.2f}) with {phase.rope_count} ropes lacks "
                    f"N-1 single-line snap redundancy (surviving static FoS={n_minus_1_fos:.2f} < 1.00)"
                )

        # v3.2 Bulk-course wood-roller Hertzian contact check (previously megalith-only!)
        if phase.lubricant == "rolling_wood" and max_blk_kg > 500.0:
            blk_d_b = (max_blk_kg / rho_core) ** (1.0 / 3.0)
            n_roll_b = max(3, int(blk_d_b / 0.45))
            contact_w_b = max(0.50, blk_d_b * 0.70)
            # 2.0x uneven-sleeper load-sharing factor on rough stone
            w_line_b = (2.0 * max_blk_kg * g * math.cos(theta_p)) / (n_roll_b * contact_w_b)
            p0_b_pa = math.sqrt((w_line_b * 1.5e9) / (math.pi * 0.08 * (1.0 - 0.35**2)))
            wood_allow_b = acacia_perp_pa * (1.35 if has_hardened_tech else 1.0)
            roll_fos_b = wood_allow_b / max(p0_b_pa, 1.0)
            if roll_fos_b < g4_min_fos:
                g4_min_fos = roll_fos_b
                g4_worst_z = c_start.z_bottom_m
                g4_worst_course = c_start.course
            if roll_fos_b < 1.15:
                g4_violations.append(
                    f"Phase '{phase.name}': bulk wood-roller Hertzian stress ({p0_b_pa / 1e6:.1f} MPa on "
                    f"{max_blk_kg / 1e3:.1f} t block) crushes hardwood rollers ({wood_allow_b / 1e6:.1f} MPa, "
                    f"FoS={roll_fos_b:.2f})"
                )

        if not has_hardened_tech and phase.rope_diameter_m > ec.rope_diameter_cap_m.central:
            g4_min_fos = min(g4_min_fos, ec.rope_diameter_cap_m.central / phase.rope_diameter_m)
            g4_violations.append(
                f"Phase '{phase.name}': Bronze-Age plant-fiber rope diameter {phase.rope_diameter_m * 1e3:.0f} mm "
                f"exceeds {ec.rope_diameter_cap_m.central * 1e3:.0f} mm practical handling & bend-radius limit"
            )
        # v2.9 Whistleblower fix (Wildcard #9): enforce Bronze-Age MA <= 2.5x on bulk NOVEL_EDGE phases too!
        if (
            not has_hardened_tech
            and phase.edge_type == EdgeType.NOVEL_EDGE
            and phase.novel_assumption_ref is not None
        ):
            bulk_ma = plan.get_novel_assumption(
                phase.novel_assumption_ref
            ).quantitative_params.mechanical_advantage
            if bulk_ma > 2.5:
                g4_min_fos = min(g4_min_fos, 2.5 / bulk_ma)
                g4_violations.append(
                    f"Phase '{phase.name}': Bronze-Age mechanical advantage MA={bulk_ma:.1f}x > 2.5x "
                    f"requires hardened_alloy_mechanical tier"
                )
        # Continuous external crest-headframe anchor pullout check (v2.3: 180-deg wrap carries 2*T*cos(theta)
        # across ascending+descending funicular legs, AND multi-track lanes share finite top-rim blocks!)
        if (
            (
                phase.edge_type == EdgeType.FLANK_TRACK
                or (phase.edge_type == EdgeType.NOVEL_EDGE and phase.rope_redirection != "none")
            )
            and grade > 0.25
            and not has_hardened_tech
        ):
            leg_mult = 2.0 if wrap_rad >= 3.0 else 1.0
            n_tr_face = max(1, phase.lanes_up * phase.parallel_tracks_per_face)
            # Case 1: heaviest block (c_start) across concurrent tracks sharing c_start rim
            blks_bot = min(16 * n_tr_face, max(16, int(c_start.side_length_m / 1.8)))
            f_horiz_bot = n_tr_face * leg_mult * total_rope_tension_n * math.cos(theta_p)
            anchor_res_bot = blks_bot * mu_joint * max_blk_kg * g
            fos_bot = anchor_res_bot / max(f_horiz_bot, 1.0)
            # Case 2: top-of-phase block (c_end) + full rope self-weight against finite c_end rim blocks
            blks_top = min(16 * n_tr_face, max(12, int(c_end.side_length_m / 1.8)))
            hf_top = compute_haul_force_bound(
                c_end.typical_block_mass_kg, grade, mu_k, primitives, corner, mu_s_override
            )
            t_top = (hf_top.design_pull_n + rope_self_weight_n) * cap_mult
            f_horiz_top = n_tr_face * leg_mult * t_top * math.cos(theta_p)
            anchor_res_top = blks_top * mu_joint * c_end.typical_block_mass_kg * g
            fos_top = anchor_res_top / max(f_horiz_top, 1.0)
            anchor_fos = min(fos_bot, fos_top)
            f_horiz_n = f_horiz_top if fos_top <= fos_bot else f_horiz_bot
            anchor_res_n = anchor_res_top if fos_top <= fos_bot else anchor_res_bot
            if anchor_fos < g4_min_fos:
                g4_min_fos = anchor_fos
                g4_worst_z = c_end.z_top_m
                g4_worst_course = c_end.course
            if anchor_fos < 1.5:
                g4_violations.append(
                    f"Phase '{phase.name}': external crest headframe outward pull ({f_horiz_n / 1e3:.0f} kN "
                    f"across {n_tr_face} track(s), {leg_mult:.0f}x wrap) exceeds top-course masonry anchor "
                    f"resistance ({anchor_res_n / 1e3:.0f} kN, FoS={anchor_fos:.2f} < 1.50)"
                )

        # Sheave-packing width & crest cross-beam bending check for rotating sheaves on bulk phases
        if phase.rope_redirection == "rotating_sheave":
            pitch_m = (
                max(1.6 * phase.rope_diameter_m, 0.14)
                if has_hardened_tech
                else max(2.2 * phase.rope_diameter_m, ec.sheave_min_pitch_m.central)
            )
            req_sheave_w = math.ceil(phase.rope_count / 2.0) * pitch_m
            avail_sheave_w = phase.lane_width_m * 0.85
            if req_sheave_w > avail_sheave_w:
                g4_min_fos = min(g4_min_fos, avail_sheave_w / max(req_sheave_w, 0.01))
                g4_violations.append(
                    f"Phase '{phase.name}': {phase.rope_count} x {phase.rope_diameter_m * 1e3:.0f} mm "
                    f"sheaves need {req_sheave_w:.2f} m bank width > lane clearance {avail_sheave_w:.2f} m"
                )
            if not has_hardened_tech:
                # Wire timber_beam_section_m2 into real crest cross-beam bending check!
                beam_a = (
                    plan.get_novel_assumption(
                        phase.novel_assumption_ref
                    ).quantitative_params.timber_beam_section_m2
                    if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref
                    else 0.09
                )
                b_side = math.sqrt(max(beam_a, 0.01))
                z_beam = (b_side**3) / 6.0
                leg_m = 2.0 if wrap_rad >= 3.0 else 1.0
                # v3.2: Remove bogus 2.5 m cap on wide-lane crest beams (trestle-braced span <= 4.5 m)
                span_m = min(phase.lane_width_m, 4.5)
                m_beam = (leg_m * total_rope_tension_n / 2.0) * span_m / 4.0
                beam_fos = cedar_struct_pa / max(m_beam / z_beam, 1.0)
                if beam_fos < g4_min_fos:
                    g4_min_fos = beam_fos
                    g4_worst_z = c_end.z_top_m
                    g4_worst_course = c_end.course
                if beam_fos < 1.5:
                    g4_violations.append(
                        f"Phase '{phase.name}': sheave cross-beam (A={beam_a:.2f} m2, span={span_m:.1f} m) "
                        f"fails cedar bending (FoS={beam_fos:.2f} < 1.50)"
                    )

        # Timber bending stress check for levers, rolling cradles & timber novel frames
        if phase.edge_type in (EdgeType.LEVER_TIER, EdgeType.ROLLING_CRADLE):
            section_mod_m3 = 2.0 * (0.22 * (0.22**2) / 6.0)
            moment_nm = (0.5 * max_blk_kg * g * 1.25) * 0.9
            bend_stress_pa = moment_nm / section_mod_m3
            timber_fos = cedar_struct_pa / max(bend_stress_pa, 1.0)
            if timber_fos < g4_min_fos:
                g4_min_fos = timber_fos
                g4_worst_z = c_start.z_bottom_m
                g4_worst_course = c_start.course
            if timber_fos < 1.5:
                g4_violations.append(
                    f"Phase '{phase.name}': derated timber lever/cradle bending FoS={timber_fos:.2f} "
                    f"< 1.50 on {max_blk_kg / 1e3:.1f} t blocks"
                )

        # Hydraulic hydrostatic burst & karstic seepage gate
        if phase.edge_type == EdgeType.WATER_LOCK:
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
                    f"Phase '{phase.name}': unlined water shaft in karstic limestone "
                    f"suffers catastrophic seepage loss"
                )
            # v2.7: Enforce green_sahara_wet climate AND realistic plateau watershed elevation (<= 60 m)!
            if phase.water_source == "green_sahara_catchment":
                if plan.disputed_assumptions.climate_regime != "green_sahara_wet":
                    g4_violations.append(
                        f"Phase '{phase.name}': green_sahara_catchment water lock requires "
                        f"green_sahara_wet climate regime (got {plan.disputed_assumptions.climate_regime})"
                    )
                elif c_end.z_top_m > 60.0:
                    g4_violations.append(
                        f"Phase '{phase.name}': gravity-fed watershed catchment cannot supply "
                        f"locks above z=60.0 m (phase reaches z={c_end.z_top_m:.1f} m, >120 m ASL "
                        f"with no higher natural basin near Giza)"
                    )

    # Megalith rigging, sheave-packing, scaled roller Hertzian contact, continuous anchor pullout & flexure
    # Checked across ALL site.megaliths (closes upper-course unchecked-monolith loophole!)
    meg_rope_fos = 5.0
    meg_tension_n = 0.0
    meg_hf = None
    meg_hfs: list[tuple[MegalithElement, float, float]] = []  # (meg, steady_pull_n, grade)
    meg_rope_work_km_blocks = 0.0
    meg_na_params = (
        plan.get_novel_assumption(mp.novel_assumption_ref).quantitative_params
        if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and mp.novel_assumption_ref
        else None
    )
    local_q_g4 = next((q for q in site.quarries if q.transport_mode == "overland"), None)

    for meg in site.megaliths:
        meg_mass = _megalith_mass(meg, corner)
        meg_mu = _effective_mu_k(
            mp.lubricant, mp.final_lift_mechanism, plan, mp.novel_assumption_ref, primitives, corner
        )
        if not has_hardened_tech and meg_mu < 0.055:
            meg_mu = 0.055
        if mp.haul_unit in ("oxen_team", "elephant_team"):
            meg_mu += 0.04
        meg_mu_s_override: float | None = None
        if meg_na_params is not None:
            # v2.7: Scale static breakaway override proportionally across T3 corners!
            t3_mu_s_scale = primitives.static_breakaway_ratio.pick(corner) / max(
                primitives.static_breakaway_ratio.central, 1.0
            )
            meg_mu_s_override = max(
                meg_mu * 1.15,
                meg_na_params.breakaway_friction_mu_s * t3_mu_s_scale,
            )
            if meg_na_params.max_payload_kg < meg_mass:
                g4_min_fos = min(g4_min_fos, meg_na_params.max_payload_kg / meg_mass)
                g4_violations.append(
                    f"Megalith '{meg.id}' NovelAssumption max_payload_kg "
                    f"({meg_na_params.max_payload_kg:.0f} kg) < monolith ({meg_mass:.0f} kg)"
                )

        m_grade = (
            math.tan(math.radians(min(site.slope_deg, 80.0)))
            if mp.final_lift_mechanism == EdgeType.FLANK_TRACK
            else mp.grade_tan_theta
        )
        m_theta = math.atan(m_grade)
        m_hf = compute_haul_force_bound(meg_mass, m_grade, meg_mu, primitives, corner, meg_mu_s_override)
        meg_hfs.append((meg, m_hf.steady_pull_n, m_grade))
        if abs(math.sin(m_theta)) >= 0.05:
            m_slope_len = min(max(meg.elevation_z_m, 10.0) / abs(math.sin(m_theta)), 250.0)
        else:
            m_slope_len = min(local_q_g4.distance_m if local_q_g4 else 150.0, 250.0)
        # v3.3 Whistleblower fix: iron_wheels require hardened_alloy_mechanical tier!
        if (
            not has_hardened_tech
            and meg_na_params is not None
            and meg_na_params.contact_type == "iron_wheels"
        ):
            g4_min_fos = min(g4_min_fos, 0.5)
            g4_violations.append(
                f"Megalith '{meg.id}': contact_type='iron_wheels' requires hardened_alloy_mechanical tier"
            )
        is_lever_inching = meg_na_params is not None and meg_na_params.drive_mode == "lever_inching"
        ma_factor = meg_na_params.mechanical_advantage if meg_na_params is not None else 1.0
        if is_lever_inching:
            # v3.3 Short-stroke multi-lever inching (Arnold 1991 / Lehner 1997 Khafre basal lever bosses):
            # Pure rigid-body class-1/2 cedar pry-beams (MA <= 8.0x, ZERO ropes/sheaves required!),
            # governed by real cedar beam bending & acacia fulcrum bearing rather than rope tension!
            if not has_hardened_tech and ma_factor > 8.0:
                g4_min_fos = min(g4_min_fos, 8.0 / ma_factor)
                g4_violations.append(
                    f"Megalith '{meg.id}': timber lever-inching MA={ma_factor:.1f}x exceeds 8.0x "
                    f"practical rigid cedar pry-beam leverage limit"
                )
            n_levers_g4 = max(4, int((2.0 * meg.length_m + meg.width_m) / 1.0))
            f_tip_n = m_hf.design_pull_n / n_levers_g4
            pry_a = min(meg_na_params.timber_beam_section_m2, 0.12) if meg_na_params else 0.09
            b_pry = math.sqrt(max(pry_a, 0.02))
            z_pry = (b_pry**3) / 6.0
            m_pry_nm = f_tip_n * 0.50  # 0.50 m short fulcrum arm on 4.5-5.0 m cedar baulk
            pry_bend_fos = cedar_struct_pa / max(m_pry_nm / z_pry, 1.0)
            fulc_stress_pa = (f_tip_n * (1.0 + 1.0 / max(ma_factor, 1.0))) / max(b_pry * 0.25, 0.02)
            fulc_bear_fos = acacia_perp_pa / max(fulc_stress_pa, 1.0)
            lever_g4_fos = min(pry_bend_fos, fulc_bear_fos)
            if lever_g4_fos < g4_min_fos:
                g4_min_fos = lever_g4_fos
                g4_worst_z = meg.elevation_z_m
                g4_worst_course = meg.enclosing_course_min
            if pry_bend_fos < 1.5:
                g4_violations.append(
                    f"Megalith '{meg.id}' ({meg_mass / 1e3:.0f} t) lever-inching pry-beam bending "
                    f"FoS={pry_bend_fos:.2f} < 1.50 ({f_tip_n / 1e3:.1f} kN/lever across {n_levers_g4} levers)"
                )
            if fulc_bear_fos < 1.2:
                g4_violations.append(
                    f"Megalith '{meg.id}' lever-inching fulcrum bearing FoS={fulc_bear_fos:.2f} < 1.20"
                )
            m_tension_n = m_hf.design_pull_n
            if m_tension_n > meg_tension_n:
                meg_tension_n = m_tension_n
                meg_hf = m_hf
        else:
            if not has_hardened_tech and ma_factor > 2.5:
                g4_min_fos = min(g4_min_fos, 2.5 / ma_factor)
                g4_violations.append(
                    f"Megalith '{meg.id}': compound mechanical advantage MA={ma_factor:.1f}x > 2.5x "
                    f"requires hardened_alloy_mechanical tier (anachronistic multi-fall polyspaston in Bronze Age)"
                )
            if not has_hardened_tech and mp.rope_diameter_m > ec.rope_diameter_cap_m.central:
                g4_min_fos = min(g4_min_fos, ec.rope_diameter_cap_m.central / mp.rope_diameter_m)
                g4_violations.append(
                    f"Megalith '{meg.id}': Bronze-Age plant-fiber rope diameter {mp.rope_diameter_m * 1e3:.0f} mm "
                    f"exceeds {ec.rope_diameter_cap_m.central * 1e3:.0f} mm practical handling & bend-radius limit"
                )
            meg_d_mass_scale = (mp.rope_diameter_m / 0.055) ** 2
            meg_rope_work_km_blocks += (
                meg.count * m_slope_len * mp.rope_count * ma_factor * meg_d_mass_scale
            ) / 1000.0

            meg_rope_area = mp.rope_count * (math.pi * (mp.rope_diameter_m / 2.0) ** 2)
            meg_rope_wt_n = meg_rope_area * m_slope_len * 800.0 * g * max(0.0, math.sin(m_theta))
            eff_meg_redirection = (
                "fixed_timber_crossbeam"
                if mp.final_lift_mechanism == EdgeType.COUNTERWEIGHT and mp.rope_redirection == "none"
                else mp.rope_redirection
            )
            meg_wrap = (
                math.pi
                if mp.final_lift_mechanism
                in (EdgeType.COUNTERWEIGHT, EdgeType.FLANK_TRACK, EdgeType.NOVEL_EDGE)
                and eff_meg_redirection != "none"
                else (math.pi / 2.0 if eff_meg_redirection != "none" else 0.0)
            )
            meg_cap = _rope_capstan_multiplier(eff_meg_redirection, primitives, corner, meg_wrap)
            # Newton's 3rd Law: total parallel rope cross-section carries 100% of F_load regardless of MA!
            # (Capstan levers/tackles reduce operator force in G5, NEVER dividing total rope tension in G4.)
            m_tension_n = (m_hf.design_pull_n + meg_rope_wt_n) * meg_cap
            meg_derate = _rope_derating_factor(mp.rope_count, mp.rope_redirection, has_hardened_tech, ec)
            m_rope_fos = (rope_ult_pa * meg_derate * meg_rope_area) / max(m_tension_n, 1.0)
            if m_rope_fos < meg_rope_fos:
                meg_rope_fos = m_rope_fos
            if m_tension_n > meg_tension_n:
                meg_tension_n = m_tension_n
                meg_hf = m_hf
            if m_rope_fos < g4_min_fos:
                g4_min_fos = m_rope_fos
                g4_worst_z = meg.elevation_z_m
                g4_worst_course = meg.enclosing_course_min
            if m_rope_fos < 1.5:
                g4_violations.append(
                    f"Megalith '{meg.id}' ({meg_mass / 1e3:.0f} t) derated rope FoS={m_rope_fos:.2f} < 1.50 "
                    f"(tension={m_tension_n / 1e3:.0f} kN, derate={meg_derate:.2f}x across {mp.rope_count} ropes)"
                )

        # Sheave-bank corridor packing width check (v2.3: enforces REAL 2.09 m Grand Gallery width
        # for internal COUNTERWEIGHT on sites with a Grand Gallery, allowing up to 3 staggered tiers!)
        if mp.rope_redirection == "rotating_sheave":
            pitch_m = (
                max(1.6 * mp.rope_diameter_m, 0.14)
                if has_hardened_tech
                else max(2.2 * mp.rope_diameter_m, ec.sheave_min_pitch_m.central)
            )
            if mp.final_lift_mechanism == EdgeType.COUNTERWEIGHT and site.has_grand_gallery:
                eff_corridor_w = min(mp.corridor_width_m, site.grand_gallery_width_m)
                n_banks = 3  # 3 staggered longitudinal cross-beam tiers along the 46.7 m Grand Gallery
            else:
                eff_corridor_w = mp.corridor_width_m
                n_banks = 2
            req_sheave_w = math.ceil(mp.rope_count / n_banks) * pitch_m
            avail_sheave_w = eff_corridor_w * ec.gallery_sheave_width_frac.central
            if req_sheave_w > avail_sheave_w:
                g4_min_fos = min(g4_min_fos, avail_sheave_w / max(req_sheave_w, 0.01))
                g4_violations.append(
                    f"Megalith '{meg.id}': {mp.rope_count} x {mp.rope_diameter_m * 1e3:.0f} mm sheaves "
                    f"need {req_sheave_w:.2f} m width ({n_banks} tiers) > corridor clearance "
                    f"{avail_sheave_w:.2f} m (eff width {eff_corridor_w:.2f} m)"
                )
            if not has_hardened_tech:
                # Grand Gallery / megalith cross-beam bending check (paired 40x60 cm lintels default,
                # or novel timber_beam_section_m2 if declared!)
                meg_beam_a = meg_na_params.timber_beam_section_m2 if meg_na_params is not None else 0.24
                b_meg = math.sqrt(max(meg_beam_a, 0.01))
                # Deep rectangular lintel (h = 1.5*b, width = b/1.5) for heavy gallery cross-beams
                z_meg_beam = (meg_beam_a * (b_meg * 1.22)) / 6.0
                meg_span = min(eff_corridor_w, 2.5)
                m_meg_beam = (2.0 * m_tension_n / n_banks) * meg_span / 4.0
                meg_beam_fos = cedar_struct_pa / max(m_meg_beam / z_meg_beam, 1.0)
                if meg_beam_fos < g4_min_fos:
                    g4_min_fos = meg_beam_fos
                    g4_worst_z = meg.elevation_z_m
                    g4_worst_course = meg.enclosing_course_min
                if meg_beam_fos < 1.5:
                    g4_violations.append(
                        f"Megalith '{meg.id}': sheave cross-beam (A={meg_beam_a:.2f} m2 across {n_banks} "
                        f"tiers, span={meg_span:.2f} m) fails cedar bending (FoS={meg_beam_fos:.2f} < 1.50)"
                    )

        # Typed roller contact check (ZERO prose substring matching!) scaled to monolith dimensions
        # v3.2: Roman oak rollers STILL have finite perpendicular bearing strength (1.35x acacia) —
        # hardened_alloy_mechanical no longer grants infinite wood strength on 800-1650 t monoliths!
        uses_wood_rollers = mp.lubricant == "rolling_wood" or (
            meg_na_params is not None and meg_na_params.contact_type == "wood_rollers"
        )
        if uses_wood_rollers:
            n_rollers = max(4, int(meg.length_m / 0.80))
            contact_w = max(0.60, meg.width_m * 0.70)
            normal_n = meg_mass * g * math.cos(m_theta)
            w_line = normal_n / (n_rollers * contact_w)
            p0_pa = math.sqrt((w_line * 1.5e9) / (math.pi * 0.12 * (1.0 - 0.35**2)))
            wood_allow_pa = acacia_perp_pa * (1.35 if has_hardened_tech else 1.0)
            roller_fos = wood_allow_pa / max(p0_pa, 1.0)
            if roller_fos < g4_min_fos:
                g4_min_fos = roller_fos
                g4_worst_z = meg.elevation_z_m
                g4_worst_course = meg.enclosing_course_min
            if roller_fos < 1.2:
                g4_violations.append(
                    f"Megalith '{meg.id}' wood-roller Hertzian contact ({p0_pa / 1e6:.1f} MPa across "
                    f"{n_rollers} rollers) crushes hardwood perp to grain ({wood_allow_pa / 1e6:.1f} MPa, "
                    f"FoS={roller_fos:.2f})"
                )

        # Continuous external crest anchor pullout (NO grade >= 0.80 cliff, NO capstan_winch exemption!)
        if (
            (
                mp.final_lift_mechanism == EdgeType.FLANK_TRACK
                or (mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and mp.rope_redirection != "none")
            )
            and m_grade > 0.25
            and not has_hardened_tech
        ):
            meg_f_horiz = m_tension_n * math.cos(m_theta)
            meg_anchor_res = 25.0 * mu_joint * 2500.0 * g
            meg_anchor_fos = meg_anchor_res / max(meg_f_horiz, 1.0)
            if meg_anchor_fos < g4_min_fos:
                g4_min_fos = meg_anchor_fos
                g4_worst_z = meg.elevation_z_m
                g4_worst_course = meg.enclosing_course_min
            if meg_anchor_fos < 1.5:
                g4_violations.append(
                    f"External megalith hoist '{meg.id}' outward pull ({meg_f_horiz / 1e3:.0f} kN) "
                    f"exceeds unmortared backing-course anchor limit ({meg_anchor_res / 1e3:.0f} kN, "
                    f"FoS={meg_anchor_fos:.2f} < 1.50)"
                )

        # Granite flexural tensile stress check across clear span
        if meg.clear_span_m > 0.0 and "granite" in meg.lithology.lower():
            gran_flex_pa = primitives.granite_flexural_tensile_mpa.pick(corner) * 1e6
            m_span = meg_mass * g * meg.clear_span_m / 8.0
            z_sec = meg.width_m * (meg.height_m**2) / 6.0
            sig_flex = m_span / max(z_sec, 1e-3)
            flex_fos = gran_flex_pa / max(sig_flex, 1.0)
            g4_min_fos = min(g4_min_fos, flex_fos)

        if mp.final_lift_mechanism in (EdgeType.LEVER_TIER, EdgeType.ROLLING_CRADLE) or (
            meg_mass >= 25_000.0 and mp.delivery_mechanism in (EdgeType.LEVER_TIER, EdgeType.ROLLING_CRADLE)
        ):
            g4_violations.append(
                f"Megalith '{meg.id}' uses lever_tier/rolling_cradle: cedar levers/cradles fail "
                f"in bending/crushing under {meg_mass / 1e3:.0f} t monoliths"
            )
        if mp.final_lift_mechanism == EdgeType.WATER_LOCK:
            g4_violations.append(
                f"Megalith '{meg.id}' uses water_lock: {meg_mass / 1e3:.0f} t monolith requires "
                f">{meg_mass / 1000.0:.0f} m3 submerged pontoon displacement in sealed high-head lock"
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
        name="Structural, Rigging, Wood-Bearing & Anchor Integrity",
        status=g4_status,
        min_margin=round(g4_margin, 4),
        governing_equation="Derated rope/anchor/roller/timber FoS >= 1.50 (incl. rope weight & wood perp bearing)",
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

        # Check G5 traction against HEAVIEST block in the phase (closes c_end lightest-course loophole!)
        # Geopolymer slurry baskets carry <=300 kg payloads, matching G4!
        blk_kg = max(
            site.courses[c - 1].typical_block_mass_kg for c in range(phase.course_start, phase.course_end + 1)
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
        if (
            phase.edge_type == EdgeType.HATNUB_RAMP
            and grade > ec.hatnub_max_grade.central
            and not has_hardened_tech
        ):
            g5_violations.append(
                f"Phase '{phase.name}': Hatnub stepped ramp grade {grade:.2f} exceeds engine cap "
                f"{ec.hatnub_max_grade.central:.2f} (hatnub_max_grade, unsourced)"
            )
        # v3.2: Loose cylindrical wooden rollers are statically unstable (sin(theta) > mu_r*cos(theta))
        # and cannot stay seated under stones on inclines > 10% (let alone 51.84 deg flanks!)
        if phase.lubricant == "rolling_wood" and grade > 0.10 and not has_hardened_tech:
            g5_min_margin = min(g5_min_margin, (0.10 - grade) / max(grade, 0.10))
            g5_worst_z = c_end.z_top_m
            g5_worst_course = c_end.course
            g5_violations.append(
                f"Phase '{phase.name}': loose rolling_wood rollers are statically unstable on grade {grade:.2f} "
                f"(> 0.10 rolling-resistance threshold; downhill runaway without captive braked axles)"
            )
        hf = compute_haul_force_bound(blk_kg, grade, mu_k, primitives, corner)

        if phase.haul_unit == "oxen_team":
            if phase.edge_type == EdgeType.HATNUB_RAMP:
                g5_violations.append(
                    f"Phase '{phase.name}': oxen teams cannot climb Hatnub flanking rock-cut staircases"
                )
            ox_foot = (
                max(0.40, 1.0 - 4.0 * (grade - 0.12))
                if phase.lubricant == "wetted_tafla_sleepers" and grade > 0.12
                else 1.0
            )
            n_animals = max(1, math.ceil(hf.steady_pull_n / (f_ox * ox_foot)))
            concurrent_ox = n_animals * max(1, phase.lanes_up * len(phase.active_faces))
            if plan.disputed_assumptions.draft_animals.oxen < concurrent_ox:
                g5_violations.append(
                    f"Phase '{phase.name}': requires {concurrent_ox} concurrent oxen "
                    f"({n_animals}/team x {phase.lanes_up * len(phase.active_faces)} lanes) > "
                    f"{plan.disputed_assumptions.draft_animals.oxen} allocated"
                )
            if n_animals > 24 and grade > 0.05:
                g5_violations.append(
                    f"Phase '{phase.name}': {n_animals} oxen hitched in tandem on {grade:.2f} ramp "
                    f"exceeds 24-ox (12-yoke) multi-yoke coordination limit"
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
                    f"Phase '{phase.name}': living-climber ballast needs {req_riders} riders on one "
                    f"{phase.lane_width_m:.1f} m wide sled for {blk_kg / 1e3:.1f} t block (max {max_riders})"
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
                        f"Phase '{phase.name}': human gang cannot walk/haul directly on {grade:.2f} "
                        f"({math.degrees(math.atan(grade)):.1f} deg) face without crest rope redirection"
                    )
                else:
                    req_flank_team = max(4, math.ceil(hf.steady_pull_n / f_hum_sus))
                    chk_idx = min(
                        phase.course_end - 1,
                        max(0, int(len(site.courses) * ec.upper_check_height_frac.central) - 1),
                    )
                    chk_c = site.courses[chk_idx]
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
                            f"Phase '{phase.name}': crest-redirected hauling requires {concurrent_deck_haulers} "
                            f"concurrent deck haulers ({train_len_m:.1f} m rope train) exceeding Course "
                            f"{chk_c.course} deck capacity ({max_deck_pullers} workers, {chk_c.side_length_m:.1f} m side)"
                        )
            # Wet-tafla barefoot traction degrades on unstepped straight, spiral, zigzag & IER ramps > 12% grade!
            foot_mult = (
                max(0.45, 1.0 - 3.5 * (grade - 0.12))
                if phase.edge_type
                in (
                    EdgeType.STRAIGHT_RAMP,
                    EdgeType.SPIRAL_RAMP,
                    EdgeType.ZIGZAG_RAMP,
                    EdgeType.INTEGRATED_EDGE_RAMP,
                )
                and phase.lubricant == "wetted_tafla_sleepers"
                and grade > 0.12
                else 1.0
            )
            req_team = max(4, math.ceil(hf.steady_pull_n / (f_hum_sus * foot_mult)))
            max_team_in_lane = max(8, int((phase.lane_width_m / 1.0) * ec.bulk_haulers_per_m_lane.central))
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

    if heaviest_meg is not None and mp.runaway_arrest == "none":
        g5_violations.append("Megalith heavy-lift lacks physical runaway-arrest hardware")

    gg_extra_strokes_per_meg: dict[str, int] = {}
    meg_ballast_reset_workers = 0
    peak_meg_crew_workers = 0
    for meg, steady_pull_n, m_grade in meg_hfs:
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
                f"Megalith '{meg.id}': loose rolling_wood rollers are statically unstable on grade {m_grade:.2f} (> 0.10)"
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
                        f"Megalith '{meg.id}' Grand Gallery counterweight ({m_cw_kg / 1e3:.0f} t -> "
                        f"{trolley_len_m:.1f} m trolley) exceeds 65% of gallery length ({max_trolley_m:.1f} m)"
                    )
                stroke_m = max(8.0, site.grand_gallery_length_m - trolley_len_m - 4.0)
                dz_m = max(0.0, meg.elevation_z_m - mp.handover_elevation_m)
                lift_len = dz_m / max(math.sin(math.atan(max(m_grade, 0.05))), 0.10)
                gg_extra_strokes_per_meg[meg.id] = max(1, math.ceil(lift_len / stroke_m))
                meg_ballast_reset_workers = max(meg_ballast_reset_workers, max(20, int(m_cw_kg / 1500.0)))
            continue
        if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and meg_na_params is not None:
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
                        f"Megalith '{meg.id}': short-stroke lever-inching unstable on grade {m_grade:.3f} "
                        f"(exceeds 0.04 level/gentle-apron slip-back limit)"
                    )
                if mp.corridor_width_m < meg.width_m + 8.0:
                    g5_violations.append(
                        f"Megalith '{meg.id}': lever-inching corridor {mp.corridor_width_m:.1f} m < "
                        f"{meg.width_m + 8.0:.1f} m needed for 4 m pry-beam swing clearance on both flanks"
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
                        f"Megalith '{meg.id}' lever-inching requires {req_lever_men} crew "
                        f"(MA_eff={eff_lma:.1f}x), exceeding perimeter slot capacity ({max_lever_crew} across "
                        f"{n_levers} levers)"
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
                            f"Megalith '{meg.id}' novel counterweight ({m_cw_kg / 1e3:.0f} t -> "
                            f"{trolley_len_m:.1f} m trolley) exceeds 65% of ballast track ({max_trolley_m:.1f} m)"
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
            req_capstan_men = max(8, math.ceil(steady_pull_n / (f_hum_sus * eff_ma)))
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
                    f"Megalith '{meg.id}' capstan/gantry requires {req_capstan_men} operators "
                    f"(MA={eff_ma:.1f}x), exceeding workyard/workforce capacity ({max_capstan_men})"
                )
            continue

        if mp.haul_unit == "elephant_team":
            req_el = max(1, math.ceil(steady_pull_n / f_el))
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
                    f"Megalith '{meg.id}': oxen teams cannot climb Hatnub flanking staircases"
                )
            ox_foot_m = (
                max(0.40, 1.0 - 4.0 * (m_grade - 0.12))
                if mp.lubricant == "wetted_tafla_sleepers" and m_grade > 0.12
                else 1.0
            )
            req_ox = max(1, math.ceil(steady_pull_n / (f_ox * ox_foot_m)))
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
                    f"Megalith '{meg.id}' oxen lift requires {req_ox} linked oxen on grade {m_grade:.2f}, "
                    f"exceeding {max_yoke_ox}-ox multi-yoke harness coordination limit"
                )
        else:
            if (
                mp.final_lift_mechanism == EdgeType.HATNUB_RAMP
                and m_grade > ec.hatnub_max_grade.central
                and not has_hardened_tech
            ):
                g5_violations.append(
                    f"Megalith '{meg.id}': Hatnub stepped ramp grade {m_grade:.2f} exceeds engine cap "
                    f"{ec.hatnub_max_grade.central:.2f} (hatnub_max_grade, unsourced)"
                )
            f_per_hauler = (
                primitives.human_peak_pull_n.pick(corner) if mp.burst_heave_and_chock else f_hum_sus
            )
            # Wet-tafla barefoot traction degrades on unstepped straight ramps > 12% without burst-chock!
            if (
                mp.final_lift_mechanism == EdgeType.STRAIGHT_RAMP
                and mp.lubricant == "wetted_tafla_sleepers"
                and m_grade > 0.12
                and not mp.burst_heave_and_chock
            ):
                f_per_hauler *= max(0.45, 1.0 - 3.5 * (m_grade - 0.12))
            req_meg_haulers = max(1, math.ceil(steady_pull_n / f_per_hauler))
            peak_meg_crew_workers = max(peak_meg_crew_workers, req_meg_haulers)
            # Parallel hauler files cannot exceed rope_count or extreme lateral rope splay (>9 m/side)!
            n_files = min(
                int(mp.corridor_width_m / ec.hauler_file_pitch_m.central),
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
                    f"Megalith '{meg.id}' lift requires {req_meg_haulers} haulers on grade {m_grade:.3f}, "
                    f"exceeding {mp.corridor_width_m:.1f} m / {mp.rope_count}-rope corridor capacity ({max_meg_haulers})"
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
    q_dist_m = local_q.distance_m if local_q else 450.0
    q_depth_m = max(0.0, local_q.elevation_below_base_m) if local_q else 15.0
    q_mu = primitives.sledge_mu_k_tafla_sleepers.pick(corner)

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
        rope_work_km_blocks += (n_blocks * path_len * phase.rope_count * d_mass_scale) / 1000.0

        # Physical mechanical work: slope lift + horizontal deck drag + quarry overland drag
        slope_work_j = course_mass_kg * g * (z_mid + mu_k * path_len * math.cos(theta))
        n_faces = len(phase.active_faces)
        avg_deck_drag_m = c.side_length_m * (0.48 if n_faces == 1 else 0.28)
        deck_drag_work_j = course_mass_kg * g * (0.28 * avg_deck_drag_m)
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
                if na.drive_mode in ("capstan_winch", "gantry_crane") and na.ballast_mode == "none":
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
        # Continuous 4-face SPIRAL_RAMP has parallel_tracks_per_face helices (not 4 phantom stacked helices!)
        eff_face_tracks = (
            phase.parallel_tracks_per_face
            if phase.edge_type == EdgeType.SPIRAL_RAMP
            else n_faces * phase.parallel_tracks_per_face
        )
        lanes = phase.lanes_up * eff_face_tracks
        bidir_factor = 0.42 if phase.lanes_down == 0 else 1.0

        p_hum_w = primitives.human_sustained_power_w.pick(corner) * labor_prof.power_multiplier
        is_kinematic_ramp = phase.edge_type in (
            EdgeType.STRAIGHT_RAMP,
            EdgeType.HATNUB_RAMP,
            EdgeType.SPIRAL_RAMP,
            EdgeType.INTEGRATED_EDGE_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.INTERNAL_RAMP,
        )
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
            # v4.0 commit C: Derive ramp headway from first-principles hauling speed, rope-train
            # spacing, and corner-turning dwell (replaces 5 hardcoded 180/210/280/360/420 s literals!).
            # Worker power conservation: P_w = v_haul * (F_pull_per_worker + m_human * g * sin(theta))
            f_drag_c = c.typical_block_mass_kg * g * (math.sin(theta) + mu_k * math.cos(theta))
            n_crew_c = max(4, math.ceil(f_drag_c / max(f_hum_sus, 50.0)))
            f_per_worker = f_drag_c / n_crew_c
            v_haul_ms = min(
                ec.max_haul_speed_m_s.central,
                p_hum_w / max(f_per_worker + ec.hauler_body_mass_kg.central * g * math.sin(theta), 60.0),
            )
            if has_hardened_tech:
                v_haul_ms = max(v_haul_ms, 0.65)
            files_c = max(1, int(phase.lane_width_m / ec.hauler_file_pitch_m.central))
            train_len_c = math.ceil(n_crew_c / files_c) * ec.hauler_rank_pitch_m.central
            spacing_m = ec.sledge_length_m.central + train_len_c + ec.ramp_safety_buffer_m.central
            t_turn_s = 0.0
            if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
                t_turn_s = ec.ramp_turn_90_dwell_s.central
            elif phase.edge_type == EdgeType.ZIGZAG_RAMP:
                t_turn_s = ec.ramp_turn_180_dwell_s.central
            elif phase.edge_type == EdgeType.INTERNAL_RAMP:
                t_turn_s = ec.ramp_turn_90_dwell_s.central + ec.internal_tunnel_dwell_s.central
            headway_s = spacing_m / max(v_haul_ms, 0.08) + t_turn_s
        elif phase.edge_type == EdgeType.COUNTERWEIGHT:
            headway_s = max(420.0, 90.0 + (2.0 * path_len) / 0.40)
        elif phase.edge_type == EdgeType.FLANK_TRACK:
            # v3.2: Enforce kinematic round-trip hoist floor (fixes 1.73 m/s Stealth Wildcard artifact!)
            v_flank_ms = (
                1.5
                if has_hardened_tech
                else min(0.45, 0.18 / max(math.sin(theta), 0.15)) * labor_prof.power_multiplier
            )
            headway_s = max(240.0, 90.0 + (2.0 * path_len) / max(v_flank_ms, 0.08))
        elif phase.edge_type == EdgeType.WATER_LOCK:
            headway_s = 900.0
        elif phase.edge_type == EdgeType.LEVER_TIER:
            perim_slots = max(1, int((len(phase.active_faces) * c.side_length_m) / 16.0))
            avail_stack_tmp = max(
                20,
                int(plan.disputed_assumptions.peak_workforce * ec.stack_workforce_frac.central) // shifts_day,
            )
            max_staffed_lanes = max(1, avail_stack_tmp // max(1, c.course * 14))
            lanes = min(perim_slots, max_staffed_lanes)
            headway_s = 1800.0
        else:  # ROLLING_CRADLE
            # v3.2: Enforce kinematic round-trip hoist floor on ROLLING_CRADLE!
            v_cradle_ms = (
                1.5
                if has_hardened_tech
                else min(0.45, 0.18 / max(math.sin(theta), 0.15)) * labor_prof.power_multiplier
            )
            headway_s = max(260.0, 90.0 + (2.0 * path_len) / max(v_cradle_ms, 0.08))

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
        max_deck_crews = max(
            1, min(int(c.area_m2 / 45.0), int(plan.disputed_assumptions.peak_workforce * 0.08))
        )
        deck_cap_blocks_day = max_deck_crews * (net_daily_s / 1500.0)

        eff_avail = min(1.0, phase.availability * labor_prof.availability_multiplier)
        if phase.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech:
            eff_avail = min(eff_avail, 0.78)
        rework_div = 1.0 + labor_prof.breakage_rework_rate
        lane_blocks_day = (lanes * bidir_factor * eff_avail * (net_daily_s / headway_s)) / rework_div

        # Workforce energy/hauling cap (properly distinguishes single-shift vs 2-shift headcount!)
        avail_stack_workers_total = int(
            plan.disputed_assumptions.peak_workforce * ec.stack_workforce_frac.central
        )
        avail_per_shift = max(20, avail_stack_workers_total // shifts_day)
        animal_w = (
            plan.disputed_assumptions.draft_animals.oxen * 450.0
            + plan.disputed_assumptions.draft_animals.elephants * 1800.0
        )
        # Mechanical power delivered across all shifts (each worker works 1 shift = single_shift_net_s!)
        daily_mech_cap_j = (avail_per_shift * p_hum_w + animal_w) * net_daily_s
        work_per_block_j = course_work_j / n_blocks
        power_blocks_day = daily_mech_cap_j / max(work_per_block_j, 1.0)

        eff_blocks_day = max(0.5, min(lane_blocks_day, deck_cap_blocks_day, power_blocks_day))
        c_days = n_blocks / eff_blocks_day
        total_bulk_days += c_days

        # True total stacking headcount across ALL shifts (incl. 1.7x return-walk/rigging + active deck setters;
        # credit animal_w on oxen/elephant phases and bill simultaneous step-relay staffing on LEVER_TIER!)
        active_deck_setters = (
            min(max_deck_crews, max(1, math.ceil(eff_blocks_day * 1500.0 / max(net_daily_s, 1.0)))) * 6
        )
        animal_credit_j = animal_w * net_daily_s if phase.haul_unit in ("oxen_team", "elephant_team") else 0.0
        hum_work_j = max(0.0, eff_blocks_day * work_per_block_j - animal_credit_j)
        lever_relay_staff = int(lanes * c.course * 14 * 0.45) if phase.edge_type == EdgeType.LEVER_TIER else 0
        per_shift_workers = max(
            20,
            max(
                int((hum_work_j / max(p_hum_w * net_daily_s, 1.0)) * 1.70),
                lever_relay_staff,
            )
            + active_deck_setters,
        )
        total_course_workers = min(avail_stack_workers_total, per_shift_workers * shifts_day)
        peak_stack_workers = max(peak_stack_workers, total_course_workers)

        # Little's Law stair-climbing ballast-reset crew for human_reset_paid counterweights
        # (v2.9 Dissent fix: skip when drive_mode is direct capstan_winch/gantry_crane with ballast_mode=none!)
        needs_ballast_reset = False
        if phase.edge_type == EdgeType.COUNTERWEIGHT:
            needs_ballast_reset = True
        elif phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            na_b = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params
            if na_b.energy_reset_mode == "human_reset_paid" and not (
                na_b.drive_mode in ("capstan_winch", "gantry_crane") and na_b.ballast_mode == "none"
            ):
                needs_ballast_reset = True
        if needs_ballast_reset and not has_hardened_tech:
            # Each climber outputs p_hum_w on vertical ascent; 1.8x round-trip/loading cycle overhead
            ballast_per_shift = int(
                ((eff_blocks_day * (slope_work_j / n_blocks)) / max(p_hum_w * net_daily_s, 1.0)) * 1.80
            )
            peak_ballast_reset_workers = max(peak_ballast_reset_workers, ballast_per_shift * shifts_day)

        util = eff_blocks_day / max(min(lane_blocks_day, deck_cap_blocks_day), 1.0)
        if util > worst_course_util:
            worst_course_util = util
            g6_worst_z = z_mid
            g6_worst_course = c.course

    # Megalith campaign duration: heavy monoliths (>=25 t) move serially; smaller granite casing
    # blocks (<25 t, e.g. Menkaure's ~3,500 7 t blocks) place concurrently along the perimeter!
    granite_days = 0.0
    for meg in site.megaliths:
        m_kg = _megalith_mass(meg, corner)
        if m_kg < 25_000.0:
            granite_days += meg.count * 0.08 * (1.2 if mp.has_90deg_turns else 1.0)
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
            mass_scale = max(0.35, (m_kg / 60_000.0) ** 0.70)
            granite_days += meg.count * base_d * mass_scale

    # Parasitic temp-works build+teardown: dressed Rankine masonry lays at ~600 m3/d vs ~1,200 m3/d loose fill
    loose_fill_v = max(0.0, total_temp_vol - ramp_masonry_vol)
    earthwork_rate_loose = ec.earthwork_loose_m3_per_day.central * labor_prof.power_multiplier
    earthwork_rate_masonry = ec.earthwork_masonry_m3_per_day.central * labor_prof.power_multiplier
    temp_work_days = ramp_masonry_vol / max(earthwork_rate_masonry, 150.0) + (
        loose_fill_v + disposed_vol
    ) / max(earthwork_rate_loose, 200.0)

    # Architectural phase transitions (unbundled — NEVER discounted by 0.65!)
    transition_years = 0.0
    for prev_p, next_p in zip(plan.lifting_phases, plan.lifting_phases[1:], strict=False):
        if prev_p.edge_type != next_p.edge_type or prev_p.novel_assumption_ref != next_p.novel_assumption_ref:
            is_novel_rig = (next_p.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech) or (
                prev_p.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech
            )
            transition_years += 0.60 if is_novel_rig else 0.35
        elif prev_p.active_faces != next_p.active_faces:
            transition_years += 0.25
        elif prev_p.lanes_up != next_p.lanes_up:
            transition_years += 0.20

    # Cross-site optical outer-casing dressing tail (scaled by actual site casing volume vs Khufu!)
    total_casing_v = sum(c.casing_volume_m3 for c in site.courses)
    casing_scale = total_casing_v / 84_876.0 if total_casing_v > 0.0 else 0.0
    casing_dress_days = (320.0 * casing_scale / max(labor_prof.power_multiplier, 0.5)) * (
        1.0 + labor_prof.breakage_rework_rate
    )

    bulk_years = total_bulk_days / work_days_yr
    granite_years = granite_days / work_days_yr
    temp_fin_years = (temp_work_days + casing_dress_days) / work_days_yr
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
        ramp_masonry_volume_m3=ramp_masonry_vol,
        ramp_surface_area_m2=ramp_surface_area_m2,
        rope_work_km_blocks=rope_work_km_blocks,
        embodied_mechanical_energy_tj=total_mech_energy_j / 1e12,
        bulk_stacking_years=bulk_years,
        granite_campaign_years=granite_years,
        temp_works_and_finishing_years=temp_fin_years,
        transition_years=transition_years,
        total_years=total_years,
        peak_deck_workers=peak_deck_workers,
        peak_total_stacking_workers=max(
            peak_stack_workers + int(0.60 * peak_ballast_reset_workers) + meg_ballast_reset_workers,
            peak_meg_crew_workers,
        ),
        peak_ballast_reset_workers=peak_ballast_reset_workers + meg_ballast_reset_workers,
        bottleneck_summary=bottlenecks,
    )
