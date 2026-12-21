"""Phase-diagram Pareto sweeps and committed Markdown report generator (Phase 4)."""

from __future__ import annotations

import json
import time
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from pyramids.analysis.sensitivity import (
    compute_engine_constant_pass_rate,
    compute_primitive_survival,
    compute_shadow_prices,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, SimulatorConfig, SiteDossier
from pyramids.engine1.simulator import evaluate_plan


@dataclass(frozen=True)
class SweepResult:
    n_points: int
    elapsed_s: float
    pass_count: int
    pass_fraction: float
    min_years_passing: float | None
    frontier_rows: list[dict[str, float | int | str | bool]]


def run_pareto_sweep(
    site: SiteDossier,
    plan: ConstructionPlan,
    n_points: int = 2000,
) -> SweepResult:
    """Run an N-point coupled phase-diagram sweep across (workforce x shift_hours x working_days x benches).

    Benchmarks simulator throughput against the Phase 4 compute budget (< 5-30 s for 2,000 points).
    """
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # Balanced 4D grid sized to n_points (20 x 10 x 5 x 2 = 2,000 when n_points=2000)
    benches_list = [1, 2]
    days_list = [180, 220, 260, 300, 340]
    n_wf = max(4, min(20, int(round((n_points / (len(benches_list) * len(days_list))) ** 0.5 * 1.4))))
    n_hrs = max(3, int(round(n_points / (len(benches_list) * len(days_list) * n_wf))))
    wfs = np.linspace(4000, 60000, n_wf, dtype=int)
    shifts_h = np.linspace(5.5, 11.5, n_hrs)

    t0 = time.perf_counter()
    count = 0
    passed = 0
    min_yrs: float | None = None
    frontier_rows: list[dict[str, float | int | str | bool]] = []

    da0 = plan.disputed_assumptions
    for benches in benches_list:
        for days in days_list:
            for hrs in shifts_h:
                for wf in wfs:
                    if count >= n_points:
                        break
                    p = plan.model_copy(
                        update={
                            "disputed_assumptions": da0.model_copy(
                                update={
                                    "peak_workforce": int(wf),
                                    "effective_shift_hours": float(round(hrs, 2)),
                                    "working_days_per_year": int(days),
                                    "quarry_active_benches": int(benches),
                                }
                            )
                        }
                    )
                    rep = evaluate_plan(site, prims, p, cfg)
                    count += 1
                    ok = rep.overall_physics_verdict == "PASS"
                    if ok:
                        passed += 1
                        if min_yrs is None or rep.estimated_years_total < min_yrs:
                            min_yrs = rep.estimated_years_total
                    if count % 40 == 0:
                        e2 = rep.engine2_report
                        frontier_rows.append(
                            {
                                "workforce": int(wf),
                                "shift_hours": float(round(hrs, 2)),
                                "working_days": int(days),
                                "benches": int(benches),
                                "years": rep.estimated_years_total,
                                "pass": ok,
                                "quarry_bound": bool(e2.is_quarry_bound) if e2 else False,
                            }
                        )

    elapsed = time.perf_counter() - t0
    return SweepResult(
        n_points=count,
        elapsed_s=round(elapsed, 3),
        pass_count=passed,
        pass_fraction=round(passed / max(count, 1), 3),
        min_years_passing=round(min_yrs, 2) if min_yrs is not None else None,
        frontier_rows=frontier_rows,
    )


def write_phase4_report(base_dir: Path | None = None) -> tuple[Path, Path, SweepResult]:
    """Evaluate all baselines (coupled + Micro-DES + 100 shocks + shadow prices + survival) and write reports/."""
    root = base_dir or repo_root()
    site = load_site("giza-khufu", root)
    prims = load_primitives(root)
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=100, seed=42)

    plans = sorted((root / "plans" / "baselines").glob("*.yaml"))
    rows_md: list[str] = []
    json_records: list[dict[str, object]] = []

    for path in plans:
        plan = load_plan(path)
        plan_site = load_site(plan.site_id, root)
        rep = evaluate_plan(plan_site, prims, plan, cfg)
        sp = compute_shadow_prices(plan_site, prims, plan, supply_mode="coupled")
        surv = compute_primitive_survival(plan_site, prims, plan, supply_mode="coupled")
        rob = compute_engine_constant_pass_rate(plan_site, prims, plan, supply_mode="coupled", n_draws=100)
        e2 = rep.engine2_report
        ss = rep.stochastic_summary
        ma = rep.micro_des_audit
        assert e2 is not None and ss is not None and ma is not None

        failing = [k for k, g in rep.gates.items() if g.status.value == "HARD_FAIL"]
        fail_str = ", ".join(failing) if failing else "—"
        top_lever = min(sp.items(), key=lambda kv: kv[1])
        verdict_cell = (
            f"**PASS** ({rob * 100:.0f}%)"
            if rep.detailed_verdict == "PASS"
            else f"**{rep.detailed_verdict}**"
        )

        rows_md.append(
            f"| `{rep.plan_id}` | {verdict_cell} | {rep.estimated_years_total:.1f} yr | "
            f"{ss.p50_years:.1f} / {ss.p90_years:.1f} yr | {ss.on_time_probability * 100:.0f}% | "
            f"{surv * 100:.0f}% | {rep.total_temp_fill_m3 / 1e6:.2f}M m³ | {rep.embodied_mechanical_energy_tj:.1f} TJ | "
            f"{e2.peak_total_headcount_required:,} | {fail_str} | `{top_lever[0]}` ({top_lever[1]:+.2f} yr) | "
            f"`{rep.concordance.category.value}` |"
        )
        json_records.append(
            {
                "plan_id": rep.plan_id,
                "verdict": rep.overall_physics_verdict,
                "detailed_verdict": rep.detailed_verdict,
                "engine_constant_pass_rate": rob,
                "years_base": rep.estimated_years_total,
                "p50_years": ss.p50_years,
                "p90_years": ss.p90_years,
                "on_time_probability": ss.on_time_probability,
                "primitive_survival_fraction": surv,
                "temp_fill_m3": rep.total_temp_fill_m3,
                "embodied_energy_tj": rep.embodied_mechanical_energy_tj,
                "headcount_required": e2.peak_total_headcount_required,
                "quarry_bound": e2.is_quarry_bound,
                "des_penalty": ma.congestion_penalty_applied,
                "failing_gates": failing,
                "shadow_prices": sp,
                "concordance": rep.concordance.category.value,
            }
        )

    # Run 2,000-point phase-diagram sweep on our surviving Houdin steelman baseline
    sweep_plan = load_plan(root / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml")
    sweep = run_pareto_sweep(site, sweep_plan, n_points=2000)

    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    md_path = reports_dir / "phase4-baseline-matrix.md"
    json_path = reports_dir / "phase4-pareto-frontiers.json"

    md_lines = [
        "# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)",
        "",
        "Generated deterministically via `uv run pyramids phase4`.",
        "",
        "## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)",
        "",
        "| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |",
        "|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|",
        *rows_md,
        "",
        f"## 2. 2,000-Point Coupled Phase-Diagram Sweep (`{sweep_plan.plan_id}`)",
        "",
        f"- **Points evaluated:** `{sweep.n_points:,}` (`workforce × shift_hours × working_days × quarry_benches`)",
        f"- **Wall-clock time:** **`{sweep.elapsed_s:.2f} s`** ({sweep.elapsed_s / max(sweep.n_points, 1) * 1000:.2f} ms/point single-threaded)",
        f"- **Feasible region:** `{sweep.pass_count:,} / {sweep.n_points:,}` points pass (`{sweep.pass_fraction * 100:.1f}%`)",
        f"- **Fastest passing build in sweep:** `{sweep.min_years_passing}` yr",
        "",
    ]
    md_path.write_text("\n".join(md_lines), encoding="utf-8")

    json_payload = {
        "site_id": site.site_id,
        "baselines": json_records,
        "pareto_sweep": {
            "plan_id": sweep_plan.plan_id,
            "n_points": sweep.n_points,
            "elapsed_s": sweep.elapsed_s,
            "pass_count": sweep.pass_count,
            "pass_fraction": sweep.pass_fraction,
            "min_years_passing": sweep.min_years_passing,
            "sampled_frontier": sweep.frontier_rows,
        },
    }
    json_path.write_text(json.dumps(json_payload, indent=2) + "\n", encoding="utf-8")
    return md_path, json_path, sweep
