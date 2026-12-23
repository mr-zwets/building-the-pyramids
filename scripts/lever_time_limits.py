"""How slow may one lever step be before a plan stops being possible? (docs/findings.md, v4.9)

Since v4.14 bare levers on shallow steps fail, so every plan is run as if its lever steps were staged.
Timed trials of levering a block up one step run from under a minute to an hour and a half.

    uv run python scripts/lever_time_limits.py
"""

from __future__ import annotations

import math

from pyramids.analysis.sensitivity import with_step_staging
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    FeasibilityReport,
    PrimitiveSet,
    SimulatorConfig,
    SiteDossier,
)
from pyramids.engine1.simulator import evaluate_plan

PLANS = (
    "agent-runs/2026-12-22-mode-a-engineer/plan.yaml",
    "agent-runs/2026-12-22-strict-w1a-traditionalist/plan.yaml",
    "agent-runs/2026-12-22-w6-wildcard-resonant-swings/plan.yaml",
    "agent-runs/2026-12-22-wildcard-inheritor/plan.yaml",
    "baselines/07-herodotus-levers-only.yaml",
    "agent-runs/2026-12-23-levers-granite-ramp/plan.yaml",
)
MINUTES = (3.7, 7.0, 15.0, 30.0, 45.0, 60.0, 90.0)
SEARCH_TO_MIN = 600.0


def run(site: SiteDossier, prims: PrimitiveSet, plan: ConstructionPlan, minutes: float) -> FeasibilityReport:
    step = prims.engine.lever_step_cycle_s.model_copy(
        update={"low": 0.0, "central": minutes * 60.0, "high": math.inf}
    )
    engine = prims.engine.model_copy(update={"lever_step_cycle_s": step})
    return evaluate_plan(
        site, prims.model_copy(update={"engine": engine}), plan, SimulatorConfig(supply_mode="coupled")
    )


def main() -> None:
    site, prims = load_site("giza-khufu"), load_primitives()
    print("| Plan | " + " | ".join(f"{m:g} min" for m in MINUTES) + " | Limit | Stops being possible above |")
    print("|---|" + "---:|" * (len(MINUTES) + 2))
    for path in PLANS:
        plan = with_step_staging(load_plan(repo_root() / "plans" / path))
        reports = [run(site, prims, plan, m) for m in MINUTES]
        if not reports[0].possible:
            limit = "blocked at every time"
        elif run(site, prims, plan, SEARCH_TO_MIN).possible:
            limit = f"none up to {SEARCH_TO_MIN:g} min"
        else:
            low, high = MINUTES[0], SEARCH_TO_MIN
            while high - low > 0.5:
                mid = (low + high) / 2.0
                low, high = (mid, high) if run(site, prims, plan, mid).possible else (low, mid)
            limit = f"{low:.0f} min"
        name = path.removeprefix("agent-runs/").removesuffix("/plan.yaml")
        years = " | ".join(f"{r.estimated_years_total:.1f}" for r in reports)
        print(f"| {name} | {years} | {plan.disputed_assumptions.max_duration_years:g} yr | {limit} |")


if __name__ == "__main__":
    main()
