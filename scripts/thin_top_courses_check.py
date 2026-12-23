"""Would the two possible plans still work if the lost top courses were as thin as those below them? (v4.15)

Courses 202 to 210 are gone and their heights are assumed. This gives every course from 201 up the height of
Course 200 and scales the block mass with it. Only the step check is meaningful: the column gets shorter.
Run: uv run python scripts/thin_top_courses_check.py
"""

from __future__ import annotations

from step_staging_design import thin_top

from pyramids.analysis.sensitivity import with_step_staging
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

PLANS = ("2026-12-22-mode-a-engineer", "2026-12-22-strict-w1a-traditionalist")


def main() -> None:
    site, prims = load_site("giza-khufu"), load_primitives()
    lower = thin_top(site)
    for name in PLANS:
        plan = load_plan(repo_root() / "plans/agent-runs" / name / "plan.yaml")
        for label, s, p in (
            ("assumed heights", site, plan),
            ("thin top courses", lower, plan),
            ("thin, with staging", lower, with_step_staging(plan)),
        ):
            gate = evaluate_plan(s, prims, p, SimulatorConfig(supply_mode="coupled")).gates["G2"]
            tips = [v for v in gate.violations if "tips off" in v]
            print(f"{name:40} {label:19} {'blocked: ' + tips[0] if tips else 'steps hold'}")


if __name__ == "__main__":
    main()
