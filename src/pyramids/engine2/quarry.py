"""Does the main quarry hold enough stone, given that a south ramp may stand on part of it?

Rock under a ramp cannot be cut while the ramp stands. Crossing the quarry is therefore a loss of stone, not a
failure in itself. Only the measured main quarry is counted; other fields at Giza have no measured volume.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.bounds.ground_ramp import (
    STONE_WALL_TYPES,
    AbuttingRampSection,
    abutting_stone_section,
    ramp_peak_height_m,
    ramp_worker_days,
    shared_outline_m2,
    side_width_m,
    stone_ramp_options,
    wall_base_width_m,
)
from pyramids.core.schemas import (
    ConstructionPlan,
    CornerLiteral,
    EdgeType,
    LiftingPhase,
    PrimitiveSet,
    SiteDossier,
)

GROUND_RAMPS = (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP)
FACE_RAMPS = (EdgeType.SPIRAL_RAMP, EdgeType.ZIGZAG_RAMP)
WASTE_FRACTION = 0.12  # the same kerf and chip waste as the rest of G7


@dataclass(frozen=True)
class QuarryStoneCheck:
    """Stone needed and available, while the south ramp stands and over the whole build (m3)."""

    ramp_foot_from_base_m: float
    overlap_m: float
    blocked_m3: float
    need_standing_m3: float
    need_total_m3: float
    central_m3: float
    high_m3: float

    @property
    def central_margin(self) -> float:
        """Smaller of the two margins against the central quarry volume (negative: short of stone)."""
        return self._margin(self.central_m3)

    @property
    def high_margin(self) -> float:
        """The same against the high end of the quarry volume (negative: fails)."""
        return self._margin(self.high_m3)

    def _margin(self, volume_m3: float) -> float:
        available = volume_m3 - self.blocked_m3
        return min(
            (available - self.need_standing_m3) / max(self.need_standing_m3, 1.0),
            (volume_m3 - self.need_total_m3) / max(self.need_total_m3, 1.0),
        )


def ramp_foot_m(top_m: float, grade: float, face_tan: float) -> float:
    """Distance of the ramp's foot from the pyramid's base edge: its run minus the part over the sloping face."""
    return max(0.0, top_m / grade - top_m / face_tan)


def same_ramp_below(plan: ConstructionPlan, phase: LiftingPhase) -> LiftingPhase | None:
    """The highest earlier phase that is the lower part of the same ground ramp."""
    if phase.edge_type not in GROUND_RAMPS:
        return None

    def shape(p: LiftingPhase) -> tuple[object, ...]:
        return p.edge_type, sorted(p.active_faces), p.grade_tan_theta, p.retaining_wall_type

    # It may get narrower on the way up, not wider (v4.21)
    below = [
        p
        for p in plan.lifting_phases
        if p.course_end < phase.course_start
        and shape(p) == shape(phase)
        and road_width_m(p) >= road_width_m(phase) - 1e-6
    ]
    return max(below, key=lambda p: p.course_end, default=None)


def ramp_top_phase(plan: ConstructionPlan, ramp: LiftingPhase) -> LiftingPhase:
    """The phase that finishes the ground ramp this phase belongs to; the phase itself if it is not split."""
    top = ramp
    for p in plan.lifting_phases:  # sorted by course
        if same_ramp_below(plan, p) == top:
            top = p
    return top


def feeds_phase_above(plan: ConstructionPlan, ramp: LiftingPhase) -> bool:
    """True if a ramp on the face starts from this ramp, or levers directly above it get their blocks from it."""
    ramp = ramp_top_phase(plan, ramp)
    later = [p for p in plan.lifting_phases if p.course_start > ramp.course_end]
    return any(
        p.edge_type in FACE_RAMPS
        or (p.edge_type == EdgeType.LEVER_TIER and p.course_start == ramp.course_end + 1)
        for p in later
    )


def _stands_to_the_end(plan: ConstructionPlan, ramp: LiftingPhase) -> bool:
    """A ramp is taken down early only if its stone is reused and nothing above it still needs it."""
    if not any(p.course_start > ramp_top_phase(plan, ramp).course_end for p in plan.lifting_phases):
        return True
    return ramp.recycle_into_upper_core_fraction <= 0.0 or feeds_phase_above(plan, ramp)


def road_width_m(ramp: LiftingPhase) -> float:
    """Width of a ground ramp's road, all lanes and tracks."""
    return max(1, ramp.lanes_up + ramp.lanes_down) * ramp.lane_width_m * ramp.parallel_tracks_per_face


def separate_granite_ramp_top_m(plan: ConstructionPlan, site: SiteDossier) -> float:
    """Top of a south ramp built only for the granite, or 0 if a south ramp for the blocks can carry it.

    One ramp must reach the granite, be no steeper than its declared slope and no narrower than its road (v4.19).

    An inclined novel ramp that ends inside the pyramid stands on the ground only up to where it enters the face.
    """
    mp = plan.megalith_plan
    face_tan = math.tan(math.radians(min(site.slope_deg, 80.0)))
    grade = mp.grade_tan_theta
    if not site.megaliths or grade <= 0.0:
        return 0.0
    needed = max(m.elevation_z_m for m in site.megaliths)
    if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and grade < face_tan - 0.02:
        needed -= grade * max(0.0, (site.original_height_m - needed) / max(face_tan - grade, 0.05))
    elif mp.final_lift_mechanism not in GROUND_RAMPS:
        return 0.0
    have = max(
        (
            site.courses[p.course_end - 1].z_top_m
            for p in south_block_ramps(plan)
            if p.grade_tan_theta <= grade + 0.005
            and road_width_m(p) >= mp.corridor_width_m - 1e-6
            and (p.edge_type == EdgeType.HATNUB_RAMP or mp.final_lift_mechanism != EdgeType.HATNUB_RAMP)
        ),
        default=0.0,
    )
    return needed if needed > have + 1.0 else 0.0


@dataclass(frozen=True)
class GraniteRamp:
    """A south ramp built for the granite: its section, and what must be added to the blocks' ramp for it."""

    top_m: float
    section: AbuttingRampSection
    extra_stone_m3: float
    extra_fill_m3: float


def separate_granite_ramp(
    plan: ConstructionPlan, site: SiteDossier, primitives: PrimitiveSet, corner: CornerLiteral
) -> GraniteRamp | None:
    """The granite's own ramp, extended from the blocks' ramp where that helps; None if it needs none (v4.19).

    The blocks' ramp with the largest overlap counts. Ramps are not added up, because they can overlap each other.
    The ramp is built with side walls or in solid stone, whichever takes less extra work.
    """
    top_m = separate_granite_ramp_top_m(plan, site)
    if top_m <= 0.0:
        return None
    mp = plan.megalith_plan
    road_m, grade = mp.corridor_width_m, mp.grade_tan_theta
    face_tan = math.tan(math.radians(site.slope_deg))
    fill_there = walls_there = solid_there = 0.0
    narrower = False
    for ramp in south_block_ramps(plan):
        if stands_beside_granite_ramp(plan, site, ramp):
            continue
        ramp_top, ramp_road = site.courses[ramp.course_end - 1].z_top_m, road_width_m(ramp)
        ramp_grade = ramp.grade_tan_theta
        outline = shared_outline_m2((ramp_top, ramp_grade), (top_m, grade), face_tan)
        if min(ramp_road, road_m) * outline <= fill_there:
            continue
        fill_there, walls_there, solid_there = min(ramp_road, road_m) * outline, 0.0, 0.0
        narrower = ramp_road < road_m - 1e-6
        if ramp.retaining_wall_type in STONE_WALL_TYPES:
            built = abutting_stone_section(
                ramp_top, ramp_grade, ramp_road, ramp.retaining_wall_type, site, primitives, corner
            )
            # Walls and sloping sides stand beside the road, so they come on top of what lies under it (v4.20)
            part = outline / (0.5 * ramp_top**2 * (1.0 / ramp_grade - 1.0 / face_tan))
            if built.solid:
                solid_there = built.masonry_m3 * part * min(1.0, road_m / ramp_road)
            else:
                walls_there = built.masonry_m3 * part
    peak_m = ramp_peak_height_m(top_m, grade, face_tan)
    fill_m3 = max(0.0, 0.5 * road_m * top_m**2 * (1.0 / grade - 1.0 / face_tan))
    wall_base_m = wall_base_width_m(peak_m, "dressed_stone_retained", site, primitives, corner)
    batter = primitives.engine.solid_ramp_batter.central
    walled, solid = stone_ramp_options(peak_m, road_m, top_m / grade, fill_m3, wall_base_m, batter)
    # Solid stone needs no walls beside it. A narrower ramp can give at most one of the two walls
    covered = walled.masonry_m3 * min(1.0, fill_there / max(fill_m3, 1.0))
    walls = min(covered, covered if solid_there > 0.0 else walls_there) * (0.5 if narrower else 1.0)
    options = [
        GraniteRamp(top_m, walled, walled.masonry_m3 - walls, max(0.0, walled.fill_m3 - fill_there)),
        GraniteRamp(top_m, solid, max(0.0, solid.masonry_m3 - solid_there), 0.0),
    ]
    return min(options, key=lambda r: ramp_worker_days(r.extra_stone_m3, r.extra_fill_m3, primitives, corner))


def beam_courses(site: SiteDossier) -> tuple[int, int]:
    """First and last course at which heavy pieces come up a ramp; (0, 0) without any above the ground."""
    courses = [m.enclosing_course_min for m in site.megaliths if m.elevation_z_m > 1.0]
    return (min(courses), max(courses)) if courses else (0, 0)


def stands_beside_granite_ramp(plan: ConstructionPlan, site: SiteDossier, ramp: LiftingPhase) -> bool:
    """A steeper ramp still in use when the beams come would be buried in their gentler ramp (v4.21)."""
    steeper = ramp.grade_tan_theta > plan.megalith_plan.grade_tan_theta + 0.005
    return steeper and ramp.course_end >= beam_courses(site)[0]


def reuse_from_course(plan: ConstructionPlan, site: SiteDossier, ramp: LiftingPhase) -> int:
    """First course that can use this ramp's stone: not before the last beam that comes up it (v4.21)."""
    first = ramp.course_end + 1
    mp = plan.megalith_plan
    carries_beams = (
        mp.final_lift_mechanism in GROUND_RAMPS
        and ramp in south_block_ramps(plan)
        and separate_granite_ramp_top_m(plan, site) <= 0.0
        and road_width_m(ramp) >= mp.corridor_width_m - 1e-6
        and ramp.grade_tan_theta <= mp.grade_tan_theta + 0.005
    )
    return max(first, beam_courses(site)[1] + 1) if carries_beams else first


def quarry_haul_distance_m(
    plan: ConstructionPlan, site: SiteDossier, phase: LiftingPhase, z_m: float
) -> float:
    """Level distance from the main quarry to the foot of the ramp that takes the stone up (v4.21).

    Only for a measured quarry, which lies south of the pyramid. Without a ground ramp the stone goes to the
    base of the pyramid itself.
    """
    quarry = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    if quarry is None:
        return 450.0
    if quarry.near_edge_from_base_m is None or quarry.north_south_extent_m <= 0.0:
        return quarry.distance_m
    ramp, top_m = phase, z_m
    if phase.edge_type not in GROUND_RAMPS:
        below = [
            p
            for p in plan.lifting_phases
            if p.course_end < phase.course_start
            and p.edge_type in GROUND_RAMPS
            and p.recycle_into_upper_core_fraction <= 0.0
        ]
        first = next(p for p in plan.lifting_phases if p.edge_type not in GROUND_RAMPS)
        ramp = below[-1] if below else first
        top_m = site.courses[ramp.course_end - 1].z_top_m
    # Without a ground ramp the way up starts at the base, on the sides of the first phase (v4.22)
    on_ground = ramp.edge_type in GROUND_RAMPS
    foot = (
        ramp_foot_m(top_m, ramp.grade_tan_theta, math.tan(math.radians(site.slope_deg))) if on_ground else 0.0
    )
    near, extent = quarry.near_edge_from_base_m.central, quarry.north_south_extent_m
    half = 0.5 * site.courses[0].side_length_m
    middle = near + 0.5 * extent
    a, b = foot - near, near + extent - foot  # parts of the quarry on either side of the foot
    by_side = {
        "south": (a * abs(a) + b * abs(b)) / (2.0 * extent),
        "east": math.hypot(middle + half, foot + half),
        "west": math.hypot(middle + half, foot + half),
        "north": math.hypot(middle, half) + 2.0 * half + math.hypot(half, foot),  # round the base (v4.23)
    }
    if ramp.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTERNAL_RAMP):
        starts = sorted(by_side.values())[
            : ramp.parallel_tracks_per_face
        ]  # these can start on the nearest side
        return sum(starts) / len(starts)
    return sum(by_side[f] for f in ramp.active_faces) / len(ramp.active_faces)


def south_block_ramps(plan: ConstructionPlan) -> list[LiftingPhase]:
    """Ground ramps for the blocks on the south side, where the granite comes up."""
    return [p for p in plan.lifting_phases if p.edge_type in GROUND_RAMPS and "south" in p.active_faces]


@dataclass(frozen=True)
class _SouthRamp:
    top_m: float
    grade: float
    road_m: float
    wall_type: str
    to_the_end: bool
    solid: bool
    whole: str  # name of the ramp it is a part of


def _granite_ramp_belongs_to(plan: ConstructionPlan, site: SiteDossier) -> str:
    """Name of the blocks' ramp that the granite's ramp extends; a name of its own if it stands beside them."""
    extended = [p for p in south_block_ramps(plan) if not stands_beside_granite_ramp(plan, site, p)]
    if not extended:
        return "granite's own ramp"
    return ramp_top_phase(plan, max(extended, key=lambda p: p.course_end)).name


def _south_ramps(
    plan: ConstructionPlan, site: SiteDossier, primitives: PrimitiveSet, corner: CornerLiteral
) -> list[_SouthRamp]:
    ramps = []
    for p in south_block_ramps(plan):
        top_m, road_m, walls = site.courses[p.course_end - 1].z_top_m, road_width_m(p), p.retaining_wall_type
        solid = (
            walls in STONE_WALL_TYPES
            and abutting_stone_section(
                top_m, p.grade_tan_theta, road_m, walls, site, primitives, corner
            ).solid
        )
        ramps.append(
            _SouthRamp(
                top_m,
                p.grade_tan_theta,
                road_m,
                walls,
                _stands_to_the_end(plan, p),
                solid,
                ramp_top_phase(plan, p).name,
            )
        )
    granite = separate_granite_ramp(plan, site, primitives, corner)
    if granite is not None:
        mp = plan.megalith_plan
        ramps.append(
            _SouthRamp(
                granite.top_m,
                mp.grade_tan_theta,
                mp.corridor_width_m,
                "dressed_stone_retained",
                True,
                granite.section.solid,
                _granite_ramp_belongs_to(plan, site),
            )
        )
    return ramps


def check_quarry_stone(
    plan: ConstructionPlan,
    site: SiteDossier,
    core_m3: float,
    ramp_masonry_m3: float,
    rework_mult: float,
    corner: CornerLiteral,
    bedrock_corner: CornerLiteral,
    primitives: PrimitiveSet,
    rubble_dug_m3: float = 0.0,
    reused_ramp_stone_m3: float = 0.0,
) -> QuarryStoneCheck | None:
    """Compare stone needed with the measured quarry volume; None if the site has no measured quarry."""
    quarry = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    if quarry is None or quarry.near_edge_from_base_m is None or quarry.rock_volume_m3 is None:
        return None
    edge_m = quarry.near_edge_from_base_m.pick(corner)
    setback_m = quarry.ramp_setback_m.pick(corner) if quarry.ramp_setback_m is not None else 0.0
    face_tan = math.tan(math.radians(site.slope_deg))
    per_m3 = rework_mult * (1.0 + WASTE_FRACTION)

    foot = overlap = 0.0
    # By ramp and by whether that part stays: rock under it, its top (v4.23)
    under: dict[tuple[str, bool], tuple[float, float]] = {}
    for ramp in _south_ramps(plan, site, primitives, corner):
        ramp_foot = ramp_foot_m(ramp.top_m, ramp.grade, face_tan)
        inside = min(max(0.0, ramp_foot - edge_m), quarry.north_south_extent_m)
        # Ramp height above each sixth of the stretch over the quarry
        heights = [(ramp_foot - edge_m - inside * (i + 0.5) / 6) * ramp.grade for i in range(6)]
        sides = (
            sum(2.0 * side_width_m(h, ramp.wall_type, ramp.solid, site, primitives, corner) for h in heights)
            / 6
        )
        width = ramp.road_m + sides + 2.0 * setback_m
        foot = max(foot, ramp_foot)
        overlap = max(overlap, inside)
        # Parts of one ramp lie inside each other; separate ramps stand side by side (v4.22)
        part = (ramp.whole, ramp.to_the_end)
        if inside * width * quarry.mean_depth_m > under.get(part, (0.0, 0.0))[0]:
            under[part] = (inside * width * quarry.mean_depth_m, ramp.top_m)

    need_total = (core_m3 + ramp_masonry_m3) * per_m3 + rubble_dug_m3
    # At the end, and at the moment each ramp that is taken down earlier has done its work
    blocked = sum(m3 for (_, stays), (m3, _) in under.items() if stays)
    need_standing = need_total
    for (_, stays), (_, standing_top_m) in under.items():
        if stays:
            continue
        above = sum(c.core_volume_m3 for c in site.courses if c.z_bottom_m >= standing_top_m - 1e-6)
        above_core = above * (1.0 - site.internal_void_and_porosity_fraction.pick(bedrock_corner))
        # Reused ramp stone is already left out of core_m3, and it is laid above the ramp
        need_then = need_total - max(0.0, above_core - reused_ramp_stone_m3) * per_m3
        standing: dict[str, float] = {}  # parts of one ramp lie inside each other
        for (whole, end), (m3, top_m) in under.items():
            if end or top_m >= standing_top_m - 1e-6:
                standing[whole] = max(standing.get(whole, 0.0), m3)
        blocked_then = sum(standing.values())
        if blocked_then + need_then > blocked + need_standing:
            blocked, need_standing = blocked_then, need_then
    return QuarryStoneCheck(
        ramp_foot_from_base_m=foot,
        overlap_m=overlap,
        blocked_m3=blocked,
        need_standing_m3=need_standing,
        need_total_m3=need_total,
        central_m3=quarry.rock_volume_m3.central,
        high_m3=quarry.rock_volume_m3.high,
    )
