"""Run the Red Pyramid plan forward and compare it with the dated marks.

Rules: docs/ai-workflow/red-pyramid-test-rules.md. Run from the repo root:
    uv run python scripts/red_pyramid_forward.py
"""

from __future__ import annotations

from concurrent.futures import ProcessPoolExecutor

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.gates import evaluate_engine1_gates
from pyramids.engine1.simulator import evaluate_plan
from pyramids.engine2.supply import evaluate_engine2_supply

RED = repo_root() / "plans" / "red-pyramid"
YEARS = (1, 2, 4, 6, 8)


def run(job: tuple[str, int, float, float]) -> str:
    name, benches, face_m, rate = job
    site = load_site("dashur-red")
    quarries = [
        q.model_copy(update={"max_working_face_m": face_m}) if q.transport_mode == "overland" else q
        for q in site.quarries
    ]
    site = site.model_copy(update={"quarries": quarries})
    prims = load_primitives()
    quarry = prims.limestone_quarry_m3_per_worker_day.model_copy(update={"central": rate})
    prims = prims.model_copy(update={"limestone_quarry_m3_per_worker_day": quarry})
    plan = load_plan(RED / name / "plan.yaml")
    choices = plan.disputed_assumptions.model_copy(update={"quarry_active_benches": benches})
    plan = plan.model_copy(update={"disputed_assumptions": choices})
    report = evaluate_plan(site, prims, plan, SimulatorConfig(supply_mode="coupled", run_micro_des=True))

    # Stone laid after so many years from the first course; what fills a channel later is left out
    engine1 = evaluate_engine1_gates(site, prims, plan)
    schedule = evaluate_engine2_supply(site, prims, plan, engine1)[2]
    laid = [
        w.n_blocks * c.typical_block_mass_kg for w, c in zip(engine1.course_work, site.courses, strict=True)
    ]
    whole = laid
    if any(p.edge_type.value == "integrated_edge_ramp" for p in plan.lifting_phases):
        whole = [
            c.gross_volume_m3 * sum(laid) / sum(x.gross_volume_m3 for x in site.courses) for c in site.courses
        ]

    def share(t: float) -> str:
        done = start = 0.0
        for kg, end, pause in zip(laid, schedule.plain_course_ends(), schedule.pause_years, strict=True):
            begin = start + pause
            done += kg * min(1.0, max(0.0, (t - begin) / max(end - begin, 1e-9)))
            start = end
        return f"{done / sum(whole):.0%}"

    ahead = schedule.head_start_years  # building the ramp comes first
    people = report.engine2_report.peak_total_headcount_required if report.engine2_report else 0
    return (
        f"{name:28s} benches {benches} front {face_m:.0f} m rate {rate}: {report.estimated_years_total:5.1f} yr "
        f"{people:6d} people {report.detailed_verdict:18s} laid after {YEARS} yr: {', '.join(share(t) for t in YEARS)}; "
        f"4 yr from the start of the project, {ahead:.1f} yr of ramp building included: {share(4.0 - ahead)}"
    )


def main() -> None:
    one, roads = "2026-12-23-one-stone-ramp", "2026-12-23-four-open-roads"
    jobs = [(one, b, 900.0, 0.19) for b in (2, 3, 4, 5)]
    jobs += [(one, 5, f, 0.19) for f in (450.0, 1800.0)]
    jobs += [(one, 5, 900.0, r) for r in (0.13, 0.26)]
    jobs += [(roads, 5, 900.0, 0.19)]
    with ProcessPoolExecutor(6) as pool:
        for line in pool.map(run, jobs):
            print(line)


if __name__ == "__main__":
    main()
