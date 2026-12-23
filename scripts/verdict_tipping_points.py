"""How far can each assumption move before a passing 2026-12-22 plan fails? One assumption at a time.

Every sourced or unsourced range is scanned from its central value to both ends. The table lists the assumptions that
flip a verdict inside their own range, nearest tipping point first. Used to rank docs/engine-review-package.md.
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor
from typing import Any

from pyramids.analysis.sensitivity import ENGINE_INTEGER_FIELDS
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import BoundedValue, PrimitiveSet, SimulatorConfig, SiteDossier
from pyramids.engine1.simulator import evaluate_plan

PLANS = ("mode-a-engineer", "strict-w1a-traditionalist", "w6-wildcard-resonant-swings")
STEPS = 20


def _fields(model: Any) -> dict[str, BoundedValue]:
    found = {n: getattr(model, n) for n in type(model).model_fields}
    return {n: v for n, v in found.items() if isinstance(v, BoundedValue) and v.low < v.high}


def _with(prims: PrimitiveSet, site: SiteDossier, group: str, name: str, value: float) -> tuple[Any, Any]:
    owner: Any = {"primitive": prims, "engine": prims.engine, "site": site, "quarry": site.quarries[0]}[group]
    changed = owner.model_copy(update={name: getattr(owner, name).model_copy(update={"central": value})})
    if group == "primitive":
        return changed, site
    if group == "engine":
        return prims.model_copy(update={"engine": changed}), site
    if group == "site":
        return prims, changed
    return prims, site.model_copy(update={"quarries": [changed, *site.quarries[1:]]})


def scan(job: tuple[str, str, str]) -> tuple[float, str] | None:
    plan_name, group, name = job
    prims, site = load_primitives(), load_site("giza-khufu")
    plan = load_plan(repo_root() / f"plans/agent-runs/2026-12-22-{plan_name}/plan.yaml")
    owner: Any = {"primitive": prims, "engine": prims.engine, "site": site, "quarry": site.quarries[0]}[group]
    band: BoundedValue = getattr(owner, name)
    base = evaluate_plan(site, prims, plan, SimulatorConfig(supply_mode="coupled"))
    best: tuple[float, str] | None = None
    for end in (band.low, band.high):
        for i in range(1, STEPS + 1):
            value = band.central + (end - band.central) * i / STEPS
            if name in ENGINE_INTEGER_FIELDS:
                value = round(value)
            p, s = _with(prims, site, group, name, value)
            rep = evaluate_plan(s, p, plan, SimulatorConfig(supply_mode="coupled"))
            if not rep.holds_like(base):
                gates = ", ".join(
                    g
                    for g, r in rep.gates.items()
                    if r.violations or r.status.value == "MARGINAL" and r.conditions
                )
                sourced = "no" if "unsourced" in band.source_id else "yes"
                row = (
                    f"| {name} | {plan_name} | {band.central:g} | {value:g} | "
                    f"{band.low:g} to {band.high:g} {band.unit} | {gates} | {sourced} |"
                )
                if best is None or i / STEPS < best[0]:
                    best = (i / STEPS, row)
                break
    return best


if __name__ == "__main__":
    prims, site = load_primitives(), load_site("giza-khufu")
    owners = {"primitive": prims, "engine": prims.engine, "site": site, "quarry": site.quarries[0]}
    jobs = [(p, g, n) for p in PLANS for g, o in owners.items() for n in _fields(o)]
    with ProcessPoolExecutor(12) as pool:
        rows = sorted(r for r in pool.map(scan, jobs, chunksize=4) if r)
    print(
        f"{len(jobs) // len(PLANS)} ranges scanned for {len(PLANS)} plans; {len(rows)} changes (impossible, or a new condition).\n"
    )
    print("| Share of range used | Assumption | Plan | Now | Changes at | Range | Gate | Has a source |")
    print("|---:|---|---|---:|---:|---|---|---|")
    for share, row in rows:
        print(f"| {share:.0%} {row}")
