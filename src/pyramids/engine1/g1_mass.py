"""Gate G1: Mass, volume, parasitic work and spoil-sink closure."""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.closed_form import compute_straight_ramp_volume
from pyramids.bounds.ground_ramp import (
    ABUTTING_RAMPS,
)
from pyramids.bounds.leaning_ramp import LeaningRamp, leaning_ramp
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
    _phase_temp_volume_and_masonry,
)
from pyramids.engine2.quarry import (
    GraniteRamp,
    feeds_phase_above,
    ramp_top_phase,
    reuse_from_course,
    same_ramp_below,
    separate_granite_ramp,
)


@dataclass(frozen=True)
class G1Result:
    """Gate verdict plus the values later gates or the report read."""

    gate_g1: GateResult
    is_meg_incline: bool
    phase_runs: dict[str, tuple[float, float, float, float, bool]]
    tan_pyr_site: float
    meg_ext_wall_z: float
    granite_ramp: GraniteRamp | None  # built only for the granite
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
    ramp_stone_on_lanes_kg: tuple[float, ...]  # by course: stone for the ramp then in use
    leaning_ramps: dict[str, LeaningRamp]  # by phase: ramps that lean on the pyramid but stand on the ground
    block_ramps_kg: float  # all of it, also what is built before a ramp comes into use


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


def _add_growth(
    growth: list[float],
    site: SiteDossier,
    phase: LiftingPhase | None,
    z_from: float,
    stone_m3: float,
    z_to: float | None = None,
) -> None:
    """Spread a ramp's stone over the courses it grows with.

    By height squared for a straight ramp, by height cubed for one that winds round the pyramid but stands on the
    ground (its section grows with height squared), else evenly.
    """
    on_ground = phase is None or phase.edge_type in ABUTTING_RAMPS
    power = 3 if phase is not None and phase.stands_on_ground else 2 if on_ground else 1
    top = z_to if z_to is not None else site.courses[phase.course_end - 1].z_top_m if phase else 0.0
    parts = []
    for c in site.courses:
        lo, hi = max(z_from, min(top, c.z_bottom_m)), max(z_from, min(top, c.z_top_m))
        parts.append(hi**power - lo**power)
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
    first_use: dict[int, int] = {}  # first course that can use a ramp's stone, by its top course
    recycled_by_ramp: dict[str, float] = {}
    in_sink: dict[str, float] = {}  # all phases that use the same heap (v4.20)
    ramp_surface_area_m2 = 0.0
    ramp_work_area_m2 = 0.0  # all ramp surface, wetted or not: room for the earthworks crew
    g1_violations: list[str] = []
    g1_worst_z = 0.0
    g1_worst_course = 1
    g1_min_margin = 1.0
    temp_lift_energy_j = 0.0

    lower_ramp_z_by_face: dict[str, float] = {}
    leaning_ramps: dict[str, LeaningRamp] = {}
    for p in plan.lifting_phases:
        if p.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
            z_p_top = site.courses[p.course_end - 1].z_top_m
            for f in p.active_faces:
                lower_ramp_z_by_face[f] = max(lower_ramp_z_by_face.get(f, 0.0), z_p_top)

    phase_runs: dict[str, tuple[float, float, float, float, bool]] = {}
    ramp_growth = [0.0] * len(site.courses)
    ramp_stone_on_lanes_kg = [0.0] * len(site.courses)
    block_ramps_kg = 0.0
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
            # Only the new layer, at this phase's own width (v4.21)
            lower = phase.model_copy(update={"name": lower.name, "course_end": lower.course_end})
            low_vol, low_mas, low_area = _phase_temp_volume_and_masonry(
                lower, site, primitives, corner, lower_ramp_z_by_face
            )[:3]
            rubble_v -= _rubble_fill_m3(lower, low_vol - low_mas, site, primitives, corner)
            vol, mas_v, surf_a = (
                max(0.0, vol - low_vol),
                max(0.0, mas_v - low_mas),
                max(0.0, surf_a - low_area),
            )
            rubble_v = max(0.0, rubble_v)
            z_from = site.courses[lower.course_end - 1].z_top_m
        if phase.stands_on_ground:
            fed_mid_face = (
                lower_ramp_z_by_face.get(phase.active_faces[0], 0.0) > 0.0 and phase.course_start > 1
            )
            leaning_ramps[phase.name] = leaning_ramp(phase, site, primitives, corner, fed_mid_face)
        leaning_body = leaning_ramps.get(phase.name)
        below = [
            p
            for p in plan.lifting_phases
            if p.course_end < phase.course_start and p.edge_type in ABUTTING_RAMPS
        ]
        if leaning_body is not None and below:
            # What lies below the start of its road comes along the ramp that is already there (v4.24)
            low_v = rubble_v - leaning_body.above_start_m3
            feeder_top_m = site.courses[below[-1].course_end - 1].z_top_m
            _add_growth(ramp_growth, site, None, 0.0, low_v, feeder_top_m)
            low_kg = [0.0] * len(site.courses)
            _add_growth(low_kg, site, None, 0.0, low_v * rho_fill, feeder_top_m)
            for i, kg in enumerate(low_kg):
                ramp_stone_on_lanes_kg[i] += kg
            block_ramps_kg += low_v * rho_fill
            ramp_rubble_vol += low_v
            rubble_v = leaning_body.above_start_m3
            vol_on_lanes = rubble_v
        else:
            vol_on_lanes = vol
        _add_growth(ramp_growth, site, phase, z_from, mas_v + rubble_v)
        # Bricks and timber of a ramp have to come up as well (v4.22)
        built = phase.edge_type in (*ABUTTING_RAMPS, EdgeType.SPIRAL_RAMP, EdgeType.ZIGZAG_RAMP)
        loose_v = max(0.0, vol_on_lanes - mas_v) if built else rubble_v
        if mas_v + loose_v > 0.0:
            own_kg = [0.0] * len(site.courses)
            _add_growth(own_kg, site, phase, z_from, mas_v * ctx.rho_core + loose_v * rho_fill)
            for i in range(phase.course_start - 1, phase.course_end):
                ramp_stone_on_lanes_kg[i] = own_kg[i]
            block_ramps_kg += sum(own_kg)
        total_temp_vol += vol
        ramp_masonry_vol += mas_v
        ramp_rubble_vol += rubble_v
        if phase.stands_on_ground:  # its whole slope is a place to work (v4.24)
            ramp_work_area_m2 += leaning_ramps[phase.name].plan_area_m2
        else:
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
        first_use[whole_ramp.course_end] = reuse_from_course(plan, site, whole_ramp)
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
        in_sink[sink] = in_sink.get(sink, 0.0) + disp
        if disp > 1000.0:
            margin = (sink_cap - in_sink[sink]) / max(sink_cap, 1.0)
            if margin < g1_min_margin:
                g1_min_margin = margin
                g1_worst_z = c_end.z_top_m
                g1_worst_course = c_end.course
            if in_sink[sink] > sink_cap:
                g1_violations.append(
                    soft(
                        f"Phase '{phase.name}': disposed temp fill brings it to {in_sink[sink]:,.0f} m3, over "
                        f"spoil sink '{sink}' capacity ({sink_cap:,.0f} m3)"
                    )
                )

    # Stone in the reused fill, for each ramp as a whole: the 30% limit cuts all its parts alike
    reuse_credits = tuple(
        (first_use[top], recycled_by_top[top] * stone / fill)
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
    granite_ramp = None
    if heaviest_meg is not None and is_meg_incline and mp.grade_tan_theta > 0.0:
        max_meg_z_g1 = max(m.elevation_z_m for m in site.megaliths)
        # For NOVEL_EDGE recessed core spines, compute exact elevation where spine exits the pyramid face
        if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE:
            x_int = max(
                0.0,
                (site.original_height_m - max_meg_z_g1) / max(tan_pyr_site - mp.grade_tan_theta, 0.05),
            )
            z_ext_target = max(0.0, max_meg_z_g1 - mp.grade_tan_theta * x_int)
        else:
            z_ext_target = max_meg_z_g1

        granite_ramp = separate_granite_ramp(plan, site, primitives, corner)
        if granite_ramp is not None:
            meg_ext_wall_z = z_ext_target
            rv_hi = compute_straight_ramp_volume(
                site, primitives, z_ext_target, mp.grade_tan_theta, mp.corridor_width_m, "south", corner
            )
            extra_wall, extra_fill = granite_ramp.extra_stone_m3, granite_ramp.extra_fill_m3
            extra_tot = extra_fill + extra_wall
            total_temp_vol += extra_tot
            ramp_masonry_vol += extra_wall
            if mp.lubricant.startswith("wetted"):
                ramp_surface_area_m2 += rv_hi.run_length_m * mp.corridor_width_m
            ramp_work_area_m2 += rv_hi.run_length_m * mp.corridor_width_m
            ramp_rubble_vol += extra_fill
            _add_growth(ramp_growth, site, None, 0.0, extra_wall + extra_fill, z_ext_target)
            disposed_vol += extra_tot  # the plan declares no reuse for this ramp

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
        granite_ramp=granite_ramp,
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
        ramp_stone_on_lanes_kg=tuple(ramp_stone_on_lanes_kg),
        block_ramps_kg=block_ramps_kg,
        leaning_ramps=leaning_ramps,
    )
