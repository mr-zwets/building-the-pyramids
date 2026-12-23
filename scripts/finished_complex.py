"""What the works around Khufu's pyramid, a smooth casing and a golden tip add to the two possible plans.

Amounts, method and limit: docs/finished-complex.md, written before the first run.
Run: uv run python scripts/finished_complex.py
"""

from __future__ import annotations

import math
from typing import Any

import yaml
from step_staging_design import PLANS, design, evaluate

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root

CASES = ("low", "central", "high")
ENGINE_FINISH_DAYS = 320.0  # engine1/g6_throughput.py, before the labour regime factor
MASON_SPACING_M = 1.5
MASON_ROWS = 3
CAP_BASE_M, CAP_HEIGHT_M, GOLD_M, GOLD_KG_M3 = 1.57, 1.00, 1.0e-4, 19_300.0


def extra_volumes() -> dict[str, float]:
    path = repo_root() / "evidence/sites/giza-khufu/finished-complex.yaml"
    works: dict[str, Any] = yaml.safe_load(path.read_text(encoding="utf-8"))
    return {case: sum(float(w[case]) for w in works.values()) for case in CASES}


def finish_days(slant_m: float, person_days_per_m2: float) -> float:
    """Days to smooth the faces ring by ring. A ring's crew grows with its length, so only the slant counts."""
    return slant_m * person_days_per_m2 * MASON_SPACING_M / MASON_ROWS


def main() -> None:
    site, prims = load_site("giza-khufu"), load_primitives()
    volumes = extra_volumes()
    # The engine puts only this part of the finishing time after other work
    charged_days = ENGINE_FINISH_DAYS * prims.engine.temp_finish_serial_frac.central
    masonry = site.net_masonry_volume_m3("central", "central")
    slant = math.hypot(site.original_height_m, site.base_side_m / 2.0)
    cap_side = math.hypot(CAP_HEIGHT_M, CAP_BASE_M / 2.0)
    gold_kg = 2.0 * CAP_BASE_M * cap_side * GOLD_M * GOLD_KG_M3
    cap_kg = CAP_BASE_M**2 * CAP_HEIGHT_M / 3.0 * site.casing_density_kg_m3.central
    print("Extra works: " + ", ".join(f"{c} {v:,.0f} m3 ({v / masonry:.1%})" for c, v in volumes.items()))
    print(f"Golden tip: {gold_kg:.0f} kg of gold on a capstone of {cap_kg / 1e3:.1f} t")
    print(
        f"Faces: {2.0 * site.base_side_m * slant:,.0f} m2, {finish_days(slant, 1.0):.0f} days per person-day/m2"
    )
    print(
        f"The engine's {ENGINE_FINISH_DAYS:.0f} days mean {ENGINE_FINISH_DAYS / finish_days(slant, 1.0):.1f}"
    )
    for name in PLANS:
        plan = load_plan(repo_root() / "plans/agent-runs" / name / "plan.yaml")
        rep, cribs = evaluate(site, prims, plan), design(site, prims, plan)
        assert rep.stochastic_summary is not None and rep.engine2_report is not None
        base = rep.estimated_years_total + cribs.build_years
        p90 = rep.stochastic_summary.p90_years + cribs.build_years
        people = rep.engine2_report.peak_total_headcount_required
        limit = plan.disputed_assumptions.max_duration_years
        print(f"\n{name}: {base:.1f} yr, P90 {p90:.1f} yr, {people:,} people")
        for case, volume in volumes.items():
            share = volume / masonry
            after, after_p90 = base * (1.0 + share), p90 * (1.0 + share)
            spare_days = (limit - after_p90) * plan.disputed_assumptions.working_days_per_year
            slowest = (charged_days + spare_days) / finish_days(slant, 1.0)
            print(
                f"  {case:8} afterwards {after:.1f} yr, P90 {after_p90:.1f} ({'within' if after_p90 <= limit else 'OVER'} "
                f"{limit:g}); alongside +{people * share:,.0f} people; smoothing may take {slowest:.1f} person-days/m2"
            )


if __name__ == "__main__":
    main()
