"""Ramp lane counts, friction and headways shared by Engine 1 (G2, G5, G6), the Micro-DES and shocks.

Kept apart from the gates so that both engines use one definition and neither imports the other.
"""

from __future__ import annotations

import math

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


def _ramp_channels(phase: LiftingPhase) -> int:
    """Independent ramp channels in a phase.

    One spiral or internal helix wraps all four faces, so it counts once per parallel track, not once per
    face. Every other edge type has a separate channel on each active face.
    """
    if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTERNAL_RAMP):
        return phase.parallel_tracks_per_face
    return len(phase.active_faces) * phase.parallel_tracks_per_face


def _turning_slots(phase: LiftingPhase, course: CourseSpec) -> int:
    """Sledges that can turn at once on one channel's corner pad: at most one per up-lane."""
    single_pad_m = max(3.5, course.typical_block_length_m + 1.5)
    return min(phase.lanes_up, max(1, int(phase.corner_turn_pad_m / single_pad_m)))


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
    the next team can close up behind a stopped one. A pad that holds fewer
    sledges than there are lanes is shared between them. The slower of the two sets the lane's rate. Shared
    by G6 and the Micro-DES.
    """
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
    n_crew = max(4, math.ceil(drag_n / max(primitives.human_sustained_pull_n.pick(corner), 50.0)))
    v_ms = min(
        ec.max_haul_speed_m_s.central,
        power_w / max(drag_n / n_crew + ec.hauler_body_mass_kg.central * g * math.sin(theta), 60.0),
    )
    if "hardened_alloy_mechanical" in plan.disputed_assumptions.allowed_tech_tiers:
        v_ms = max(v_ms, 0.65)
    v_ms = max(v_ms, 0.08)
    files = max(1, int(phase.lane_width_m / ec.hauler_file_pitch_m.central))
    team_len_m = ec.sledge_length_m.central + math.ceil(n_crew / files) * ec.hauler_rank_pitch_m.central
    straight_s = (team_len_m + ec.ramp_safety_buffer_m.central) / v_ms
    turn_s = 0.0
    if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
        turn_s = ec.ramp_turn_90_dwell_s.central
    elif phase.edge_type == EdgeType.ZIGZAG_RAMP:
        turn_s = ec.ramp_turn_180_dwell_s.central
    elif phase.edge_type == EdgeType.INTERNAL_RAMP:
        turn_s = ec.ramp_turn_90_dwell_s.central + ec.internal_tunnel_dwell_s.central
    if turn_s <= 0.0:
        return straight_s, 0.0
    lanes_per_slot = phase.lanes_up / _turning_slots(phase, course)
    return straight_s, (turn_s + team_len_m / v_ms) * lanes_per_slot
