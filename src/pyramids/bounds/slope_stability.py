"""How steep can the side of an earth or rubble ramp stand? Log-spiral slip surface through the toe (Chen 1975)."""

from __future__ import annotations

import math
from functools import lru_cache

import numpy as np


@lru_cache(maxsize=4096)
def critical_stability_number(beta_rad: float, phi_rad: float) -> float:
    """gamma * H / c at which a slope of angle beta fails (upper-bound limit analysis, dry, homogeneous)."""
    t = math.tan(max(phi_rad, 1e-4))
    th0, thh = np.meshgrid(np.radians(np.arange(1.0, 100.0, 1.0)), np.radians(np.arange(20.0, 179.0, 1.0)))
    with np.errstate(all="ignore"):
        d = thh - th0
        e = np.exp(d * t)
        h = np.sin(thh) * e - np.sin(th0)
        width = np.sin(d) / np.sin(thh) - np.sin(thh + beta_rad) / (np.sin(thh) * math.sin(beta_rad)) * h
        f1 = ((3 * t * np.cos(thh) + np.sin(thh)) * e**3 - (3 * t * np.cos(th0) + np.sin(th0))) / (
            3 * (1 + 9 * t * t)
        )
        f2 = width * (2 * np.cos(th0) - width) * np.sin(th0) / 6
        f3 = e * (np.sin(d) - width * np.sin(thh)) * (np.cos(th0) - width + np.cos(thh) * e) / 6
        work = f1 - f2 - f3
        n = (e**2 - 1) / (2 * t * work) * h
        ok = (d > 0.02) & (h > 0) & (width > 0) & (work > 0) & np.isfinite(n)
    return float(n[ok].min()) if ok.any() else math.inf


@lru_cache(maxsize=4096)
def side_slope_cot(
    height_m: float,
    cohesion_pa: float,
    phi_rad: float,
    unit_weight_n_m3: float,
    surcharge_pa: float,
    fos: float,
) -> float:
    """Horizontal run per metre of height of the steepest side slope that keeps the safety factor.

    Both strength terms are divided by the safety factor. Without cohesion the slope is limited by friction alone.
    The haul load on the road is added as extra height.
    """
    phi_d = math.atan(math.tan(phi_rad) / fos)
    if cohesion_pa <= 0.0:
        return 1.0 / math.tan(phi_d)
    needed = unit_weight_n_m3 * (height_m + surcharge_pa / unit_weight_n_m3) / (cohesion_pa / fos)
    lo, hi = phi_d + 1e-3, math.pi / 2.0
    if critical_stability_number(hi, phi_d) >= needed:
        return 0.0
    for _ in range(14):
        mid = 0.5 * (lo + hi)
        if critical_stability_number(mid, phi_d) >= needed:
            lo = mid
        else:
            hi = mid
    return 1.0 / math.tan(lo)
