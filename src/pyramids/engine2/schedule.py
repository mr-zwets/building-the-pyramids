"""Build order: when each course can be finished, given its lifting time and when its stone has been cut.

Comparing only the totals (years of lifting, years of quarrying) lets stone that is cut late be used early.
Here a course ends no earlier than its lifting allows and no earlier than its own stone is ready.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from typing import Any

import numpy as np
from numpy.typing import NDArray


@dataclass(frozen=True)
class CourseWork:
    """Work on one course as G6 sees it, before anyone waits for stone."""

    course: int
    n_blocks: float
    lift_days: float
    core_m3: float
    haul_people_per_daily_block: float  # per shift
    relay_people: int  # per shift, lever crews at the full pace
    relay_people_min: int  # per shift, one lane of levers
    max_deck_crews: int
    blocks_per_deck_crew_day: float

    def people(self, blocks_per_day: float, shifts: int, pool: int) -> int:
        """Stacking people over all shifts at a given pace."""
        full = self.n_blocks / max(self.lift_days, 1e-9)
        relay = max(self.relay_people_min, math.ceil(self.relay_people * min(1.0, blocks_per_day / full)))
        setters = (
            min(self.max_deck_crews, max(1, math.ceil(blocks_per_day / self.blocks_per_deck_crew_day))) * 6
        )
        per_shift = max(20, max(int(self.haul_people_per_daily_block * blocks_per_day), relay) + setters)
        return min(pool, per_shift * shifts)


@dataclass(frozen=True)
class BuildSchedule:
    """Years per course, in building order from course 1."""

    lift_years: tuple[float, ...]
    stone_years: tuple[float, ...]  # quarry time for the stone of each course, its ramp stone included
    pause_years: tuple[float, ...]  # granite and changes of method; the quarry keeps working
    head_start_years: float  # quarrying during the ramp building that is charged in series

    def course_ends(self, lift_factor: Any = 1.0, quarry_factor: Any = 1.0) -> list[NDArray[np.float64]]:
        """End of each course in years since laying began, pauses included. Factors may be arrays of runs."""
        t: Any = np.zeros(np.broadcast(lift_factor, quarry_factor).shape)
        stone: Any = t - self.head_start_years
        ends = []
        for lift, cut, pause in zip(self.lift_years, self.stone_years, self.pause_years, strict=True):
            stone = stone + cut * quarry_factor
            t = np.maximum(t + pause + lift * lift_factor, stone)
            ends.append(t)
        return ends

    def bulk_years(self, lift_factor: Any = 1.0, quarry_factor: Any = 1.0) -> NDArray[np.float64]:
        """Laying time without the pauses, which the reports list separately."""
        return self.course_ends(lift_factor, quarry_factor)[-1] - sum(self.pause_years)


def stone_need_by_course(
    core_m3: list[float],
    ramp_profile: list[float],
    ramp_stone_m3: float,
    reused_m3: float,
    reuse_from_course: int,
    leveling_stone_m3: float,
) -> list[float]:
    """Quarry stone each course waits for: its own core and the growth of the ramps up to it (m3).

    Reused ramp stone replaces core from ``reuse_from_course`` up, levelling stone replaces it from course 1 up.
    """
    need = list(core_m3)
    for start, credit in ((reuse_from_course, reused_m3), (1, leveling_stone_m3)):
        for i in range(start - 1, len(need)):
            used = min(credit, need[i])
            need[i] -= used
            credit -= used
    total = sum(ramp_profile)
    if total > 0.0:
        need = [n + ramp_stone_m3 * p / total for n, p in zip(need, ramp_profile, strict=True)]
    return need
