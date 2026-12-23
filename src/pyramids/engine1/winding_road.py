"""Roads left open in the pyramid, and tunnels, followed side by side (v4.26).

A sledge turns on a level pad at each corner, so the road climbs only between the pads. Ramps that cling to the
outside are not covered here: their pads lie outside the corner and take nothing from the side.
"""

from __future__ import annotations

import functools
import math
from dataclasses import dataclass

import numpy as np

from pyramids.core.schemas import ConstructionPlan, EdgeType, LiftingPhase, SiteDossier
from pyramids.engine2.ramp_kinematics import _ramp_channels, corner_pad_m, road_width_of

RECESSED_ROADS = (EdgeType.INTEGRATED_EDGE_RAMP, EdgeType.INTERNAL_RAMP)
SHORTEST_CLIMB_M = 3.0  # below any valid road; keeps turn counts finite on plans that fail G2
DECK_GRID = 80


@dataclass(frozen=True)
class RoadGap:
    course: int
    rise_m: float  # to the next road above, at the same corner
    needed_m: float


def road_gaps(
    plan: ConstructionPlan, site: SiteDossier, face_tan: float, headroom_m: float
) -> dict[str, list[RoadGap]]:
    """For every course with a road above it: how far above, and how far it has to be, by phase name."""
    phase_at = {
        c: p
        for p in plan.lifting_phases
        if p.edge_type in RECESSED_ROADS
        for c in range(p.course_start, p.course_end + 1)
    }
    gaps: dict[str, list[RoadGap]] = {}
    for first, below in phase_at.items():
        start_m = z = site.courses[first - 1].z_top_m
        course, phase, sides = first, below, 4.0 / _ramp_channels(below)
        while sides > 1e-9 and course + 1 in phase_at:
            here = site.courses[course - 1]
            side_m = here.side_length_m - 2.0 * (z - here.z_top_m) / face_tan
            climb_m = side_m - 2.0 * corner_pad_m(phase)
            if climb_m <= 0.0:
                break  # no slope left between the pads
            share = min(1.0, sides)
            z += share * phase.grade_tan_theta * climb_m / (1.0 + share * phase.grade_tan_theta / face_tan)
            sides -= share
            while course < len(site.courses) and site.courses[course - 1].z_top_m < z - 1e-9:
                course += 1
            if course not in phase_at:
                break
            if phase_at[course] is not phase:
                # Roads that stop leave the way still to go as it is. New ones start evenly round the
                # pyramid, so the nearest may begin sooner, or right above (v4.27)
                between = 4.0 / _ramp_channels(phase_at[course])
                if _ramp_channels(phase_at[course]) > _ramp_channels(phase):
                    sides = math.fmod(sides + 1e-9, between)
                    sides = 0.0 if sides < 1e-6 else sides
                phase = phase_at[course]
        if course not in phase_at or (course + 1 not in phase_at and sides > 1e-9):
            continue  # the road ends before it passes here again
        wall_m = corner_pad_m(below) * face_tan if below.edge_type == EdgeType.INTEGRATED_EDGE_RAMP else 0.0
        gaps.setdefault(below.name, []).append(RoadGap(first, z - start_m, max(headroom_m, wall_m)))
    return gaps


def rise_below_m(phase: LiftingPhase, side_m: float, sides: int, face_tan: float) -> float:
    """How much lower the road was this many sides earlier, seen from a course with this side length."""
    drop_m = 0.0
    for _ in range(sides):
        climb_m = max(0.0, side_m + 2.0 * drop_m / face_tan - 2.0 * corner_pad_m(phase))
        drop_m += phase.grade_tan_theta * climb_m / (1.0 - min(0.9, phase.grade_tan_theta / face_tan))
    return drop_m


def turns_in_phase(phase: LiftingPhase, site: SiteDossier) -> float:
    """Corners that one road passes in this phase."""
    pads_m = 2.0 * corner_pad_m(phase)
    return sum(
        c.height_m / phase.grade_tan_theta / max(SHORTEST_CLIMB_M, c.side_length_m - pads_m)
        for c in site.courses[phase.course_start - 1 : phase.course_end]
    )


def pads_notch_m3(phase: LiftingPhase, site: SiteDossier, face_tan: float) -> float:
    """Stone left out above the level pads of all roads: the corner of the pyramid over a square floor."""
    return turns_in_phase(phase, site) * corner_pad_m(phase) ** 3 / 3.0 * face_tan * _ramp_channels(phase)


@functools.lru_cache(maxsize=50_000)
def _deck_share(
    side_m: float, road_m: float, pad_m: float, grade: float, roads: int, face_tan: float
) -> float:
    x = (np.arange(DECK_GRID) + 0.5) * side_m / DECK_GRID
    along, inward = np.meshgrid(x, x)
    free = np.ones_like(along, dtype=bool)
    # Distance along each side from its start, and inward from its edge
    views = (
        (along, inward),
        (inward, side_m - along),
        (side_m - along, side_m - inward),
        (side_m - inward, along),
    )
    climb_m = max(0.0, side_m - 2.0 * pad_m)
    for road in range(roads):
        drop_m = 0.0
        for back in range(40):
            u, depth = views[(road * 4 // roads - back) % 4]
            from_end = side_m - u
            on_pad = (from_end < pad_m) | (u < pad_m)
            floor_m = drop_m + grade * np.clip(from_end - pad_m, 0.0, climb_m)
            free &= depth >= np.where(on_pad, pad_m, road_m) - floor_m / face_tan
            drop_m += grade * climb_m
            if drop_m >= pad_m * face_tan or climb_m <= 0.0:
                break
    return float(free.mean())


def free_deck_m2(phase: LiftingPhase, side_m: float, area_m2: float, face_tan: float) -> float:
    """Room left on the deck beside the open roads that have just reached it; overlaps count once."""
    share = _deck_share(
        round(side_m, 3),
        road_width_of(phase),
        corner_pad_m(phase),
        phase.grade_tan_theta,
        _ramp_channels(phase),
        round(face_tan, 6),
    )
    return area_m2 * share
