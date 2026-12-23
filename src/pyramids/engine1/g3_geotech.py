"""Gate G3: Gravity-wall geotechnics and runner subgrade stability."""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.closed_form import (
    compute_face_wedge_sliding,
    compute_gravity_wall_equilibrium,
)
from pyramids.bounds.ground_ramp import (
    ABUTTING_RAMPS,
    STONE_WALL_TYPES,
    abutting_stone_section,
    ramp_peak_height_m,
)
from pyramids.bounds.rubble_ramp import RUBBLE_RAMP, RUBBLE_SLOPE_FOS
from pyramids.core.conditions import soft
from pyramids.core.schemas import (
    EdgeType,
    GateResult,
    GateStatus,
)
from pyramids.engine1.g1_mass import G1Result
from pyramids.engine1.gate_common import (
    GateContext,
    _clinging_wall_height_m,
    _megalith_mass,
    solid_ramp_stability,
)


@dataclass(frozen=True)
class G3Result:
    """Gate verdict plus the values later gates or the report read."""

    gate_g3: GateResult


def evaluate_g3(ctx: GateContext, g1: G1Result) -> G3Result:
    """Gravity-wall geotechnics and runner subgrade stability."""
    site = ctx.site
    primitives = ctx.primitives
    plan = ctx.plan
    corner = ctx.corner
    g = ctx.g
    has_hardened_tech = ctx.has_hardened_tech
    heaviest_meg = ctx.heaviest_meg
    mp = ctx.mp
    mu_joint = ctx.mu_joint
    phi_rad = ctx.phi_rad
    rho_core = ctx.rho_core
    rho_fill = ctx.rho_fill
    is_meg_incline = g1.is_meg_incline
    meg_ext_wall_z = g1.meg_ext_wall_z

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

        if phase.edge_type == EdgeType.INTEGRATED_EDGE_RAMP:  # v4.21
            road_m = max(
                max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m, phase.corner_turn_pad_m
            )
            g3_violations.append(
                soft(
                    f"Phase '{phase.name}': the wall behind the open channel, up to "
                    f"{road_m * g1.tan_pyr_site:.1f} m high, is not checked for strength"
                )
            )

        if phase.edge_type in (
            EdgeType.STRAIGHT_RAMP,
            EdgeType.SPIRAL_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.HATNUB_RAMP,
        ):
            # A ground ramp is highest at the pyramid's base edge
            h_body = (
                ramp_peak_height_m(h_ramp, phase.grade_tan_theta, g1.tan_pyr_site)
                if phase.edge_type in ABUTTING_RAMPS
                else h_ramp
            )
            solid_stone = False
            if phase.retaining_wall_type == "none_unretained":
                # Flattened side slope (~0.80 * phi) gives FoS = tan(phi)/tan(0.80*phi) ~ 1.31
                fos_wall = math.tan(phi_rad) / math.tan(0.80 * phi_rad)
                toe_mpa = (rho_fill * g * h_body) / 1e6
            elif phase.retaining_wall_type == RUBBLE_RAMP:
                fos_wall = RUBBLE_SLOPE_FOS  # the side slope is sized for it (gate_common.rubble_side_cot)
                toe_mpa = (rho_fill * g * h_body) / 1e6
                if not phase.stands_on_ground:  # a leaning one says so below
                    g3_violations.append(
                        soft(
                            f"Phase '{phase.name}': only the side slope of a rubble ramp {h_ramp:.0f} m high is checked "
                            f"(settlement, rain and shaking by the crews are not checked)"
                        )
                    )
            else:
                # Clinging spiral ramps lean against the 51.84 deg masonry face (local fill depth ~12-18 m),
                # and so do stacked zigzags; straight/Hatnub ramps stand full H!
                total_w = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
                h_eff = (
                    _clinging_wall_height_m(h_ramp, total_w, g1.tan_pyr_site)
                    if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.ZIGZAG_RAMP)
                    else h_body
                )
                gw = compute_gravity_wall_equilibrium(
                    h_eff, phase.retaining_wall_type, rho_fill, rho_core, phi_rad, mu_joint, g
                )
                fos_wall = gw.min_fos
                toe_mpa = gw.toe_bearing_mpa
                if phase.edge_type in ABUTTING_RAMPS and phase.retaining_wall_type in STONE_WALL_TYPES:
                    road_w = total_w * phase.parallel_tracks_per_face
                    sec = abutting_stone_section(
                        h_ramp,
                        phase.grade_tan_theta,
                        road_w,
                        phase.retaining_wall_type,
                        site,
                        primitives,
                        ctx.corner,
                    )
                    solid_stone = sec.solid
                    if sec.solid:
                        fos_wall, toe_mpa = solid_ramp_stability(
                            h_eff, road_w, rho_core, g, primitives.engine.solid_ramp_batter.central
                        )
                        g3_violations.append(
                            soft(
                                f"Phase '{phase.name}': a dry-laid stone ramp {h_ramp:.0f} m high is checked as one "
                                f"rigid block (bulging, sliding between layers and settlement are not checked)"
                            )
                        )
                    else:
                        g3_violations.append(
                            soft(
                                f"Phase '{phase.name}': a ramp {h_ramp:.0f} m high of fill between stone walls is checked "
                                f"as two rigid walls (bulging, sliding between layers and settlement are not checked)"
                            )
                        )

            # A ramp that wraps around the pyramid rests on the sloping face, not on level ground
            # (stacked hairpins that start at the ground lean on it too: only their lowest leg stands on rock).
            leaning = g1.leaning_ramps.get(phase.name)
            if leaning is not None:
                fos_wall = min(fos_wall, leaning.fos)
                g3_violations.append(
                    soft(
                        f"Phase '{phase.name}': a rubble ramp {h_ramp:.0f} m high that leans on the pyramid is checked "
                        f"as two sliding wedges (settlement, rain and shaking by the crews are not checked)"
                    )
                )
            footed_on_face = leaning is None and phase.edge_type in (
                EdgeType.SPIRAL_RAMP,
                EdgeType.ZIGZAG_RAMP,
            )
            ramp_w = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
            if footed_on_face and not site.stepped_terraces and h_ramp > ramp_w * g1.tan_pyr_site:
                mu_face = (
                    mu_joint
                    if phase.retaining_wall_type in STONE_WALL_TYPES
                    else min(mu_joint, math.tan(phi_rad))
                )
                fos_face, cohesion_req_pa = compute_face_wedge_sliding(
                    ramp_w, g1.tan_pyr_site, mu_face, phase.face_interface_cohesion_pa, rho_core, g, 1.2
                )
                if fos_face < g3_min_fos:
                    g3_min_fos = fos_face
                    g3_worst_z = h_ramp
                    g3_worst_course = c_end.course
                if fos_face < 1.2:
                    g3_violations.append(
                        soft(
                            f"Phase '{phase.name}': ramp body slides on the {site.slope_deg:.1f} deg pyramid face "
                            f"(FoS={fos_face:.2f} < 1.20); needs {cohesion_req_pa / 1e3:.0f} kPa of declared "
                            f"face_interface_cohesion_pa (stepped or keyed seating)",
                            hard_if=fos_face < 1.0,
                        )
                    )

            if phase.face_interface_cohesion_pa > 0.0:
                g3_violations.append(
                    soft(
                        f"Phase '{phase.name}': relies on a declared {phase.face_interface_cohesion_pa / 1e3:.0f} kPa "
                        f"bond with the pyramid face (no measured value for such a joint)"
                    )
                )

            # Hatnub bollard pullout check: loose fill fails under heavy bollard tension, also between stone walls
            in_solid_stone = phase.retaining_wall_type == "dressed_stone_retained" and solid_stone
            if phase.edge_type == EdgeType.HATNUB_RAMP and not in_solid_stone:
                g3_violations.append(
                    soft(
                        f"Phase '{phase.name}': Hatnub steep-ramp bollards anchored in loose fill "
                        f"rather than dressed stone/bedrock risk pull-out shear failure"
                    )
                )

            if fos_wall < g3_min_fos:
                g3_min_fos = fos_wall
                g3_worst_z = h_ramp
                g3_worst_course = c_end.course
            if fos_wall < 1.2:
                g3_violations.append(
                    soft(
                        f"Phase '{phase.name}': gravity retaining wall fails sliding/overturning "
                        f"equilibrium (FoS={fos_wall:.2f} < 1.20 at z={h_ramp:.1f} m)",
                        hard_if=fos_wall < 1.0,
                    )
                )

            # Rock-mass eccentric toe bearing check
            fos_bear = rockmass_allow_mpa / max(toe_mpa, 0.01)
            if fos_bear < g3_min_fos:
                g3_min_fos = fos_bear
                g3_worst_z = h_ramp
                g3_worst_course = c_end.course
            if fos_bear < 1.2:
                g3_violations.append(
                    soft(
                        f"Phase '{phase.name}': eccentric ramp toe bearing {toe_mpa:.2f} MPa exceeds "
                        f"fractured rock-mass limit {rockmass_allow_mpa:.1f} MPa (FoS={fos_bear:.2f})",
                        hard_if=fos_bear < 1.0,
                    )
                )

    # Also evaluate G3 gravity-wall & rock-mass toe bearing on ALL projecting megalith ramp extensions!
    if heaviest_meg is not None and is_meg_incline and mp.grade_tan_theta > 0.0:
        z_g3_meg = (
            meg_ext_wall_z
            if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE
            else max(m.elevation_z_m for m in site.megaliths)
        )
        if z_g3_meg > 1.0:
            peak_meg = ramp_peak_height_m(z_g3_meg, mp.grade_tan_theta, g1.tan_pyr_site)
            gw_meg = compute_gravity_wall_equilibrium(
                peak_meg, "dressed_stone_retained", rho_fill, rho_core, phi_rad, mu_joint, g
            )
            fos_meg, toe_meg = gw_meg.min_fos, gw_meg.toe_bearing_mpa
            if g1.granite_ramp is not None and g1.granite_ramp.section.solid:
                fos_meg, toe_meg = solid_ramp_stability(
                    peak_meg, mp.corridor_width_m, rho_core, g, primitives.engine.solid_ramp_batter.central
                )
                g3_violations.append(
                    soft(
                        f"Granite ramp: a dry-laid stone ramp {z_g3_meg:.0f} m high is checked as one rigid block "
                        f"(bulging, sliding between layers and settlement are not checked)"
                    )
                )
            fos_meg_bear = rockmass_allow_mpa / max(toe_meg, 0.01)
            g3_min_fos = min(g3_min_fos, fos_meg, fos_meg_bear)
            if fos_meg < 1.2 or fos_meg_bear < 1.2:
                g3_violations.append(
                    soft(
                        f"Megalith ramp wall at z={z_g3_meg:.1f} m fails stability/toe bearing "
                        f"(wall FoS={fos_meg:.2f}, toe FoS={fos_meg_bear:.2f})",
                        hard_if=min(fos_meg, fos_meg_bear) < 1.0,
                    )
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
                soft(
                    f"Monolith '{meg.id}' non-uniform runner contact stress {m_runner_mpa:.2f} MPa "
                    f"exceeds sleeper/tafla track limit {allow_runner_mpa:.1f} MPa (FoS={fos_runner:.2f})",
                    hard_if=fos_runner < 1.0,
                )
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

    return G3Result(
        gate_g3=gate_g3,
    )
