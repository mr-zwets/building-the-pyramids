"""Gate G2: 3D geometric clearance, taper crunch and sightlines."""

from __future__ import annotations

import math
from dataclasses import dataclass
from itertools import combinations

from pyramids.bounds.closed_form import min_corner_turn_pad_m
from pyramids.bounds.ground_ramp import (
    ABUTTING_RAMPS,
    STONE_WALL_TYPES,
    abutting_stone_section,
    ramp_peak_height_m,
    side_width_m,
)
from pyramids.bounds.leaning_ramp import is_round_trip_order
from pyramids.core.conditions import soft
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    GateResult,
    GateStatus,
    LiftingPhase,
    SiteDossier,
)
from pyramids.engine1.g1_mass import G1Result
from pyramids.engine1.gate_common import (
    GateContext,
    _phase_for_course,
    ground_fed_channel_rise_m,
    lever_run_start,
    roads_reaching,
    roads_without_supply,
)
from pyramids.engine1.winding_road import rise_below_m, road_gaps
from pyramids.engine2.quarry import (
    ramp_top_phase,
    road_width_m,
    separate_granite_ramp_top_m,
    stands_beside_granite_ramp,
)
from pyramids.engine2.ramp_kinematics import LANE_CLEARANCE_M, _ramp_channels, corner_pad_m, pad_places


@dataclass(frozen=True)
class G2Result:
    """Gate verdict plus the values later gates or the report read."""

    gate_g2: GateResult


def _ground_ramp_widths(
    ctx: GateContext, top_m: float, grade: float, road_w: float, wall_type: str, face_tan: float
) -> tuple[float, float]:
    """Outer width of a ground ramp at its base and at its top, sides included."""
    if wall_type in STONE_WALL_TYPES:
        sec = abutting_stone_section(top_m, grade, road_w, wall_type, ctx.site, ctx.primitives, ctx.corner)
        return sec.base_width_m, sec.top_width_m
    peak = ramp_peak_height_m(top_m, grade, face_tan)
    side = side_width_m(peak, wall_type, False, ctx.site, ctx.primitives, ctx.corner)
    top_wall = 0.25 * side if wall_type == "tafla_mudbrick_cellular" else 0.0  # wall tops are 1/4 of the base
    return road_w + 2.0 * side, road_w + 2.0 * top_wall


TURNING_RAMPS = (
    EdgeType.SPIRAL_RAMP,
    EdgeType.ZIGZAG_RAMP,
    EdgeType.INTERNAL_RAMP,
    EdgeType.INTEGRATED_EDGE_RAMP,
)

CARRYING_RAMPS = (*ABUTTING_RAMPS, *TURNING_RAMPS)


def _granite_way_up(
    plan: ConstructionPlan, site: SiteDossier, by: EdgeType, up_to_m: float, own_ramp: bool
) -> list[str]:
    """Why the beams cannot travel from the ground to a height by the declared means (empty if they can).

    ``own_ramp``: a ground ramp declared here is built for the granite and charged in G1 if the plan has none.
    """
    mp = plan.megalith_plan
    g2_violations: list[str] = []  # named as in the gate, so the rule audits find these rules too
    raised = [m for m in site.megaliths if m.elevation_z_m > 1.0]
    if up_to_m <= 1.0 or not raised:
        return []
    if by == EdgeType.LEVER_TIER:
        # Same rule as for ordinary blocks: less than half supported tips off the step (v4.17)
        for m in raised:
            step_m = min(
                c.height_m / math.tan(math.radians(min(c.course_slope_deg or site.slope_deg, 80.0)))
                for c in site.courses
                if c.z_bottom_m < min(m.elevation_z_m, up_to_m)
            )
            if step_m < 0.5 * m.width_m:
                g2_violations.append(
                    f"Megalith '{m.id}': levers cannot bring a {m.width_m:.2f} m wide beam up steps of "
                    f"{step_m:.2f} m; less than half of it is supported"
                )
        return g2_violations
    if by in ABUTTING_RAMPS:
        if own_ramp:
            if mp.grade_tan_theta <= 0.0:
                g2_violations.append(f"Granite at z={up_to_m:.1f} m: a flat {by.value} does not climb")
            return g2_violations
        top = max(
            (
                site.courses[p.course_end - 1].z_top_m
                for p in plan.lifting_phases
                if p.edge_type in ABUTTING_RAMPS and road_width_m(p) >= max(m.width_m for m in raised)
            ),
            default=0.0,
        )
        if top < up_to_m - 1.0:
            g2_violations.append(
                f"Granite is handed over at z={up_to_m:.1f} m, but the ground ramps wide enough for it end at {top:.1f} m"
            )
        return g2_violations
    # A beam is brought in over the course it stands on
    way = [p for p in plan.lifting_phases if site.courses[p.course_start - 1].z_bottom_m < up_to_m - 1.0]
    reach = site.courses[way[-1].course_end - 1].z_top_m
    if way[-1].edge_type != by or reach < up_to_m - 1.0:
        g2_violations.append(f"Granite at z={up_to_m:.1f} m: the plan has no {by.value} that reaches it")
        return g2_violations
    for p in way:
        if p.edge_type != by and p.edge_type not in CARRYING_RAMPS:
            g2_violations.append(
                f"Granite cannot pass phase '{p.name}': a {p.edge_type.value} does not carry the beams"
            )
            continue
        if p.edge_type not in CARRYING_RAMPS:
            continue
        road_m = max(1, p.lanes_up + p.lanes_down) * p.lane_width_m
        if p.edge_type in ABUTTING_RAMPS:  # parallel tracks of a ground ramp lie side by side
            road_m *= p.parallel_tracks_per_face
        # corridor_width_m belongs to the last lift; a ramp that only delivers must at least hold the beam
        need_road_m = mp.corridor_width_m if own_ramp else max(m.width_m for m in raised)
        if need_road_m > road_m + 1e-6:
            g2_violations.append(
                f"Granite needs {need_road_m:.1f} m of width on phase '{p.name}', which is {road_m:.1f} m wide"
            )
        if own_ramp and mp.grade_tan_theta < p.grade_tan_theta - 0.005:
            g2_violations.append(
                f"Granite uses phase '{p.name}' at grade {mp.grade_tan_theta:.3f}, but that ramp is built at "
                f"{p.grade_tan_theta:.3f}"
            )
        if p.edge_type not in TURNING_RAMPS:
            continue
        if own_ramp and not mp.has_90deg_turns:
            g2_violations.append(f"Granite turns corners on phase '{p.name}', but has_90deg_turns is false")
        z_from = site.courses[p.course_start - 1].z_bottom_m
        for m in raised:
            if m.elevation_z_m <= z_from + 1.0:
                continue
            need_m = min_corner_turn_pad_m(m.length_m, m.width_m, 0.75)
            if p.corner_turn_pad_m < need_m:
                g2_violations.append(
                    soft(
                        f"Megalith '{m.id}' needs {need_m:.1f} m to turn on phase '{p.name}', whose corner pads "
                        f"are {p.corner_turn_pad_m:.1f} m",
                        hard_if=p.corner_turn_pad_m < min_corner_turn_pad_m(m.length_m, m.width_m, 0.0),
                    )
                )
    return g2_violations


def granite_delivery(plan: ConstructionPlan, site: SiteDossier) -> tuple[EdgeType, float, float] | None:
    """The ramp that brings the granite to a counterweight or machine: (type, steepest slope, narrowest road)."""
    mp = plan.megalith_plan
    if mp.final_lift_mechanism not in (EdgeType.COUNTERWEIGHT, EdgeType.NOVEL_EDGE):
        return None
    up_to_m = min(mp.handover_elevation_m, max((m.elevation_z_m for m in site.megaliths), default=0.0))
    by = mp.delivery_mechanism
    if up_to_m <= 1.0 or by not in CARRYING_RAMPS:
        return None
    if by in ABUTTING_RAMPS:
        wide_m = max(m.width_m for m in site.megaliths)
        ramps = [
            p
            for p in plan.lifting_phases
            if p.edge_type in ABUTTING_RAMPS
            and site.courses[p.course_end - 1].z_top_m >= up_to_m - 1.0
            and road_width_m(p) >= wide_m
        ]
        way = [min(ramps, key=lambda p: p.grade_tan_theta)] if ramps else []
    else:
        way = [
            p
            for p in plan.lifting_phases
            if p.edge_type in CARRYING_RAMPS and site.courses[p.course_start - 1].z_bottom_m < up_to_m - 1.0
        ]
    if not way:
        return None  # already reported as a gap in the route
    roads_m = [
        road_width_m(p)
        if p.edge_type in ABUTTING_RAMPS
        else max(1, p.lanes_up + p.lanes_down) * p.lane_width_m
        for p in way
    ]
    steepest = max(way, key=lambda p: p.grade_tan_theta)
    if (
        mp.final_lift_mechanism == EdgeType.NOVEL_EDGE
        and not plan.granite_rises_with_building  # straight up: its own slope means nothing (v4.30)
        and 0.0 < mp.grade_tan_theta <= steepest.grade_tan_theta
        and (by in ABUTTING_RAMPS or separate_granite_ramp_top_m(plan, site) > 0.0)  # v4.23
    ):
        return None  # a machine on its own slope is already checked all the way from the ground
    return steepest.edge_type, steepest.grade_tan_theta, min(roads_m)


def _granite_route_gaps(plan: ConstructionPlan, site: SiteDossier) -> list[str]:
    """Follow the granite from the ground to its place, or to the machine that lifts it the rest of the way."""
    mp = plan.megalith_plan
    if mp.final_lift_mechanism in (EdgeType.COUNTERWEIGHT, EdgeType.NOVEL_EDGE):
        return _granite_way_up(plan, site, mp.delivery_mechanism, mp.handover_elevation_m, own_ramp=False)
    top = max((m.elevation_z_m for m in site.megaliths), default=0.0)
    return _granite_way_up(plan, site, mp.final_lift_mechanism, top, own_ramp=True)


def evaluate_g2(ctx: GateContext, g1: G1Result) -> G2Result:
    """3D geometric clearance, taper crunch and sightlines."""
    site = ctx.site
    plan = ctx.plan
    ec = ctx.ec
    heaviest_meg = ctx.heaviest_meg
    mp = ctx.mp
    rho_core = ctx.rho_core
    is_meg_incline = g1.is_meg_incline
    phase_runs = g1.phase_runs
    tan_pyr_site = g1.tan_pyr_site

    # =========================================================================
    # GATE G2: 3D Geometric Clearance, Taper Crunch & Sightlines
    # =========================================================================
    g2_violations: list[str] = []
    g2_min_margin = 5.0
    g2_worst_z = 0.0
    g2_worst_course = 1

    ramp_base_width_by_face: dict[str, float] = {}
    ramp_parts: dict[str, tuple[float, float, float]] = {}  # base width, top width, deck
    side_by_side: dict[str, list[tuple[LiftingPhase | None, float, float, float]]] = {}
    ground_ramps: list[tuple[str, float, float, float, int]] = []  # name, base, top width, top height, course
    gaps = road_gaps(plan, site, tan_pyr_site, ec.ier_min_vertical_pitch_m.central)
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
        blk_w = c_start.turning_width_m
        if phase.edge_type in (
            EdgeType.SPIRAL_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.INTERNAL_RAMP,
            EdgeType.INTEGRATED_EDGE_RAMP,
        ):
            sledge_l = max(blk_l, ec.sledge_length_m.central)
            req_pad = min_corner_turn_pad_m(sledge_l, blk_w, margin_m=ec.turn_box_margin_m.central)
            pad_margin = (phase.corner_turn_pad_m - req_pad) / req_pad
            if pad_margin < g2_min_margin:
                g2_min_margin = pad_margin
                g2_worst_z = c_end.z_top_m
                g2_worst_course = c_end.course
            if phase.corner_turn_pad_m < req_pad:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': corner turn pad {phase.corner_turn_pad_m:.2f} m "
                        f"< required {req_pad:.2f} m for {sledge_l:.1f}x{blk_w:.1f} m sledge",
                        hard_if=phase.corner_turn_pad_m
                        < min_corner_turn_pad_m(sledge_l, blk_w, margin_m=0.0),
                    )
                )

            teams = min(
                phase.lanes_up,
                pad_places(phase, c_start, ec.sledge_length_m.central, ec.turn_box_margin_m.central),
            )
            if teams > 1:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': {teams} sledges with their rope teams turn at the same time on one "
                        f"corner pad ({phase.corner_turn_pad_m:.1f} m); no trial of this is known"
                    )
                )

            if phase.corner_turn_pad_m > 0.5 * c_end.side_length_m:
                g2_violations.append(
                    f"Phase '{phase.name}': corner turn pad {phase.corner_turn_pad_m:.1f} m takes more than half "
                    f"the {c_end.side_length_m:.1f} m side at Course {c_end.course}"
                )

        if phase.edge_type in TURNING_RAMPS and (short := roads_without_supply(plan, phase)):
            g2_violations.append(
                soft(
                    f"Phase '{phase.name}': {short} of its roads start on a side where no blocks arrive; the level "
                    f"road round the pyramid that this needs is not designed or charged"
                )
            )
        if phase.edge_type == EdgeType.LEVER_TIER:
            arrive = roads_reaching(plan, lever_run_start(plan, phase))[1]
            if not set(phase.active_faces) & arrive:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': no blocks arrive on the sides of these levers; the level road round "
                        f"the pyramid that this needs is not designed or charged"
                    )
                )
        if phase.edge_type == EdgeType.INTERNAL_RAMP:
            tunnel_m = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
            g2_violations.append(
                soft(
                    f"Phase '{phase.name}': the roof over the {tunnel_m:.1f} m wide tunnel and its "
                    f"{phase.corner_turn_pad_m:.1f} m corner rooms is not designed or checked"
                )
            )
        if phase.edge_type == EdgeType.WATER_LOCK:
            g2_violations.append(
                soft(
                    f"Phase '{phase.name}': no trial of lifting building stone in water locks is known; "
                    f"gates, floats and leakage are not designed or checked"
                )
            )

        # A block has to fit its lane
        if phase.edge_type != EdgeType.LEVER_TIER:
            lane_margin = (phase.lane_width_m - blk_w - LANE_CLEARANCE_M) / blk_w
            if lane_margin < g2_min_margin:
                g2_min_margin = lane_margin
                g2_worst_z = c_end.z_top_m
                g2_worst_course = c_end.course
            if lane_margin < 0.0:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': lane {phase.lane_width_m:.2f} m is too narrow for a "
                        f"{blk_w:.2f} m block with {LANE_CLEARANCE_M:.1f} m to spare",
                        hard_if=phase.lane_width_m < blk_w,
                    )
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
                    soft(
                        f"Phase '{phase.name}': zigzag hairpin collapse at Course {c_end.course} "
                        f"(face {top_side:.1f} m - 2x{phase.corner_turn_pad_m:.1f} m pads = "
                        f"{avail_straight:.1f} m < 12.0 m minimum straight ramp)",
                        hard_if=avail_straight <= 0.0,
                    )
                )

            # Each leg must rise by at least the height of the ramp body below it, or stacked legs overlap
            leg_rise = avail_straight * phase.grade_tan_theta
            leg_body = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m * tan_pyr_site
            if phase.course_end > phase.course_start and avail_straight >= 12.0:
                leg_margin = (leg_rise - leg_body) / max(leg_body, 1.0)
                total_rise = c_end.z_top_m - c_start.z_bottom_m
                if total_rise > leg_rise:  # a single leg has nothing to overlap
                    if leg_margin < g2_min_margin:
                        g2_min_margin = leg_margin
                        g2_worst_z = c_end.z_top_m
                        g2_worst_course = c_end.course
                    if leg_rise < leg_body:
                        g2_violations.append(
                            f"Phase '{phase.name}': hairpin legs rise {leg_rise:.2f} m at Course "
                            f"{c_end.course} < {leg_body:.2f} m ramp body height (stacked legs overlap)"
                        )

        # Outer width of a ground-standing ramp, sides included, against the face it leans on
        if phase.edge_type in ABUTTING_RAMPS:
            road_w = (
                max(1, phase.lanes_up + phase.lanes_down)
                * phase.lane_width_m
                * phase.parallel_tracks_per_face
            )
            base_w, top_w = _ground_ramp_widths(
                ctx, c_end.z_top_m, phase.grade_tan_theta, road_w, phase.retaining_wall_type, tan_pyr_site
            )
            for face in phase.active_faces:
                ramp_base_width_by_face[face] = max(ramp_base_width_by_face.get(face, 0.0), base_w)
            ground_ramps.append((f"Phase '{phase.name}'", base_w, top_w, c_end.z_top_m, c_end.course))
            whole = ramp_top_phase(plan, phase)
            low_base, low_top, low_deck = ramp_parts.get(whole.name, (0.0, 0.0, math.inf))
            if base_w > low_base:  # the widest part of the whole ramp stands on the ground (v4.22)
                low_base = base_w
            if c_end.side_length_m - top_w < low_deck - low_top:
                low_top, low_deck = top_w, c_end.side_length_m
            ramp_parts[whole.name] = (low_base, low_top, low_deck)
            if whole == phase:
                for face in phase.active_faces:
                    side_by_side.setdefault(face, []).append((phase, *ramp_parts[whole.name]))

        # SPIRAL_RAMP topology & multi-helix vertical clearance (v2.4):
        # Continuous 90-deg spiral MUST wrap all 4 faces (open-face requires zigzag_ramp 180-deg hairpins!)
        body = g1.leaning_ramps.get(phase.name)
        if body is not None:  # it covers everything below its road, so each side can be used once (v4.24)
            if not is_round_trip_order(list(phase.active_faces)):
                g2_violations.append(
                    f"Phase '{phase.name}': the sides of a leaning ramp must follow each other round the pyramid"
                )
            if body.missing_m > 0.0:
                g2_violations.append(
                    f"Phase '{phase.name}': {body.missing_m:.0f} m of its road do not fit on the sides given"
                )
            for side_name, foot_m in body.foot_by_face.items():
                room_m = {str(f): m for f, m in site.plateau.max_ramp_run_by_face_m.items()}[side_name]
                g2_min_margin = min(g2_min_margin, (room_m - foot_m) / room_m)
                if foot_m > room_m:
                    g2_violations.append(
                        f"Phase '{phase.name}': its foot lies {foot_m:.0f} m out on the {side_name} side, "
                        f"past the edge of the plateau ({room_m:.0f} m)"
                    )
            arrive = roads_reaching(plan, phase.course_start)[1]
            if phase.active_faces[0] not in arrive:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': starts on the {phase.active_faces[0]} side, where no blocks arrive; "
                        f"the level road round the pyramid that this needs is not designed or charged"
                    )
                )
        elif phase.edge_type == EdgeType.SPIRAL_RAMP and len(phase.active_faces) < 4:
            g2_violations.append(
                f"Phase '{phase.name}': continuous 90-deg spiral_ramp requires all 4 faces "
                f"(got {len(phase.active_faces)}; use zigzag_ramp for open-face 180-deg switchbacks)"
            )

        # Summit taper width & helical wrap vertical-pitch check (v2.7: WATER_LOCK no longer exempted!)
        req_width = (
            max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m * phase.parallel_tracks_per_face
        )
        if phase.edge_type != EdgeType.LEVER_TIER:
            check_c = c_end  # the narrowest course of the phase
            width_cap = check_c.side_length_m * 0.90
            width_margin = (width_cap - req_width) / max(req_width, 1.0)
            if width_margin < g2_min_margin:
                g2_min_margin = width_margin
                g2_worst_z = check_c.z_top_m
                g2_worst_course = check_c.course
            if req_width > width_cap:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': track/ramp width {req_width:.1f} m exceeds "
                        f"Course {check_c.course} usable face width {width_cap:.1f} m",
                        hard_if=req_width > check_c.side_length_m,
                    )
                )
            if phase.edge_type == EdgeType.SPIRAL_RAMP and body is None:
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
            elif phase.edge_type in (EdgeType.INTEGRATED_EDGE_RAMP, EdgeType.INTERNAL_RAMP):
                # An edge ramp is an open-air channel (Rosell Roig, arXiv:2511.06112: "an open-air channel
                # formed by temporarily omitting perimeter blocks"), so a channel of width w leaves a back
                # wall w * tan(face slope) high and the next road above must clear it, at a corner the wall
                # behind the pad. A tunnel only needs headroom (its roof is not checked). The road is followed
                # from every course to where it passes above itself, level on its pads (v4.26).
                clear_m = corner_pad_m(phase) * tan_pyr_site
                for above in gaps.get(phase.name, []):
                    pitch_margin = (above.rise_m - above.needed_m) / max(above.needed_m, 1.0)
                    if pitch_margin < g2_min_margin:
                        g2_min_margin = pitch_margin
                        g2_worst_z = site.courses[above.course - 1].z_top_m
                        g2_worst_course = above.course
                close = [x for x in gaps.get(phase.name, []) if x.rise_m < x.needed_m]
                if close:
                    tightest = min(close, key=lambda x: x.rise_m - x.needed_m)
                    g2_violations.append(
                        soft(
                            f"Phase '{phase.name}': {phase.edge_type.value} vertical pitch {tightest.rise_m:.2f} m "
                            f"at Course {tightest.course} < required {tightest.needed_m:.2f} m, first at Course "
                            f"{close[0].course} (channels overlap)",
                            hard_if=phase.edge_type == EdgeType.INTEGRATED_EDGE_RAMP
                            and tightest.rise_m < clear_m,
                        )
                    )
                # Opposite recessed channels cannot overlap across the pyramid core. With several channels the
                # opposite road is at the same height. A single one passes there half a turn lower: what is left
                # of an open channel at this height is narrower by that rise, a tunnel is out of the way (v4.25)
                opposite_m = req_width
                if _ramp_channels(phase) == 1:
                    half_turn_m = rise_below_m(phase, check_c.side_length_m, 2, tan_pyr_site)
                    if phase.edge_type == EdgeType.INTEGRATED_EDGE_RAMP:
                        opposite_m = max(0.0, req_width - half_turn_m / tan_pyr_site)
                    elif half_turn_m >= ec.ier_min_vertical_pitch_m.central:
                        opposite_m = 0.0
                if req_width + opposite_m > check_c.side_length_m:
                    g2_violations.append(
                        f"Phase '{phase.name}': opposite-face channels ({req_width:.1f} + {opposite_m:.1f} m = "
                        f"{req_width + opposite_m:.1f} m) collide across Course {check_c.course} core width "
                        f"({check_c.side_length_m:.1f} m)"
                    )

        # A machine's line must be at least as wide as the machine it declares
        if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
            device_w = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params.lane_width_m
            if phase.lanes_up * phase.parallel_tracks_per_face > 1 and phase.lane_width_m < device_w - 1e-6:
                g2_min_margin = min(g2_min_margin, (phase.lane_width_m - device_w) / device_w)
                g2_violations.append(
                    f"Phase '{phase.name}': lines are {phase.lane_width_m:.1f} m apart but the declared device "
                    f"is {device_w:.1f} m wide (neighbouring stations collide)"
                )

        # Ledge depth check for step-by-step levers (v3.2: enforce real step-tread width vs block depth
        # + crew footing below the top 20% summit cap; short summit caps allow temporary apex cribbing!)
        climbs_steps = phase.edge_type == EdgeType.LEVER_TIER or (
            phase.edge_type == EdgeType.NOVEL_EDGE
            and phase.novel_assumption_ref is not None
            and plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params.drive_mode
            in ("gantry_crane", "lever_inching")
            and phase.grade_tan_theta >= tan_pyr_site - 0.02
        )
        if climbs_steps:
            # Each course's own slope, for monuments whose slope changes (Bent Pyramid)
            steps = {
                c.course: c.height_m / math.tan(math.radians(min(c.course_slope_deg or site.slope_deg, 80.0)))
                for c in site.courses[phase.course_start - 1 : phase.course_end]
            }
            min_step_w = min(steps.values())
            # A block resting on less than half its depth tips off the step unless something holds it
            rho_block = site.core_density_kg_m3.central
            shares = [
                (steps[c.course] / c.block_depth_m(rho_block), c.course)
                for c in site.courses[phase.course_start - 1 : phase.course_end]
            ]
            share, worst = min(shares)
            if share < 0.5:
                n_tip = sum(s < 0.5 for s, _ in shares)
                if not phase.step_staging.strip():
                    g2_min_margin = min(g2_min_margin, share / 0.5 - 1.0)
                    g2_worst_z = site.courses[worst - 1].z_bottom_m
                    g2_worst_course = worst
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': on {n_tip} steps less than half of the block's depth is supported "
                        f"(worst {share * 100:.0f}% at Course {worst}), so it tips off without step_staging",
                        hard_if=phase.edge_type == EdgeType.LEVER_TIER and not phase.step_staging.strip(),
                    )
                )
            if phase.edge_type != EdgeType.LEVER_TIER:
                continue
            c_bot_z = site.courses[phase.course_start - 1].z_bottom_m
            is_summit_cap = c_bot_z >= ec.summit_cap_height_frac.central * site.original_height_m
            if is_summit_cap and min_step_w < 1.05:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': levers work from steps only {min_step_w:.2f} m deep "
                        f"(the scaffolding this needs is not designed or charged)"
                    )
                )
            if not is_summit_cap:
                max_blk_d = max(
                    (site.courses[c - 1].typical_block_mass_kg / rho_core) ** (1.0 / 3.0)
                    for c in range(phase.course_start, phase.course_end + 1)
                )
                req_ledge_m = max(1.05, max_blk_d * 0.90)
                if min_step_w < req_ledge_m:
                    g2_violations.append(
                        soft(
                            f"Phase '{phase.name}': levers work from steps only {min_step_w:.2f} m deep "
                            f"(the scaffolding this needs is not designed or charged)"
                        )
                    )
            elif min_step_w < ec.summit_min_step_width_m.central:
                g2_violations.append(
                    soft(
                        f"Phase '{phase.name}': upper course step width {min_step_w:.2f} m too narrow "
                        f"for summit lever staging"
                    )
                )

    if g1.granite_ramp is not None:
        granite_top, section = g1.granite_ramp.top_m, g1.granite_ramp.section
        base_w, top_w = section.base_width_m, section.top_width_m
        ramp_base_width_by_face["south"] = max(ramp_base_width_by_face.get("south", 0.0), base_w)
        top_course = min(
            (c.course for c in site.courses if c.z_top_m >= granite_top), default=len(site.courses)
        )
        ground_ramps.append(("Granite ramp", base_w, top_w, granite_top, top_course))
        side_by_side.setdefault("south", []).append(
            (None, base_w, top_w, site.courses[top_course - 1].side_length_m)
        )
    # Two ramps on one side: each may stand off centre only as far as its own deck is wider than the ramp (v4.21)
    for side_name, ramps in side_by_side.items():
        for (one, base_1, top_1, deck_1), (two, base_2, top_2, deck_2) in combinations(ramps, 2):
            blocks_ramp = two if one is None else one if two is None else None
            if blocks_ramp is not None and not stands_beside_granite_ramp(plan, site, blocks_ramp):
                continue  # the granite's ramp is an extension of this one
            apart_m = 0.5 * (max(0.0, deck_1 - top_1) + max(0.0, deck_2 - top_2))
            if 0.5 * (base_1 + base_2) > apart_m:
                names = " and ".join(f"'{p.name}'" if p else "the granite's ramp" for p in (one, two))
                g2_violations.append(
                    soft(
                        f"Ramps {names} on the {side_name} side overlap by "
                        f"{0.5 * (base_1 + base_2) - apart_m:.0f} m at the ground"
                    )
                )
    for name, base_w, top_w, z_r, course in ground_ramps:
        side = site.courses[course - 1].side_length_m
        for label, need, have, z_at in (
            ("top", top_w, 0.90 * side, z_r),
            ("base", base_w, 0.90 * site.courses[0].side_length_m, 0.0),
        ):
            fit_margin = (have - need) / max(need, 1.0)
            if fit_margin < g2_min_margin:
                g2_min_margin = fit_margin
                g2_worst_z = z_at
                g2_worst_course = course if label == "top" else 1
            if need > have:
                g2_violations.append(
                    soft(
                        f"{name}: ramp with side walls is {need:.1f} m wide at its {label}, "
                        f"wider than the usable face ({have:.1f} m)",
                        hard_if=label == "top" and need > side,
                    )
                )

    # An open channel that replaces a dismantled ramp must climb from the ground without crossing the ramp
    channel_rise = ground_fed_channel_rise_m(plan, site)
    if channel_rise > 0.0:
        first = next(p for p in plan.lifting_phases if p.edge_type == EdgeType.INTEGRATED_EDGE_RAMP)
        side_mean = 0.5 * (site.courses[0].side_length_m + site.deck_side_m(channel_rise))
        n_ch = _ramp_channels(first)
        # channels follow each other at the distance that gives each its own back-wall height
        channel_w = max(1, first.lanes_up + first.lanes_down) * first.lane_width_m
        spacing = channel_w * tan_pyr_site / first.grade_tan_theta
        arc_need = channel_rise / first.grade_tan_theta + (n_ch - 1) * spacing
        arc_free = 4.0 * side_mean - max(ramp_base_width_by_face.values(), default=0.0)
        arc_margin = (arc_free - arc_need) / arc_need
        if arc_margin < g2_min_margin:
            g2_min_margin = arc_margin
            g2_worst_z = channel_rise
        if arc_need > arc_free:
            g2_violations.append(
                f"Phase '{first.name}': the reused lower ramp must be replaced by {n_ch} channel(s) from the "
                f"ground, needing {arc_need:.0f} m of perimeter with {arc_free:.0f} m free (channel cuts the ramp)"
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
                    soft(
                        f"Megalith '{meg.id}' 90-deg turn pad {mp.turn_pad_width_m:.2f} m < required "
                        f"{req_meg_pad:.2f} m for {meg.length_m:.1f} m monolith",
                        hard_if=mp.turn_pad_width_m < min_corner_turn_pad_m(meg.length_m, meg.width_m, 0.0),
                    )
                )
        if mp.corridor_width_m < meg.width_m + 1.0:
            g2_violations.append(
                soft(
                    f"Megalith '{meg.id}' corridor width {mp.corridor_width_m:.2f} m too tight for "
                    f"{meg.width_m:.2f} m wide monolith + clearance",
                    hard_if=mp.corridor_width_m < meg.width_m,
                )
            )
        meg_face_w = site.deck_side_m(meg.elevation_z_m)
        if meg_face_w > 0.0 and mp.corridor_width_m > meg_face_w * 0.85:
            g2_violations.append(
                soft(
                    f"Megalith '{meg.id}' corridor width {mp.corridor_width_m:.1f} m exceeds usable face "
                    f"width {meg_face_w * 0.85:.1f} m at z={meg.elevation_z_m:.1f} m",
                    hard_if=mp.corridor_width_m > meg_face_w,
                )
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
                    soft(
                        f"Megalith '{meg.id}' Grand Gallery counterweight handover z={mp.handover_elevation_m:.1f} m "
                        f"< 41.5 m: real Grand Gallery begins north of center (z=21.3 m), rises southward at 26.2 deg, "
                        f"and terminates at z=42.9 m (21.6 m below Campbell's chevrons); cannot couple a low South "
                        f"ramp straight through the gallery without spatial collision or internal core tunneling"
                    )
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
                        soft(
                            f"Upper monolith '{meg.id}' at z={meg.elevation_z_m:.1f} m sits above "
                            f"megalith handover ({mp.handover_elevation_m:.1f} m) and cannot navigate "
                            f"phase '{cov_phase.name}' turn pad ({cov_phase.corner_turn_pad_m:.2f} m < "
                            f"{req_cov_pad:.2f} m required)",
                            hard_if=cov_phase.corner_turn_pad_m
                            < min_corner_turn_pad_m(meg.length_m, meg.width_m, 0.0),
                        )
                    )

    route_gaps = _granite_route_gaps(plan, site)
    if route_gaps:
        g2_min_margin = min(g2_min_margin, -1.0)
        g2_violations.extend(route_gaps)

    # Bridging over Grand Gallery trench (only on sites that have one!)
    if site.has_grand_gallery and not mp.bridging_over_grand_gallery:
        g2_violations.append(soft("Plan omits temporary bridging/shoring across open Grand Gallery trench"))

    sf = plan.surveying_and_finishing
    if sf.corners_kept_exposed == 0 and not sf.has_internal_or_notched_sightlines:
        g2_violations.append(
            soft("All 4 monument corners occluded with no notched or internal surveying sightline protocol")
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

    return G2Result(
        gate_g2=gate_g2,
    )
