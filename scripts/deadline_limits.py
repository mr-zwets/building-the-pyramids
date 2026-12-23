"""How likely is each ramp design to be done within different time limits? (docs/sites/giza-khufu.md, section 8)

The length of Khufu's reign is uncertain, so one deadline says little. Shock runs include setbacks, but not
the uncertainty in the engine's own constants.

    uv run python scripts/deadline_limits.py
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

PLANS = ("2026-12-23-engineer-staged", "2026-12-23-traditionalist-staged")
LIMITS_YEARS = (23.0, 27.0, 30.0, 34.0, 40.0, 46.0)


def chance(case: tuple[str, float]) -> str:
    name, limit = case
    plan = load_plan(repo_root() / "plans" / "agent-runs" / name / "plan.yaml")
    assumptions = plan.disputed_assumptions.model_copy(update={"max_duration_years": limit})
    report = evaluate_plan(
        load_site(),
        load_primitives(),
        plan.model_copy(update={"disputed_assumptions": assumptions}),
        SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=2000),
    )
    shocks = report.stochastic_summary
    assert shocks is not None
    return (
        f"| {name} | {limit:.0f} yr | {report.estimated_years_total:.1f} yr | {shocks.p90_years:.1f} yr | "
        f"{shocks.on_time_probability:.0%} |"
    )


def main() -> None:
    print("| Plan | Limit | Time | P90 | Done in time |\n|---|---:|---:|---:|---:|")
    with ProcessPoolExecutor(6) as pool:
        for row in pool.map(chance, [(name, limit) for name in PLANS for limit in LIMITS_YEARS]):
            print(row)


if __name__ == "__main__":
    main()
