"""Why are our edge-ramp times longer than Rosell Roig's? One input changed at a time, engine untouched.

    uv run python scripts/pull_and_time_check.py

See docs/ai-workflow/pull-decisions.md.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from typing import Any

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import PrimitiveSet, SimulatorConfig
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.ramp_kinematics import _effective_mu_k, _ramp_headway_parts_s, haul_trip

SEALED = repo_root() / "docs/ai-workflow/sealed-test/scored/config-B.yaml"
RUNS = repo_root() / "plans/agent-runs"
PLANS = (
    "2026-12-23-engineer-one-steep-ramp-repaired",
    "2026-12-23-minimalist-one-rubble-ramp-repaired",
    "2026-12-23-traditionalist-staged",
    "2026-12-23-leaning-rubble-ramp-repaired",
)
WHOLE_DAY = {"shift_productive_frac_1shift": 1.0}
CASES: tuple[tuple[str, dict[str, float]], ...] = (
    ("as is", {}),
    ("pull 196 N", {"human_sustained_pull_n": 196.0}),
    ("pull 300 N", {"human_sustained_pull_n": 300.0}),
    ("turn 1 min instead of 2", {"ramp_turn_90_dwell_s": 60.0}),
    ("every working hour counts", WHOLE_DAY),
    ("pull 300 N and every hour", {"human_sustained_pull_n": 300.0} | WHOLE_DAY),
)


def with_values(changes: dict[str, float]) -> PrimitiveSet:
    prims = load_primitives()
    top: dict[str, Any] = {}
    engine: dict[str, Any] = {}
    for name, value in changes.items():
        home, found = (prims, top) if hasattr(prims, name) else (prims.engine, engine)
        old = getattr(home, name)
        found[name] = old.model_copy(
            update={"central": value, "low": min(value, old.low), "high": max(value, old.high)}
        )
    if engine:
        top["engine"] = prims.engine.model_copy(update=engine)
    return prims.model_copy(update=top)


def sealed_case(case: tuple[str, dict[str, float]]) -> str:
    name, changes = case
    site, prims, plan = load_site(), with_values(changes), load_plan(SEALED)
    work = evaluate_engine1_gates(site, prims, plan)
    phase = next(p for p in plan.lifting_phases if p.name == "four_roads")
    course = site.courses[60]
    mu = _effective_mu_k(phase.lubricant, phase.edge_type, plan, None, prims, "central")
    trip = haul_trip(prims, plan, phase, course, mu, "central")
    straight, corner = _ramp_headway_parts_s(prims, plan, phase, course, mu, "central")
    return (
        f"| {name} | {work.bulk_stacking_years:.1f} | {trip.crew} | {trip.speed_m_s:.2f} "
        f"| {straight:.0f} | {corner:.0f} |"
    )


def plan_case(case: tuple[str, float]) -> str:
    name, pull = case
    plan = load_plan(RUNS / name / "plan.yaml")
    config = SimulatorConfig(supply_mode="coupled", run_micro_des=True)
    report = evaluate_plan(load_site(), with_values({"human_sustained_pull_n": pull}), plan, config)
    assert report.engine2_report is not None
    people = report.engine2_report.peak_total_headcount_required
    return f"| {name[11:]} | {pull:.0f} | {report.estimated_years_total:.1f} | {people:,} |"


if __name__ == "__main__":
    pulls = [(name, pull) for name in PLANS for pull in (120.0, 196.0, 300.0)]
    with ProcessPoolExecutor(8) as pool:
        print("| Rosell Roig, 7 degrees | Stacking, yr | Crew | m/s | Straight, s | Corner, s |")
        print("|---|---:|---:|---:|---:|---:|")
        print("\n".join(pool.map(sealed_case, CASES)))
        print("\n| Our plan | Pull, N | Years | People |\n|---|---:|---:|---:|")
        print("\n".join(pool.map(plan_case, pulls)))
