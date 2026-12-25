"""Gate G4: Structure, rope derating, wood bearing and anchor pullout."""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from pyramids.bounds.closed_form import (
    HaulForceBound,
    compute_haul_force_bound,
    compute_hydrostatic_bound,
)
from pyramids.core.conditions import soft
from pyramids.core.schemas import (
    EdgeType,
    GateResult,
    GateStatus,
    MegalithElement,
    NovelAssumptionParams,
    QuarrySpec,
)
from pyramids.engine1.gate_common import (
    GateContext,
    _megalith_mass,
    _rope_derating_factor,
)
from pyramids.engine2.ramp_kinematics import (
    _effective_mu_k,
    _rope_capstan_multiplier,
    rope_over_block,
    shared_by_rope,
)


@dataclass(frozen=True)
class G4Result:
    """Gate verdict plus the values later gates or the report read."""

    gate_g4: GateResult
    local_q_g4: QuarrySpec | None
    meg_hf: HaulForceBound | None
    meg_hfs: list[tuple[MegalithElement, float, float, float]]
    meg_na_params: NovelAssumptionParams | None
    meg_rope_work_km_blocks: float
    water_lift_extra_j: float


def evaluate_g4(ctx: GateContext) -> G4Result:
    """Structure, rope derating, wood bearing and anchor pullout."""
    site = ctx.site
    primitives = ctx.primitives
    plan = ctx.plan
    corner = ctx.corner
    ec = ctx.ec
    g = ctx.g
    has_hardened_tech = ctx.has_hardened_tech
    mp = ctx.mp
    mu_joint = ctx.mu_joint
    rho_core = ctx.rho_core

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
            g4_violations.append(
                soft(
                    f"Phase '{phase.name}': how '{phase.novel_assumption_ref}' works is taken from the plan "
                    f"(strength and labour are charged; the motion is not simulated and wearing parts are not charged)"
                )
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
        hf = shared_by_rope(hf, rope_over_block(phase), primitives, corner)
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
        hauls_by_rope = phase.edge_type not in (EdgeType.LEVER_TIER, EdgeType.WATER_LOCK)
        if hauls_by_rope and rope_fos < g4_min_fos:
            g4_min_fos = rope_fos
            g4_worst_z = c_end.z_top_m
            g4_worst_course = c_end.course
        if hauls_by_rope and rope_fos < 1.5:
            g4_violations.append(
                soft(
                    f"Phase '{phase.name}': derated rope FoS={rope_fos:.2f} < 1.50 "
                    f"(tension={total_rope_tension_n / 1e3:.1f} kN incl. {rope_self_weight_n / 1e3:.1f} kN "
                    f"rope weight, derate={derate:.2f}x)",
                    hard_if=rope_fos < 1.0,
                )
            )
        # v3.2 Single-rope failure redundancy on steep inclines (> 15%): N-1 ropes must hold static load!
        if not has_hardened_tech and grade > 0.15 and hauls_by_rope and phase.rope_count >= 1:
            surviving_area = max(0, phase.rope_count - 1) * (math.pi * (phase.rope_diameter_m / 2.0) ** 2)
            n_minus_1_fos = (rope_ult_pa * derate * surviving_area) / max(
                (hf.steady_pull_n + rope_self_weight_n) * cap_mult, 1.0
            )
            if n_minus_1_fos < 1.0:
                g4_min_fos = min(g4_min_fos, n_minus_1_fos)
                g4_violations.append(
                    soft(
                        f"Phase '{phase.name}': steep incline ({grade:.2f}) with {phase.rope_count} ropes lacks "
                        f"N-1 single-line snap redundancy (surviving static FoS={n_minus_1_fos:.2f} < 1.00)"
                    )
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
                    soft(
                        f"Phase '{phase.name}': bulk wood-roller Hertzian stress ({p0_b_pa / 1e6:.1f} MPa on "
                        f"{max_blk_kg / 1e3:.1f} t block) crushes hardwood rollers ({wood_allow_b / 1e6:.1f} MPa, "
                        f"FoS={roll_fos_b:.2f})"
                    )
                )

        if hauls_by_rope and not has_hardened_tech and phase.rope_diameter_m > ec.rope_diameter_cap_m.central:
            g4_min_fos = min(g4_min_fos, ec.rope_diameter_cap_m.central / phase.rope_diameter_m)
            g4_violations.append(
                soft(
                    f"Phase '{phase.name}': Bronze-Age plant-fiber rope diameter {phase.rope_diameter_m * 1e3:.0f} mm "
                    f"exceeds {ec.rope_diameter_cap_m.central * 1e3:.0f} mm practical handling & bend-radius limit"
                )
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
                    soft(
                        f"Phase '{phase.name}': Bronze-Age mechanical advantage MA={bulk_ma:.1f}x > 2.5x "
                        f"requires hardened_alloy_mechanical tier"
                    )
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
                    soft(
                        f"Phase '{phase.name}': external crest headframe outward pull ({f_horiz_n / 1e3:.0f} kN "
                        f"across {n_tr_face} track(s), {leg_mult:.0f}x wrap) exceeds top-course masonry anchor "
                        f"resistance ({anchor_res_n / 1e3:.0f} kN, FoS={anchor_fos:.2f} < 1.50)",
                        hard_if=anchor_fos < 1.0,
                    )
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
                    soft(
                        f"Phase '{phase.name}': {phase.rope_count} x {phase.rope_diameter_m * 1e3:.0f} mm "
                        f"sheaves need {req_sheave_w:.2f} m bank width > lane clearance {avail_sheave_w:.2f} m"
                    )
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
                        soft(
                            f"Phase '{phase.name}': sheave cross-beam (A={beam_a:.2f} m2, span={span_m:.1f} m) "
                            f"fails cedar bending (FoS={beam_fos:.2f} < 1.50)",
                            hard_if=beam_fos < 1.0,
                        )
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
                    soft(
                        f"Phase '{phase.name}': derated timber lever/cradle bending FoS={timber_fos:.2f} "
                        f"< 1.50 on {max_blk_kg / 1e3:.1f} t blocks",
                        hard_if=timber_fos < 1.0,
                    )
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
                    soft(
                        f"Phase '{phase.name}': hydrostatic pressure {hb.pressure_mpa:.2f} MPa "
                        f"at {head_m:.1f} m head breaches unreinforced masonry sliding stability "
                        f"(FoS={hb.unreinforced_masonry_sliding_fos:.2f} < 1.50)",
                        hard_if=hb.unreinforced_masonry_sliding_fos < 1.0,
                    )
                )
            if not phase.water_shaft_lined:
                g4_violations.append(
                    soft(
                        f"Phase '{phase.name}': unlined water shaft in karstic limestone "
                        f"suffers catastrophic seepage loss"
                    )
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
                        soft(
                            f"Phase '{phase.name}': gravity-fed watershed catchment cannot supply "
                            f"locks above z=60.0 m (phase reaches z={c_end.z_top_m:.1f} m, >120 m ASL "
                            f"with no higher natural basin near Giza)"
                        )
                    )

    # Megalith rigging, sheave-packing, scaled roller Hertzian contact, continuous anchor pullout & flexure
    # Checked across ALL site.megaliths (closes upper-course unchecked-monolith loophole!)
    meg_rope_fos = 5.0
    meg_tension_n = 0.0
    meg_hf = None
    meg_hfs: list[tuple[MegalithElement, float, float, float]] = []  # (meg, steady, breakaway pull N, grade)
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
        rises = meg_na_params is not None and meg_na_params.drive_mode == "rise_with_building"
        if rises:  # straight up: levers carry the whole weight, nothing slides
            weight_n = meg_mass * g
            m_hf = replace(
                m_hf,
                steady_pull_n=weight_n,
                breakaway_pull_n=weight_n,
                design_pull_n=m_hf.dynamic_surge * weight_n,
            )
            if meg.length_m > 0.0 and "granite" in meg.lithology.lower():
                # Worst case of uneven lifting: held at both ends only, or in the middle only
                sig_pa = (m_hf.design_pull_n * meg.length_m / 8.0) / (meg.width_m * meg.height_m**2 / 6.0)
                held_fos = primitives.granite_flexural_tensile_mpa.pick(corner) * 1e6 / sig_pa
                g4_min_fos = min(g4_min_fos, held_fos)
                if held_fos < 1.5:
                    g4_violations.append(
                        soft(
                            f"Megalith '{meg.id}': held at its ends only it bends to {sig_pa / 1e6:.1f} MPa "
                            f"(FoS={held_fos:.2f} < 1.50)",
                            hard_if=held_fos < 1.0,
                        )
                    )
        meg_hfs.append((meg, m_hf.steady_pull_n, m_hf.breakaway_pull_n, m_grade))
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
        is_lever_inching = meg_na_params is not None and meg_na_params.drive_mode in (
            "lever_inching",
            "rise_with_building",
        )
        ma_factor = meg_na_params.mechanical_advantage if meg_na_params is not None else 1.0
        if is_lever_inching:
            # v3.3 Short-stroke multi-lever inching (Arnold 1991 / Lehner 1997 Khafre basal lever bosses):
            # Pure rigid-body class-1/2 cedar pry-beams (MA <= 8.0x, ZERO ropes/sheaves required!),
            # governed by real cedar beam bending & acacia fulcrum bearing rather than rope tension!
            if not has_hardened_tech and ma_factor > 8.0:
                g4_min_fos = min(g4_min_fos, 8.0 / ma_factor)
                g4_violations.append(
                    soft(
                        f"Megalith '{meg.id}': timber lever-inching MA={ma_factor:.1f}x exceeds 8.0x "
                        f"practical rigid cedar pry-beam leverage limit"
                    )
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
                    soft(
                        f"Megalith '{meg.id}' ({meg_mass / 1e3:.0f} t) lever-inching pry-beam bending "
                        f"FoS={pry_bend_fos:.2f} < 1.50 ({f_tip_n / 1e3:.1f} kN/lever across {n_levers_g4} levers)",
                        hard_if=pry_bend_fos < 1.0,
                    )
                )
            if fulc_bear_fos < 1.2:
                g4_violations.append(
                    soft(
                        f"Megalith '{meg.id}' lever-inching fulcrum bearing FoS={fulc_bear_fos:.2f} < 1.20",
                        hard_if=fulc_bear_fos < 1.0,
                    )
                )
            m_tension_n = m_hf.design_pull_n
            if m_tension_n > meg_tension_n:
                meg_tension_n = m_tension_n
                meg_hf = m_hf
        else:
            if not has_hardened_tech and ma_factor > 2.5:
                g4_min_fos = min(g4_min_fos, 2.5 / ma_factor)
                g4_violations.append(
                    soft(
                        f"Megalith '{meg.id}': compound mechanical advantage MA={ma_factor:.1f}x > 2.5x "
                        f"requires hardened_alloy_mechanical tier (anachronistic multi-fall polyspaston in Bronze Age)"
                    )
                )
            if not has_hardened_tech and mp.rope_diameter_m > ec.rope_diameter_cap_m.central:
                g4_min_fos = min(g4_min_fos, ec.rope_diameter_cap_m.central / mp.rope_diameter_m)
                g4_violations.append(
                    soft(
                        f"Megalith '{meg.id}': Bronze-Age plant-fiber rope diameter {mp.rope_diameter_m * 1e3:.0f} mm "
                        f"exceeds {ec.rope_diameter_cap_m.central * 1e3:.0f} mm practical handling & bend-radius limit"
                    )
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
                    soft(
                        f"Megalith '{meg.id}' ({meg_mass / 1e3:.0f} t) derated rope FoS={m_rope_fos:.2f} < 1.50 "
                        f"(tension={m_tension_n / 1e3:.0f} kN, derate={meg_derate:.2f}x across {mp.rope_count} ropes)",
                        hard_if=m_rope_fos < 1.0,
                    )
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
                    soft(
                        f"Megalith '{meg.id}': {mp.rope_count} x {mp.rope_diameter_m * 1e3:.0f} mm sheaves "
                        f"need {req_sheave_w:.2f} m width ({n_banks} tiers) > corridor clearance "
                        f"{avail_sheave_w:.2f} m (eff width {eff_corridor_w:.2f} m)"
                    )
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
                        soft(
                            f"Megalith '{meg.id}': sheave cross-beam (A={meg_beam_a:.2f} m2 across {n_banks} "
                            f"tiers, span={meg_span:.2f} m) fails cedar bending (FoS={meg_beam_fos:.2f} < 1.50)",
                            hard_if=meg_beam_fos < 1.0,
                        )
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
                    soft(
                        f"Megalith '{meg.id}' wood-roller Hertzian contact ({p0_pa / 1e6:.1f} MPa across "
                        f"{n_rollers} rollers) crushes hardwood perp to grain ({wood_allow_pa / 1e6:.1f} MPa, "
                        f"FoS={roller_fos:.2f})"
                    )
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
                    soft(
                        f"External megalith hoist '{meg.id}' outward pull ({meg_f_horiz / 1e3:.0f} kN) "
                        f"exceeds unmortared backing-course anchor limit ({meg_anchor_res / 1e3:.0f} kN, "
                        f"FoS={meg_anchor_fos:.2f} < 1.50)",
                        hard_if=meg_anchor_fos < 1.0,
                    )
                )

        # Granite flexural tensile stress check across clear span
        if meg.clear_span_m > 0.0 and "granite" in meg.lithology.lower():
            gran_flex_pa = primitives.granite_flexural_tensile_mpa.pick(corner) * 1e6
            m_span = meg_mass * g * meg.clear_span_m / 8.0
            z_sec = meg.width_m * (meg.height_m**2) / 6.0
            sig_flex = m_span / max(z_sec, 1e-3)
            flex_fos = gran_flex_pa / max(sig_flex, 1.0)
            g4_min_fos = min(g4_min_fos, flex_fos)
            if flex_fos < 1.5:
                g4_violations.append(
                    soft(
                        f"Megalith '{meg.id}': its own weight bends it to {sig_flex / 1e6:.1f} MPa over "
                        f"{meg.clear_span_m:.1f} m, against a strength of {gran_flex_pa / 1e6:.1f} MPa "
                        f"(FoS={flex_fos:.2f} < 1.50)",
                        hard_if=flex_fos < 1.0,
                    )
                )

        if mp.final_lift_mechanism in (EdgeType.LEVER_TIER, EdgeType.ROLLING_CRADLE) or (
            meg_mass >= 25_000.0 and mp.delivery_mechanism in (EdgeType.LEVER_TIER, EdgeType.ROLLING_CRADLE)
        ):
            g4_violations.append(
                soft(
                    f"Megalith '{meg.id}' uses lever_tier/rolling_cradle: cedar levers/cradles fail "
                    f"in bending/crushing under {meg_mass / 1e3:.0f} t monoliths"
                )
            )
        if mp.final_lift_mechanism == EdgeType.WATER_LOCK:
            g4_violations.append(
                soft(
                    f"Megalith '{meg.id}' uses water_lock: {meg_mass / 1e3:.0f} t monolith requires "
                    f">{meg_mass / 1000.0:.0f} m3 submerged pontoon displacement in sealed high-head lock"
                )
            )

    if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and mp.novel_assumption_ref:
        g4_violations.append(
            soft(
                f"Granite beams: how '{mp.novel_assumption_ref}' works is taken from the plan "
                f"(strength and labour are charged; the motion is not simulated and wearing parts are not charged)"
            )
        )
        machine = plan.get_novel_assumption(mp.novel_assumption_ref).quantitative_params
        if machine.drive_mode == "rise_with_building":
            g4_violations.append(
                soft(
                    "Granite beams rise with the building: how blocks are laid under a raised beam, how the rooms are "
                    "built between the beams and a beam slipping off its packing are not simulated"
                )
            )
        climbs = machine.drive_mode in ("gantry_crane", "lever_inching") and mp.grade_tan_theta >= 0.8
        if climbs and machine.cycle_rise_m is None:
            g4_violations.append(
                soft(
                    f"Granite beams: '{mp.novel_assumption_ref}' climbs step by step, but the plan does not say how "
                    f"far one cycle lifts (cycle_rise_m), so each beam pays for a single cycle"
                )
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

    return G4Result(
        gate_g4=gate_g4,
        local_q_g4=local_q_g4,
        meg_hf=meg_hf,
        meg_hfs=meg_hfs,
        meg_na_params=meg_na_params,
        meg_rope_work_km_blocks=meg_rope_work_km_blocks,
        water_lift_extra_j=water_lift_extra_j,
    )
