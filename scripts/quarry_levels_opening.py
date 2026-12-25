"""What if the levels of the quarry open one after another, instead of all on day one?

    uv run python scripts/quarry_levels_opening.py

The engine gives a plan all its working levels from the start. Nothing here changes the engine: the script only
replaces the time at which the stone of each course is ready.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from typing import Any

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2 import supply
from pyramids.engine2.schedule import BuildSchedule

PLANS = {
    "one steep ramp": "2026-12-23-engineer-one-steep-ramp-repaired",
    "one rubble ramp": "2026-12-23-minimalist-one-rubble-ramp-repaired",
    "leaning ramp": "2026-12-23-leaning-rubble-ramp-repaired",
    "ledge ramps": "2026-12-23-traditionalist-staged",
}
YEARS_BETWEEN = (0.0, 0.5, 1.0, 2.0)
GAIN = load_primitives().engine.extra_bench_face_gain.central


def opened_later(stone_years: tuple[float, ...], levels: int, gap: float) -> tuple[float, ...]:
    """Time to cut the stone of each course if level k opens (k - 1) * gap years after the first.

    The input is that time with all levels open.
    """
    if gap <= 0.0:
        return stone_years
    full = 1.0 + GAIN * (levels - 1)
    out, now = [], 0.0
    for need in stone_years:
        start = now
        while need > 1e-12:
            k = min(levels, 1 + int(now / gap + 1e-9))
            pace = (1.0 + GAIN * (k - 1)) / full
            until = k * gap - now if k < levels else float("inf")
            step = min(need / pace, until)
            need -= step * pace
            now += step
        out.append(now - start)
    return tuple(out)


def run(job: tuple[str, float]) -> str:
    name, gap = job
    plan = load_plan(repo_root() / "plans" / "agent-runs" / PLANS[name] / "plan.yaml")
    levels = plan.disputed_assumptions.quarry_active_benches

    def schedule(**kw: Any) -> BuildSchedule:
        return BuildSchedule(**{**kw, "stone_years": opened_later(kw["stone_years"], levels, gap)})

    supply.BuildSchedule = schedule  # type: ignore[attr-defined, misc, assignment]
    sim = SimulatorConfig(supply_mode="coupled", stochastic_runs=10_000, seed=42)
    report = evaluate_plan(load_site(), load_primitives(), plan, sim)
    shocks = report.stochastic_summary
    assert shocks is not None
    return (
        f"| {name} | {levels} | {gap:g} | {report.estimated_years_total:.1f} | {shocks.p90_years:.1f} | "
        f"{shocks.on_time_probability:.0%} |"
    )


def main() -> None:
    print(
        "| Plan | Levels | Years between levels | Years | Slow case | In time |\n|---|---:|---:|---:|---:|---:|"
    )
    with ProcessPoolExecutor(8) as pool:
        print(*pool.map(run, [(n, g) for n in PLANS for g in YEARS_BETWEEN]), sep="\n")


if __name__ == "__main__":
    main()
