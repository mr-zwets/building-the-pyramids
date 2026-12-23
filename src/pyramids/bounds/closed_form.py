"""Closed-form physical and geometric bounds (Layer 1 / Phase 0).

Pure analytical functions with zero historical narrative: answers what cannot
possibly work before running the full course-by-course simulator.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Literal

from pyramids.core.invariants import check_volume_identity
from pyramids.core.schemas import CornerLiteral, PrimitiveSet, SiteDossier

Corner = CornerLiteral


@dataclass(frozen=True)
class GravityFloorResult:
    v_gross_m3: float
    v_bedrock_m3: float
    v_voids_m3: float
    v_masonry_m3: float
    lifted_masonry_mass_mt: float
    e_monument_above_base_tj: float
    e_quarry_to_base_tj: float
    e_harbor_to_plateau_tj: float
    e_total_stone_gravity_tj: float


@dataclass(frozen=True)
class RampVolumeBound:
    target_height_m: float
    grade_tan_theta: float
    run_length_m: float
    unretained_volume_m3: float
    retained_volume_m3: float
    ratio_unretained_to_pyramid: float
    ratio_retained_to_pyramid: float
    fits_face_run_limit: bool


@dataclass(frozen=True)
class HaulForceBound:
    mass_kg: float
    grade_tan_theta: float
    mu_k: float
    mu_s: float
    dynamic_surge: float
    steady_pull_n: float
    breakaway_pull_n: float
    design_pull_n: float
    human_haulers_steady: int
    human_haulers_breakaway: int


@dataclass(frozen=True)
class HydrostaticBound:
    head_m: float
    pressure_mpa: float
    outward_force_per_m_width_mn: float
    unreinforced_masonry_sliding_fos: float
    water_lift_energy_mj_per_1000m3: float


def compute_gravity_floor(
    site: SiteDossier,
    primitives: PrimitiveSet,
    bedrock_corner: Corner = "central",
    primitive_corner: Corner = "central",
) -> GravityFloorResult:
    """Compute datum-split gravitational potential energy floor (TJ)."""
    g = primitives.gravity_m_s2.pick(primitive_corner)
    rho_core = site.core_density_kg_m3.pick(primitive_corner)
    rho_casing = site.casing_density_kg_m3.pick(primitive_corner)

    f_bed = site.bedrock_volume_fraction.pick(bedrock_corner)
    f_void = site.internal_void_and_porosity_fraction.pick(bedrock_corner)
    v_gross = site.gross_volume_m3
    v_bedrock = v_gross * f_bed
    v_voids = v_gross * f_void
    v_masonry = v_gross - v_bedrock - v_voids
    check_volume_identity(v_gross, v_bedrock, v_masonry, v_voids)

    # Bedrock knoll occupies lower courses up to bedrock_knoll_max_z_m; allocate bedrock reduction
    # proportionally across courses within that band so upper courses keep full stone mass.
    knoll_z = site.bedrock_knoll_max_z_m
    low_band_vol = sum(c.core_volume_m3 for c in site.courses if c.z_top_m <= knoll_z)
    bedrock_frac_in_low = min(0.85, v_bedrock / max(low_band_vol, 1.0))

    total_core_mass_kg = 0.0
    total_casing_mass_kg = 0.0
    e_monument_j = 0.0

    for c in site.courses:
        z_mid = 0.5 * (c.z_bottom_m + c.z_top_m)
        core_v = c.core_volume_m3 * (1.0 - f_void)
        if c.z_top_m <= knoll_z:
            core_v *= 1.0 - bedrock_frac_in_low
        casing_v = c.casing_volume_m3

        m_core = core_v * rho_core
        m_casing = casing_v * rho_casing
        total_core_mass_kg += m_core
        total_casing_mass_kg += m_casing
        e_monument_j += (m_core + m_casing) * g * z_mid

    # Add granite monoliths explicitly
    total_granite_mass_kg = 0.0
    for meg in site.megaliths:
        if "granite" in meg.lithology.lower():
            m_tot = meg.count * (
                meg.unit_mass_low_kg
                if primitive_corner in ("low", "optimistic")
                else meg.unit_mass_high_kg
                if primitive_corner in ("high", "pessimistic")
                else meg.unit_mass_central_kg
            )
            total_granite_mass_kg += m_tot
            e_monument_j += m_tot * g * meg.elevation_z_m

    # Quarry-to-base lift (local Mokattam core sits in depressed quarry)
    local_q = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    quarry_depth_m = local_q.elevation_below_base_m if local_q else 15.0
    e_quarry_j = total_core_mass_kg * g * max(0.0, quarry_depth_m)

    # Harbor-to-plateau escarpment lift for Tura casing + Aswan granite
    escarpment_m = max(0.0, site.plateau.base_elevation_asl_m - site.plateau.nile_floodplain_asl_m)
    e_harbor_j = (total_casing_mass_kg + total_granite_mass_kg) * g * escarpment_m

    total_mass_kg = total_core_mass_kg + total_casing_mass_kg + total_granite_mass_kg
    return GravityFloorResult(
        v_gross_m3=v_gross,
        v_bedrock_m3=v_bedrock,
        v_voids_m3=v_voids,
        v_masonry_m3=v_masonry,
        lifted_masonry_mass_mt=total_mass_kg / 1e9,
        e_monument_above_base_tj=e_monument_j / 1e12,
        e_quarry_to_base_tj=e_quarry_j / 1e12,
        e_harbor_to_plateau_tj=e_harbor_j / 1e12,
        e_total_stone_gravity_tj=(e_monument_j + e_quarry_j + e_harbor_j) / 1e12,
    )


def compute_straight_ramp_volume(
    site: SiteDossier,
    primitives: PrimitiveSet,
    target_height_m: float,
    grade_tan_theta: float,
    top_width_m: float,
    face: Literal["north", "east", "south", "west"] = "south",
    primitive_corner: Corner = "central",
) -> RampVolumeBound:
    """Analytical volume of a straight ramp rising from z=0 to target_height_m.

    Unretained ramp has trapezoidal cross-section A(h) = w*h + h^2 / tan(phi).
    Integrating h from 0 to H along x = h / s gives:
      V_unretained = (1/s) * (0.5 * w * H^2 + (1 / (3 * tan(phi))) * H^3)
    Vertical retained ramp omits the side-slope prisms:
      V_retained = 0.5 * w * H^2 / s
    Both leave out the part of the ramp's outline that lies inside the pyramid.
    """
    phi_rad = math.radians(primitives.ramp_angle_of_repose_deg.pick(primitive_corner))
    tan_phi = math.tan(phi_rad)
    s = grade_tan_theta
    h = target_height_m

    run_length = h / s
    # Subtract the pyramid-face abutment wedge (pyramid slope ~51.84 deg)
    tan_pyr = math.tan(math.radians(site.slope_deg))
    retained_raw = 0.5 * top_width_m * h * h / s
    wedge_cut = 0.5 * top_width_m * h * h / tan_pyr
    v_retained = max(0.0, retained_raw - wedge_cut)

    # The body is highest at the pyramid's base edge, h * (1 - s / tan_pyr), and thins out up the face.
    # Height squared integrated along the ramp gives h^3 * (1 - s / tan_pyr)^2 / (3 s) for both sides together.
    v_unretained = v_retained + (h**3) * max(0.0, 1.0 - s / tan_pyr) ** 2 / (3.0 * s * tan_phi)

    max_run = site.plateau.max_ramp_run_by_face_m[face]
    return RampVolumeBound(
        target_height_m=h,
        grade_tan_theta=s,
        run_length_m=run_length,
        unretained_volume_m3=v_unretained,
        retained_volume_m3=v_retained,
        ratio_unretained_to_pyramid=v_unretained / site.gross_volume_m3,
        ratio_retained_to_pyramid=v_retained / site.gross_volume_m3,
        fits_face_run_limit=run_length <= max_run,
    )


def compute_haul_force_bound(
    mass_kg: float,
    grade_tan_theta: float,
    mu_k: float,
    primitives: PrimitiveSet,
    primitive_corner: Corner = "central",
    mu_s_override: float | None = None,
) -> HaulForceBound:
    """Static breakaway, steady kinetic, and dynamic design hauling force on slope."""
    g = primitives.gravity_m_s2.pick(primitive_corner)
    theta = math.atan(grade_tan_theta)
    mu_s = (
        max(mu_k, mu_s_override)
        if mu_s_override is not None
        else mu_k * primitives.static_breakaway_ratio.pick(primitive_corner)
    )
    k_dyn = primitives.dynamic_surge_factor.pick(primitive_corner)

    steady_raw = mass_kg * g * (math.sin(theta) + mu_k * math.cos(theta))
    breakaway_raw = mass_kg * g * (math.sin(theta) + mu_s * math.cos(theta))
    # On gentle downhill grades where |sin(theta)| < mu*cos(theta), hauling force stays positive;
    # if downhill gravity exceeds friction, abs() governs braking/runaway tension.
    steady_n = abs(steady_raw)
    breakaway_n = abs(breakaway_raw)
    design_n = k_dyn * max(steady_n, breakaway_n)

    f_hum_sus = primitives.human_sustained_pull_n.pick(primitive_corner)
    f_hum_peak = primitives.human_peak_pull_n.pick(primitive_corner)

    return HaulForceBound(
        mass_kg=mass_kg,
        grade_tan_theta=grade_tan_theta,
        mu_k=mu_k,
        mu_s=mu_s,
        dynamic_surge=k_dyn,
        steady_pull_n=steady_n,
        breakaway_pull_n=breakaway_n,
        design_pull_n=design_n,
        human_haulers_steady=max(1, math.ceil(steady_n / f_hum_sus)),
        human_haulers_breakaway=max(1, math.ceil(breakaway_n / f_hum_peak)),
    )


def min_corner_turn_pad_m(block_length_m: float, block_width_m: float, margin_m: float = 0.6) -> float:
    """Minimum square 90-degree turning pad side to pivot an L x W sledge/monolith."""
    # Diagonal swept envelope plus crew levering clearance on both sides
    diag = math.hypot(block_length_m, block_width_m)
    return diag + 2.0 * margin_m


def compute_hydrostatic_bound(
    head_m: float,
    wall_thickness_m: float,
    site: SiteDossier,
    primitives: PrimitiveSet,
    primitive_corner: Corner = "central",
) -> HydrostaticBound:
    """Hydrostatic pressure and unreinforced dry/gypsum masonry sliding stability."""
    g = primitives.gravity_m_s2.pick(primitive_corner)
    rho_w = primitives.water_density_kg_m3.pick(primitive_corner)
    rho_stone = site.core_density_kg_m3.pick(primitive_corner)
    mu_joint = primitives.masonry_joint_mu.pick(primitive_corner)

    p_pa = rho_w * g * head_m
    # Total triangular hydrostatic thrust per meter width of shaft wall: 0.5 * rho_w * g * h^2
    thrust_n_per_m = 0.5 * rho_w * g * (head_m**2)
    # Resisting weight of unreinforced limestone wall of height head_m and thickness wall_thickness_m
    wall_weight_n_per_m = rho_stone * g * head_m * wall_thickness_m
    sliding_resistance_n_per_m = mu_joint * wall_weight_n_per_m
    fos = sliding_resistance_n_per_m / max(thrust_n_per_m, 1.0)

    # Minimum gravity energy to lift 1000 m^3 of makeup water from Nile floodplain to base + head
    escarpment_m = max(0.0, site.plateau.base_elevation_asl_m - site.plateau.nile_floodplain_asl_m)
    e_lift_mj = (1000.0 * rho_w * g * (escarpment_m + head_m)) / 1e6

    return HydrostaticBound(
        head_m=head_m,
        pressure_mpa=p_pa / 1e6,
        outward_force_per_m_width_mn=thrust_n_per_m / 1e6,
        unreinforced_masonry_sliding_fos=fos,
        water_lift_energy_mj_per_1000m3=e_lift_mj,
    )


@dataclass(frozen=True)
class GravityWallResult:
    height_m: float
    lateral_thrust_mn_per_m: float
    overturning_moment_mnm_per_m: float
    required_wall_base_m: float
    actual_wall_base_m: float
    sliding_fos: float
    overturning_fos: float
    toe_bearing_mpa: float
    min_fos: float


def compute_gravity_wall_equilibrium(
    height_m: float,
    wall_type: str,
    fill_density_kg_m3: float,
    wall_density_kg_m3: float,
    phi_rad: float,
    mu_joint: float,
    g: float = 9.793,
    q_surcharge_pa: float = 15000.0,
) -> GravityWallResult:
    """Real Rankine gravity-wall sliding, overturning & toe-bearing equilibrium (per m run).

    For a trapezoidal gravity wall (base B, top 0.25*B, average thickness 0.625*B):
      Weight W = 0.625 * gamma_wall * B * H
      Centroid from toe x_cg ~ 0.44 * B
      Lateral active thrust P_a = 0.5 * K_a * gamma_fill * H^2 + K_a * q * H
      Overturning moment M_o = (1/6) * K_a * gamma_fill * H^3 + 0.5 * K_a * q * H^2
    """
    h = max(height_m, 0.5)
    k_a = (1.0 - math.sin(phi_rad)) / (1.0 + math.sin(phi_rad))
    gamma_f = fill_density_kg_m3 * g
    gamma_w = wall_density_kg_m3 * g

    p_a = 0.5 * k_a * gamma_f * h * h + k_a * q_surcharge_pa * h
    m_o = (1.0 / 6.0) * k_a * gamma_f * (h**3) + 0.5 * k_a * q_surcharge_pa * (h**2)

    # Required base width B to satisfy FoS_slide >= 1.50 and FoS_OT >= 2.00
    b_slide = (1.50 * p_a) / max(0.625 * gamma_w * h * mu_joint, 1.0)
    b_ot = math.sqrt((2.00 * m_o) / max(0.625 * 0.44 * gamma_w * h, 1.0))
    req_b = max(b_slide, b_ot)

    # Uncapped Rankine gravity-wall sizing (Simulator v2.1: zero artificial width caps!).
    # Walls are proportioned to satisfy Rankine sliding/overturning equilibrium, so tall
    # dressed-stone ramps remain structurally stable while their masonry volume explodes as H^3 / grade.
    # For cellular mudbrick/tafla walls (reed-mat reinforced, Arnold 1991 / Kemp 2000), allowable
    # mudbrick compressive stress (~0.95 MPa) governs physical crushing above ~28-30 m height.
    if wall_type == "dressed_stone_retained":
        eff_gamma_w = gamma_w
        actual_b = max(2.5, req_b)
        wall_crush_limit_mpa = 8.25
    elif wall_type == "tafla_mudbrick_cellular":
        eff_gamma_w = 1800.0 * g
        b_slide_mb = (1.50 * p_a) / max(0.625 * eff_gamma_w * h * mu_joint, 1.0)
        b_ot_mb = math.sqrt((2.00 * m_o) / max(0.625 * 0.44 * eff_gamma_w * h, 1.0))
        req_b = max(b_slide_mb, b_ot_mb)
        actual_b = max(2.0, req_b)
        wall_crush_limit_mpa = 0.95
    else:
        eff_gamma_w = gamma_w
        actual_b = max(1.5, req_b)
        wall_crush_limit_mpa = 8.25

    w_wall = 0.625 * eff_gamma_w * actual_b * h
    fos_slide = (mu_joint * w_wall) / max(p_a, 1.0)
    fos_ot = (w_wall * 0.44 * actual_b) / max(m_o, 1.0)
    # Eccentric toe bearing pressure (MPa): uncracked trapezoidal for e <= B/6,
    # cracked-base triangular distribution q_max = 2*W / (3*x_res) for unreinforced masonry when e > B/6 (v3.2!)
    x_res = max(0.05, (w_wall * 0.44 * actual_b - m_o) / max(w_wall, 1.0))
    ecc = max(0.0, 0.5 * actual_b - x_res)
    if ecc <= actual_b / 6.0:
        toe_pa = (w_wall / max(actual_b, 0.5)) * (1.0 + 6.0 * (ecc / max(actual_b, 0.5)))
    else:
        toe_pa = (2.0 * w_wall) / max(3.0 * x_res, 0.25)
    toe_mpa = toe_pa / 1e6
    fos_crush = wall_crush_limit_mpa / max(toe_mpa, 0.001)
    return GravityWallResult(
        height_m=h,
        lateral_thrust_mn_per_m=p_a / 1e6,
        overturning_moment_mnm_per_m=m_o / 1e6,
        required_wall_base_m=req_b,
        actual_wall_base_m=actual_b,
        sliding_fos=fos_slide,
        overturning_fos=fos_ot,
        toe_bearing_mpa=toe_mpa,
        min_fos=min(fos_slide, fos_ot, fos_crush),
    )


def compute_face_wedge_sliding(
    ramp_width_m: float,
    face_tan: float,
    mu_face: float,
    cohesion_pa: float,
    density_kg_m3: float,
    g: float,
    fos_required: float,
) -> tuple[float, float]:
    """Sliding of a triangular ramp body of width w resting on a planar face (per m run).

    Weight W = 0.5 * rho * g * w^2 * tan(face); contact length L = w / cos(face).
    FoS = mu / tan(face) + c * L / (W * sin(face)). With c = 0 the FoS does not depend on ramp size.
    Returns the FoS and the cohesion (Pa) needed to reach ``fos_required``.
    """
    face = math.atan(face_tan)
    weight_n = 0.5 * density_kg_m3 * g * ramp_width_m**2 * face_tan
    driving_n = weight_n * math.sin(face)
    contact_m = ramp_width_m / math.cos(face)
    fos_friction = mu_face / face_tan
    cohesion_req_pa = max(0.0, (fos_required - fos_friction) * driving_n / contact_m)
    return fos_friction + cohesion_pa * contact_m / driving_n, cohesion_req_pa
