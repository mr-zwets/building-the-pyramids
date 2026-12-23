"""Counterfactual & Monte Carlo experiments behind docs/key-insights-and-caveats.md.

1. Menkaure granite counterfactual (~3,500 blocks, Courses 1-22, 95% dolerite + 5% selective sawing).
2. Uncapped Rankine retaining-wall cubic volume explosion (H=20..100 m) + mudbrick crushing (~28-30 m).
3. Bent vs Red Pyramid geometric & mean-load summary (frustum volume & W/A).
4. Cross-site megalith phase diagram (120 t -> 131 t -> 200 t -> 400 t -> 800 t) on tafla vs rollers.
5. 200-draw T3 + mass Monte Carlo (as-submitted vs 27x85 mm real 2.09 m Grand Gallery rope control).
6. Viable Architecture Family Census across all 11 Khufu construction families + historical tie-breakers.
7. Disputed-Assumptions Global Sensitivity Matrix (Nile height/seasonality, epoch/climate, quarry
   benches, labor regime, shifts, working days, workforce cap, draft animals).
8. Lowest workforce cap at which each representative Khufu plan still passes.
9. The rope gate for the main Khufu plans with ropes of at most 6.5, 8 and 11 cm.
10. What-if: wrap-around ramps keyed to the pyramid face at several strengths.
"""

from __future__ import annotations

import json
import math
import random
import time
from typing import Any

from pyramids.analysis.cross_site import build_site_archetype_plans
from pyramids.analysis.sensitivity import compute_minimum_workforce_cap, with_face_seating, with_step_staging
from pyramids.bounds.closed_form import compute_gravity_wall_equilibrium
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import (
    BoundedValue,
    ConstructionPlan,
    DraftAnimalConfig,
    EdgeType,
    MegalithPlan,
    PrimitiveSet,
    SimulatorConfig,
)
from pyramids.engine1.simulator import evaluate_plan

KHUFU_PLANS = (
    ("strict_w1a_v7", "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml"),
    ("houdin_04b", "plans/baselines/04b-houdin-steelman-2shift.yaml"),
    ("rosell_06b", "plans/baselines/06b-rosell-roig-steelman.yaml"),
)


def exp1_menkaure_granite_counterfactual() -> dict[str, Any]:
    """Compare Menkaure rough-boss anathyrosis vs smoothed bosses vs 6-face optical vs all-96 granite."""
    root = repo_root()
    prims = load_primitives(root)
    mk = load_site("giza-menkaure", root)
    base_plan = dict(build_site_archetype_plans(mk))["A_attested_ramp"]
    # Evaluate against Menkaure's realistic ~22-year reign ceiling as well as 27-year Khufu baseline
    plan_22 = base_plan.model_copy(
        update={
            "disputed_assumptions": base_plan.disputed_assumptions.model_copy(
                update={"max_duration_years": 22.0}
            )
        }
    )
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)
    meg0 = mk.megaliths[0]  # 3,500 blocks, 2.0 x 1.5 x 1.0 m (~10,500 m3), rough outer boss (0.38)

    # Exact 6-face SA per 2.0x1.5x1.0 m block = 13.0 m2; outer face = 2.0 m2 (15.4%)
    cases = [
        (
            "A_observed_16c_rough_boss_anathyrosis",
            "Observed 16 courses, rough outer bosses & rough backs, dolerite anathyrosis joints",
            meg0,
            22.0,
        ),
        (
            "B_observed_16c_smoothed_outer_bosses",
            "Observed 16 courses + smoothing 7,000 m2 outer bosses top-down (+2.5 cm boss removal)",
            meg0.model_copy(
                update={
                    "dressed_face_fraction": 0.54,
                    "dressing_depth_cm": 1.65,
                    "saw_fraction": 0.05,
                }
            ),
            22.0,
        ),
        (
            "C_observed_16c_full_6face_optical",
            "Observed 16 courses, hypothetical full 6-face optical dressing (15% Cu saw, 2.0 cm)",
            meg0.model_copy(
                update={
                    "dressed_face_fraction": 1.00,
                    "dressing_depth_cm": 2.0,
                    "saw_fraction": 0.15,
                }
            ),
            22.0,
        ),
        (
            "D_hypothetical_all_96c_rough_boss",
            "Hypothetical ALL 96 courses in granite (3.23x casing volume = 11,300 blocks), rough bosses",
            meg0.model_copy(
                update={
                    "count": int(meg0.count * 3.23),
                    "enclosing_course_max": 96,
                    "dressed_face_fraction": 0.38,
                    "dressing_depth_cm": 1.2,
                    "saw_fraction": 0.05,
                }
            ),
            22.0,
        ),
        (
            "E_hypothetical_all_96c_smoothed_outer",
            "Hypothetical ALL 96 courses in granite, smoothed outer faces",
            meg0.model_copy(
                update={
                    "count": int(meg0.count * 3.23),
                    "enclosing_course_max": 96,
                    "dressed_face_fraction": 0.54,
                    "dressing_depth_cm": 1.65,
                    "saw_fraction": 0.05,
                }
            ),
            22.0,
        ),
    ]

    results: dict[str, Any] = {}
    for key, label, meg_variant, reign_cap in cases:
        s_var = mk.model_copy(update={"megaliths": [meg_variant]})
        r450 = evaluate_plan(s_var, prims, plan_22, cfg)
        assert r450.engine2_report is not None
        e2 = r450.engine2_report
        results[key] = {
            "label": label,
            "reign_cap_yr": reign_cap,
            "blocks": meg_variant.count,
            "dressed_face_fraction": meg_variant.dressed_face_fraction,
            "saw_fraction": meg_variant.saw_fraction,
            "granite_prep_years_450_spec": round(e2.granite_prep_years, 2),
            "granite_prep_years_900_spec_est": round(e2.granite_prep_years / 2.0, 2),
            "granite_stall_years": round(e2.granite_stall_years, 2),
            "coupled_total_years": round(r450.estimated_years_total, 2),
            "copper_loss_tonnes": round(e2.copper_abrasion_loss_tonnes, 1),
            "verdict_at_22yr": r450.overall_physics_verdict,
        }
    return results


def exp1b_menkaure_pounding_rate_sweep() -> list[dict[str, Any]]:
    """Exp 1 cases A and B across the sourced dolerite-pounding band (primitives.yaml low/central/high)."""
    root = repo_root()
    prims = load_primitives(root)
    mk = load_site("giza-menkaure", root)
    plan = dict(build_site_archetype_plans(mk))["A_attested_ramp"]
    plan = plan.model_copy(
        update={
            "disputed_assumptions": plan.disputed_assumptions.model_copy(update={"max_duration_years": 22.0})
        }
    )
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)
    rough = mk.megaliths[0]
    smooth = rough.model_copy(
        update={"dressed_face_fraction": 0.54, "dressing_depth_cm": 1.65, "saw_fraction": 0.05}
    )
    band = prims.dolerite_pound_granite_cm3_per_hr
    rows: list[dict[str, Any]] = []
    for finish, meg in (("rough", rough), ("smoothed", smooth)):
        for rate in (band.low, band.central, band.high):
            p2 = prims.model_copy(
                update={"dolerite_pound_granite_cm3_per_hr": band.model_copy(update={"central": rate})}
            )
            rep = evaluate_plan(mk.model_copy(update={"megaliths": [meg]}), p2, plan, cfg)
            assert rep.engine2_report is not None
            rows.append(
                {
                    "finish": finish,
                    "pounding_cm3_per_hr": rate,
                    "granite_prep_years": round(rep.engine2_report.granite_prep_years, 1),
                    "total_years": round(rep.estimated_years_total, 1),
                    "verdict_at_22yr": rep.detailed_verdict,
                }
            )
    return rows


def exp2_uncapped_ramp_cubic_volume_and_mudbrick_sweep() -> list[dict[str, Any]]:
    """Sweep uncapped Rankine gravity walls (H=20..100 m) at 8.5% grade on Khufu."""
    root = repo_root()
    prims = load_primitives(root)
    khufu = load_site("giza-khufu", root)
    phi_rad = math.radians(prims.ramp_angle_of_repose_deg.central)
    rho_fill = prims.ramp_fill_density_kg_m3.central
    rho_wall = khufu.core_density_kg_m3.central
    mu_j = prims.masonry_joint_mu.central
    g = prims.gravity_m_s2.central
    grade = 0.085
    max_south_run = khufu.plateau.max_ramp_run_by_face_m["south"]

    rows: list[dict[str, Any]] = []
    for h in [20.0, 25.0, 30.0, 40.0, 43.0, 50.0, 55.0, 60.0, 65.0, 70.0, 80.9, 100.0]:
        gw_stone = compute_gravity_wall_equilibrium(
            h, "dressed_stone_retained", rho_fill, rho_wall, phi_rad, mu_j, g
        )
        gw_mud = compute_gravity_wall_equilibrium(
            h, "tafla_mudbrick_cellular", rho_fill, rho_wall, phi_rad, mu_j, g
        )
        run_m = h / grade
        # Two flanking trapezoidal dressed-stone gravity walls integrated over triangular ramp profile
        wall_vol = 2.0 * (1.0 / 3.0) * 0.625 * gw_stone.actual_wall_base_m * h * run_m
        fill_vol = 0.5 * 14.0 * h * h / grade
        rows.append(
            {
                "height_m": h,
                "run_m_at_8_5pct": round(run_m, 0),
                "fits_south_plateau_750m": run_m <= max_south_run,
                "stone_req_base_m": round(gw_stone.actual_wall_base_m, 1),
                "stone_min_fos": round(gw_stone.min_fos, 2),
                "stone_toe_mpa": round(gw_stone.toe_bearing_mpa, 2),
                "stone_wall_vol_m3": round(wall_vol, 0),
                "stone_wall_pct_of_khufu": round(100.0 * wall_vol / khufu.gross_volume_m3, 1),
                "total_ramp_vol_pct_of_khufu": round(
                    100.0 * (wall_vol + fill_vol) / khufu.gross_volume_m3, 1
                ),
                "mudbrick_min_fos": round(gw_mud.min_fos, 2),
                "mudbrick_toe_mpa": round(gw_mud.toe_bearing_mpa, 2),
                "mudbrick_passes_1_2": gw_mud.min_fos >= 1.20,
            }
        )
    return rows


def exp3_bent_vs_red_pyramid_load_summary() -> dict[str, Any]:
    """Exact geometric volume, upper-masonry relief above z=47.04 m, and mean base load (W/A)."""
    root = repo_root()
    bent = load_site("dashur-bent", root)
    red = load_site("dashur-red", root)
    rho = 2250.0
    g = 9.793
    base = bent.base_side_m
    z_bend = 47.04
    tan_low = math.tan(math.radians(54.45))
    h_unbent = (base / 2.0) * tan_low
    v_unbent = (1.0 / 3.0) * (base**2) * h_unbent
    v_bent = bent.gross_volume_m3

    side_bend = base - 2.0 * (z_bend / tan_low)
    v_below_bend = (z_bend / 3.0) * (base**2 + base * side_bend + side_bend**2)
    v_upper_unbent = v_unbent - v_below_bend
    v_upper_bent = v_bent - v_below_bend

    mean_stress_unbent_mpa = (v_unbent * rho * g) / (base**2 * 1e6)
    mean_stress_bent_mpa = (v_bent * rho * g) / (base**2 * 1e6)
    mean_stress_red_mpa = (red.gross_volume_m3 * rho * g) / (red.base_side_m**2 * 1e6)

    return {
        "unbent_height_m": round(h_unbent, 2),
        "bent_height_m": bent.original_height_m,
        "height_reduction_pct": round(100.0 * (1.0 - bent.original_height_m / h_unbent), 1),
        "unbent_volume_m3": round(v_unbent, 0),
        "bent_volume_m3": round(v_bent, 0),
        "total_volume_saved_pct": round(100.0 * (1.0 - v_bent / v_unbent), 1),
        "remaining_upper_volume_above_47m_saved_pct": round(100.0 * (1.0 - v_upper_bent / v_upper_unbent), 1),
        "mean_base_stress_unbent_mpa": round(mean_stress_unbent_mpa, 2),
        "mean_base_stress_bent_mpa": round(mean_stress_bent_mpa, 2),
        "mean_base_stress_red_pyramid_mpa": round(mean_stress_red_mpa, 2),
    }


def exp4_corrected_megalith_causeway_phase_diagram() -> dict[str, Any]:
    """Sweep decoupled megalith hauling (grades -1% to +8.5%, widths 12-50 m, 48x90 mm ropes)
    across Puma Punku (131 t), Sacsayhuaman (120 t), Giza Temples (200 t wall vs 400 t peak),
    and Baalbek (800 t) on tafla sledges & rollers.
    """
    root = repo_root()
    prims = load_primitives(root)
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    grades = [-0.01, 0.0, 0.005, 0.01, 0.02, 0.03, 0.05, 0.085]
    widths = [12.0, 16.0, 20.0, 24.0, 30.0, 40.0, 50.0]

    out: dict[str, Any] = {}
    sweep_targets: list[tuple[str, str, bool]] = [
        ("tiwanaku-puma-punku", "tiwanaku-puma-punku", False),
        ("cusco-sacsayhuaman", "cusco-sacsayhuaman", False),
        ("giza-khafre-temple", "giza-temple-200t-walls", True),
        ("giza-khafre-temple", "giza-temple-400t-peak", False),
        ("baalbek-trilithon", "baalbek-trilithon", False),
    ]
    for sid, label_prefix, filter_200t in sweep_targets:
        site = load_site(sid, root)
        if filter_200t:
            site = site.model_copy(
                update={"megaliths": [m for m in site.megaliths if m.unit_mass_central_kg <= 250_000.0]}
            )
        arch = dict(build_site_archetype_plans(site))
        base_a = arch["A_attested_ramp"]
        # Give bulk podium phase generous width & 2.5% grade so bulk blocks NEVER mask monolith physics!
        ph0_clean = base_a.lifting_phases[0].model_copy(
            update={"grade_tan_theta": 0.025, "lane_width_m": 10.0, "lanes_up": 2, "lanes_down": 1}
        )
        base_clean = base_a.model_copy(update={"lifting_phases": [ph0_clean]})

        for lub in ("wetted_tafla_sleepers", "rolling_wood"):
            passing: list[dict[str, Any]] = []
            sample_fail = ""
            for gr in grades:
                for w in widths:
                    # Respect physical face width cap (0.85 * deck_side)
                    mp_try = MegalithPlan(
                        delivery_mechanism=EdgeType.STRAIGHT_RAMP,
                        handover_elevation_m=max(m.elevation_z_m for m in site.megaliths),
                        final_lift_mechanism=EdgeType.STRAIGHT_RAMP,
                        grade_tan_theta=gr,
                        corridor_width_m=w,
                        has_90deg_turns=False,
                        burst_heave_and_chock=True,
                        lubricant=lub,
                        rope_count=48,
                        rope_diameter_m=0.09,
                        runaway_arrest="bollard_chock_stations",
                        bridging_over_grand_gallery=False,
                    )
                    plan_try = base_clean.model_copy(update={"megalith_plan": mp_try})
                    rep = evaluate_plan(site, prims, plan_try, cfg)
                    if rep.possible:
                        passing.append(
                            {
                                "grade_pct": round(gr * 100.0, 1),
                                "width_m": w,
                                "years": round(rep.estimated_years_total, 2),
                            }
                        )
                    elif not sample_fail and gr == 0.0 and w == 30.0:
                        sample_fail = rep.bottleneck_summary[0] if rep.bottleneck_summary else ""
            key = f"{label_prefix}__{lub}"
            out[key] = {
                "site_id": label_prefix,
                "lubricant": lub,
                "max_monolith_t": max(m.unit_mass_central_kg / 1e3 for m in site.megaliths),
                "total_grid_cells": len(grades) * len(widths),
                "passing_cells": len(passing),
                "min_passing_width_m": min((p["width_m"] for p in passing), default=None),
                "max_passing_grade_pct": max((p["grade_pct"] for p in passing), default=None),
                "fastest_years": min((p["years"] for p in passing), default=None),
                "sample_level_30m_failure": sample_fail,
            }

        # Also record Wave-2 Wildcard #4 Bronze-Age wooden capstan solver for Giza Khafre 400 t
        if label_prefix == "giza-temple-400t-peak":
            p_kh = load_plan(root / "plans/wildcards/wildcard-khafre-400t-bronze-age-v1.yaml")
            rep_kh = evaluate_plan(site, prims, p_kh, cfg)
            rep_kh_pess = evaluate_plan(
                site,
                prims,
                p_kh,
                SimulatorConfig(
                    supply_mode="coupled",
                    primitive_corner="pessimistic",
                    bedrock_corner="low",
                    run_micro_des=False,
                    stochastic_runs=0,
                ),
            )
            out["giza-khafre-temple-400t__bronze_age_capstan"] = {
                "verdict": rep_kh.overall_physics_verdict,
                "pessimistic_verdict": rep_kh_pess.overall_physics_verdict,
                "years": round(rep_kh.estimated_years_total, 2),
                "g5_margin": rep_kh.gates["G5"].min_margin,
                "g4_min_fos": rep_kh.gates["G4"].details.get("min_fos"),
                "peak_workers": rep_kh.engine2_report.peak_total_headcount_required
                if rep_kh.engine2_report
                else 0,
                "timber_m3": rep_kh.engine2_report.timber_m3_required if rep_kh.engine2_report else 0.0,
            }

        # Also record Adam (1977) horizontal Roman compound capstan (Archetype D) for Baalbek
        if label_prefix == "baalbek-trilithon":
            rep_d = evaluate_plan(site, prims, arch["D_iron_capstan"], cfg)
            out["baalbek-trilithon__roman_capstan_D"] = {
                "verdict": rep_d.overall_physics_verdict,
                "years": round(rep_d.estimated_years_total, 2),
                "g5_margin": rep_d.gates["G5"].min_margin,
                "g4_min_fos": rep_d.gates["G4"].details.get("min_fos"),
                "rope_wear_tonnes": rep_d.engine2_report.rope_wear_tonnes if rep_d.engine2_report else 0.0,
                "timber_m3": rep_d.engine2_report.timber_m3_required if rep_d.engine2_report else 0.0,
            }
    return out


def exp5_200draw_t3_mc_with_rope_control(n_draws: int = 200, seed: int = 2027) -> dict[str, Any]:
    """200-draw Monte Carlo across all 34 varying T3 primitives + monolith mass [45-72 t].

    Runs BOTH as-submitted plans AND rope-equalized controls (27x85 mm ropes inside real 2.09 m
    Grand Gallery sheave clearance) to cleanly separate rope-sizing margins from physics!
    """
    root = repo_root()
    khufu = load_site("giza-khufu", root)
    base_prims = load_primitives(root)
    rng = random.Random(seed)

    # Pre-sample 200 correlated T3 PrimitiveSets + monolith mass multipliers (low=0.75, central=1.0, high=1.20)
    # Uncited engine constants (nested `engine` set) are not part of this T3 primitive draw.
    field_names = [f for f in PrimitiveSet.model_fields if f != "engine"]
    sampled_worlds: list[tuple[PrimitiveSet, float]] = []
    for _ in range(n_draws):
        kwargs: dict[str, BoundedValue] = {}
        # Shared ergonomic draw (correlates pull & power realistically!)
        u_ergo = rng.triangular(0.0, 1.0, 0.5)
        for fname in field_names:
            bv: BoundedValue = getattr(base_prims, fname)
            if bv.low == bv.high:
                val = bv.central
            elif fname in ("human_sustained_pull_n", "human_peak_pull_n", "human_sustained_power_w"):
                # 70% shared ergonomic factor + 30% idiosyncratic noise
                u = min(1.0, max(0.0, 0.70 * u_ergo + 0.30 * rng.triangular(0.0, 1.0, 0.5)))
                val = bv.low + u * (bv.high - bv.low)
            else:
                val = rng.triangular(bv.low, bv.high, bv.central)
            kwargs[fname] = bv.model_copy(update={"central": val})
        meg_mass_scale = rng.triangular(0.75, 1.20, 1.00)
        sampled_worlds.append((PrimitiveSet(**kwargs, engine=base_prims.engine), meg_mass_scale))

    raw_plans: list[tuple[str, ConstructionPlan]] = [
        ("04b-houdin-as-submitted", load_plan(root / "plans/baselines/04b-houdin-steelman-2shift.yaml")),
        ("06b-rosell-as-submitted", load_plan(root / "plans/baselines/06b-rosell-roig-steelman.yaml")),
        (
            "agent1-blind-v6-as-submitted",
            load_plan(root / "plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml"),
        ),
        (
            "agent2-wildcard-v7-as-submitted",
            load_plan(root / "plans/agent-runs/2026-12-21-w6-wildcard-hydro-roll-tower/plan.yaml"),
        ),
        (
            "agent3-strict-w1a-v7-as-submitted",
            load_plan(root / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml"),
        ),
    ]

    # Add rope-equalized controls: max Grand Gallery 2.09 m packing (27 x 85 mm in 3 staggered tiers:
    # ceil(27/3) * 0.187 = 1.68 m <= 1.78 m; 32 x 85 mm = 2.06 m > 1.78 m physically fails!)
    def _equalize_ropes(p: ConstructionPlan, label: str) -> tuple[str, ConstructionPlan]:
        mp_eq = p.megalith_plan.model_copy(update={"rope_count": 27, "rope_diameter_m": 0.085})
        phases_eq = [
            ph.model_copy(update={"rope_diameter_m": max(ph.rope_diameter_m, 0.06)})
            for ph in p.lifting_phases
        ]
        return label, p.model_copy(update={"megalith_plan": mp_eq, "lifting_phases": phases_eq})

    all_plans = [
        *raw_plans,
        _equalize_ropes(raw_plans[0][1], "04b-houdin-rope-equalized"),
        _equalize_ropes(raw_plans[1][1], "06b-rosell-rope-equalized"),
        _equalize_ropes(raw_plans[2][1], "agent1-blind-v6-rope-equalized"),
        _equalize_ropes(raw_plans[3][1], "agent2-wildcard-v7-rope-equalized"),
    ]

    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)
    summary: dict[str, Any] = {}
    for label, plan in all_plans:
        pass_cnt = 0
        fail_gates: dict[str, int] = {}
        durations: list[float] = []
        for prim_draw, m_scale in sampled_worlds:
            scaled_megs = [
                m.model_copy(update={"unit_mass_central_kg": m.unit_mass_central_kg * m_scale})
                for m in khufu.megaliths
            ]
            site_draw = khufu.model_copy(update={"megaliths": scaled_megs})
            rep = evaluate_plan(site_draw, prim_draw, plan, cfg)
            durations.append(rep.estimated_years_total)
            if rep.possible:
                pass_cnt += 1
            else:
                for gk, gv in rep.gates.items():
                    if gv.status.value == "HARD_FAIL":
                        fail_gates[gk] = fail_gates.get(gk, 0) + 1
        durations.sort()
        summary[label] = {
            "n_draws": n_draws,
            "varying_primitives": sum(
                1 for f in field_names if getattr(base_prims, f).low != getattr(base_prims, f).high
            ),
            "pass_count": pass_cnt,
            "survival_pct": round(100.0 * pass_cnt / n_draws, 1),
            "p10_t3_years": round(durations[int(0.10 * (n_draws - 1))], 2),
            "p50_t3_years": round(durations[n_draws // 2], 2),
            "p90_t3_years": round(durations[int(0.90 * (n_draws - 1))], 2),
            "fail_gate_counts": fail_gates,
        }
    return summary


def exp6_viable_family_census() -> list[dict[str, Any]]:
    """Evaluate all 11 distinct Khufu construction families under Simulator v2.5 (coupled + Micro-DES + 10,000 shock runs)
    with explicit historical concordance & surviving-family classification.
    """
    root = repo_root()
    khufu = load_site("giza-khufu", root)
    prims = load_primitives(root)
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=10_000, seed=42)

    families: list[tuple[str, str, str]] = [
        ("F01_full_straight_ramp", "plans/baselines/01-straight-ramp-full.yaml", "Bronze-Age (ATTESTED)"),
        (
            "F02_lower_ramp_plus_spiral_hatnub_levers",
            "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml",
            "Bronze-Age 0-Slack (ATTESTED)",
        ),
        ("F03_hatnub_steep_plus_cw", "plans/baselines/03b-hatnub-plus-counterweight.yaml", "Bronze-Age"),
        (
            "F04_houdin_internal_spiral_plus_gg_cw",
            "plans/baselines/04b-houdin-steelman-2shift.yaml",
            "Bronze-Age (NOVEL_COMPATIBLE)",
        ),
        ("F05_pure_flank_counterweight", "plans/baselines/05b-scheuring-steelman-4track.yaml", "Bronze-Age"),
        (
            "F06_rosell_roig_4ch_ier_plus_gg_cw",
            "plans/baselines/06b-rosell-roig-steelman.yaml",
            "Bronze-Age (NOVEL_COMPATIBLE)",
        ),
        ("F07_herodotus_levers_only", "plans/baselines/07-herodotus-levers-only.yaml", "Bronze-Age"),
        (
            "F07b_herodotus_isler_cradle_steelman",
            "plans/wildcards/wildcard-herodotus-isler-steelman-v1.yaml",
            "Bronze-Age Wildcard (FAMILY #5)",
        ),
        (
            "F02b_zero_sheave_open_corners_w1a",
            "plans/wildcards/wildcard-zero-sheave-open-corners-v1.yaml",
            "Bronze-Age 0-Slack 4-Corner (ATTESTED)",
        ),
        (
            "F13_arid_oxen_ramp_diagnostic",
            "plans/wildcards/wildcard-arid-oxen-v1.yaml",
            "Bronze-Age Oxen Test (W1b)",
        ),
        ("F08_water_lock_elevator", "plans/baselines/08-water-lock-elevator.yaml", "Fringe Hydraulic"),
        (
            "F08b_water_lock_lowhead_hybrid_rescue",
            "plans/wildcards/wildcard-water-lock-rescue-v1.yaml",
            "Fringe Rescue (W2 Wet, z<=51m)",
        ),
        (
            "F09_lower_ramp_plus_living_funicular_hybrid",
            "plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml",
            "Bronze-Age AI-Discovered (NOVEL_COMPATIBLE)",
        ),
        (
            "F06b_20yr_1bench_2shift_ier_speedrun",
            "plans/wildcards/wildcard-20yr-1bench-speedrun-v1.yaml",
            "Bronze-Age 20yr x 1-Bench (W1b)",
        ),
        (
            "F06c_ultra_lean_desert_minimalist",
            "plans/wildcards/wildcard-desert-minimalist-v1.yaml",
            "Bronze-Age Minimalist 4.4k HC (W1b)",
        ),
        (
            "F02c_subterranean_g8_attested_2shift",
            "plans/wildcards/wildcard-subterranean-g8-khufu-v1.yaml",
            "Bronze-Age G1-G8 ATTESTED (W1b)",
        ),
        (
            "F14_wind_treadwheel_zero_ramp_zero_cw",
            "plans/wildcards/wildcard-wind-treadwheel-v1.yaml",
            "Bronze-Age 0-Ramp 0-CW Capstan (W1b)",
        ),
        (
            "F15_stealth_zero_masonry_zero_seam",
            "plans/wildcards/wildcard-stealth-zero-trace-v1.yaml",
            "Bronze-Age Stealth 0-Masonry 0-Seam",
        ),
        ("F10_green_sahara_elephants", "plans/baselines/09-green-sahara-elephants.yaml", "Out-of-Epoch (W2)"),
        (
            "F11_ancient_high_tech_gantry",
            "plans/baselines/11-w3-ancient-high-tech-hybrid.yaml",
            "Out-of-Tech (W3)",
        ),
        (
            "F12_cast_geopolymer_core",
            "plans/baselines/12-w4-cast-geopolymer-core.yaml",
            "Alternative Stone (W4 Arid)",
        ),
        (
            "F12b_cast_geopolymer_wet_rescue",
            "plans/wildcards/wildcard-geopolymer-rescue-v1.yaml",
            "Fringe Rescue (W4 Wet, Attested)",
        ),
    ]

    rows: list[dict[str, Any]] = []
    for fam_id, rel_path, era_tag in families:
        plan = load_plan(root / rel_path)
        rep = evaluate_plan(khufu, prims, plan, cfg)
        fails = [k for k, v in rep.gates.items() if v.status.value == "HARD_FAIL"]
        st = rep.stochastic_summary
        rows.append(
            {
                "family_id": fam_id,
                "plan_id": plan.plan_id,
                "era_class": era_tag,
                "verdict": rep.overall_physics_verdict,
                "concordance": rep.concordance.category.value,
                "base_years": round(rep.estimated_years_total, 2),
                "p50_years": round(st.p50_years, 2) if st else round(rep.estimated_years_total, 2),
                "p90_years": round(st.p90_years, 2) if st else round(rep.estimated_years_total, 2),
                "on_time_pct": round(100.0 * st.on_time_probability, 1) if st else 0.0,
                "temp_fill_m3": round(rep.total_temp_fill_m3, 0),
                "peak_workers": rep.engine2_report.peak_total_headcount_required if rep.engine2_report else 0,
                "failing_gates": fails,
            }
        )
    return rows


def exp7_disputed_assumptions_sensitivity() -> dict[str, list[dict[str, Any]]]:
    """One-at-a-time disputed-assumption sensitivity sweep across the 3 top surviving Khufu families:
    quantifies exactly which disputed variables move completion time or flip PASS/HARD_FAIL.
    """
    root = repo_root()
    khufu = load_site("giza-khufu", root)
    prims = load_primitives(root)
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=10_000, seed=42)

    targets = {
        "strict_w1a_v7": load_plan(root / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml"),
        "houdin_04b": load_plan(root / "plans/baselines/04b-houdin-steelman-2shift.yaml"),
        "rosell_06b": load_plan(root / "plans/baselines/06b-rosell-roig-steelman.yaml"),
        "blind_funicular_v6": load_plan(
            root / "plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml"
        ),
    }

    sweeps: list[tuple[str, dict[str, Any]]] = [
        ("baseline", {}),
        ("nile_year_round_canal", {"nile_access": "year_round_canal"}),
        ("nile_green_sahara_catchment", {"nile_access": "green_sahara_catchment"}),
        (
            "epoch_6500bce_green_sahara_wet",
            {
                "epoch_bce": 6500,
                "climate_regime": "green_sahara_wet",
                "nile_access": "green_sahara_catchment",
            },
        ),
        ("quarry_1_bench", {"quarry_active_benches": 1}),
        ("quarry_2_benches", {"quarry_active_benches": 2}),
        ("quarry_3_benches", {"quarry_active_benches": 3}),
        ("quarry_4_benches", {"quarry_active_benches": 4}),
        ("shifts_1", {"shifts_per_day": 1}),
        ("shifts_2", {"shifts_per_day": 2}),
        ("labor_coerced_slaves", {"labor_regime": "coerced_slaves"}),
        ("labor_permanent_pros", {"labor_regime": "permanent_professionals"}),
        ("workdays_240_yr", {"working_days_per_year": 240}),
        ("workdays_340_yr", {"working_days_per_year": 340}),
        ("workforce_cap_12000", {"peak_workforce": 12000}),
        ("workforce_cap_50000", {"peak_workforce": 50000}),
        (
            "animals_250_elephants_arid",
            {"draft_animals": DraftAnimalConfig(donkeys=400, oxen=0, elephants=250)},
        ),
        (
            "animals_120_elephants_wet",
            {
                "epoch_bce": 6500,
                "climate_regime": "green_sahara_wet",
                "draft_animals": DraftAnimalConfig(donkeys=400, oxen=0, elephants=120),
            },
        ),
    ]

    out: dict[str, list[dict[str, Any]]] = {}
    for pname, plan in targets.items():
        plist: list[dict[str, Any]] = []
        for sname, upd in sweeps:
            p2 = plan.model_copy(
                update={"disputed_assumptions": plan.disputed_assumptions.model_copy(update=upd)}
            )
            rep = evaluate_plan(khufu, prims, p2, cfg)
            fails = [k for k, v in rep.gates.items() if v.status.value == "HARD_FAIL"]
            st = rep.stochastic_summary
            plist.append(
                {
                    "perturbation": sname,
                    "verdict": rep.overall_physics_verdict,
                    "base_years": round(rep.estimated_years_total, 2),
                    "p50_years": round(st.p50_years, 2) if st else round(rep.estimated_years_total, 2),
                    "on_time_pct": round(100.0 * st.on_time_probability, 1) if st else 0.0,
                    "failing_gates": fails,
                    "quarry_bound": rep.engine2_report.is_quarry_bound if rep.engine2_report else None,
                    "headcount": rep.engine2_report.peak_total_headcount_required
                    if rep.engine2_report
                    else None,
                }
            )
        out[pname] = plist
    return out


def exp8_minimum_workforce_cap() -> dict[str, dict[str, Any]]:
    """Lowest workforce cap (500-person steps) at which each representative plan still passes.

    The reported headcount is what a plan uses at its own cap, not a minimum: apex lever crews expand to
    fill the workforce available.
    """
    root = repo_root()
    khufu = load_site("giza-khufu", root)
    prims = load_primitives(root)
    out: dict[str, dict[str, Any]] = {}
    for name, rel in (
        *KHUFU_PLANS,
        ("blind_funicular_v6", "plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml"),
    ):
        plan = load_plan(root / rel)
        own_cap = plan.disputed_assumptions.peak_workforce
        base = evaluate_plan(khufu, prims, plan, SimulatorConfig(supply_mode="coupled"))
        found = compute_minimum_workforce_cap(khufu, prims, plan)
        assert base.engine2_report is not None
        out[name] = {
            "own_cap": own_cap,
            "headcount_at_own_cap": base.engine2_report.peak_total_headcount_required,
            "years_at_own_cap": round(base.estimated_years_total, 2),
            "verdict_at_own_cap": base.detailed_verdict,
            "minimum_passing_cap": found[0] if found else None,
            "years_at_minimum": round(found[1], 2) if found else None,
        }
    return out


def exp9_rope_thickness() -> list[dict[str, Any]]:
    """Does the rope gate (G4) hold if ropes may be at most 6.5, 8 or 11 cm thick?

    6.5 cm: Lucas (1948) on the Tura rope. 8 cm: the same rope in Hall (2025), from undocumented personal
    communication. 11 cm: the engine's unsourced default. Only G4 is reported, because each plan now has
    other failures. `re_rigged` tries 20-60 granite ropes of 60 mm up to the limit in 5 mm steps.
    """
    root = repo_root()
    khufu = load_site("giza-khufu", root)
    base = load_primitives(root)
    cfg = SimulatorConfig(supply_mode="coupled")
    rows: list[dict[str, Any]] = []
    for cap in (0.065, 0.08, 0.11):
        field = base.engine.rope_diameter_cap_m
        engine = base.engine.model_copy(
            update={"rope_diameter_cap_m": field.model_copy(update={"central": cap})}
        )
        prims = base.model_copy(update={"engine": engine})
        for name, rel in KHUFU_PLANS:
            plan = load_plan(root / rel)
            mp = plan.megalith_plan

            def rope_gate(n: int, d: float, plan: Any = plan, prims: Any = prims) -> tuple[bool, float]:
                ropes = plan.megalith_plan.model_copy(update={"rope_count": n, "rope_diameter_m": d})
                rep = evaluate_plan(khufu, prims, plan.model_copy(update={"megalith_plan": ropes}), cfg)
                g4 = rep.gates["G4"]
                return not (g4.violations or g4.conditions), rep.gates["G4"].min_margin

            sizes = [round(0.06 + 0.005 * k, 3) for k in range(11) if 0.06 + 0.005 * k <= cap + 1e-9]
            tried = [(*rope_gate(n, d), n, d) for d in sizes for n in range(20, 61, 2)]
            best = max(tried, key=lambda r: (r[0], r[1]))
            rows.append(
                {
                    "plan": name,
                    "max_rope_mm": round(cap * 1e3, 1),
                    "planned_granite_ropes": f"{mp.rope_count} x {mp.rope_diameter_m * 1e3:.0f} mm",
                    "rope_gate_as_planned": rope_gate(mp.rope_count, mp.rope_diameter_m)[0],
                    "rope_gate_re_rigged": best[0],
                    "best_granite_ropes": f"{best[2]} x {best[3] * 1e3:.0f} mm",
                }
            )
    return rows


def exp10_ramps_seated_on_the_face() -> list[dict[str, Any]]:
    """What-if: verdicts if every wrap-around ramp were keyed to the pyramid face, at several strengths.

    Staging for the levers is assumed at every strength, 0 included, so only the seating varies.
    """
    root = repo_root()
    khufu = load_site("giza-khufu", root)
    prims = load_primitives(root)
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=10_000, seed=42)
    rows: list[dict[str, Any]] = []
    for name, rel in (
        *KHUFU_PLANS[:1],
        ("zero_sheave", "plans/wildcards/wildcard-zero-sheave-open-corners-v1.yaml"),
        ("hybrid_02", "plans/baselines/02-hybrid-external-ramp.yaml"),
    ):
        for kpa in (0, 25, 50, 75, 100):
            plan = with_step_staging(load_plan(root / rel))
            plan = with_face_seating(plan, kpa * 1e3) if kpa else plan
            rep = evaluate_plan(khufu, prims, plan, cfg)
            assert rep.stochastic_summary is not None
            rows.append(
                {
                    "plan": name,
                    "declared_seating_kpa": kpa,
                    "lever_steps_staged": True,
                    "verdict": rep.detailed_verdict,
                    "failing_gates": [g for g, r in rep.gates.items() if r.violations],
                    "years": rep.estimated_years_total,
                    "p90_years": rep.stochastic_summary.p90_years,
                    "on_time": rep.stochastic_summary.on_time_probability,
                }
            )
    return rows


def main() -> None:
    t0 = time.perf_counter()
    payload = {
        "simulator_version": "v4.15 (step staging, fixes from four Gemini reviews, lever crews, lever-step range, turn-time ranges, crew space and bends, conditions, measured pull and friction, quarry stone check, ramp footprint and channel refill checks)",
        "exp1_menkaure_granite": exp1_menkaure_granite_counterfactual(),
        "exp1b_menkaure_pounding_rate_sweep": exp1b_menkaure_pounding_rate_sweep(),
        "exp2_uncapped_ramp_cubic_volume": exp2_uncapped_ramp_cubic_volume_and_mudbrick_sweep(),
        "exp3_bent_vs_red_pyramid": exp3_bent_vs_red_pyramid_load_summary(),
        "exp4_megalith_causeway_phase_diagram": exp4_corrected_megalith_causeway_phase_diagram(),
        "exp5_200draw_t3_mc_with_rope_control": exp5_200draw_t3_mc_with_rope_control(200, 2027),
        "exp6_viable_family_census": exp6_viable_family_census(),
        "exp7_disputed_assumptions_sensitivity": exp7_disputed_assumptions_sensitivity(),
        "exp8_minimum_workforce_cap": exp8_minimum_workforce_cap(),
        "exp9_rope_thickness": exp9_rope_thickness(),
        "exp10_ramps_seated_on_the_face": exp10_ramps_seated_on_the_face(),
    }
    elapsed = time.perf_counter() - t0

    out_path = repo_root() / "reports" / "novel-insights-experiments.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Ran all experiments in {elapsed:.2f} s -> {out_path}")

    print("\n=== EXP 1: Menkaure Granite Counterfactual (real 3,500 blocks, 22 yr reign cap) ===")
    for k, v in payload["exp1_menkaure_granite"].items():
        print(
            f"  {k:40s} | prep450={v['granite_prep_years_450_spec']:5.1f}y "
            f"(900:{v['granite_prep_years_900_spec_est']:4.1f}y) | "
            f"total={v['coupled_total_years']:5.1f}y | Cu={v['copper_loss_tonnes']:5.1f}t | {v['verdict_at_22yr']}"
        )

    print("\n=== EXP 2: Uncapped Rankine Wall Volume & Mudbrick Crushing Sweep (8.5% grade) ===")
    for r in payload["exp2_uncapped_ramp_cubic_volume"]:
        print(
            f"  H={r['height_m']:5.1f}m | run={r['run_m_at_8_5pct']:4.0f}m ({'OK' if r['fits_south_plateau_750m'] else 'OVF'}) | "
            f"stone B={r['stone_req_base_m']:4.1f}m FoS={r['stone_min_fos']:.2f} "
            f"wall={r['stone_wall_pct_of_khufu']:4.1f}% total={r['total_ramp_vol_pct_of_khufu']:5.1f}% | "
            f"mud FoS={r['mudbrick_min_fos']:.2f} ({'OK' if r['mudbrick_passes_1_2'] else 'CRUSH'})"
        )

    print("\n=== EXP 3: Bent vs Red Pyramid Load Summary ===")
    b3 = payload["exp3_bent_vs_red_pyramid"]
    print(
        f"  Total vol saved={b3['total_volume_saved_pct']}% | Upper vol >47m saved={b3['remaining_upper_volume_above_47m_saved_pct']}% | "
        f"Mean W/A: {b3['mean_base_stress_unbent_mpa']}->{b3['mean_base_stress_bent_mpa']} MPa "
        f"(Red={b3['mean_base_stress_red_pyramid_mpa']} MPa)"
    )

    print("\n=== EXP 4: Corrected Andean vs Baalbek Human-Only Causeway Sweep (56 cells each) ===")
    for k, v in payload["exp4_megalith_causeway_phase_diagram"].items():
        if "passing_cells" in v:
            print(
                f"  {k:44s} | pass={v['passing_cells']:2d}/{v['total_grid_cells']} | "
                f"minW={v['min_passing_width_m']}m maxG={v['max_passing_grade_pct']}% | "
                f"fail@0%,30m={v['sample_level_30m_failure'][:70]}"
            )
        else:
            print(f"  {k:44s} | {v}")

    print("\n=== EXP 5: 200-Draw T3+Mass Monte Carlo (As-Submitted vs Rope-Equalized Control) ===")
    for k, v in payload["exp5_200draw_t3_mc_with_rope_control"].items():
        print(
            f"  {k:36s} | surv={v['survival_pct']:5.1f}% ({v['pass_count']:3d}/200) | "
            f"P10/P50/P90={v['p10_t3_years']:5.2f}/{v['p50_t3_years']:5.2f}/{v['p90_t3_years']:5.2f}y | "
            f"fails={v['fail_gate_counts']}"
        )

    print("\n=== EXP 6: Viable Architecture Family Census (22 Khufu Variants, Simulator v2.9) ===")
    for row in payload["exp6_viable_family_census"]:
        print(
            f"  {row['family_id']:44s} | {row['verdict']:9s} | {row['concordance']:16s} | "
            f"base={row['base_years']:5.1f}y p90={row['p90_years']:5.1f}y ({row['on_time_pct']:5.1f}%) | fails={row['failing_gates']}"
        )

    print("\n=== EXP 7: Disputed-Assumptions Global Sensitivity (strict_w1a_v7 highlights) ===")
    for row in payload["exp7_disputed_assumptions_sensitivity"]["strict_w1a_v7"]:
        print(
            f"  {row['perturbation']:32s} | {row['verdict']:9s} | base={row['base_years']:5.1f}y "
            f"p50={row['p50_years']:5.1f}y ({row['on_time_pct']:5.1f}%) | fails={row['failing_gates']}"
        )


if __name__ == "__main__":
    main()
