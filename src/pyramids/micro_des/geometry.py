"""Cached 2D shapely swept-path collision checker for ramp corners and switchbacks.

Follows the Compute Guardrail: static polygon intersections are cached per
(block_length, block_width, corridor_width, turn_pad, turn_deg) so DES event
loops never recompute geometry on every tick.
"""

from __future__ import annotations

from dataclasses import dataclass
from functools import lru_cache

from shapely import affinity
from shapely.geometry import box
from shapely.ops import unary_union


@dataclass(frozen=True)
class SweptPathResult:
    collides: bool
    min_clearance_m: float  # >0 = safe wall clearance, <=0 = collision / penetration depth
    swept_area_m2: float
    pad_area_m2: float


@lru_cache(maxsize=512)
def check_corner_swept_path(
    block_length_m: float,
    block_width_m: float,
    corridor_width_m: float,
    turn_pad_m: float,
    turn_deg: int = 90,
    crew_margin_m: float = 0.25,
) -> SweptPathResult:
    """Sweep a rigid rectangular sledge/monolith through a 90-deg or 180-deg corner pad.

    The turning pad is centered at (0, 0) with size turn_pad_m x turn_pad_m.
    For a 90-deg turn, an incoming lane extends along -x and an outgoing lane along +y.
    For a 180-deg switchback, twin parallel lanes extend along -x.
    """
    half_pad = turn_pad_m / 2.0
    half_lane = corridor_width_m / 2.0
    pad = box(-half_pad, -half_pad, half_pad, half_pad)

    if turn_deg == 180:
        # Hairpin switchback: incoming lower lane and outgoing upper lane along -x
        in_lane = box(-half_pad - 12.0, -half_pad, 0.0, -half_pad + corridor_width_m)
        out_lane = box(-half_pad - 12.0, half_pad - corridor_width_m, 0.0, half_pad)
        corridor = unary_union([pad, in_lane, out_lane])
    else:
        # 90-deg L-turn: incoming from -x, outgoing toward +y
        in_lane = box(-half_pad - 12.0, -half_lane, 0.0, half_lane)
        out_lane = box(-half_lane, 0.0, half_lane, half_pad + 12.0)
        corridor = unary_union([pad, in_lane, out_lane])

    eff_l = block_length_m + 2.0 * crew_margin_m
    eff_w = block_width_m + 2.0 * crew_margin_m
    sledge = box(-eff_l / 2.0, -eff_w / 2.0, eff_l / 2.0, eff_w / 2.0)

    step = 5
    rotated = [affinity.rotate(sledge, angle, origin=(0.0, 0.0)) for angle in range(0, turn_deg + 1, step)]
    swept = unary_union(rotated)

    if corridor.contains(swept):
        clearance = float(swept.distance(corridor.boundary))
        return SweptPathResult(
            collides=False,
            min_clearance_m=round(clearance, 4),
            swept_area_m2=round(float(swept.area), 3),
            pad_area_m2=round(float(pad.area), 3),
        )

    # Compute penetration depth outside corridor boundary
    outside = swept.difference(corridor)
    # Approximate worst penetration using Hausdorff-like distance from outside centroid/exterior
    max_pen = max(
        0.01,
        float(outside.hausdorff_distance(corridor.boundary.intersection(swept)))
        if not outside.is_empty
        else 0.01,
    )
    # Tighter bound: half diagonal excess over turn_pad_m if pure pad overflow
    diag = (eff_l**2 + eff_w**2) ** 0.5
    pen = max(0.01, min(max_pen, max(0.01, (diag - turn_pad_m) / 2.0)))
    return SweptPathResult(
        collides=True,
        min_clearance_m=-round(pen, 4),
        swept_area_m2=round(float(swept.area), 3),
        pad_area_m2=round(float(pad.area), 3),
    )
