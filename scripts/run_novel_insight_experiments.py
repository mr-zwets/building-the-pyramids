"""Run 5 fast (<2 s) counterfactual & sensitivity experiments to test and fortify our novel insights.

1. Menkaure Granite Counterfactual: full 6-face dressing vs. rough outer bosses (as seen today!) vs.
   hypothetical full-pyramid (96-course) granite casing.
2. Ramp-Height Geotechnical Cliff: H = 20..90 m sliding/overturning FoS & retaining-wall masonry share
   for mudbrick cellular vs. dressed-stone gravity walls.
3. Bent Pyramid Counterfactual: actual 54.45->43.37 deg bend at z=47 m vs. hypothetical unbent 54.45 deg.
4. Andean vs. Baalbek Megalith Causeway Phase Diagram: exact human-hauler width x grade boundary for
   Puma Punku (131 t), Sacsayhuaman (125/200 t), and Baalbek (800 t).
5. 200-Draw Independent Triangular Monte Carlo across ALL T3 primitives (beyond the extreme 3x3 box)
   on our top Khufu survivors (Houdin 04b, Rosell Roig 06b, Strict W1a v3, Blind v3, Wildcard v3).
"""

from __future__ import annotations

import json
import math
import time
from typing import Any

import numpy as np

from pyramids.analysis.cross_site import build_site_archetype_plans
from pyramids.bounds.closed_form import compute_gravity_wall_equilibrium
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import BoundedValue, PrimitiveSet, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan


def exp1_menkaure_granite_counterfactual() -> dict[str, Any]:
    """Test full dressing vs. joints-only (rough outer bosses) vs. full 96-course granite casing."""
    site = load_site("giza-menkaure")
    prims = load_primitives()
    plan = dict(build_site_archetype_plans(site))["A_attested_ramp"]
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # Case A: As modeled (16 courses, full 6-face precision dressing ~3 cm across all faces)
    r_full = evaluate_plan(site, prims, plan, cfg)
    assert r_full.engine2_report is not None

    # Case B: Historically observed Menkaure strategy — leave outer face rough with quarry bosses!
    # Only bedding & side joints dressed (~45% of total 6-face surface area -> equiv count scale 0.45)
    meg0 = site.megaliths[0]
    site_rough_boss = site.model_copy(
        update={
            "megaliths": [
                meg0.model_copy(
                    update={
                        "length_m": meg0.length_m * 0.65,
                        "height_m": meg0.height_m * 0.65,
                    }
                )
            ]
        }
    )
    r_rough = evaluate_plan(site_rough_boss, prims, plan, cfg)
    assert r_rough.engine2_report is not None

    # Case C: Counterfactual — what if Menkaure had NOT switched to limestone at Course 16 and
    # encased the entire pyramid (all 96 courses, ~2.8x more granite surface area)?
    site_all_granite = site.model_copy(
        update={"megaliths": [meg0.model_copy(update={"count": int(meg0.count * 2.8)})]}
    )
    r_all = evaluate_plan(site_all_granite, prims, plan, cfg)
    assert r_all.engine2_report is not None

    return {
        "16_courses_full_dressed": {
            "verdict": r_full.overall_physics_verdict,
            "total_years": r_full.estimated_years_total,
            "granite_prep_years": r_full.engine2_report.granite_prep_years,
            "granite_stall_years": r_full.engine2_report.granite_stall_years,
            "copper_loss_t": r_full.engine2_report.copper_abrasion_loss_tonnes,
        },
        "16_courses_rough_outer_bosses_observed": {
            "verdict": r_rough.overall_physics_verdict,
            "total_years": r_rough.estimated_years_total,
            "granite_prep_years": r_rough.engine2_report.granite_prep_years,
            "granite_stall_years": r_rough.engine2_report.granite_stall_years,
            "copper_loss_t": r_rough.engine2_report.copper_abrasion_loss_tonnes,
        },
        "counterfactual_all_96_courses_granite": {
            "verdict": r_all.overall_physics_verdict,
            "total_years": r_all.estimated_years_total,
            "granite_prep_years": r_all.engine2_report.granite_prep_years,
            "granite_stall_years": r_all.engine2_report.granite_stall_years,
            "copper_loss_t": r_all.engine2_report.copper_abrasion_loss_tonnes,
        },
    }


def exp2_ramp_height_cliff() -> list[dict[str, Any]]:
    """Exact Rankine gravity-wall stability & wall-masonry share from H = 20 m to 90 m."""
    prims = load_primitives()
    phi = math.radians(prims.ramp_angle_of_repose_deg.central)
    mu_j = prims.masonry_joint_mu.central
    rows: list[dict[str, Any]] = []
    for h in (20.0, 30.0, 35.0, 40.0, 45.0, 50.0, 55.0, 60.0, 70.0, 80.9, 90.0):
        gw_mb = compute_gravity_wall_equilibrium(h, "tafla_mudbrick_cellular", 1850.0, 2300.0, phi, mu_j)
        gw_ds = compute_gravity_wall_equilibrium(h, "dressed_stone_retained", 1850.0, 2300.0, phi, mu_j)
        # Solid wall masonry for an 8.5% straight ramp (2 flanking walls along run H/0.085)
        run_m = h / 0.085
        wall_vol = 2.0 * (1.0 / 3.0) * 0.625 * gw_ds.actual_wall_base_m * h * run_m
        rows.append(
            {
                "height_m": h,
                "mudbrick_fos": round(gw_mb.min_fos, 2),
                "mudbrick_ok": gw_mb.min_fos >= 1.2,
                "dressed_stone_fos": round(gw_ds.min_fos, 2),
                "dressed_stone_ok": gw_ds.min_fos >= 1.2,
                "dressed_wall_base_each_m": round(gw_ds.actual_wall_base_m, 1),
                "dressed_wall_vol_pct_khufu": round(100.0 * wall_vol / 2_593_039.0, 1),
            }
        )
    return rows


def exp3_bent_pyramid_counterfactual() -> dict[str, Any]:
    """Compare actual Bent Pyramid (54.45->43.37 deg) vs. hypothetical unbent 54.45 deg pyramid."""
    site_bent = load_site("dashur-bent")
    base = site_bent.base_side_m
    h_unbent = (base / 2.0) * math.tan(math.radians(54.45))
    v_unbent = (1.0 / 3.0) * (base**2) * h_unbent
    v_actual = site_bent.gross_volume_m3
    # Peak central vertical overburden stress at base center ~ rho * g * H
    sigma_actual_mpa = (2250.0 * 9.793 * site_bent.original_height_m) / 1e6
    sigma_unbent_mpa = (2250.0 * 9.793 * h_unbent) / 1e6
    return {
        "actual_bent_height_m": site_bent.original_height_m,
        "unbent_54deg_height_m": round(h_unbent, 1),
        "actual_bent_volume_m3": round(v_actual, 0),
        "unbent_54deg_volume_m3": round(v_unbent, 0),
        "volume_saved_pct": round(100.0 * (v_unbent - v_actual) / v_unbent, 1),
        "actual_base_center_stress_mpa": round(sigma_actual_mpa, 2),
        "unbent_base_center_stress_mpa": round(sigma_unbent_mpa, 2),
        "stress_reduction_pct": round(100.0 * (sigma_unbent_mpa - sigma_actual_mpa) / sigma_unbent_mpa, 1),
    }


def exp4_andean_vs_baalbek_causeway_diagram() -> dict[str, Any]:
    """Sweep causeway width x grade for human-only Bronze/Inca hauling on Puma Punku, Sacsayhuaman & Baalbek."""
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)
    out: dict[str, Any] = {}

    for sid in ("tiwanaku-puma-punku", "cusco-sacsayhuaman", "baalbek-trilithon"):
        site = load_site(sid)
        base_plan = dict(build_site_archetype_plans(site))["A_attested_ramp"]
        passing_combos: list[dict[str, Any]] = []
        best_fail = ""
        for grade in (0.02, 0.03, 0.04, 0.05, 0.085):
            for width in (12.0, 16.0, 20.0, 24.0, 30.0):
                # Give wide straight ramps realistic generous plant ropes (up to 32x90mm) for human hauling
                ph0 = base_plan.lifting_phases[0].model_copy(
                    update={"grade_tan_theta": grade, "lane_width_m": max(4.5, width / 4.0)}
                )
                mp = base_plan.megalith_plan.model_copy(
                    update={
                        "grade_tan_theta": grade,
                        "corridor_width_m": width,
                        "rope_count": 32,
                        "rope_diameter_m": 0.09,
                    }
                )
                p_test = base_plan.model_copy(update={"lifting_phases": [ph0], "megalith_plan": mp})
                rep = evaluate_plan(site, prims, p_test, cfg)
                if rep.overall_physics_verdict == "PASS":
                    passing_combos.append(
                        {
                            "grade_pct": round(grade * 100, 1),
                            "width_m": width,
                            "years": rep.estimated_years_total,
                        }
                    )
                elif not best_fail:
                    best_fail = rep.bottleneck_summary[0] if rep.bottleneck_summary else ""
        out[sid] = {
            "human_bronze_age_passing_count": len(passing_combos),
            "min_passing_width_m": min((c["width_m"] for c in passing_combos), default=None),
            "max_passing_grade_pct": max((c["grade_pct"] for c in passing_combos), default=None),
            "sample_passing": passing_combos[:3],
            "representative_failure_if_none": None if passing_combos else best_fail,
        }
    return out


def exp5_200draw_independent_t3_montecarlo(n_draws: int = 200, seed: int = 42) -> dict[str, Any]:
    """Independent triangular Monte Carlo sampling across ALL T3 primitives simultaneously."""
    site = load_site("giza-khufu")
    prims = load_primitives()
    rng = np.random.default_rng(seed)
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    targets = [
        (
            "04b-houdin-steelman-2shift",
            repo_root() / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml",
        ),
        ("06b-rosell-roig-steelman", repo_root() / "plans" / "baselines" / "06b-rosell-roig-steelman.yaml"),
        (
            "agent1-blind-v3",
            repo_root() / "plans" / "agent-runs" / "2026-12-21-mode-a-blind-funicular-hybrid" / "plan.yaml",
        ),
        (
            "agent2-wildcard-v3",
            repo_root() / "plans" / "agent-runs" / "2026-12-21-w6-wildcard-hydro-roll-tower" / "plan.yaml",
        ),
        (
            "agent3-strict-w1a-v3",
            repo_root() / "plans" / "agent-runs" / "2026-12-21-mode-b-strict-w1a-hatnub" / "plan.yaml",
        ),
    ]

    # Pre-sample 200 independent PrimitiveSets using triangular(low, central, high) per primitive!
    prim_fields = list(PrimitiveSet.model_fields.keys())
    sampled_prims: list[PrimitiveSet] = []
    for _ in range(n_draws):
        overrides: dict[str, BoundedValue] = {}
        for fname in prim_fields:
            bv: BoundedValue = getattr(prims, fname)
            val = bv.central if bv.low >= bv.high else float(rng.triangular(bv.low, bv.central, bv.high))
            overrides[fname] = bv.model_copy(update={"low": val, "central": val, "high": val})
        sampled_prims.append(PrimitiveSet(**overrides))

    results: dict[str, Any] = {}
    for label, path in targets:
        plan = load_plan(path)
        passed = 0
        years_list: list[float] = []
        fail_counts: dict[str, int] = {}
        for ps in sampled_prims:
            rep = evaluate_plan(site, ps, plan, cfg)
            years_list.append(rep.estimated_years_total)
            if rep.overall_physics_verdict == "PASS":
                passed += 1
            else:
                for gid, g in rep.gates.items():
                    if g.status.value == "HARD_FAIL":
                        fail_counts[gid] = fail_counts.get(gid, 0) + 1
        arr = np.array(years_list)
        results[label] = {
            "draws": n_draws,
            "independent_t3_survival_pct": round(100.0 * passed / n_draws, 1),
            "p50_t3_years": round(float(np.percentile(arr, 50)), 2),
            "p90_t3_years": round(float(np.percentile(arr, 90)), 2),
            "gate_failure_counts": fail_counts,
        }
    return results


def main() -> None:
    t0 = time.perf_counter()
    payload = {
        "exp1_menkaure_granite_counterfactual": exp1_menkaure_granite_counterfactual(),
        "exp2_ramp_height_cliff": exp2_ramp_height_cliff(),
        "exp3_bent_pyramid_counterfactual": exp3_bent_pyramid_counterfactual(),
        "exp4_andean_vs_baalbek_causeway_diagram": exp4_andean_vs_baalbek_causeway_diagram(),
        "exp5_200draw_independent_t3_montecarlo": exp5_200draw_independent_t3_montecarlo(200),
    }
    elapsed = time.perf_counter() - t0
    out_path = repo_root() / "reports" / "novel-insights-experiments.json"
    out_path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")
    print(f"Completed all 5 counterfactual experiments in {elapsed:.2f} s -> {out_path}\n")
    print(json.dumps(payload, indent=2))


if __name__ == "__main__":
    main()
