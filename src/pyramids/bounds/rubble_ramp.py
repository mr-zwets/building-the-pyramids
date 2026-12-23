"""Side slopes of a ground ramp built of stone rubble and desert clay (tafla)."""

from __future__ import annotations

import math

from pyramids.bounds.slope_stability import side_slope_cot
from pyramids.core.schemas import CornerLiteral, PrimitiveSet

Corner = CornerLiteral

RUBBLE_RAMP = "rubble_clay_embankment"
RUBBLE_SLOPE_FOS = 1.3  # minimum for ordinary slopes (TxDOT Geotechnical Manual, ch. 7)
HAUL_SURCHARGE_PA = 15000.0  # the same live load as the gravity walls


def rubble_side_cot(height_m: float, primitives: PrimitiveSet, corner: Corner) -> float:
    """Horizontal run per metre of height of a rubble-and-clay ramp's sides."""
    return side_slope_cot(
        height_m,
        primitives.rubble_ramp_cohesion_pa.pick(corner),
        math.radians(primitives.ramp_angle_of_repose_deg.pick(corner)),
        primitives.ramp_fill_density_kg_m3.pick(corner) * primitives.gravity_m_s2.pick(corner),
        HAUL_SURCHARGE_PA,
        RUBBLE_SLOPE_FOS,
    )


def rubble_side_volume_cot(height_m: float, primitives: PrimitiveSet, corner: Corner) -> float:
    """Average side run per metre along a ramp rising from 0 to height_m, weighted by side volume (height squared).

    Low sections of a cohesive ramp can stand steeper than the tall end.
    """
    steps = [(i + 0.5) / 6 for i in range(6)]
    weighted = sum(s * s * rubble_side_cot(s * height_m, primitives, corner) for s in steps)
    return weighted / sum(s * s for s in steps)
