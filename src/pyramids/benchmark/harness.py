"""Dual-Mode Pharaoh Agent Benchmark harness, Monotonic Tightening Ratchet & leaderboard (Phase 5)."""

from __future__ import annotations

import json
from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import yaml

from pyramids.analysis.sensitivity import (
    compute_engine_constant_pass_rate,
    compute_primitive_survival,
    compute_shadow_prices,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    DraftAnimalConfig,
    FeasibilityReport,
    PrimitiveSet,
    SimulatorConfig,
    SiteDossier,
)
from pyramids.engine1.simulator import evaluate_plan
from pyramids.micro_des.stochastic import DEFAULT_SHOCK_RUNS


@dataclass(frozen=True)
class RatchetStep:
    axis: str
    tightened_to: str
    physics_verdict: str
    years_base: float
    p90_years: float
    on_time_probability: float
    failing_gates: list[str]


def compute_assumption_slack(plan: ConstructionPlan) -> dict[str, Any]:
    """Transparently summarize how far a plan steps from strict W1a (diagnostic only, never a veto)."""
    da = plan.disputed_assumptions
    deviations: list[str] = []
    if da.epoch_bce > 3000:
        deviations.append(f"epoch={da.epoch_bce} BCE (older than 4th Dyn)")
    if da.climate_regime != "late_ahp_arid":
        deviations.append(f"climate={da.climate_regime}")
    if da.max_duration_years > 27.0:
        deviations.append(f"duration_cap={da.max_duration_years:.0f} yr (>27 yr)")
    if da.peak_workforce > 35000:
        deviations.append(f"workforce_cap={da.peak_workforce:,} (>35k)")
    if da.working_days_per_year > 300:
        deviations.append(f"working_days={da.working_days_per_year} (>300)")
    if da.effective_shift_hours > 8.5 + 1e-6:
        deviations.append(f"shift_hours={da.effective_shift_hours:.1f} (>8.5)")
    if da.shifts_per_day > 1:
        deviations.append(f"shifts_per_day={da.shifts_per_day}")
    if da.labor_regime != "rotating_corvee_plus_pros":
        deviations.append(f"labor_regime={da.labor_regime}")
    if da.quarry_active_benches > 2:
        deviations.append(f"quarry_benches={da.quarry_active_benches} (>2)")
    if da.nile_access != "khufu_branch_seasonal":
        deviations.append(f"nile_access={da.nile_access}")
    if da.draft_animals.oxen > 0 or da.draft_animals.elephants > 0:
        deviations.append(f"animals=oxen:{da.draft_animals.oxen},elephants:{da.draft_animals.elephants}")
    if da.stone_form != "solid_quarried":
        deviations.append(f"stone_form={da.stone_form}")
    non_strict_tech = [t for t in da.allowed_tech_tiers if t != "old_kingdom_attested"]
    if non_strict_tech:
        deviations.append(f"extra_tech={','.join(non_strict_tech)}")
    for na in plan.novel_assumptions:
        deviations.append(f"novel:{na.id}")

    return {
        "deviation_count": len(deviations),
        "deviations": deviations,
    }


def run_tightening_ratchet(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    seed: int = 42,
) -> list[RatchetStep]:
    """Mode A Monotonic Tightening Ratchet: peel back disputed assumptions one axis at a time.

    Reveals each plan's Minimal Necessary Assumptions Frontier — which exact
    assumptions do the real physics work vs. which ones don't even matter.
    """
    cfg = SimulatorConfig(
        supply_mode="coupled", run_micro_des=True, stochastic_runs=DEFAULT_SHOCK_RUNS, seed=seed
    )
    da = plan.disputed_assumptions

    probes: list[tuple[str, str, ConstructionPlan]] = [
        ("baseline", "as_submitted", plan),
        (
            "duration_cap",
            f"<=27.0 yr ({min(da.max_duration_years, 27.0):.0f} yr)",
            plan.model_copy(
                update={
                    "disputed_assumptions": da.model_copy(
                        update={"max_duration_years": min(da.max_duration_years, 27.0)}
                    )
                }
            ),
        ),
        (
            "duration_cap",
            f"<=20.0 yr ({min(da.max_duration_years, 20.0):.0f} yr)",
            plan.model_copy(
                update={
                    "disputed_assumptions": da.model_copy(
                        update={"max_duration_years": min(da.max_duration_years, 20.0)}
                    )
                }
            ),
        ),
        (
            "calendar_and_shift",
            "300 d/yr x 8.5 h",
            plan.model_copy(
                update={
                    "disputed_assumptions": da.model_copy(
                        update={
                            "working_days_per_year": min(da.working_days_per_year, 300),
                            "effective_shift_hours": min(da.effective_shift_hours, 8.5),
                        }
                    )
                }
            ),
        ),
        (
            "shifts_per_day",
            "1 shift",
            plan.model_copy(update={"disputed_assumptions": da.model_copy(update={"shifts_per_day": 1})}),
        ),
        (
            "quarry_benches",
            "1 bench (Dubray)",
            plan.model_copy(
                update={"disputed_assumptions": da.model_copy(update={"quarry_active_benches": 1})}
            ),
        ),
        (
            "climate_and_nile",
            "arid + seasonal Nile",
            plan.model_copy(
                update={
                    "disputed_assumptions": da.model_copy(
                        update={"climate_regime": "late_ahp_arid", "nile_access": "khufu_branch_seasonal"}
                    )
                }
            ),
        ),
        (
            "draft_animals",
            "zero oxen/elephants",
            plan.model_copy(
                update={
                    "disputed_assumptions": da.model_copy(
                        update={
                            "draft_animals": DraftAnimalConfig(
                                donkeys=da.draft_animals.donkeys, oxen=0, elephants=0
                            )
                        }
                    )
                }
            ),
        ),
        (
            "labor_regime",
            "coerced_slaves",
            plan.model_copy(
                update={"disputed_assumptions": da.model_copy(update={"labor_regime": "coerced_slaves"})}
            ),
        ),
    ]

    steps: list[RatchetStep] = []
    for axis, label, candidate in probes:
        rep = evaluate_plan(site, primitives, candidate, cfg)
        ss = rep.stochastic_summary
        assert ss is not None
        failing = [k for k, g in rep.gates.items() if g.status.value == "HARD_FAIL"]
        if rep.micro_des_audit and rep.micro_des_audit.deadlocks_detected > 0:
            failing.append("MICRO_DES_DEADLOCK")
        steps.append(
            RatchetStep(
                axis=axis,
                tightened_to=label,
                physics_verdict=rep.overall_physics_verdict,
                years_base=rep.estimated_years_total,
                p90_years=ss.p90_years,
                on_time_probability=ss.on_time_probability,
                failing_gates=failing,
            )
        )
    return steps


def archive_agent_run(
    slug: str,
    plan: ConstructionPlan,
    trace_md: str,
    base_dir: Path | None = None,
) -> tuple[Path, FeasibilityReport, list[RatchetStep]]:
    """Deterministically evaluate, ratchet, and archive an agent run under plans/agent-runs/<slug>/."""
    root = base_dir or repo_root()
    site = load_site(plan.site_id, root)
    prims = load_primitives(root)
    wvs = load_worldviews(root)
    wv = wvs.get(plan.worldview_id) if plan.worldview_id else None

    cfg = SimulatorConfig(
        supply_mode="coupled", run_micro_des=True, stochastic_runs=DEFAULT_SHOCK_RUNS, seed=42
    )
    rep = evaluate_plan(site, prims, plan, cfg, worldview=wv)
    sp = compute_shadow_prices(site, prims, plan, supply_mode="coupled")
    surv = compute_primitive_survival(site, prims, plan, supply_mode="coupled")
    rep = rep.model_copy(
        update={
            "shadow_prices_years_per_plus10pct": sp,
            "primitive_survival_fraction": surv,
        }
    )
    ratchet = run_tightening_ratchet(site, prims, plan, seed=42)
    slack = compute_assumption_slack(plan)

    run_dir = root / "plans" / "agent-runs" / slug
    run_dir.mkdir(parents=True, exist_ok=True)
    (run_dir / "plan.yaml").write_text(
        yaml.safe_dump(plan.model_dump(mode="json"), sort_keys=False), encoding="utf-8"
    )
    (run_dir / "report.json").write_text(rep.model_dump_json(indent=2) + "\n", encoding="utf-8")
    (run_dir / "ratchet.json").write_text(
        json.dumps({"assumption_slack": slack, "ratchet": [asdict(s) for s in ratchet]}, indent=2) + "\n",
        encoding="utf-8",
    )
    (run_dir / "trace.md").write_text(trace_md.strip() + "\n", encoding="utf-8")
    return run_dir, rep, ratchet


def write_phase5_leaderboard(base_dir: Path | None = None) -> Path:
    """Compile unified Phase 5 leaderboard comparing archived Pharaoh Agent runs against top baselines."""
    root = base_dir or repo_root()
    prims = load_primitives(root)
    wvs = load_worldviews(root)
    cfg = SimulatorConfig(
        supply_mode="coupled", run_micro_des=True, stochastic_runs=DEFAULT_SHOCK_RUNS, seed=42
    )

    runs_dir = root / "plans" / "agent-runs"
    agent_dirs = (
        sorted(p for p in runs_dir.iterdir() if p.is_dir() and (p / "plan.yaml").exists())
        if runs_dir.exists()
        else []
    )

    agent_rows: list[str] = []
    ratchet_sections: list[str] = []

    for rdir in agent_dirs:
        plan = load_plan(rdir / "plan.yaml")
        site = load_site(plan.site_id, root)
        wv = wvs.get(plan.worldview_id) if plan.worldview_id else None
        rep = evaluate_plan(site, prims, plan, cfg, worldview=wv)
        surv = compute_primitive_survival(site, prims, plan, supply_mode="coupled")
        rob = compute_engine_constant_pass_rate(site, prims, plan, supply_mode="coupled", n_draws=100)
        ratchet = run_tightening_ratchet(site, prims, plan, seed=42)
        slack = compute_assumption_slack(plan)
        e2 = rep.engine2_report
        ss = rep.stochastic_summary
        assert e2 is not None and ss is not None

        failing = [k for k, g in rep.gates.items() if g.status.value == "HARD_FAIL"]
        if rep.micro_des_audit and rep.micro_des_audit.deadlocks_detected > 0:
            failing.append("DES")
        fail_str = ", ".join(failing) if failing else "—"
        v_disp = (
            f"**{rep.detailed_verdict}** ({rob * 100:.0f}%, {len(rep.conditions)} conditions)"
            if rep.possible
            else f"**{rep.detailed_verdict}**"
        )

        agent_rows.append(
            f"| `{rdir.name}` | `{plan.mode}` / `{plan.worldview_id or 'open'}` | "
            f"{v_disp} ({rep.overall_worldview_verdict}) | "
            f"{rep.estimated_years_total:.1f} yr | {ss.p50_years:.1f} / {ss.p90_years:.1f} yr | "
            f"{ss.on_time_probability * 100:.0f}% | {surv * 100:.0f}% | "
            f"{rep.total_temp_fill_m3 / 1e6:.2f}M m³ | {rep.embodied_mechanical_energy_tj:.1f} TJ | "
            f"{e2.peak_total_headcount_required:,} | {slack['deviation_count']} | {fail_str} | "
            f"`{rep.concordance.category.value}` |"
        )

        # Compact ratchet summary for this agent run
        breaks = [
            f"{s.axis}→`{s.tightened_to}` ({','.join(s.failing_gates) or 'slow'})"
            for s in ratchet
            if s.physics_verdict == "HARD_FAIL" or s.on_time_probability < 0.5
        ]
        survives = [
            f"{s.axis}→`{s.tightened_to}` ({s.on_time_probability * 100:.0f}%)"
            for s in ratchet[1:]
            if s.physics_verdict != "HARD_FAIL" and s.on_time_probability >= 0.5
        ]
        ratchet_sections.append(
            f"### `{rdir.name}` (`{plan.plan_id}`)\n"
            f"- **Description:** {plan.description}\n"
            f"- **Assumption Deviations from strict W1a ({slack['deviation_count']}):** {', '.join(slack['deviations']) or 'None (100% strict W1a)'}\n"
            f"- **Tightening Ratchet — Survives (≥50% on-time):** {', '.join(survives) or 'None'}\n"
            f"- **Tightening Ratchet — Breaks or Drops <50%:** {', '.join(breaks) or 'None (bulletproof across all probes!)'}\n"
        )

    out_path = root / "reports" / "phase5-agent-leaderboard.md"
    lines = [
        "# Phase 5 Dual-Mode Pharaoh Agent Leaderboard",
        "",
        "Generated deterministically via `uv run pyramids phase5`. Every archived agent submission is",
        "verified identically through Engine 1 (`G1–G6`), Engine 2 (`G7`), 2D `SimPy`/`shapely` Micro-DES,",
        "10,000-run Monte Carlo shocks, 3×3 T3 primitive survival, and the Mode A Monotonic Tightening Ratchet.",
        "",
        "## 1. Archived Pharaoh Agent Runs",
        "",
        "| Run Slug | Mode / Worldview | Physics (WV) | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Workers | Slack # | Failing | Concordance |",
        "|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|",
        *(
            agent_rows
            or ["| *(no agent runs archived yet)* | — | — | — | — | — | — | — | — | — | — | — | — |"]
        ),
        "",
        "## 2. Minimal Necessary Assumptions Frontiers (Tightening Ratchet)",
        "",
        *(ratchet_sections or ["No archived agent runs yet."]),
    ]
    out_path.write_text("\n".join(lines), encoding="utf-8")
    return out_path
