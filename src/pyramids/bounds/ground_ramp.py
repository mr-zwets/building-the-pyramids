"""Cross-section of a ground ramp leaning on the pyramid, shared by the mass, width, stability and quarry checks."""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.closed_form import compute_gravity_wall_equilibrium
from pyramids.bounds.rubble_ramp import RUBBLE_RAMP, rubble_side_cot
from pyramids.core.schemas import CornerLiteral, EdgeType, PrimitiveSet, SiteDossier

ABUTTING_RAMPS = (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP)
STONE_WALL_TYPES = ("dressed_stone_retained", "internal_masonry")
SOLID_RAMP_BATTER = 0.10  # each side of a solid stone ramp leans in 1:10
UNRETAINED_SLOPE_SHARE = 0.80  # a loose side stands at this share of the angle of repose (FoS about 1.3)


@dataclass(frozen=True)
class AbuttingRampSection:
    """Cheapest stable cross-section of a stone ramp standing on level ground against the pyramid."""

    solid: bool
    fill_m3: float
    masonry_m3: float
    base_width_m: float  # outer width at ground level, walls included
    top_width_m: float  # outer width at the ramp's top, walls included


def ramp_peak_height_m(top_m: float, grade: float, face_tan: float) -> float:
    """Greatest height of the ramp body, at the pyramid's base edge.

    From there up, the ramp lies on the sloping face and thins out to nothing at its top. The height squared,
    summed along the ramp, is then peak^2 * run / 3 with run = top / grade.
    """
    return top_m * max(0.0, 1.0 - grade / face_tan)


def stone_ramp_section(
    peak_m: float,
    road_width_m: float,
    run_m: float,
    road_fill_m3: float,
    wall_base_m: float,
    primitives: PrimitiveSet,
    corner: CornerLiteral,
) -> AbuttingRampSection:
    """Choose between two retaining walls with fill and one solid stone ramp, by worker-days.

    The gravity walls grow with the square of the height and can hold more stone than the ramp they retain.
    Nobody would build that, so the walled section is used only while it takes less work than laying the
    whole ramp in stone (quarrying, placing and clearing all counted).
    """
    walled, solid = stone_ramp_options(peak_m, road_width_m, run_m, road_fill_m3, wall_base_m)

    def days(s: AbuttingRampSection) -> float:
        return ramp_worker_days(s.masonry_m3, s.fill_m3, primitives, corner)

    return solid if days(solid) < days(walled) else walled


def ramp_worker_days(
    stone_m3: float, fill_m3: float, primitives: PrimitiveSet, corner: CornerLiteral
) -> float:
    """Work to quarry, lay and clear a ramp's stone, and to pile up and clear its loose fill."""
    ec = primitives.engine
    lay = 1.0 / ec.earthwork_masonry_m3_per_worker_day.central
    move = 1.0 / ec.earthwork_loose_m3_per_worker_day.central
    quarry = 1.0 / primitives.limestone_quarry_m3_per_worker_day.pick(corner)
    return stone_m3 * (quarry + lay + move) + fill_m3 * 2.0 * move


def stone_ramp_options(
    peak_m: float, road_width_m: float, run_m: float, road_fill_m3: float, wall_base_m: float
) -> tuple[AbuttingRampSection, AbuttingRampSection]:
    """The same ramp as two retaining walls with fill, and as solid stone."""
    wall_m3 = 2.0 * (1.0 / 3.0) * 0.625 * wall_base_m * peak_m * run_m
    solid_m3 = road_fill_m3 + run_m * SOLID_RAMP_BATTER * peak_m**2 / 3.0
    return (
        AbuttingRampSection(
            False, road_fill_m3, wall_m3, road_width_m + 2.0 * wall_base_m, road_width_m + 0.5 * wall_base_m
        ),
        AbuttingRampSection(
            True, 0.0, solid_m3, road_width_m + 2.0 * SOLID_RAMP_BATTER * peak_m, road_width_m
        ),
    )


def abutting_stone_section(
    top_m: float,
    grade: float,
    road_width_m: float,
    wall_type: str,
    site: SiteDossier,
    primitives: PrimitiveSet,
    corner: CornerLiteral,
) -> AbuttingRampSection:
    """The stone section of a ramp given only its top, grade and road width."""
    face_tan = math.tan(math.radians(site.slope_deg))
    peak = ramp_peak_height_m(top_m, grade, face_tan)
    road_fill = max(0.0, 0.5 * road_width_m * top_m**2 * (1.0 / grade - 1.0 / face_tan))
    wall_base = wall_base_width_m(peak, wall_type, site, primitives, corner)
    return stone_ramp_section(peak, road_width_m, top_m / grade, road_fill, wall_base, primitives, corner)


def wall_base_width_m(
    height_m: float, wall_type: str, site: SiteDossier, primitives: PrimitiveSet, corner: CornerLiteral
) -> float:
    """Base width of one retaining wall of this height."""
    return compute_gravity_wall_equilibrium(
        height_m,
        wall_type,
        primitives.ramp_fill_density_kg_m3.pick(corner),
        site.core_density_kg_m3.pick(corner),
        math.radians(primitives.ramp_angle_of_repose_deg.pick(corner)),
        primitives.masonry_joint_mu.pick(corner),
        primitives.gravity_m_s2.pick(corner),
    ).actual_wall_base_m


def shared_outline_m2(a: tuple[float, float], b: tuple[float, float], face_tan: float) -> float:
    """Area that two ramps against the same face share, seen from the side. A ramp is (top in m, slope)."""

    def height(ramp: tuple[float, float], out_m: float) -> float:
        """Height of the road this far out from the base of the pyramid; negative is above its foot, inwards."""
        top, grade = ramp
        return top * (1.0 - grade / face_tan) - grade * out_m if out_m >= -top / face_tan else 0.0

    inner = -min(a[0], b[0]) / face_tan
    outer = min(top * (1.0 / grade - 1.0 / face_tan) for top, grade in (a, b))
    if outer <= inner:
        return 0.0
    steps = 400  # the outlines are straight lines, so only the cells with a corner in them are approximate
    step = (outer - inner) / steps
    area = 0.0
    for i in range(steps):
        x = inner + (i + 0.5) * step
        area += max(0.0, min(height(a, x), height(b, x)) - max(0.0, -x * face_tan)) * step
    return area


def side_width_m(
    height_m: float,
    wall_type: str,
    solid: bool,
    site: SiteDossier,
    primitives: PrimitiveSet,
    corner: CornerLiteral,
) -> float:
    """Ground covered by one side of the ramp, beyond the road, where the ramp is this high."""
    if height_m <= 0.0:
        return 0.0
    if wall_type == RUBBLE_RAMP:
        return height_m * rubble_side_cot(height_m, primitives, corner)
    if wall_type == "none_unretained":
        phi = math.radians(primitives.ramp_angle_of_repose_deg.pick(corner))
        return height_m / math.tan(UNRETAINED_SLOPE_SHARE * phi)
    if solid:
        return height_m * SOLID_RAMP_BATTER
    return wall_base_width_m(height_m, wall_type, site, primitives, corner)
