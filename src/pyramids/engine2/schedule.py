"""Build order: when each course can be finished, given its lifting time and when its stone has been cut.

Comparing only the totals (years of lifting, years of quarrying) lets stone that is cut late be used early.
Here a course ends no earlier than its lifting allows and no earlier than its own stone is ready.
"""

from __future__ import annotations

import math
from collections.abc import Callable, Sequence
from dataclasses import dataclass, replace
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
    ballast_people: int = 0  # over all shifts at the full pace, climbing back with counterweights

    def people(self, blocks_per_day: float, shifts: int, pool: int) -> int:
        """Stacking people over all shifts at a given pace."""
        full = self.n_blocks / max(self.lift_days, 1e-9)
        relay = max(self.relay_people_min, math.ceil(self.relay_people * min(1.0, blocks_per_day / full)))
        setters = (
            min(self.max_deck_crews, max(1, math.ceil(blocks_per_day / self.blocks_per_deck_crew_day))) * 6
        )
        haulers = min(pool // shifts, max(int(self.haul_people_per_daily_block * blocks_per_day), relay))
        return max(20, haulers + setters) * shifts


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

    def plain_course_ends(self) -> list[float]:
        """The same for a single run, without arrays (about ten times faster)."""
        t, stone, ends = 0.0, -self.head_start_years, []
        for lift, cut, pause in zip(self.lift_years, self.stone_years, self.pause_years, strict=True):
            stone += cut
            t = max(t + pause + lift, stone)
            ends.append(t)
        return ends

    def bulk_years(self, lift_factor: Any = 1.0, quarry_factor: Any = 1.0) -> NDArray[np.float64]:
        """Laying time without the pauses, which the reports list separately."""
        return self.course_ends(lift_factor, quarry_factor)[-1] - sum(self.pause_years)


def cut_with_levels_opening(
    full_pace_years: Sequence[float], pace_by_levels: Sequence[float], gap_years: float
) -> list[float]:
    """Time to cut the stone of each course if each quarry level opens ``gap_years`` after the one above (v4.29).

    ``full_pace_years`` is that time with every level open; ``pace_by_levels`` the share of the full pace with one
    level open, with two, and so on.
    """
    if len(pace_by_levels) < 2 or gap_years <= 0.0:
        return list(full_pace_years)
    levels, now, out = len(pace_by_levels), 0.0, []
    open_levels = 1
    for need in full_pace_years:
        start = now
        while open_levels < levels:
            left_years = open_levels * gap_years - now
            cut = left_years * pace_by_levels[open_levels - 1]
            if cut > need:
                break
            need -= cut
            now += left_years
            open_levels += 1
        now += need / pace_by_levels[open_levels - 1]
        out.append(now - start)
    return out


def level_crew(
    schedule: BuildSchedule,
    days_per_year: float,
    people: Callable[[int, float, float], int],
    max_delay_years: float,
) -> tuple[BuildSchedule, int, int]:
    """The smallest crew that delays laying by at most ``max_delay_years``: (its schedule, people, course index).

    ``people(i, laying_days, start_years)`` is everyone at work on course i if it is laid in that many days.
    Without this, the stone piled up during a granite pause would be laid at full speed, and the headcount
    would be set by a dozen days of sprinting.
    """

    def busiest(s: BuildSchedule) -> tuple[int, int]:
        start, most, where = 0.0, 0, 0
        for i, end in enumerate(s.plain_course_ends()):
            n = people(i, max((end - start - s.pause_years[i]) * days_per_year, 1e-9), start)
            if n > most:
                most, where = n, i
            start = end
        return most, where

    def with_limit(limit: int) -> BuildSchedule | None:
        """Every course at the fastest pace that keeps within the limit."""
        t, stone, lifts = 0.0, -schedule.head_start_years, []
        for i, (lift, cut, pause) in enumerate(
            zip(schedule.lift_years, schedule.stone_years, schedule.pause_years, strict=True)
        ):
            stone += cut
            waiting = max(lift, stone - t - pause)
            if people(i, max(waiting * days_per_year, 1e-9), t) > limit:
                fast, slow = waiting, waiting * 2.0
                while people(i, slow * days_per_year, t) > limit:
                    fast, slow = slow, slow * 2.0
                    if t + pause + fast > latest:
                        return None
                for _ in range(7):  # to within 1% of the pace
                    mid = 0.5 * (fast + slow)
                    fast, slow = (mid, slow) if people(i, mid * days_per_year, t) > limit else (fast, mid)
                lift = slow
            lifts.append(lift)
            t = max(t + pause + lift, stone)
            if t > latest:
                return None
        return replace(schedule, lift_years=tuple(lifts))

    peak, where = busiest(schedule)
    latest = schedule.plain_course_ends()[-1] + max_delay_years + 1e-9
    best = schedule
    if max_delay_years <= 0.0:
        return best, peak, where
    # No crew can be smaller than what the slowest pace needs, after all other work is done
    low = max(people(i, 1e9, math.inf) for i in range(len(schedule.lift_years))) - 1
    high = peak
    while high - low > max(1, peak // 200):  # to within 0.5% of the crew
        mid = (low + high) // 2
        trial = with_limit(mid)
        if trial is None:
            low = mid
        else:
            best, high = trial, mid
    peak, where = busiest(best)
    return best, peak, where


def stone_need_by_course(
    core_m3: list[float],
    ramp_profile: list[float],
    ramp_stone_m3: float,
    reuse_credits: Sequence[tuple[int, float]],
    leveling_stone_m3: float,
) -> list[float]:
    """Quarry stone each course waits for: its own core and the growth of the ramps up to it (m3).

    Reused ramp stone, given as (first course, m3), replaces core from that course up; levelling stone replaces
    it from course 1 up.
    """
    need = list(core_m3)
    for start, credit in sorted([*reuse_credits, (1, leveling_stone_m3)], reverse=True):
        for i in range(start - 1, len(need)):
            used = min(credit, need[i])
            need[i] -= used
            credit -= used
    total = sum(ramp_profile)
    if total > 0.0:
        need = [n + ramp_stone_m3 * p / total for n, p in zip(need, ramp_profile, strict=True)]
    return need
