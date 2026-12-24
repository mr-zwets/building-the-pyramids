"""v4.28: sledge in the middle of its lane, steps for the beams, pads wider than the road (v4.28-decisions.md)."""

from __future__ import annotations

import math

import pytest

from pyramids.core.loaders import load_plan, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType
from pyramids.engine1.winding_road import road_gaps
from pyramids.engine2.ramp_kinematics import stepped_lane

SITE = load_site()
TAN = math.tan(math.radians(SITE.slope_deg))
STEEP = load_plan(
    repo_root() / "plans" / "agent-runs" / "2026-12-23-engineer-one-steep-ramp-repaired" / "plan.yaml"
)
ROAD = next(p for p in STEEP.lifting_phases if p.edge_type == EdgeType.INTEGRATED_EDGE_RAMP)


@pytest.mark.parametrize(("width", "on_steps"), [(3.1, 0), (3.2, 2), (4.3, 2), (4.9, 4), (6.65, 6)])
def test_the_same_number_of_files_on_each_side(width: float, on_steps: int) -> None:
    assert stepped_lane(width, 1.3, 0.25, True, 0.85).on_steps == on_steps


def _one_then_four(change: int) -> ConstructionPlan:
    def part(name: str, a: int, b: int, n: int) -> object:
        return ROAD.model_copy(
            update={
                "name": name,
                "course_start": a,
                "course_end": b,
                "active_faces": ["south", "north", "east", "west"][:n],
                "lanes_up": 1,
                "lanes_down": 1,
                "lane_width_m": 4.0,
                "corner_turn_pad_m": 8.0,
                "grade_tan_theta": 0.12,
            }
        )

    phases = [part("low", 1, change, 1), part("high", change + 1, 200, 4)]
    return STEEP.model_copy(update={"lifting_phases": phases})


@pytest.mark.parametrize("change", [20, 60, 100])
def test_the_next_of_four_new_roads_is_one_side_away(change: int) -> None:
    """At the change the old road goes on as one of the four, so nothing starts right above it."""
    gap = next(g for g in road_gaps(_one_then_four(change), SITE, TAN, 5.0)["low"] if g.course == change)
    climb = SITE.courses[change - 1].side_length_m - 16.0
    assert gap.rise_m == pytest.approx(0.12 * climb / (1.0 + 0.12 / TAN), rel=0.01)
