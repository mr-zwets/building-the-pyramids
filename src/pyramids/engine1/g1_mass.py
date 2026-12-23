"""Gate G1: Mass, volume, parasitic work and spoil-sink closure."""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.closed_form import compute_straight_ramp_volume
from pyramids.bounds.ground_ramp import ABUTTING_RAMPS, STONE_WALL_TYPES, abutting_stone_section
from pyramids.core.conditions import soft
from pyramids.core.schemas import (
    CornerLiteral,
    EdgeType,
    GateResult,
    GateStatus,
    LiftingPhase,
    PrimitiveSet,
    SiteDossier,
)
from pyramids.engine1.gate_common import (
    GateContext,
    _phase_for_course,
    _phase_temp_volume_and_masonry,
)
from pyramids.engine2.quarry import (
    feeds_phase_above,
    ramp_top_phase,
    same_ramp_below,
    separate_granite_ramp_top_m,
    south_block_ramps,
)


@dataclass(frozen=True)
class G1Result:
    """Gate verdict plus the values later gates or the report read."""

    gate_g1: GateResult
    is_meg_incline: bool
    phase_runs: dict[str, tuple[float, float, float, float, bool]]
    tan_pyr_site: float
    meg_ext_wall_z: float
    disposed_vol: float
    ramp_masonry_vol: float
    ramp_rubble_vol: (
        float  # loose ramp fill, described in evidence/primitives.yaml as limestone rubble and clay
    )
    reused_ramp_stone: float
    reuse_credits: tuple[tuple[int, float], ...]  # (first course that can use it, m3)
    ramp_surface_area_m2: float
    ramp_work_area_m2: float
    recycled_vol: float
    temp_lift_energy_j: float
    total_temp_vol: float
    ramp_growth_m3: list[float]  # stone and rubble each course adds to the ramps


def _rubble_fill_m3(
    phase: LiftingPhase, loose_m3: float, site: SiteDossier, primitives: PrimitiveSet, corner: CornerLiteral
) -> float:
    """Loose limestone-rubble fill of a ramp. Timber cribbing and mudbrick are not rubble."""
    on_ground = phase.edge_type in ABUTTING_RAMPS
    if not on_ground and phase.edge_type not in (EdgeType.SPIRAL_RAMP, EdgeType.ZIGZAG_RAMP):
        return 0.0
    if phase.retaining_wall_type != "tafla_mudbrick_cellular":
        return max(0.0, loose_m3)
    if not on_ground:
        return 0.0  # a narrow mudbrick ramp on the face is all brick
    width = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m * phase.parallel_tracks_per_face
    top = site.courses[phase.course_end - 1].z_top_m
    return sum(
        compute_straight_ramp_volume(
            site, primitives, top, phase.grade_tan_theta, width, face, corner
        ).retained_volume_m3
        for face in phase.active_faces
    )


def _road_m(ramp: LiftingPhase) -> float:
    """Width of a ground ramp's road, all lanes and tracks."""
    return max(1, ramp.lanes_up + ramp.lanes_down) * ramp.lane_width_m * ramp.parallel_tracks_per_face


def _add_growth(
    growth: list[float],
    site: SiteDossier,
    phase: LiftingPhase | None,
    z_from: float,
    stone_m3: float,
    z_to: float | None = None,
) -> None:
    """Spread a ramp's stone over the courses it grows with: by height squared on the ground, else evenly."""
    on_ground = phase is None or phase.edge_type in ABUTTING_RAMPS
    top = z_to if z_to is not None else site.courses[phase.course_end - 1].z_top_m if phase else 0.0
    parts = []
    for c in site.courses:
        lo, hi = max(z_from, min(top, c.z_bottom_m)), max(z_from, min(top, c.z_top_m))
        parts.append(hi**2 - lo**2 if on_ground else hi - lo)
    total = sum(parts)
    if total > 0.0:
        for i, part in enumerate(parts):
            growth[i] += stone_m3 * part / total


def evaluate_g1(ctx: GateContext) -> G1Result:
    """Mass, volume, parasitic work and spoil-sink closure."""
    site = ctx.site
    primitives = ctx.primitives
    plan = ctx.plan
    corner = ctx.corner
    bedrock_corner = ctx.bedrock_corner
    f_void = ctx.f_void
    g = ctx.g
    heaviest_meg = ctx.heaviest_meg
    mp = ctx.mp
    rho_fill = ctx.rho_fill

    # =========================================================================
    # GATE G1: Mass, Volume, Parasitic Work & Spoil-Sink Closure
    # =========================================================================
    total_temp_vol = 0.0
    recycled_vol = 0.0
    disposed_vol = 0.0
    ramp_masonry_vol = 0.0
    ramp_rubble_vol = 0.0
    reuse_wanted: dict[int, tuple[float, float]] = {}  # by top course: fill and stone the plan wants to reuse
    recycled_by_top: dict[int, float] = {}
    recycled_by_ramp: dict[str, float] = {}
    ramp_surface_area_m2 = 0.0
    ramp_work_area_m2 = 0.0  # all ramp surface, wetted or not: room for the earthworks crew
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
    ramp_growth = [0.0] * len(site.courses)
    for phase in plan.lifting_phases:
        vol, mas_v, surf_a, run_m, fits_plateau = _phase_temp_volume_and_masonry(
            phase, site, primitives, corner, lower_ramp_z_by_face
        )
        phase_runs[phase.name] = (vol, mas_v, surf_a, run_m, fits_plateau)
        rubble_v = _rubble_fill_m3(phase, vol - mas_v, site, primitives, corner)
        z_from = 0.0 if phase.edge_type in ABUTTING_RAMPS else site.courses[phase.course_start - 1].z_bottom_m
        # One ground ramp described in several phases: the taller one already contains the lower one
        lower = same_ramp_below(plan, phase)
        if lower is not None:
            low_vol, low_mas, low_area = phase_runs[lower.name][:3]
            rubble_v -= _rubble_fill_m3(lower, low_vol - low_mas, site, primitives, corner)
            vol, mas_v, surf_a = (
                max(0.0, vol - low_vol),
                max(0.0, mas_v - low_mas),
                max(0.0, surf_a - low_area),
            )
            rubble_v = max(0.0, rubble_v)
            z_from = site.courses[lower.course_end - 1].z_top_m
        _add_growth(ramp_growth, site, phase, z_from, mas_v + rubble_v)
        total_temp_vol += vol
        ramp_masonry_vol += mas_v
        ramp_rubble_vol += rubble_v
        ramp_work_area_m2 += surf_a
        # v2.7 Modeling Dissent fix (Wildcard #7): dry wooden rollerways / dry sand do not evaporate wet tafla!
        if phase.lubricant in ("wetted_tafla_sleepers", "wetted_sand"):
            ramp_surface_area_m2 += surf_a
        # Cap fill recycling by actual remaining upper core masonry above the finished ramp (0 at apex!)
        whole_ramp = ramp_top_phase(plan, phase)
        rem_upper_core = sum(c.core_volume_m3 for c in site.courses if c.course > whole_ramp.course_end) * (
            1.0 - f_void
        )
        # A ramp that still feeds an outside ramp or levers above it cannot be taken apart and reused up there
        still_needed = phase.edge_type in ABUTTING_RAMPS and feeds_phase_above(plan, phase)
        rec_frac = 0.0 if still_needed else phase.recycle_into_upper_core_fraction
        room = rem_upper_core * 0.30 - recycled_by_ramp.get(whole_ramp.name, 0.0)
        rec = min(vol * rec_frac, max(0.0, room))
        recycled_by_ramp[whole_ramp.name] = recycled_by_ramp.get(whole_ramp.name, 0.0) + rec
        disp = vol - rec
        recycled_vol += rec
        wanted, stone_wanted = reuse_wanted.get(whole_ramp.course_end, (0.0, 0.0))
        reuse_wanted[whole_ramp.course_end] = (wanted + vol * rec_frac, stone_wanted + mas_v * rec_frac)
        recycled_by_top[whole_ramp.course_end] = recycled_by_top.get(whole_ramp.course_end, 0.0) + rec
        disposed_vol += disp

        c_end = site.courses[phase.course_end - 1]
        temp_lift_energy_j += vol * rho_fill * g * (c_end.z_top_m / 3.0)

        sinks = site.plateau.spoil_sinks_m3
        sink = phase.spoil_sink or max(sinks, key=lambda name: sinks[name], default="")
        sink_cap = sinks.get(sink, 0.0)
        if disp > 0.0 and sink not in sinks:
            g1_min_margin = min(g1_min_margin, -1.0)
            g1_violations.append(
                f"Phase '{phase.name}': the site has no spoil sink '{sink}' "
                f"(known: {', '.join(sorted(sinks))})"
            )
            continue
        if disp > 1000.0:
            margin = (sink_cap - disp) / max(sink_cap, 1.0)
            if margin < g1_min_margin:
                g1_min_margin = margin
                g1_worst_z = c_end.z_top_m
                g1_worst_course = c_end.course
            if disp > sink_cap:
                g1_violations.append(
                    soft(
                        f"Phase '{phase.name}': disposed temp fill {disp:,.0f} m3 exceeds "
                        f"spoil sink '{sink}' capacity ({sink_cap:,.0f} m3)"
                    )
                )

    # Stone in the reused fill, for each ramp as a whole: the 30% limit cuts all its parts alike
    reuse_credits = tuple(
        (top + 1, recycled_by_top[top] * stone / fill)
        for top, (fill, stone) in reuse_wanted.items()
        if stone > 0.0
    )
    reused_ramp_stone = sum(m3 for _, m3 in reuse_credits)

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
        straight_phases = south_block_ramps(plan)
        straight_max_z = max(
            (site.courses[p.course_end - 1].z_top_m for p in straight_phases),
            default=0.0,
        )
        # Only subtract existing dressed-stone wall volume from phases that ACTUALLY built stone walls!
        stone_straight = [p for p in straight_phases if p.retaining_wall_type in STONE_WALL_TYPES]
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

        if separate_granite_ramp_top_m(plan, site) > 0.0:
            meg_ext_wall_z = z_ext_target
            rv_hi = compute_straight_ramp_volume(
                site, primitives, z_ext_target, mp.grade_tan_theta, mp.corridor_width_m, "south", corner
            )
            # What the blocks' ramp already fills of it: at its own slope, no wider than either (v4.18)
            rv_lo = None
            if straight_max_z > 0.5:
                low = max(straight_phases, key=lambda p: site.courses[p.course_end - 1].z_top_m)
                rv_lo = compute_straight_ramp_volume(
                    site,
                    primitives,
                    min(straight_max_z, z_ext_target),
                    low.grade_tan_theta,
                    min(mp.corridor_width_m, _road_m(low)),
                    "south",
                    corner,
                )
            extra_fill = max(0.0, rv_hi.retained_volume_m3 - (rv_lo.retained_volume_m3 if rv_lo else 0.0))
            # Retaining walls or solid stone, whichever is cheaper, as for every other ground ramp
            sec_hi = abutting_stone_section(
                z_ext_target,
                mp.grade_tan_theta,
                mp.corridor_width_m,
                "dressed_stone_retained",
                site,
                primitives,
                corner,
            )
            wall_hi = sec_hi.masonry_m3
            if sec_hi.solid:
                extra_fill = 0.0
            wall_lo = 0.0
            if stone_lo_z > 0.5:
                # Stone of the lower ramp under the same corridor does not have to be laid twice
                wall_lo = abutting_stone_section(
                    min(stone_lo_z, z_ext_target),
                    stone_lo_grade,
                    min(mp.corridor_width_m, _road_m(stone_lo_p) if stone_lo_p else mp.corridor_width_m),
                    "dressed_stone_retained",
                    site,
                    primitives,
                    corner,
                ).masonry_m3
            extra_wall = max(0.0, wall_hi - wall_lo)
            extra_tot = extra_fill + extra_wall
            total_temp_vol += extra_tot
            ramp_masonry_vol += extra_wall
            if mp.lubricant.startswith("wetted"):
                ramp_surface_area_m2 += rv_hi.run_length_m * mp.corridor_width_m
            ramp_work_area_m2 += rv_hi.run_length_m * mp.corridor_width_m
            ramp_rubble_vol += extra_fill
            _add_growth(ramp_growth, site, None, 0.0, extra_wall + extra_fill, z_ext_target)
            disposed_vol += extra_tot  # the plan declares no reuse for this ramp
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
            soft(
                f"Total disposed spoil {disposed_vol:,.0f} m3 exceeds all site sinks ({total_sink_cap:,.0f} m3)"
            )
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
            "ramp_rubble_volume_m3": round(ramp_rubble_vol, 1),
            "reused_ramp_stone_m3": round(reused_ramp_stone, 1),
            "recycled_temp_fill_m3": round(recycled_vol, 1),
            "disposed_temp_fill_m3": round(disposed_vol, 1),
            "temp_to_masonry_ratio": round(total_temp_vol / max(net_masonry_v, 1.0), 3),
        },
        violations=g1_violations,
    )

    return G1Result(
        gate_g1=gate_g1,
        is_meg_incline=is_meg_incline,
        phase_runs=phase_runs,
        tan_pyr_site=tan_pyr_site,
        meg_ext_wall_z=meg_ext_wall_z,
        disposed_vol=disposed_vol,
        ramp_masonry_vol=ramp_masonry_vol,
        ramp_rubble_vol=ramp_rubble_vol,
        reused_ramp_stone=reused_ramp_stone,
        reuse_credits=reuse_credits,
        ramp_surface_area_m2=ramp_surface_area_m2,
        ramp_work_area_m2=ramp_work_area_m2,
        recycled_vol=recycled_vol,
        temp_lift_energy_j=temp_lift_energy_j,
        total_temp_vol=total_temp_vol,
        ramp_growth_m3=ramp_growth,
    )
