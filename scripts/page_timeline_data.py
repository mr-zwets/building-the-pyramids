"""Data for the illustrated page: when each layer is done, how it gets there and who is at work.

    uv run python scripts/page_timeline_data.py > timeline.json

The build times come from the simulator. The shapes that the page draws from these phases are simplified.
"""

from __future__ import annotations

import json
import math
from typing import Any

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.engine1 import simulator
from pyramids.engine2 import supply
from pyramids.engine2.schedule import BuildSchedule, level_crew

RUNS = "plans/agent-runs/"
PLANS = {  # key on the page: file
    "outside": RUNS + "2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml",
    "inside": "plans/baselines/04b-houdin-steelman-2shift.yaml",
    "edge": RUNS + "2026-12-25-rosell-roig-edge-ramp-repaired/plan.yaml",
    "riders": RUNS + "2026-12-25-human-counterweights-repaired/plan.yaml",
    "steep": RUNS + "2026-12-23-engineer-one-steep-ramp-repaired/plan.yaml",
    "rubble": RUNS + "2026-12-23-minimalist-one-rubble-ramp-repaired/plan.yaml",
    "leaning": RUNS + "2026-12-23-leaning-rubble-ramp-repaired/plan.yaml",
    "ledge": RUNS + "2026-12-23-traditionalist-staged/plan.yaml",
    "channel": RUNS + "2026-12-25-engineer-long-channel-repaired/plan.yaml",
    "roads": RUNS + "2026-12-23-sequencer-road-of-missing-stone-repaired/plan.yaml",
    "two": RUNS + "2026-12-23-mason-two-stone-ramps/plan.yaml",
    "hide": RUNS + "2026-12-23-dreamer-hide-cushions/plan.yaml",
}


BAND_M = 10.0


def limits_by_height(schedule: BuildSchedule, tops: list[float]) -> list[list[float]]:
    """Years spent in each 10 m of height: [waiting for stone, getting blocks up and laying them, stops].

    A layer waits for stone if the quarry is done with it later than the crews could have laid it. Stops are
    granite work and changes of method. Together they are the time from the first layer to the last.
    """
    bands = [[0.0, 0.0, 0.0] for _ in range(math.ceil(tops[-1] / BAND_M))]
    now, stone, bottom = 0.0, -schedule.head_start_years, 0.0
    for lift, cut, pause, top in zip(
        schedule.lift_years, schedule.stone_years, schedule.pause_years, tops, strict=True
    ):
        stone += cut
        wait = max(0.0, stone - (now + pause + lift))
        band = bands[int((bottom + top) / 2 / BAND_M)]
        for i, years in enumerate((wait, lift, pause)):
            band[i] += years
        now, bottom = now + pause + lift + wait, top
    return [[round(v, 3) for v in band] for band in bands]


def main() -> None:
    site, primitives = load_site(), load_primitives()
    seen: dict[str, Any] = {}

    def keep_crew(schedule: BuildSchedule, days: float, people: Any, delay: float) -> Any:
        result = level_crew(schedule, days, people, delay)
        seen.update(schedule=result[0], people=people, days=days)
        return result

    def keep_metrics(*args: Any, **kwargs: Any) -> Any:
        seen["metrics"] = engine1(*args, **kwargs)
        return seen["metrics"]

    engine1 = simulator.evaluate_engine1_gates
    supply.level_crew = keep_crew  # type: ignore[attr-defined]
    simulator.evaluate_engine1_gates = keep_metrics  # type: ignore[attr-defined]

    plans = {}
    for key, path in PLANS.items():
        plan = load_plan(repo_root() / path)
        report = simulator.evaluate_plan(
            site, primitives, plan, simulator.SimulatorConfig(supply_mode="coupled")
        )
        engine2 = report.engine2_report
        assert engine2 is not None
        schedule, metrics = seen["schedule"], seen["metrics"]
        head = schedule.head_start_years
        ends = schedule.plain_course_ends()
        # People cutting, hauling, laying and building ramps, averaged over the years of laying
        starts = [0.0, *ends[:-1]]
        spans = list(zip(starts, ends, schedule.pause_years, strict=True))
        at_work = [
            seen["people"](i, max((e - s - p) * seen["days"], 1e-9), s) for i, (s, e, p) in enumerate(spans)
        ]
        plans[key] = {
            "verdict": report.detailed_verdict,
            "years": round(report.estimated_years_total, 2),
            "head_start": round(head, 2),
            "ends": [round(head + e, 2) for e in ends],
            "limits": limits_by_height(schedule, [c.z_top_m for c in site.courses]),
            "refill": round(metrics.channel_refill_years, 2),
            "people": engine2.peak_total_headcount_required,
            "jobs": engine2.headcount_by_job,
            "site_crews_average": round(
                sum(n * (e - s) for n, (s, e, _) in zip(at_work, spans, strict=True)) / ends[-1]
            ),
            "site_crews_most": max(at_work),
            "reuse_from_course": [c for c, _ in metrics.reuse_credits],
            "phases": [
                {
                    "type": p.edge_type.value,
                    "from": round(site.courses[p.course_start - 1].z_bottom_m, 1),
                    "to": round(site.courses[p.course_end - 1].z_top_m, 1),
                    "faces": [f[0] for f in p.active_faces],
                    "width": round((p.lanes_up + p.lanes_down) * p.lane_width_m, 1),
                    "grade": p.grade_tan_theta,
                    "wall": p.retaining_wall_type,
                    "on_ground": p.stands_on_ground,
                }
                for p in plan.lifting_phases
            ],
        }
    tops = [round(c.z_top_m, 2) for c in site.courses]
    print(json.dumps({"tops": tops, "plans": plans}, separators=(",", ":")))


if __name__ == "__main__":
    main()
