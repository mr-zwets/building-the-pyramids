"""Do plans that run wide machinery up to the tip still work if levers finish the last courses? (v4.11)

Prints each baseline that fails G2 at the tip, as written and with levers taking over at several courses.
Run: uv run python scripts/tip_finish_check.py
"""

from __future__ import annotations

from pyramids.analysis.sensitivity import with_lever_top
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan


def main() -> None:
    prims, cfg = load_primitives(), SimulatorConfig(supply_mode="coupled")
    for path in sorted((repo_root() / "plans/baselines").glob("*.yaml")):
        plan = load_plan(path)
        site = load_site(plan.site_id)
        base = evaluate_plan(site, prims, plan, cfg)
        top = plan.lifting_phases[-1].course_end
        if not any(f"exceeds Course {top} usable" in v for v in base.gates["G2"].violations):
            continue
        variants = {"as written": base}
        for course in (200, 190, 180, 170):
            if plan.lifting_phases[-1].course_start < course < top:
                variants[f"levers above {course}"] = evaluate_plan(
                    site, prims, with_lever_top(plan, course), cfg
                )
        for label, rep in variants.items():
            fails = ",".join(k for k, g in rep.gates.items() if g.violations) or "-"
            print(
                f"{path.stem:34} {label:17} {rep.detailed_verdict:18} "
                f"{rep.estimated_years_total:6.1f} yr  fails {fails}"
            )


if __name__ == "__main__":
    main()
