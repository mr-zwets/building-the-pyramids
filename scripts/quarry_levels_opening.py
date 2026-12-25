"""How much does it matter how fast the levels of the quarry open? (v4.29)

    uv run python scripts/quarry_levels_opening.py

A level opens once the one above it has moved back by a working strip. The size of that strip has no source, so this
runs the four main plans with no wait at all (the rule before v4.29) and with the low, central and high strip.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

PLANS = {
    "one steep ramp": "2026-12-23-engineer-one-steep-ramp-repaired",
    "one rubble ramp": "2026-12-23-minimalist-one-rubble-ramp-repaired",
    "leaning ramp": "2026-12-23-leaning-rubble-ramp-repaired",
    "ledge ramps": "2026-12-23-traditionalist-staged",
}
STRIPS_M2 = {"none": 0.0, "3 x 10 m": 30.0, "5 x 15 m": 75.0, "7 x 20 m": 140.0}


def run(job: tuple[str, str]) -> str:
    name, strip = job
    plan = load_plan(repo_root() / "plans" / "agent-runs" / PLANS[name] / "plan.yaml")
    prims = load_primitives()
    height = prims.engine.quarry_level_height_m.central
    width = prims.engine.quarry_level_width_m.model_copy(update={"central": STRIPS_M2[strip] / height})
    engine = prims.engine.model_copy(update={"quarry_level_width_m": width})
    sim = SimulatorConfig(supply_mode="coupled", stochastic_runs=10_000, seed=42)
    report = evaluate_plan(load_site(), prims.model_copy(update={"engine": engine}), plan, sim)
    shocks = report.stochastic_summary
    assert shocks is not None
    levels = plan.disputed_assumptions.quarry_active_benches
    return (
        f"| {name} | {levels} | {strip} | {report.estimated_years_total:.1f} | {shocks.p90_years:.1f} | "
        f"{shocks.on_time_probability:.0%} |"
    )


def main() -> None:
    print("| Plan | Levels | Strip | Years | Slow case | In time |\n|---|---:|---|---:|---:|---:|")
    with ProcessPoolExecutor(8) as pool:
        print(*pool.map(run, [(n, s) for n in PLANS for s in STRIPS_M2]), sep="\n")


if __name__ == "__main__":
    main()
