"""Rerun the 2026-12-22 ramp plans with rubble-and-clay ramps instead of cut stone (docs/findings.md, v4.4).

Only the ramp's material changes, and its reuse as core blocks is dropped. Prints one table row per case.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

PLANS = ("mode-a-engineer", "strict-w1a-traditionalist", "wildcard-inheritor")
CASES = [(None, 0.69), *((c, 0.69) for c in (0, 14, 20, 25, 30, 35, 40, 50, 74)), (14, 0.50), (14, 0.88)]


def rubble_variant(plan: ConstructionPlan) -> ConstructionPlan:
    """The same plan with its ground ramp built of rubble and clay."""
    first, *rest = plan.lifting_phases
    ramp = first.model_copy(
        update={"retaining_wall_type": "rubble_clay_embankment", "recycle_into_upper_core_fraction": 0.0}
    )
    return plan.model_copy(update={"lifting_phases": [ramp, *rest]})


def run(case: tuple[str, float | None, float]) -> str:
    name, cohesion_kpa, stone = case
    plan = load_plan(repo_root() / f"plans/agent-runs/2026-12-22-{name}/plan.yaml")
    prims = load_primitives()
    if cohesion_kpa is not None:
        plan = rubble_variant(plan)
        cohesion = prims.rubble_ramp_cohesion_pa.model_copy(update={"central": cohesion_kpa * 1000.0})
        fraction = prims.rubble_ramp_stone_fraction.model_copy(update={"central": stone})
        prims = prims.model_copy(
            update={"rubble_ramp_cohesion_pa": cohesion, "rubble_ramp_stone_fraction": fraction}
        )
    rep = evaluate_plan(load_site("giza-khufu"), prims, plan, SimulatorConfig(supply_mode="coupled"))
    supply = rep.gates["G7"].details
    failing = ", ".join(g for g, r in rep.gates.items() if r.violations) or "none"
    label = "cut stone" if cohesion_kpa is None else f"{cohesion_kpa:.0f} kPa, {stone:.0%} stone"
    return (
        f"| {name} | {label} | {rep.total_temp_fill_m3 / 1e6:.2f} | "
        f"{float(supply['quarry_rock_under_ramp_m3']) / 1e6:.2f} | "
        f"{float(supply['quarry_stone_needed_total_m3']) / 1e6:.2f} | {rep.estimated_years_total:.1f} | {failing} |"
    )


if __name__ == "__main__":
    print("| Plan | Ramp | Ramp volume (M m3) | Rock blocked | Stone needed | Years | Failing gates |")
    print("|---|---|---:|---:|---:|---:|---|")
    with ProcessPoolExecutor(8) as pool:
        for row in pool.map(run, [(p, c, s) for p in PLANS for c, s in CASES]):
            print(row)
