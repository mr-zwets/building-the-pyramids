"""The optional finished-complex calculation (docs/finished-complex.md)."""

from __future__ import annotations

import importlib
import math
import sys
from typing import Any

import pytest

from pyramids.core.loaders import load_site, repo_root

sys.path.insert(0, str(repo_root() / "scripts"))
lib: Any = importlib.import_module("finished_complex")
SITE = load_site("giza-khufu")


def test_extra_works_are_a_small_share_of_the_pyramid() -> None:
    volumes = lib.extra_volumes()
    assert volumes["low"] < volumes["central"] < volumes["high"]
    assert volumes["high"] < 0.15 * SITE.net_masonry_volume_m3("central", "central")


def test_small_pyramids_match_their_reported_sizes() -> None:
    sizes = ((49.5, 30.25), (50.0, 30.0), (46.25, 29.6), (21.75, 13.8))
    assert sum(b * b * h / 3.0 for b, h in sizes) == pytest.approx(73_000.0, rel=0.01)


def test_smoothing_time_matches_a_ring_by_ring_sum() -> None:
    """A full crew on every ring: each ring's area over its length leaves only the slant height."""
    slope = math.sin(math.radians(SITE.slope_deg))
    rings = 0.0
    for c in SITE.courses:
        area = 4.0 * c.side_length_m * c.height_m / slope
        masons = 4.0 * c.side_length_m / lib.MASON_SPACING_M * lib.MASON_ROWS
        rings += area / masons
    assert lib.finish_days(SITE.original_height_m / slope, 1.0) == pytest.approx(rings, rel=0.01)
