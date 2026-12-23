"""Command-line interface for closed-form bounds and Engine 1 benchmarks."""

from __future__ import annotations

import argparse
from pathlib import Path
from typing import Literal

import yaml

from pyramids.analysis.cross_site import run_cross_site_validation
from pyramids.analysis.sensitivity import (
    compute_engine_constant_pass_rate,
    compute_primitive_survival,
    compute_shadow_prices,
)
from pyramids.analysis.sweeps import write_phase4_report
from pyramids.benchmark.harness import (
    compute_assumption_slack,
    run_tightening_ratchet,
    write_phase5_leaderboard,
)
from pyramids.bounds.closed_form import (
    compute_gravity_floor,
    compute_haul_force_bound,
    compute_hydrostatic_bound,
    compute_straight_ramp_volume,
    min_corner_turn_pad_m,
)
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan
from pyramids.micro_des.stochastic import DEFAULT_SHOCK_RUNS


def cmd_bounds() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()

    print("=== 1. Datum-Split Gravity Energy Floor (Khufu) ===")
    for corner in ("low", "central", "high"):
        g = compute_gravity_floor(site, prims, bedrock_corner=corner, primitive_corner=corner)
        print(
            f"  [{corner:7s}] V_masonry={g.v_masonry_m3 / 1e6:.2f}M m3 | "
            f"Lifted={g.lifted_masonry_mass_mt:.2f} Mt | "
            f"E_monument={g.e_monument_above_base_tj:.2f} TJ | "
            f"E_quarry={g.e_quarry_to_base_tj:.2f} TJ | "
            f"E_harbor={g.e_harbor_to_plateau_tj:.2f} TJ | "
            f"Total={g.e_total_stone_gravity_tj:.2f} TJ"
        )

    print("\n=== 2. Straight External South Ramp Volume vs. Slope (w=12 m) ===")
    for h_target in (43.0, 65.0, 146.59):
        for grade in (0.07, 0.085, 0.10, 0.20):
            rv = compute_straight_ramp_volume(site, prims, h_target, grade, 12.0, "south")
            fit = "OK" if rv.fits_face_run_limit else "OVERFLOW"
            print(
                f"  H={h_target:6.1f}m grade={grade * 100:4.1f}% | "
                f"run={rv.run_length_m:6.0f}m ({fit:8s}) | "
                f"V_unret={rv.unretained_volume_m3 / 1e6:5.2f}M m3 ({rv.ratio_unretained_to_pyramid:4.2f}x pyr) | "
                f"V_ret={rv.retained_volume_m3 / 1e6:5.2f}M m3"
            )

    print("\n=== 3. Hauling Force & Corner Turning Bounds (grade=8.5%) ===")
    for label, mass_kg, length_m, width_m in (
        ("Core block (2.5 t)", 2500.0, 2.2, 1.3),
        ("Granite beam (60 t)", 60000.0, 7.5, 1.4),
    ):
        pad = min_corner_turn_pad_m(length_m, width_m)
        hf = compute_haul_force_bound(mass_kg, 0.085, prims.sledge_mu_k_tafla_sleepers.central, prims)
        print(
            f"  {label:20s} | steady={hf.steady_pull_n / 1e3:6.1f} kN | "
            f"design={hf.design_pull_n / 1e3:6.1f} kN | "
            f"haulers={hf.human_haulers_steady:3d} | min 90-deg turn pad={pad:.2f} m"
        )

    print("\n=== 4. Hydrostatic Wall Burst & Water-Lift Floor ===")
    for head in (15.0, 35.0, 50.0):
        hb = compute_hydrostatic_bound(head, wall_thickness_m=4.0, site=site, primitives=prims)
        print(
            f"  Head={head:4.0f}m | p={hb.pressure_mpa:.2f} MPa | "
            f"4m-wall sliding FoS={hb.unreinforced_masonry_sliding_fos:.2f} | "
            f"Lift energy={hb.water_lift_energy_mj_per_1000m3:.0f} MJ / 1000 m3"
        )


def cmd_benchmark(run_micro_des: bool = False, shocks: int = 0) -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    cfg = SimulatorConfig(
        supply_mode="infinite_base",
        run_micro_des=run_micro_des,
        stochastic_runs=shocks,
    )
    baseline_dir = repo_root() / "plans" / "baselines"
    plans = sorted(baseline_dir.glob("*.yaml"))
    if not plans:
        print("No baseline plans found in plans/baselines/")
        return

    if run_micro_des or shocks > 0:
        header = (
            f"{'Plan ID':30s} | {'Phys':9s} | {'Base':5s} | {'P50':5s} {'P90':5s} | "
            f"{'OnTime':6s} | {'DESPen':6s} | {'Dead':4s} | {'Clr(m)':6s} | {'Concordance':16s}"
        )
        print(f"=== Engine 1 + Phase 2 Audit (Micro-DES={run_micro_des}, Shocks={shocks}) ===")
        print(header)
        print("-" * len(header))
        for path in plans:
            plan = load_plan(path)
            rep = evaluate_plan(site, prims, plan, cfg)
            p50 = f"{rep.stochastic_summary.p50_years:5.1f}" if rep.stochastic_summary else "  -  "
            p90 = f"{rep.stochastic_summary.p90_years:5.1f}" if rep.stochastic_summary else "  -  "
            otp = (
                f"{rep.stochastic_summary.on_time_probability * 100:5.0f}%"
                if rep.stochastic_summary
                else "   -  "
            )
            pen = (
                f"{rep.micro_des_audit.congestion_penalty_applied:5.2f}x" if rep.micro_des_audit else "   -  "
            )
            dl = f"{rep.micro_des_audit.deadlocks_detected:4d}" if rep.micro_des_audit else "  - "
            clr = f"{rep.micro_des_audit.min_corner_clearance_m:+6.2f}" if rep.micro_des_audit else "   -  "
            print(
                f"{rep.plan_id:30s} | {rep.overall_physics_verdict:9s} | "
                f"{rep.estimated_years_total:5.1f} | {p50} {p90} | {otp} | {pen} | {dl} | "
                f"{clr} | {rep.concordance.category.value:16s}"
            )
        return

    header = (
        f"{'Plan ID':34s} | {'Phys':9s} | {'Years':5s} | {'TempFill':8s} | "
        f"{'Energy':7s} | {'G1':4s} {'G2':4s} {'G3':4s} {'G4':4s} {'G5':4s} {'G6':4s} | "
        f"{'Concordance':16s}"
    )
    print("=== Engine 1 ('Just Stack the Blocks') Comparative Benchmark ===")
    print(header)
    print("-" * len(header))

    short = {"PASS": "OK", "MARGINAL": "MARG", "HARD_FAIL": "FAIL"}
    for path in plans:
        plan = load_plan(path)
        rep = evaluate_plan(site, prims, plan, cfg)
        gs = " ".join(f"{short[rep.gates[k].status.value]:4s}" for k in ("G1", "G2", "G3", "G4", "G5", "G6"))
        print(
            f"{rep.plan_id:34s} | {rep.overall_physics_verdict:9s} | "
            f"{rep.estimated_years_total:5.1f} | {rep.total_temp_fill_m3 / 1e6:6.2f}M | "
            f"{rep.embodied_mechanical_energy_tj:5.1f}TJ | {gs} | {rep.concordance.category.value:16s}"
        )


def cmd_eval(
    plan_path: Path,
    run_micro_des: bool = False,
    shocks: int = 0,
    supply_mode: Literal["infinite_base", "coupled"] = "coupled",
    shadow_prices: bool = False,
    include_subterranean_works: bool = False,
    subterranean_volume_scale: float = 1.0,
    subterranean_depth_override_m: float | None = None,
) -> None:
    prims = load_primitives()
    plan = load_plan(plan_path)
    site = load_site(plan.site_id)
    rep = evaluate_plan(
        site,
        prims,
        plan,
        SimulatorConfig(
            supply_mode=supply_mode,
            run_micro_des=run_micro_des,
            stochastic_runs=shocks,
            include_subterranean_works=include_subterranean_works,
            subterranean_volume_scale=subterranean_volume_scale,
            subterranean_depth_override_m=subterranean_depth_override_m,
        ),
        worldview=load_worldviews().get(plan.worldview_id) if plan.worldview_id else None,
    )
    rob_str = ""
    partial = "" if supply_mode == "coupled" else " | PARTIAL: supply gate G7 not checked"
    if rep.possible:
        rob = compute_engine_constant_pass_rate(site, prims, plan, supply_mode=supply_mode, n_draws=100)
        rob_str = f" [const-rob={rob * 100:.0f}%]"
    print(
        f"Plan: {rep.plan_id} ({rep.detailed_verdict}{rob_str}) | {rep.estimated_years_total:.2f} yr{partial}"
    )
    for gid, gr in rep.gates.items():
        print(
            f"  {gid} [{gr.status.value:9s}] margin={gr.min_margin:+.3f} @ z={gr.worst_elevation_m:.1f}m | {gr.name}"
        )
        for v in gr.violations:
            print(f"       -> {v}")
        for v in gr.conditions:
            print(f"       ?  depends on: {v}")
    if rep.engine2_report:
        e2 = rep.engine2_report
        print(
            f"Engine 2 ({e2.labor_regime}, {e2.shifts_per_day} shift): "
            f"quarry={e2.quarry_core_m3_per_day:.0f} m3/d ({e2.quarry_constrained_years:.1f} yr, "
            f"{'QUARRY-BOUND' if e2.is_quarry_bound else 'lift-bound'}) | "
            f"headcount={e2.peak_total_headcount_required:,} | "
            f"food={e2.daily_human_food_mkcal:.1f}M kcal/d | "
            f"mortar_fuel={e2.mortar_kiln_fuel_kt:.1f} kt | Cu_loss={e2.copper_abrasion_loss_tonnes:.1f} t | "
            f"forage={e2.annual_animal_forage_kt:.1f} kt/yr"
        )
    if rep.subterranean_audit:
        sa = rep.subterranean_audit
        print(
            f"Subterranean (G8 v3.0, {sa.excavation_method}/{sa.ventilation_strategy}, scale={sa.volume_scale_applied:.1f}x, "
            f"depth={sa.effective_depth_m:.0f}m -> floor {sa.cavern_floor_asl_m:.1f}m vs WT {sa.flood_water_table_asl_m:.1f}m ASL): "
            f"exc={sa.total_subterranean_excavation_m3:,.0f} m3 | "
            f"sub_time={sa.total_subterranean_years:.2f} yr (delay=+{sa.critical_path_delay_years:.2f} yr) | "
            f"O2_lamp={sa.o2_lamp_endurance_hours:.1f}h | seep={sa.karst_seepage_m3_per_day:.0f} m3/d (dw={sa.dewatering_workers}) | "
            f"crown_FoS={sa.crown_pillar_fos:.2f} | roof_FoS={sa.roof_delamination_fos:.2f} | ug_wk={sa.peak_underground_workers}"
        )
    if shadow_prices:
        sp = compute_shadow_prices(site, prims, plan, supply_mode=supply_mode)
        surv = compute_primitive_survival(site, prims, plan, supply_mode=supply_mode)
        print(f"T3 3x3 Primitive Survival: {surv * 100:.0f}%")
        print("Shadow prices (delta years):")
        for lever, delta in sp.items():
            print(f"  {lever:28s}: {delta:+.3f} yr")
    if rep.micro_des_audit:
        ma = rep.micro_des_audit
        print(
            f"Micro-DES (courses {ma.courses_checked}): deadlocks={ma.deadlocks_detected} | "
            f"max_util={ma.max_queue_utilization:.2f} (worst C{ma.worst_course}) | "
            f"penalty={ma.congestion_penalty_applied:.2f}x | min_clearance={ma.min_corner_clearance_m:+.2f}m"
        )
    if rep.stochastic_summary:
        ss = rep.stochastic_summary
        print(
            f"Stochastic ({ss.runs} seeds): P50={ss.p50_years:.1f} yr | P90={ss.p90_years:.1f} yr | "
            f"P99={ss.p99_years:.1f} yr | P(on-time)={ss.on_time_probability * 100:.0f}%"
        )
    print(f"Worldview {plan.worldview_id or 'open'}: {rep.overall_worldview_verdict}")
    print(f"Concordance: {rep.concordance.category.value}")
    for item in rep.concordance.novel_unattested:
        print(f"  unattested: {item}")


def cmd_sensitivity(plan_path: Path | None = None) -> None:
    prims = load_primitives()
    target = plan_path or (repo_root() / "plans" / "baselines" / "02-hybrid-external-ramp.yaml")
    base = load_plan(target)
    site = load_site(base.site_id)
    cfg = SimulatorConfig(supply_mode="infinite_base")

    print(f"=== Engine 1 Labor & Schedule Sensitivity ({base.plan_id}) ===")
    print("\n1. Workforce size (8.5 h/day, 300 d/yr):")
    for wf in (2000, 5000, 10000, 15000, 25000, 35000, 100000):
        p = base.model_copy(
            update={
                "disputed_assumptions": base.disputed_assumptions.model_copy(
                    update={"peak_workforce": wf, "effective_shift_hours": 8.5, "working_days_per_year": 300}
                )
            }
        )
        r = evaluate_plan(site, prims, p, cfg)
        print(
            f"  workforce={wf:6d} | years={r.estimated_years_total:5.1f} "
            f"(bulk={r.estimated_years_bulk_stacking:4.1f}, temp={r.estimated_years_temp_works_and_finishing:4.1f}) "
            f"| {r.overall_physics_verdict}"
        )

    print("\n2. Effective shift hours/day (25,000 workers, 300 d/yr):")
    for hrs in (5.0, 6.5, 8.5, 10.0, 12.0):
        p = base.model_copy(
            update={
                "disputed_assumptions": base.disputed_assumptions.model_copy(
                    update={
                        "peak_workforce": 25000,
                        "effective_shift_hours": hrs,
                        "working_days_per_year": 300,
                    }
                )
            }
        )
        r = evaluate_plan(site, prims, p, cfg)
        print(f"  shift={hrs:4.1f} h/d | years={r.estimated_years_total:5.1f} | {r.overall_physics_verdict}")

    print("\n3. Working days/year (25,000 workers, 8.5 h/day):")
    for days in (120, 200, 250, 300, 350):
        p = base.model_copy(
            update={
                "disputed_assumptions": base.disputed_assumptions.model_copy(
                    update={
                        "peak_workforce": 25000,
                        "effective_shift_hours": 8.5,
                        "working_days_per_year": days,
                    }
                )
            }
        )
        r = evaluate_plan(site, prims, p, cfg)
        print(f"  days={days:3d}/yr   | years={r.estimated_years_total:5.1f} | {r.overall_physics_verdict}")


def cmd_coupled() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=DEFAULT_SHOCK_RUNS)
    plans = sorted((repo_root() / "plans" / "baselines").glob("*.yaml"))

    header = (
        f"{'Plan ID':28s} | {'Phys':9s} | {'Yrs':5s} {'P90':5s} | {'QryYr':5s} {'QryBnd':6s} | "
        f"{'Workers':7s} | {'Forage':7s} | {'Fuel':6s} | {'G7':4s}"
    )
    print("=== Engine 1 + Engine 2 Coupled Supply Audit (Micro-DES + 100 Shocks) ===")
    print(header)
    print("-" * len(header))
    short = {"PASS": "OK", "MARGINAL": "MARG", "HARD_FAIL": "FAIL"}
    for path in plans:
        rep = evaluate_plan(site, prims, load_plan(path), cfg)
        e2 = rep.engine2_report
        assert e2 is not None
        p90 = f"{rep.stochastic_summary.p90_years:5.1f}" if rep.stochastic_summary else "  -  "
        g7 = short[rep.gates["G7"].status.value]
        print(
            f"{rep.plan_id:28s} | {rep.overall_physics_verdict:9s} | "
            f"{rep.estimated_years_total:5.1f} {p90} | {e2.quarry_constrained_years:5.1f} "
            f"{'YES' if e2.is_quarry_bound else 'no':6s} | {e2.peak_total_headcount_required:7,d} | "
            f"{e2.annual_animal_forage_kt:5.1f}kt | {e2.mortar_kiln_fuel_kt:4.1f}kt | {g7:4s}"
        )


def cmd_labor_compare() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    base = load_plan(repo_root() / "plans" / "baselines" / "10-wildcard-novel-cradle.yaml")
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=DEFAULT_SHOCK_RUNS)

    print(f"=== Labor Regime & Shift Comparison ({base.plan_id}, Coupled Engine 1+2) ===")
    cases = [
        ("Coerced slaves (1 shift)", "coerced_slaves", 1, 2),
        ("Rotating corvee + pros (1 shift)", "rotating_corvee_plus_pros", 1, 2),
        ("Permanent pros (1 shift)", "permanent_professionals", 1, 2),
        ("Permanent pros (2 staggered shifts)", "permanent_professionals", 2, 2),
        ("Single-bench quarry (Dubray test)", "rotating_corvee_plus_pros", 1, 1),
    ]
    for label, regime, shifts, benches in cases:
        p = base.model_copy(
            update={
                "disputed_assumptions": base.disputed_assumptions.model_copy(
                    update={
                        "labor_regime": regime,
                        "shifts_per_day": shifts,
                        "quarry_active_benches": benches,
                        "peak_workforce": 30000,
                    }
                )
            }
        )
        r = evaluate_plan(site, prims, p, cfg)
        e2 = r.engine2_report
        ss = r.stochastic_summary
        assert e2 is not None and ss is not None
        print(
            f"  {label:36s} | {r.overall_physics_verdict:9s} | yrs={r.estimated_years_total:4.1f} "
            f"(P90={ss.p90_years:4.1f}, onTime={ss.on_time_probability * 100:3.0f}%) | "
            f"quarry={e2.quarry_core_m3_per_day:5.0f} m3/d ({'QRY' if e2.is_quarry_bound else 'LFT'}) | "
            f"headcount={e2.peak_total_headcount_required:6,d} (supp={e2.support_and_guard_workers:4,d})"
        )


def cmd_phase4() -> None:
    md_path, json_path, sweep = write_phase4_report()
    print(f"Wrote Phase 4 reports:\n  - {md_path}\n  - {json_path}")
    print(
        f"2,000-point Pareto sweep completed in {sweep.elapsed_s:.2f} s | "
        f"{sweep.pass_count:,}/{sweep.n_points:,} feasible ({sweep.pass_fraction * 100:.1f}%) | "
        f"fastest={sweep.min_years_passing} yr"
    )


def cmd_ratchet(plan_path: Path) -> None:
    prims = load_primitives()
    plan = load_plan(plan_path)
    site = load_site(plan.site_id)
    slack = compute_assumption_slack(plan)
    steps = run_tightening_ratchet(site, prims, plan, seed=42)
    print(f"=== Mode A Monotonic Tightening Ratchet ({plan.plan_id}) ===")
    print(
        f"Deviations from strict W1a ({slack['deviation_count']}): {', '.join(slack['deviations']) or 'None'}"
    )
    print(
        f"{'Axis':18s} | {'Tightened To':22s} | {'Phys':9s} | {'Base':5s} | {'P90':5s} | {'OnTime':6s} | Failing"
    )
    print("-" * 96)
    for st in steps:
        fails = ", ".join(st.failing_gates) if st.failing_gates else "-"
        print(
            f"{st.axis:18s} | {st.tightened_to:22s} | {st.physics_verdict:9s} | "
            f"{st.years_base:5.1f} | {st.p90_years:5.1f} | {st.on_time_probability * 100:5.0f}% | {fails}"
        )


def cmd_phase5() -> None:
    out = write_phase5_leaderboard()
    print(f"Wrote Phase 5 agent leaderboard: {out}")


def cmd_phase6() -> None:
    md_path, json_path, records = run_cross_site_validation()
    print(f"Wrote Phase 6 cross-site reports ({len(records)} monuments):\n  - {md_path}\n  - {json_path}")


def _check_plan_file(path: Path) -> None:
    """Exit with a readable message, not a traceback, when a plan file cannot be used."""
    try:
        load_plan(path)
    except (OSError, ValueError, yaml.YAMLError) as err:
        raise SystemExit(f"Cannot use plan {path}:\n{err}") from None


def main() -> None:
    parser = argparse.ArgumentParser(prog="pyramids", description="Building the Pyramids simulator CLI")
    sub = parser.add_subparsers(dest="cmd", required=True)
    sub.add_parser("bounds", help="Run Phase 0 closed-form analytical bounds")
    p_bench = sub.add_parser("benchmark", help="Run Engine 1 benchmark across plans/baselines/*.yaml")
    p_bench.add_argument("--micro-des", action="store_true", help="Enable 2D SimPy/shapely spot-checker")
    p_bench.add_argument("--shocks", type=int, default=0, help="Number of Monte Carlo shock seeds")
    sub.add_parser("audit", help="Run full Phase 2 Micro-DES + 10,000-run Monte Carlo shock audit")
    sub.add_parser("coupled", help="Run Phase 3 Engine 1 + Engine 2 coupled supply audit")
    sub.add_parser("labor-compare", help="Compare slaves vs. corvee vs. professionals & 1 vs. 2 shifts")
    sub.add_parser("phase4", help="Generate Phase 4 full baseline matrix, shadow prices & 2,000-pt sweep")
    p_ratch = sub.add_parser("ratchet", help="Run Mode A monotonic tightening ratchet on a plan")
    p_ratch.add_argument("plan", type=Path)
    sub.add_parser("phase5", help="Compile Phase 5 Dual-Mode Pharaoh Agent Leaderboard")
    sub.add_parser("phase6", help="Run Phase 6 Cross-Site Validation across all 10 monuments")
    p_eval = sub.add_parser("eval", help="Evaluate a single ConstructionPlan YAML")
    p_eval.add_argument("plan", type=Path)
    p_eval.add_argument("--micro-des", action="store_true", help="Enable 2D SimPy/shapely spot-checker")
    p_eval.add_argument("--shocks", type=int, default=0, help="Number of Monte Carlo shock seeds")
    p_eval.add_argument("--coupled", action="store_true", help="Check supply gate G7 (now the default)")
    p_eval.add_argument("--no-supply", action="store_true", help="Skip supply gate G7 (partial verdict)")
    p_eval.add_argument(
        "--shadow-prices", action="store_true", help="Compute finite-difference shadow prices"
    )
    p_eval.add_argument(
        "--subterranean",
        action="store_true",
        help="Enable optional Gate G8 subterranean tunneling, leveling & crown-pillar audit",
    )
    p_eval.add_argument(
        "--subterranean-scale",
        type=float,
        default=1.0,
        help="Multiplier on mapped subterranean volume/length to test unmapped extent sensitivity",
    )
    p_eval.add_argument(
        "--subterranean-depth",
        type=float,
        default=None,
        help="Override subterranean crown depth (m) to test deep karst aquifer flooding (e.g., 45 m)",
    )
    p_sens = sub.add_parser("sensitivity", help="Run Engine 1 workforce/shift/calendar sensitivity sweeps")
    p_sens.add_argument("plan", type=Path, nargs="?", default=None)

    args = parser.parse_args()
    if args.cmd == "bounds":
        cmd_bounds()
    elif args.cmd == "benchmark":
        cmd_benchmark(run_micro_des=args.micro_des, shocks=args.shocks)
    elif args.cmd == "audit":
        cmd_benchmark(run_micro_des=True, shocks=DEFAULT_SHOCK_RUNS)
    elif args.cmd == "coupled":
        cmd_coupled()
    elif args.cmd == "labor-compare":
        cmd_labor_compare()
    elif args.cmd == "phase4":
        cmd_phase4()
    elif args.cmd == "ratchet":
        cmd_ratchet(args.plan)
    elif args.cmd == "phase5":
        cmd_phase5()
    elif args.cmd == "phase6":
        cmd_phase6()
    elif args.cmd == "eval":
        _check_plan_file(args.plan)
        cmd_eval(
            args.plan,
            run_micro_des=args.micro_des,
            shocks=args.shocks,
            supply_mode="infinite_base" if args.no_supply else "coupled",
            shadow_prices=args.shadow_prices,
            include_subterranean_works=args.subterranean,
            subterranean_volume_scale=args.subterranean_scale,
            subterranean_depth_override_m=args.subterranean_depth,
        )
    elif args.cmd == "sensitivity":
        cmd_sensitivity(args.plan)


if __name__ == "__main__":
    main()
