"""The last three overlapping roads, repaired by the rule of v4.26 (docs/ai-workflow/second-repair-decisions.md)."""

from __future__ import annotations

import math

import pytest

from pyramids.core.loaders import load_plan, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, EdgeType
from pyramids.engine1.winding_road import road_gaps

SITE = load_site()
TAN = math.tan(math.radians(SITE.slope_deg))
PLANS = repo_root() / "plans"
RUNS = PLANS / "agent-runs"
PAIRS = {
    "engineer-long-channel": RUNS / "2026-12-22-mode-a-engineer" / "plan.yaml",
    "rosell-roig-edge-ramp": PLANS / "baselines" / "06b-rosell-roig-steelman.yaml",
    "human-counterweights": RUNS / "2026-12-21-mode-a-blind-funicular-hybrid" / "plan.yaml",
}


def _clears(plan: ConstructionPlan) -> bool:
    return all(g.rise_m >= g.needed_m for v in road_gaps(plan, SITE, TAN, 5.0).values() for g in v)


@pytest.mark.parametrize("name", PAIRS)
def test_the_repair_clears_and_goes_as_far_as_it_can(name: str) -> None:
    assert not _clears(load_plan(PAIRS[name]))
    plan = load_plan(RUNS / f"2026-12-25-{name}-repaired" / "plan.yaml")
    assert _clears(plan)
    longer = [
        p.model_copy(update={"course_end": p.course_end + 1}) if p.name == "narrow_road" else p
        for p in plan.lifting_phases
        if p.edge_type != EdgeType.LEVER_TIER
    ]
    assert not _clears(plan.model_copy(update={"lifting_phases": longer}))


@pytest.mark.parametrize("name", PAIRS)
def test_the_repair_follows_the_rule_and_changes_nothing_else(name: str) -> None:
    drawn = load_plan(PAIRS[name])
    plan = load_plan(RUNS / f"2026-12-25-{name}-repaired" / "plan.yaml")
    road = next(p for p in plan.lifting_phases if p.name == "narrow_road")
    assert (road.lanes_up, road.lanes_down, road.lane_width_m, road.corner_turn_pad_m) == (1, 0, 4.2, 4.2)
    assert len(road.active_faces) == 1
    slopes = [p.grade_tan_theta for p in drawn.lifting_phases if p.edge_type == EdgeType.INTEGRATED_EDGE_RAMP]
    assert road.grade_tan_theta == slopes[-1]
    assert plan.megalith_plan == drawn.megalith_plan
    assert plan.disputed_assumptions == drawn.disputed_assumptions
    courses = [c for p in plan.lifting_phases for c in range(p.course_start, p.course_end + 1)]
    assert sorted(set(courses)) == list(range(1, len(SITE.courses) + 1))
