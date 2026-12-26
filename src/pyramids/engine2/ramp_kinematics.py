"""Ramp lane counts, friction and headways shared by Engine 1 (G2, G5, G6), the Micro-DES and shocks.

Kept apart from the gates so that both engines use one definition and neither imports the other.
"""

from __future__ import annotations

import math
from dataclasses import dataclass, replace

from pyramids.bounds.closed_form import HaulForceBound, min_corner_turn_pad_m
from pyramids.core.schemas import (
    ConstructionPlan,
    CornerLiteral,
    CourseSpec,
    EdgeType,
    LiftingPhase,
    PrimitiveSet,
)
from pyramids.engine2.supply import labor_regime_factors

Corner = CornerLiteral

KINEMATIC_RAMPS = (
    EdgeType.STRAIGHT_RAMP,
    EdgeType.HATNUB_RAMP,
    EdgeType.SPIRAL_RAMP,
    EdgeType.INTEGRATED_EDGE_RAMP,
    EdgeType.ZIGZAG_RAMP,
    EdgeType.INTERNAL_RAMP,
)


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
    if lubricant == "rolling_block":
        return primitives.rolling_block_mu.pick(corner)
    if lubricant == "rolling_wood" and edge_type != EdgeType.ROLLING_CRADLE:
        return primitives.roller_mu_ramp.pick(corner)
    if edge_type == EdgeType.ROLLING_CRADLE:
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


def hauls_directly(plan: ConstructionPlan, novel_ref: str | None) -> bool:
    """True for a novel machine that people pull directly, so it has no drive with its own efficiency."""
    return novel_ref is not None and (
        plan.get_novel_assumption(novel_ref).quantitative_params.drive_mode == "direct_haul"
    )


def redirection_force_factor(
    redirection: str,
    edge_type: EdgeType,
    primitives: PrimitiveSet,
    corner: Corner,
    direct_haul: bool = False,
) -> float:
    """How much harder a crew pulls because its rope turns round a post or sheave.

    Half a turn over the crest for face tracks and novel machines, a quarter turn elsewhere, as in the rope
    check. Counterweights and novel machines with their own drive already carry their own efficiency.
    """
    own_drive = edge_type == EdgeType.COUNTERWEIGHT or (edge_type == EdgeType.NOVEL_EDGE and not direct_haul)
    if redirection == "none" or own_drive:
        return 1.0
    wrap = math.pi if edge_type in (EdgeType.FLANK_TRACK, EdgeType.NOVEL_EDGE) else math.pi / 2.0
    return _rope_capstan_multiplier(redirection, primitives, corner, wrap)


def _ramp_channels(phase: LiftingPhase) -> int:
    """Independent ramp channels in a phase.

    One spiral or internal helix wraps all four faces, so it counts once per parallel track, not once per
    face. Every other edge type has a separate channel on each active face.
    """
    if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTERNAL_RAMP):
        return phase.parallel_tracks_per_face
    return len(phase.active_faces) * phase.parallel_tracks_per_face


def pad_places(phase: LiftingPhase, course: CourseSpec, sledge_length_m: float, margin_m: float) -> int:
    """Sledges that can turn at the same time on one channel's corner pad.

    Each needs its own turning box, side by side. Placed diagonally two loose sledges fit in less, but then the
    outer rope team has to walk in the lane for the empty sledges (v4.18).
    """
    length_m = max(course.typical_block_length_m, sledge_length_m)
    box_m = min_corner_turn_pad_m(length_m, course.turning_width_m, margin_m)
    return max(1, int(corner_pad_m(phase) / box_m + 1e-9))


LANE_CLEARANCE_M = 0.2  # unsourced


def wet_clay_grip(grade: float) -> float:
    """Share of a hauler's pull that wet clay without steps can take on a slope above 12%."""
    return max(0.45, 1.0 - 3.5 * (grade - 0.12)) if grade > 0.12 else 1.0


@dataclass(frozen=True)
class CrewRoom:
    """Files of people side by side in one lane, and how well they stand on average."""

    files: int
    on_steps: int
    grip: float


def stepped_lane(width_m: float, load_width_m: float, grade: float, wet: bool, file_m: float) -> CrewRoom:
    """A lane of a stepped ramp: a strip for the sledge in the middle, steps on both sides (v4.27, v4.28)."""
    strip_m = min(width_m, load_width_m + LANE_CLEARANCE_M)
    files = max(1, int(width_m / file_m + 1e-9))  # they fill the lane, as on any other ramp
    on_steps = min(files, 2 * int((width_m - strip_m) / 2.0 / file_m + 1e-9))  # partly on the steps slips
    grip = wet_clay_grip(grade) if wet else 1.0
    return CrewRoom(files, on_steps, (on_steps + (files - on_steps) * grip) / files)


def crew_room(phase: LiftingPhase, grade: float, load_width_m: float, file_m: float) -> CrewRoom:
    if phase.edge_type == EdgeType.HATNUB_RAMP:
        wet = phase.lubricant == "wetted_tafla_sleepers"
        return stepped_lane(phase.lane_width_m, load_width_m, grade, wet, file_m)
    return CrewRoom(max(1, int(phase.lane_width_m / file_m)), 0, footing_factor(phase, grade))


def rope_over_block(phase: LiftingPhase) -> float:
    """A rope over the top of a rolling block halves the pull; its crew walks twice as far (v4.29)."""
    return 2.0 if phase.lubricant == "rolling_block" else 1.0


def shared_by_rope(
    hf: HaulForceBound, share: float, primitives: PrimitiveSet, corner: Corner
) -> HaulForceBound:
    """The same haul with its pull divided by ``share``."""
    if share == 1.0:
        return hf
    steady, breakaway = hf.steady_pull_n / share, hf.breakaway_pull_n / share
    return replace(
        hf,
        steady_pull_n=steady,
        breakaway_pull_n=breakaway,
        design_pull_n=hf.design_pull_n / share,
        human_haulers_steady=max(1, math.ceil(steady / primitives.human_sustained_pull_n.pick(corner))),
        human_haulers_breakaway=max(1, math.ceil(breakaway / primitives.human_peak_pull_n.pick(corner))),
    )


def road_width_of(phase: LiftingPhase) -> float:
    """One road with all its lanes."""
    return max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m


def corner_pad_m(phase: LiftingPhase) -> float:
    """Side of the corner pad. In an open road or tunnel it is never narrower than the road (v4.26, v4.27)."""
    if phase.edge_type in (EdgeType.INTEGRATED_EDGE_RAMP, EdgeType.INTERNAL_RAMP):
        return max(road_width_of(phase), phase.corner_turn_pad_m)
    return phase.corner_turn_pad_m


def footing_factor(phase: LiftingPhase, grade: float) -> float:
    """Grip on ramps without steps; a stepped ramp is worked out per lane in ``crew_room``."""
    if (
        phase.edge_type
        in (
            EdgeType.STRAIGHT_RAMP,
            EdgeType.SPIRAL_RAMP,
            EdgeType.ZIGZAG_RAMP,
            EdgeType.INTEGRATED_EDGE_RAMP,
        )
        and phase.lubricant == "wetted_tafla_sleepers"
    ):
        return wet_clay_grip(grade)
    return 1.0


def face_track_headway_s(
    path_m: float, theta: float, hardened: bool, power_multiplier: float, floor_s: float
) -> float:
    """Seconds between loads on one track up the face: loading, then up and back at hoisting speed."""
    speed = 1.5 if hardened else min(0.45, 0.18 / max(math.sin(theta), 0.15)) * power_multiplier
    return max(floor_s, 90.0 + 2.0 * path_m / max(speed, 0.08))


@dataclass(frozen=True)
class HaulTrip:
    """One loaded sledge on one ramp lane."""

    crew: int
    speed_m_s: float
    team_length_m: float  # with the free road a rolling block needs ahead of it
    empty_length_m: float  # on the way back
    turn_s: float  # one bend; 0 on a ramp without bends


def haul_trip(
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    phase: LiftingPhase,
    course: CourseSpec,
    mu_k: float,
    corner: Corner,
) -> HaulTrip:
    """Crew, speed, length and turning time of a loaded sledge. Sets both the pace and the headcount."""
    block_kg = course.typical_block_mass_kg
    ec = primitives.engine
    g = primitives.gravity_m_s2.pick(corner)
    theta = math.atan(phase.grade_tan_theta)
    power_w = (
        primitives.human_sustained_power_w.pick(corner)
        * labor_regime_factors(plan.disputed_assumptions.labor_regime).power_multiplier
    )
    # Worker power conservation: P_w = v_haul * (F_pull_per_worker + m_human * g * sin(theta))
    drag_n = block_kg * g * (math.sin(theta) + mu_k * math.cos(theta))
    drag_n *= redirection_force_factor(phase.rope_redirection, phase.edge_type, primitives, corner)
    walk = rope_over_block(phase)  # metres the crew walks per metre of the block
    drag_n /= walk
    pull_n = primitives.human_sustained_pull_n.pick(corner)
    room = crew_room(phase, phase.grade_tan_theta, course.turning_width_m, ec.hauler_file_pitch_m.central)
    n_firm = max(4, math.ceil(drag_n / max(pull_n, 50.0)))
    n_crew = max(4, math.ceil(drag_n / max(pull_n * room.grip, 50.0)))
    # Extra people against slipping do not make the sledge faster (v4.22)
    v_ms = min(
        ec.max_haul_speed_m_s.central,
        power_w / max(drag_n / n_firm + ec.hauler_body_mass_kg.central * g * math.sin(theta), 60.0),
    )
    if "hardened_alloy_mechanical" in plan.disputed_assumptions.allowed_tech_tiers:
        v_ms = max(v_ms, 0.65)
    v_ms = max(v_ms, 0.08)
    team_len_m = ec.sledge_length_m.central + math.ceil(n_crew / room.files) * ec.hauler_rank_pitch_m.central
    empty_len_m = team_len_m
    if walk > 1.0:
        # The crew ends a stage as far ahead of the block as the block has moved. Speed is the average, stops included
        stage_m = ec.rolling_stage_m.central
        v_ms = stage_m / (stage_m * walk / v_ms + ec.rolling_reset_s.central)
        team_len_m += stage_m
    turn_s = 0.0
    if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
        turn_s = ec.ramp_turn_90_dwell_s.central
    elif phase.edge_type == EdgeType.ZIGZAG_RAMP:
        turn_s = ec.ramp_turn_180_dwell_s.central
    elif phase.edge_type == EdgeType.INTERNAL_RAMP:
        turn_s = ec.ramp_turn_90_dwell_s.central + ec.internal_tunnel_dwell_s.central
    return HaulTrip(n_crew, v_ms, team_len_m, empty_len_m, turn_s)


def _ramp_headway_parts_s(
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    phase: LiftingPhase,
    course: CourseSpec,
    mu_k: float,
    corner: Corner,
) -> tuple[float, float]:
    """Seconds between sledges on one ramp lane: (on the straight, through the tightest corner).

    On the straight, teams follow each other at sledge + rope train + safety buffer. A corner is held for
    the turn plus the time to clear the sledge and its rope train; the buffer is not added again, because
    the next team can close up behind a stopped one. A pad that holds fewer sledges than there are lanes is
    shared between them, and without a place for the way down each empty sledge takes its turn there too.
    (With no lane down at all, G6 and the Micro-DES already slow the whole lane for return traffic.)
    The slower of the two sets the lane's rate. Shared by G6 and the Micro-DES.
    """
    ec = primitives.engine
    trip = haul_trip(primitives, plan, phase, course, mu_k, corner)
    straight_s = (trip.team_length_m + ec.ramp_safety_buffer_m.central) / trip.speed_m_s
    if phase.lanes_down > 0:
        # Crews coming back with their empty sledge need road too, at walking speed (v4.21, own gap v4.22)
        back_s = (trip.empty_length_m + ec.empty_return_gap_m.central) / ec.walk_back_speed_m_s.central
        straight_s = max(straight_s, back_s * phase.lanes_up / phase.lanes_down)
    if trip.turn_s <= 0.0:
        return straight_s, 0.0
    places = pad_places(phase, course, ec.sledge_length_m.central, ec.turn_box_margin_m.central)
    turn_s = trip.turn_s
    if phase.lanes_down > 0 and places <= phase.lanes_up:
        turn_s *= 1.0 + ec.empty_turn_share.central
    lanes_per_place = phase.lanes_up / min(phase.lanes_up, places)
    return straight_s, (turn_s + trip.team_length_m / trip.speed_m_s) * lanes_per_place
