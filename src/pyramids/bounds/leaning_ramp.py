"""A rubble ramp that leans on the pyramid's sloping face but stands on the ground (v4.24)."""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.rubble_ramp import rubble_side_cot
from pyramids.core.schemas import CornerLiteral, LiftingPhase, PrimitiveSet, SiteDossier

ROUND = ("north", "east", "south", "west")
_LAYERS = 24
WEDGE_FOS = 1.2  # as for the other sliding checks in G3


@dataclass(frozen=True)
class LeaningSection:
    """Cross-section of the ramp body under a road at one height (per metre of road)."""

    foot_m: float  # how far its foot lies outside the pyramid's base
    area_m2: float
    fos: float  # against sliding down the face and outward over the ground


def leaning_side_cot(z_m: float, road_m: float, face_tan: float, steepest_cot: float, mu: float) -> float:
    """Run of the outer slope per metre: as steep as the fill can stand, but flat enough not to slide off."""
    if leaning_section(z_m, road_m, face_tan, steepest_cot, mu).fos >= WEDGE_FOS:
        return steepest_cot
    lo, hi = steepest_cot, 6.0
    for _ in range(30):
        mid = 0.5 * (lo + hi)
        lo, hi = (lo, mid) if leaning_section(z_m, road_m, face_tan, mid, mu).fos >= WEDGE_FOS else (mid, hi)
    return hi


@dataclass(frozen=True)
class LeaningRamp:
    """The whole ramp: route, size and stability."""

    volume_m3: float
    above_start_m3: float  # the part above the level where the road starts
    plan_area_m2: float
    fos: float
    top_by_face: dict[str, float]  # highest road level on each side used
    foot_by_face: dict[str, float]
    missing_m: float  # road that does not fit on the sides given


def leaning_section(z_m: float, road_m: float, face_tan: float, side_cot: float, mu: float) -> LeaningSection:
    """Size of the body, and the factor on friction at which its upper wedge pushes the lower one away.

    The upper wedge lies over the sloping face, the lower one stands on the ground outside the base. They meet at a
    vertical plane without friction, which is on the safe side.
    """
    lean_m = z_m / face_tan
    foot = side_cot * z_m + road_m - lean_m
    area = 0.5 * z_m * (road_m + foot)
    if foot <= 0.0:
        return LeaningSection(foot, max(area, 0.0), 0.0)
    if road_m >= lean_m:
        upper = 0.5 * z_m * lean_m
    else:
        upper = area - 0.5 * foot * z_m * foot / (foot + lean_m - road_m)
    lower = area - upper
    lo, hi = 0.01, 50.0
    for _ in range(50):
        fos = 0.5 * (lo + hi)
        m = mu / fos
        push = upper * max(0.0, face_tan - m) / (1.0 + m * face_tan)
        lo, hi = (fos, hi) if push <= m * lower else (lo, fos)
    return LeaningSection(foot, area, lo)


def leaning_ramp(
    phase: LiftingPhase,
    site: SiteDossier,
    primitives: PrimitiveSet,
    corner: CornerLiteral,
    starts_mid_face: bool,
) -> LeaningRamp:
    """Follow the road over the sides in ``active_faces`` order and add up the body under it."""
    face_tan = math.tan(math.radians(site.slope_deg))
    road_m = max(1, phase.lanes_up + phase.lanes_down) * phase.lane_width_m
    mu = min(
        primitives.masonry_joint_mu.pick(corner),
        math.tan(math.radians(primitives.ramp_angle_of_repose_deg.pick(corner))),
    )
    faces = list(phase.active_faces)
    side = 0
    used = 0.0
    volume = above = plan_area = missing = 0.0
    start_m = site.courses[phase.course_start - 1].z_bottom_m
    fos = math.inf
    tops: dict[str, float] = {}
    feet: dict[str, float] = {}

    def round_corner(z: float, cot: float) -> tuple[float, float]:
        """Body round an outside corner: a quarter turn, plus the strips beside the lower, longer faces.

        Returns all of it, and the part above the start of the road.
        """
        total = high = 0.0
        for i in range(_LAYERS):
            below = z * (i + 0.5) / _LAYERS
            thick = road_m + (cot - 1.0 / face_tan) * below
            layer = (math.pi / 4.0 * thick**2 + 2.0 * thick * below / face_tan) * z / _LAYERS
            total += layer
            high += layer if z - below > start_m else 0.0
        return total, high

    courses = site.courses[phase.course_start - 1 : phase.course_end]
    cot = 0.0
    for c in courses:
        z = c.z_top_m
        cot = leaning_side_cot(z, road_m, face_tan, rubble_side_cot(z, primitives, corner), mu)
        section = leaning_section(z, road_m, face_tan, cot, mu)
        length = c.height_m / phase.grade_tan_theta
        volume += section.area_m2 * length
        over = z - start_m
        above += over * (road_m + 0.5 * (cot - 1.0 / face_tan) * over) * length
        plan_area += (cot * z + road_m) * length
        fos = min(fos, section.fos)
        used += length
        room = c.side_length_m * (0.5 if side == 0 and starts_mid_face else 1.0)
        if used > room:
            if side + 1 < len(faces):
                side += 1
                used -= room
                bend, bend_high = round_corner(z, cot)
                volume += bend
                above += bend_high
                tops[faces[side - 1]] = z
                feet[faces[side - 1]] = max(feet.get(faces[side - 1], 0.0), section.foot_m)
            else:
                missing += used - room
                used = room
        tops[faces[side]] = z
        feet[faces[side]] = max(feet.get(faces[side], 0.0), section.foot_m)
    # The end of the ramp slopes down as steeply as its sides
    z = courses[-1].z_top_m
    for i in range(_LAYERS):
        below = z * (i + 0.5) / _LAYERS
        layer = (road_m + (cot - 1.0 / face_tan) * below) * cot * below * z / _LAYERS / 2.0
        volume += layer
        above += layer if z - below > start_m else 0.0
    return LeaningRamp(volume, above, plan_area, fos, tops, feet, missing)


def is_round_trip_order(faces: list[str]) -> bool:
    """True if each side is used once and follows its neighbour, all the way in one direction."""
    if len(set(faces)) != len(faces):
        return False
    steps = {(ROUND.index(b) - ROUND.index(a)) % 4 for a, b in zip(faces, faces[1:], strict=False)}
    return steps <= {1} or steps <= {3}
