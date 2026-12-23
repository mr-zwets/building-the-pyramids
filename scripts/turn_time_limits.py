"""How slow may a turn be before a ramp plan breaks its own time limit? (docs/findings.md, v4.8)

Nobody has measured the time to turn a loaded sledge. This raises the time per right angle and per hairpin
in the same proportion and finds where each plan stops being possible.

    uv run python scripts/turn_time_limits.py
"""

from __future__ import annotations

import math

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    FeasibilityReport,
    PrimitiveSet,
    SimulatorConfig,
    SiteDossier,
)
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine1.winding_road import RECESSED_ROADS, turns_in_phase

PLANS = ("2026-12-22-mode-a-engineer", "2026-12-22-strict-w1a-traditionalist")
TURNING = (EdgeType.SPIRAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP, EdgeType.ZIGZAG_RAMP)
MINUTES = (0.5, 1.0, 2.0, 2.8, 4.0, 6.0)


def run(
    site: SiteDossier, prims: PrimitiveSet, plan: ConstructionPlan, minutes_90: float
) -> FeasibilityReport:
    engine = prims.engine
    k = minutes_90 * 60.0 / engine.ramp_turn_90_dwell_s.central
    turns = {
        name: value.model_copy(update={"low": 0.0, "central": value.central * k, "high": math.inf})
        for name, value in (
            ("ramp_turn_90_dwell_s", engine.ramp_turn_90_dwell_s),
            ("ramp_turn_180_dwell_s", engine.ramp_turn_180_dwell_s),
        )
    }
    slow = prims.model_copy(update={"engine": engine.model_copy(update=turns)})
    return evaluate_plan(site, slow, plan, SimulatorConfig(supply_mode="coupled"))


def bends(site: SiteDossier, plan: ConstructionPlan) -> int:
    """Bends one block passes on its way up: ramp length in each phase over the length of a side."""
    return sum(
        round(
            turns_in_phase(phase, site)
            if phase.edge_type in RECESSED_ROADS
            else sum(
                c.height_m / phase.grade_tan_theta / c.side_length_m
                for c in site.courses[phase.course_start - 1 : phase.course_end]
            )
        )
        for phase in plan.lifting_phases
        if phase.edge_type in TURNING
    )


def main() -> None:
    site, prims = load_site("giza-khufu"), load_primitives()
    print(
        "| Plan | "
        + " | ".join(f"{m:g} min" for m in MINUTES)
        + " | Limit | Breaks above | Bends to the top |"
    )
    print("|---|" + "---:|" * (len(MINUTES) + 3))
    for name in PLANS:
        plan = load_plan(repo_root() / f"plans/agent-runs/{name}/plan.yaml")
        years = [run(site, prims, plan, m).estimated_years_total for m in MINUTES]
        cap = plan.disputed_assumptions.max_duration_years
        low, high = 0.5, 30.0
        while high - low > 0.05:
            mid = (low + high) / 2.0
            low, high = (
                (mid, high) if run(site, prims, plan, mid).estimated_years_total <= cap else (low, mid)
            )
        print(
            f"| {name[11:]} | "
            + " | ".join(f"{y:.1f}" for y in years)
            + f" | {cap:g} yr | {low:.1f} min | {bends(site, plan)} |"
        )


if __name__ == "__main__":
    main()
