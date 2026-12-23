"""Shared inputs and helper mechanics for the six Engine 1 gates."""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.closed_form import (
    compute_gravity_wall_equilibrium,
    compute_straight_ramp_volume,
)
from pyramids.bounds.ground_ramp import (
    ABUTTING_RAMPS,
    STONE_WALL_TYPES,
    UNRETAINED_SLOPE_SHARE,
    abutting_stone_section,
    ramp_peak_height_m,
)
from pyramids.bounds.leaning_ramp import leaning_ramp
from pyramids.bounds.rubble_ramp import RUBBLE_RAMP, rubble_side_volume_cot
from pyramids.core.schemas import (
    ConstructionPlan,
    CornerLiteral,
    EdgeType,
    EngineConstantSet,
    LiftingPhase,
    MegalithElement,
    MegalithPlan,
    PrimitiveSet,
    SiteDossier,
)
from pyramids.engine2.ramp_kinematics import _ramp_channels

Corner = CornerLiteral


@dataclass(frozen=True)
class GateContext:
    """Inputs resolved once per evaluation (one primitive corner) and read by every gate."""

    site: SiteDossier
    primitives: PrimitiveSet
    plan: ConstructionPlan
    corner: Corner
    bedrock_corner: Corner
    ec: EngineConstantSet
    g: float
    rho_core: float
    rho_casing: float
    rho_fill: float
    f_bed: float
    f_void: float
    phi_rad: float
    mu_joint: float
    has_hardened_tech: bool
    mp: MegalithPlan
    heaviest_meg: MegalithElement | None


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


SOLID_RAMP_LATERAL_G = 0.10  # sideways load used for its overturning check


def solid_ramp_stability(
    z_top_m: float, road_width_m: float, rho: float, g: float, batter: float
) -> tuple[float, float]:
    """(overturning FoS under a sideways load, toe pressure in MPa) of a solid stone ramp."""
    h = max(z_top_m, 0.5)
    base = road_width_m + 2.0 * batter * h
    weight = rho * g * h * (road_width_m + batter * h)
    eccentricity = SOLID_RAMP_LATERAL_G * 0.5 * h
    fos = 0.5 * base / eccentricity
    x_res = max(0.05, 0.5 * base - eccentricity)
    toe = (
        weight / base * (1.0 + 6.0 * eccentricity / base)
        if eccentricity <= base / 6.0
        else 2.0 * weight / (3.0 * x_res)
    )
    return fos, toe / 1e6


def channel_notch_m3(path_m: float, channel_width_m: float, face_tan: float, n_channels: int) -> float:
    """Stone left out for open channels: a triangle of width w and height w * tan(face) along the path."""
    return path_m * 0.5 * channel_width_m**2 * face_tan * n_channels


def corner_pad_extra_m3(phase: LiftingPhase, path_m: float, side_m: float, face_tan: float) -> float:
    """Stone added (or left out, for a channel) where a corner pad is wider than the ramp itself."""
    width = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
    pad = phase.corner_turn_pad_m
    if pad <= width:
        return 0.0
    turns = path_m / max(side_m, 1.0)
    return turns * pad * 0.5 * (pad**2 - width**2) * face_tan * _ramp_channels(phase)


def ground_fed_channel_rise_m(plan: ConstructionPlan, site: SiteDossier) -> float:
    """Height an open channel must climb from the ground to replace a ramp that is taken down, else 0.

    Reusing a lower ramp's stone higher up means the ramp is gone while the upper courses are built, so an
    edge channel above it must have its own route from the ground.
    """
    ramps = [p for p in plan.lifting_phases if p.edge_type in ABUTTING_RAMPS]
    reused = [p for p in ramps if p.recycle_into_upper_core_fraction > 0.0]
    has_channel = any(p.edge_type == EdgeType.INTEGRATED_EDGE_RAMP for p in plan.lifting_phases)
    if not reused or not has_channel:
        return 0.0
    return max(site.courses[p.course_end - 1].z_top_m for p in ramps)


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
        peak = ramp_peak_height_m(z_top, phase.grade_tan_theta, math.tan(math.radians(site.slope_deg)))
        gw = compute_gravity_wall_equilibrium(
            peak, phase.retaining_wall_type, rho_fill, rho_wall, phi_rad, mu_joint, g
        )
        for face in phase.active_faces:
            rv = compute_straight_ramp_volume(
                site, primitives, z_top, phase.grade_tan_theta, total_width, face, corner
            )
            max_run = max(max_run, rv.run_length_m)
            fits_all = fits_all and rv.fits_face_run_limit
            area_sum += total_width * rv.run_length_m
            if phase.retaining_wall_type == "none_unretained":
                # Sides flattened to the slope G2, G3 and the quarry check use
                flatter = math.tan(phi_rad) / math.tan(UNRETAINED_SLOPE_SHARE * phi_rad)
                vol_face = rv.retained_volume_m3 + flatter * (rv.unretained_volume_m3 - rv.retained_volume_m3)
                vol_sum += vol_face
            elif phase.retaining_wall_type == RUBBLE_RAMP:
                sides = rv.unretained_volume_m3 - rv.retained_volume_m3  # at the angle of repose
                vol_sum += rv.retained_volume_m3 + sides * math.tan(phi_rad) * rubble_side_volume_cot(
                    peak, primitives, corner
                )
            elif phase.retaining_wall_type in STONE_WALL_TYPES:
                sec = abutting_stone_section(
                    z_top,
                    phase.grade_tan_theta,
                    total_width,
                    phase.retaining_wall_type,
                    site,
                    primitives,
                    corner,
                )
                vol_sum += sec.fill_m3 + sec.masonry_m3
                masonry_sum += sec.masonry_m3
            else:
                # Cellular mudbrick/tafla walls coupled to Rankine base width gw.actual_wall_base_m (v3.2!)
                mb_wall_vol = 2.0 * (1.0 / 3.0) * 0.625 * gw.actual_wall_base_m * peak * rv.run_length_m
                vol_sum += rv.retained_volume_m3 + mb_wall_vol
        return vol_sum, masonry_sum, area_sum, max_run, fits_all

    if phase.stands_on_ground:
        fed_mid_face = (lower_ramp_z_by_face or {}).get(phase.active_faces[0], 0.0) > 0.0 and z_bot > 0.0
        body = leaning_ramp(phase, site, primitives, corner, fed_mid_face)
        road_area = total_width * (z_top - z_bot) / phase.grade_tan_theta
        return body.volume_m3, 0.0, road_area, 0.0, True

    if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.ZIGZAG_RAMP):
        # Both cling to the face: a narrow wedge, whatever the height above ground
        avg_perim = 4.0 * 0.5 * (c_start.side_length_m + c_end.side_length_m)
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        tan_pyr = math.tan(math.radians(min(site.slope_deg, 80.0)))
        n_helices = _ramp_channels(phase)
        single_w = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
        cross_sec = 0.5 * (single_w**2) * min(tan_pyr, 1.3)
        # Charge the same retaining wall that G3 checks (section factor 0.625 as for straight ramps)
        masonry_sec = 0.0
        if phase.retaining_wall_type != "none_unretained":
            h_wall = _clinging_wall_height_m(z_top, single_w, tan_pyr)
            gw = compute_gravity_wall_equilibrium(
                h_wall, phase.retaining_wall_type, rho_fill, rho_wall, phi_rad, mu_joint, g
            )
            # The wall is part of the wedge, so it cannot hold more than the wedge itself
            wall_sec = min(cross_sec, 0.625 * gw.actual_wall_base_m * h_wall)
            if phase.retaining_wall_type in STONE_WALL_TYPES:
                masonry_sec = wall_sec
        # Volume, masonry & wetted surface scale with n_helices (1 continuous 4-face wrap = 1 helix!)
        pads = corner_pad_extra_m3(phase, path_len, avg_perim / 4.0, min(tan_pyr, 1.3))
        vol = path_len * cross_sec * n_helices + pads
        masonry_v = path_len * masonry_sec * n_helices + pads * masonry_sec / cross_sec
        return vol, masonry_v, path_len * single_w * n_helices, min(path_len, avg_perim), True

    if phase.edge_type in (EdgeType.INTERNAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
        path_len = (z_top - z_bot) / phase.grade_tan_theta
        single_w = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
        n_channels = _ramp_channels(phase)
        vol = path_len * single_w * 2.5 * 0.15 * n_channels
        return vol, 0.0, path_len * single_w * n_channels, 0.0, True

    if phase.edge_type == EdgeType.WATER_LOCK:
        # A row of 5 x 5 m shafts with 3 m walls; neighbours share a wall (v4.20)
        shafts = max(1, phase.lanes_up + phase.lanes_down) * phase.parallel_tracks_per_face
        wall_vol = (z_top - z_bot) * 5.0 * 3.0 * (3 * shafts + 1) * n_faces
        return wall_vol + 25.0 * 2.0 * shafts * n_faces, wall_vol * 0.5, 0.0, 0.0, True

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


def _clinging_wall_height_m(z_top_m: float, ramp_width_m: float, face_tan: float) -> float:
    """Outer wall height of a ramp that wraps around the pyramid: from its road down to the face."""
    return min(z_top_m, ramp_width_m * face_tan)


def _phase_for_course(plan: ConstructionPlan, course_num: int) -> LiftingPhase:
    for p in plan.lifting_phases:
        if p.course_start <= course_num <= p.course_end:
            return p
    raise KeyError(f"No lifting phase covers course {course_num}")


LEVER_CREW_PER_STEP = 14  # unsourced; timed trials used 6 to 10 (docs/findings.md, v4.9)
LEVER_LANE_SPACING_M = 16.0  # face length per lane, unsourced


def lever_run_start(plan: ConstructionPlan, phase: LiftingPhase) -> int:
    """First course of the unbroken run of lever phases that this phase belongs to."""
    start = phase.course_start
    for p in reversed(plan.lifting_phases):
        if p.edge_type == EdgeType.LEVER_TIER and p.course_end == start - 1:
            start = p.course_start
    return start


WINDING_RAMPS = (EdgeType.SPIRAL_RAMP, EdgeType.INTERNAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP)


def roads_reaching(plan: ConstructionPlan, first_course: int) -> tuple[int, set[str]]:
    """Where blocks arrive for a method that starts at this course: how many sides, and which can be among them.

    A ramp delivers where it ends (v4.22). A winding road ends on one side, which the builders can choose. From
    the ground every side can be reached.
    """
    every = {"north", "east", "south", "west"}
    below = [p for p in plan.lifting_phases if p.course_end < first_course]
    if not below:
        return 4, every
    last = below[-1]
    own: set[str] = set(last.active_faces)
    # Ramps on the ground, and tracks up the face: those are charged from the ground up on each side
    if last.edge_type not in WINDING_RAMPS and last.edge_type not in (
        EdgeType.LEVER_TIER,
        EdgeType.ZIGZAG_RAMP,
    ):
        return len(own), own
    # It cannot pass on more than it gets itself (v4.23)
    supplied, sides = roads_reaching(plan, last.course_start)
    if last.edge_type in WINDING_RAMPS:
        return min(supplied, _ramp_channels(last)), every
    if last.edge_type == EdgeType.LEVER_TIER:
        return min(supplied, len(own & sides)), own & sides
    return min(supplied, len(own)), own


def roads_without_supply(plan: ConstructionPlan, phase: LiftingPhase) -> int:
    """Separate roads of a face ramp or tunnel that start on a side where no blocks arrive."""
    count, sides = roads_reaching(plan, phase.course_start)
    if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTERNAL_RAMP):
        starts, usable = min(4, _ramp_channels(phase)), count  # may start on any side
    else:
        starts = min(4, _ramp_channels(phase))
        usable = min(count, len(set(phase.active_faces) & sides))
    return max(0, starts - usable)


def lever_faces(plan: ConstructionPlan, phase: LiftingPhase) -> int:
    """Sides on which these levers get blocks; at least one."""
    count, sides = roads_reaching(plan, lever_run_start(plan, phase))
    return max(1, min(count, len(set(phase.active_faces) & sides)))


def lever_stations(
    phase: LiftingPhase,
    course: int,
    side_length_m: float,
    crew_pool: int,
    run_start: int | None = None,
    n_faces: int | None = None,
) -> tuple[int, int, float]:
    """Lanes of levers at a course, the people a full lane needs, and the pace of a lane (1 = full crews).

    Blocks pass from step to step, so every step from the start of the levers up to the course needs a crew
    at the same time. Below ``run_start`` (default: this phase) another method delivers the blocks. If there are too few people for even
    one lane, the crews move between steps and that lane runs slower in proportion.
    """
    first = phase.course_start if run_start is None else run_start
    people_per_lane = (course - first + 1) * LEVER_CREW_PER_STEP
    faces = len(phase.active_faces) if n_faces is None else n_faces
    room = max(1, int(faces * side_length_m / LEVER_LANE_SPACING_M))
    lanes = min(room, max(1, crew_pool // people_per_lane))
    return lanes, people_per_lane, min(1.0, crew_pool / people_per_lane)


def _megalith_mass(meg: MegalithElement, corner: Corner) -> float:
    if corner in ("low", "optimistic"):
        return meg.unit_mass_low_kg
    if corner in ("high", "pessimistic"):
        return meg.unit_mass_high_kg
    return meg.unit_mass_central_kg


def build_gate_context(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    corner: Corner,
    bedrock_corner: Corner,
) -> GateContext:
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
    return GateContext(
        site=site,
        primitives=primitives,
        plan=plan,
        corner=corner,
        bedrock_corner=bedrock_corner,
        ec=ec,
        g=g,
        rho_core=rho_core,
        rho_casing=rho_casing,
        rho_fill=rho_fill,
        f_bed=f_bed,
        f_void=f_void,
        phi_rad=phi_rad,
        mu_joint=mu_joint,
        has_hardened_tech=has_hardened_tech,
        mp=mp,
        heaviest_meg=heaviest_meg,
    )
