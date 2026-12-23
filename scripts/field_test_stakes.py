"""What the field test in docs/field-test.md would change: building years for each possible outcome.

uv run python scripts/field_test_stakes.py
"""

from __future__ import annotations

import math
from concurrent.futures import ProcessPoolExecutor

from pull_and_time_check import PLANS, RUNS, with_values

from pyramids.core.loaders import load_plan, load_primitives, load_site
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan

TURN_MIN = (0.5, 1.0, 2.0, 3.0, 4.0)
DAY_SHARE = (0.65, 0.75, 0.85, 1.0)


def years(case: tuple[str, float, float]) -> float:
    """Hairpins take proportionally as long as they do now."""
    name, turn_min, share = case
    engine = load_primitives().engine
    hairpin = engine.ramp_turn_180_dwell_s.central / engine.ramp_turn_90_dwell_s.central
    prims = with_values(
        {
            "ramp_turn_90_dwell_s": 60.0 * turn_min,
            "ramp_turn_180_dwell_s": 60.0 * turn_min * hairpin,
            "shift_productive_frac_1shift": share,
        }
    )
    plan = load_plan(RUNS / name / "plan.yaml")
    config = SimulatorConfig(supply_mode="coupled", run_micro_des=True)
    return evaluate_plan(load_site(), prims, plan, config).estimated_years_total


def table(title: str, heads: list[str], cases: list[list[tuple[str, float, float]]]) -> None:
    print(f"\n| {title} | " + " | ".join(heads) + " |\n|---|" + "---:|" * len(heads))
    with ProcessPoolExecutor(8) as pool:
        found = list(pool.map(years, [c for row in cases for c in row]))
    for i, name in enumerate(PLANS):
        row = found[i * len(heads) : (i + 1) * len(heads)]
        print(f"| {name[11:]} | " + " | ".join(f"{y:.1f}" for y in row) + " |")


if __name__ == "__main__":
    prims = load_primitives()
    for mass, grade in ((1000.0, 0.12), (2000.0, 0.12)):
        slope = math.atan(grade)
        mu = prims.sledge_mu_k_tafla_sleepers.central
        pull = mass * prims.gravity_m_s2.central * (math.sin(slope) + mu * math.cos(slope))
        start = pull + mass * prims.gravity_m_s2.central * math.cos(slope) * mu * (
            prims.static_breakaway_ratio.central - 1.0
        )
        people = math.ceil(pull / prims.human_sustained_pull_n.central)
        print(f"{mass:.0f} kg up {grade:.0%}: {pull:.0f} N, to start {start:.0f} N, {people} people at 120 N")
    table(
        "Minutes per corner", [f"{t:g}" for t in TURN_MIN], [[(n, t, 0.85) for t in TURN_MIN] for n in PLANS]
    )
    table("Share of day", [f"{s:.0%}" for s in DAY_SHARE], [[(n, 2.0, s) for s in DAY_SHARE] for n in PLANS])
