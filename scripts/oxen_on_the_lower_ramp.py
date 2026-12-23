"""What changes when oxen instead of people pull on the lower ramp of the two possible plans?

Run: uv run python scripts/oxen_on_the_lower_ramp.py
"""

from __future__ import annotations

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

PLANS = ("2026-12-23-engineer-staged", "2026-12-23-traditionalist-staged")


def main() -> None:
    site, prims = load_site("giza-khufu"), load_primitives()
    for name in PLANS:
        plan = load_plan(repo_root() / "plans/agent-runs" / name / "plan.yaml")
        for oxen in (0, 200, 1000, 3000):
            variant = plan
            if oxen:
                lower = plan.lifting_phases[0].model_copy(update={"haul_unit": "oxen_team"})
                da = plan.disputed_assumptions
                animals = da.draft_animals.model_copy(update={"oxen": oxen})
                variant = plan.model_copy(
                    update={
                        "lifting_phases": [lower, *plan.lifting_phases[1:]],
                        "disputed_assumptions": da.model_copy(update={"draft_animals": animals}),
                    }
                )
            rep = evaluate_plan(site, prims, variant, SimulatorConfig(supply_mode="coupled"))
            assert rep.engine2_report is not None
            print(
                f"{name}, {oxen} oxen: {rep.detailed_verdict}, {rep.estimated_years_total:.1f} yr, "
                f"{rep.engine2_report.peak_total_headcount_required:,} people"
            )


if __name__ == "__main__":
    main()
