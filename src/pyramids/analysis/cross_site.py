"""Phase 6 Cross-Site Validation across 10 Egyptian & non-Egyptian megalithic monuments.

Zero site-specific hardcoding inside the physics engine: every monument plugs in purely via
evidence/sites/<site_id>/site.yaml + courses.csv and is evaluated identically across 4
canonical construction archetypes through Simulator v2 (Gates G1-G7 + Micro-DES + 10,000 shock runs).
"""

from __future__ import annotations

import json
import math
from pathlib import Path
from typing import Any

from pyramids.analysis.sensitivity import with_lever_top
from pyramids.bounds.closed_form import compute_gravity_floor
from pyramids.core.loaders import list_sites, load_primitives, load_site, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    DisputedAssumptions,
    EdgeType,
    LiftingPhase,
    MegalithPlan,
    NovelAssumption,
    NovelAssumptionParams,
    SimulatorConfig,
    SiteDossier,
    SurveyingAndFinishing,
)
from pyramids.engine1.simulator import evaluate_plan
from pyramids.micro_des.stochastic import DEFAULT_SHOCK_RUNS


def build_site_archetype_plans(site: SiteDossier) -> list[tuple[str, ConstructionPlan]]:
    """Build 4 standardized, site-adaptive construction archetypes from a SiteDossier."""
    n_c = len(site.courses)
    ramp_cap_c = max(
        1,
        max((c.course for c in site.courses if c.z_top_m <= 48.0), default=n_c),
    )
    max_meg_w = max((m.width_m for m in site.megaliths), default=1.5)
    max_meg_z = max((m.elevation_z_m for m in site.megaliths), default=0.0)
    max_blk_kg = max(c.typical_block_mass_kg for c in site.courses)
    max_meg_kg = max((m.unit_mass_high_kg for m in site.megaliths), default=max_blk_kg)
    # Realistic wide straight haul corridor capped by site geometry
    corridor_w = min(max(12.0, max_meg_w + 4.0), max(6.0, site.base_side_m * 0.45))
    lane_w = max(3.2, max((c.turning_width_m for c in site.courses), default=1.3) + 1.5)
    pad_w = max(4.5, max((c.typical_block_length_m for c in site.courses), default=2.2) * 1.8)
    has_upper = ramp_cap_c < n_c

    # Archetype A: Strict Bronze-Age / Neolithic Human Ramp + Spiral Hybrid
    phases_a = [
        LiftingPhase(
            name="lower_straight_ramp",
            course_start=1,
            course_end=ramp_cap_c,
            edge_type=EdgeType.STRAIGHT_RAMP,
            active_faces=["south"],
            grade_tan_theta=0.085,
            lanes_up=3,
            lanes_down=2,
            lane_width_m=lane_w,
            retaining_wall_type="dressed_stone_retained",
            lubricant="wetted_tafla_sleepers",
            runaway_arrest="bollard_chock_stations",
            recycle_into_upper_core_fraction=0.35,
        )
    ]
    if has_upper:
        apex_c = max(ramp_cap_c + 1, int(n_c * 0.84))
        apex_side = site.courses[apex_c - 1].side_length_m
        sp_lanes_up = 2 if apex_side >= 34.0 else 1
        sp_lane_w = min(lane_w, 3.0) if sp_lanes_up == 2 else min(lane_w, 2.8)
        # Ensure spiral grade satisfies helical wrap vertical clearance at apex_c!
        tan_p = math.tan(math.radians(min(site.slope_deg, 80.0)))
        req_sp_g = ((sp_lanes_up + 1) * sp_lane_w * tan_p) / max(4.0 * apex_side, 1.0)
        sp_grade = min(0.14, max(0.095, round(req_sp_g + 0.015, 3)))
        phases_a.append(
            LiftingPhase(
                name="upper_spiral_wrap",
                course_start=ramp_cap_c + 1,
                course_end=apex_c,
                edge_type=EdgeType.SPIRAL_RAMP,
                active_faces=["south", "west", "north", "east"],
                grade_tan_theta=sp_grade,
                lanes_up=sp_lanes_up,
                lanes_down=1,
                lane_width_m=sp_lane_w,
                corner_turn_pad_m=pad_w,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.15,
            )
        )
        if apex_c < n_c:
            phases_a.append(
                LiftingPhase(
                    name="apex_lever_tier",
                    step_staging="template: staging assumed, not designed",
                    course_start=apex_c + 1,
                    course_end=n_c,
                    edge_type=EdgeType.LEVER_TIER,
                    active_faces=["north", "east", "south", "west"],
                    grade_tan_theta=1.273,
                    lanes_up=2,
                    lanes_down=1,
                    lane_width_m=2.5,
                    corner_turn_pad_m=4.0,
                    retaining_wall_type="internal_masonry",
                    lubricant="wetted_tafla_sleepers",
                    runaway_arrest="ratchet_timber_posts",
                )
            )
    plan_a = ConstructionPlan(
        plan_id=f"{site.site_id}--A-attested-ramp",
        site_id=site.site_id,
        mode="mode_a_sandbox",
        description="Bronze-Age attested human ramp (<=48 m dressed-stone) + clinging spiral + burst heave-and-chock",
        disputed_assumptions=DisputedAssumptions(
            max_duration_years=27.0,
            peak_workforce=35000,
            working_days_per_year=300,
            effective_shift_hours=8.5,
            shifts_per_day=1,
            allowed_tech_tiers=["old_kingdom_attested"],
        ),
        lifting_phases=phases_a,
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.STRAIGHT_RAMP,
            handover_elevation_m=max_meg_z,
            final_lift_mechanism=EdgeType.STRAIGHT_RAMP,
            grade_tan_theta=0.085,
            corridor_width_m=corridor_w,
            has_90deg_turns=False,
            burst_heave_and_chock=True,
            rope_count=20,
            rope_diameter_m=0.08,
            runaway_arrest="bollard_chock_stations",
            bridging_over_grand_gallery=site.has_grand_gallery,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=2, has_internal_or_notched_sightlines=True
        ),
    )

    # Archetype B: Houdin-Style 2-Shift Lower Ramp + Internal Spiral + Counterweight Monolith Lift
    phases_b = [
        LiftingPhase(
            name="lower_straight_ramp",
            course_start=1,
            course_end=ramp_cap_c,
            edge_type=EdgeType.STRAIGHT_RAMP,
            active_faces=["south"],
            grade_tan_theta=0.085,
            lanes_up=3,
            lanes_down=2,
            lane_width_m=lane_w,
            retaining_wall_type="dressed_stone_retained",
            lubricant="wetted_tafla_sleepers",
            runaway_arrest="bollard_chock_stations",
            recycle_into_upper_core_fraction=0.60,
        )
    ]
    if has_upper:
        phases_b.append(
            LiftingPhase(
                name="upper_internal_spiral",
                course_start=ramp_cap_c + 1,
                course_end=n_c,
                edge_type=EdgeType.INTERNAL_RAMP,
                active_faces=["south", "west", "north", "east"],
                grade_tan_theta=0.07,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=max(2.2, lane_w * 0.75),
                corner_turn_pad_m=pad_w,
                retaining_wall_type="internal_masonry",
                lubricant="wetted_tafla_sleepers",
                runaway_arrest="bollard_chock_stations",
            )
        )
    plan_b = ConstructionPlan(
        plan_id=f"{site.site_id}--B-houdin-2shift",
        site_id=site.site_id,
        mode="mode_a_sandbox",
        description="Houdin-style <=48 m dressed-stone ramp + 2-shift internal spiral + counterweight monolith lift",
        disputed_assumptions=DisputedAssumptions(
            max_duration_years=27.0,
            peak_workforce=30000,
            working_days_per_year=300,
            effective_shift_hours=8.5,
            shifts_per_day=2,
            labor_regime="permanent_professionals",
            allowed_tech_tiers=["old_kingdom_attested", "unpreserved_bronze_age_wood_rope"],
        ),
        lifting_phases=phases_b,
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.STRAIGHT_RAMP,
            handover_elevation_m=min(43.0, max_meg_z),
            final_lift_mechanism=EdgeType.COUNTERWEIGHT,
            grade_tan_theta=0.45,
            corridor_width_m=max(5.5, max_meg_w + 1.5),
            has_90deg_turns=False,
            rope_redirection="rotating_sheave",
            rope_count=24,
            rope_diameter_m=0.08,
            runaway_arrest="ratchet_timber_posts",
            bridging_over_grand_gallery=site.has_grand_gallery,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=4, has_internal_or_notched_sightlines=True
        ),
    )

    # Archetype C: Rosell Roig 4-Channel Integrated Helical Edge-Ramp + Counterweight Monolith Lift
    plan_c = ConstructionPlan(
        plan_id=f"{site.site_id}--C-rosell-roig-ier",
        site_id=site.site_id,
        mode="mode_a_sandbox",
        description="Zero-external-ramp 4-channel integrated helical edge-ramp + counterweight monolith hoist",
        disputed_assumptions=DisputedAssumptions(
            max_duration_years=27.0,
            peak_workforce=30000,
            working_days_per_year=300,
            effective_shift_hours=8.5,
            shifts_per_day=1,
            allowed_tech_tiers=["old_kingdom_attested", "unpreserved_bronze_age_wood_rope"],
        ),
        lifting_phases=[
            LiftingPhase(
                name="ier_4channel_helical",
                course_start=1,
                course_end=n_c,
                edge_type=EdgeType.INTEGRATED_EDGE_RAMP,
                active_faces=["south", "west", "north", "east"],
                grade_tan_theta=0.12,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=lane_w,
                corner_turn_pad_m=pad_w,
                retaining_wall_type="internal_masonry",
                lubricant="wetted_tafla_sleepers",
                runaway_arrest="bollard_chock_stations",
            )
        ],
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.INTEGRATED_EDGE_RAMP,
            handover_elevation_m=min(43.0, max_meg_z),
            final_lift_mechanism=EdgeType.COUNTERWEIGHT,
            grade_tan_theta=0.45,
            corridor_width_m=max(5.5, max_meg_w + 1.5),
            has_90deg_turns=False,
            rope_redirection="rotating_sheave",
            rope_count=24,
            rope_diameter_m=0.08,
            runaway_arrest="ratchet_timber_posts",
            bridging_over_grand_gallery=site.has_grand_gallery,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=4, has_internal_or_notched_sightlines=True
        ),
    )

    # Archetype D: Roman / Mechanized Compound Capstan & Iron-Pulley Tackle (Adam 1977 / W3!)
    local_q_d = next((q for q in site.quarries if q.transport_mode == "overland"), None)
    is_level_or_downhill_meg = (
        local_q_d is not None and local_q_d.elevation_below_base_m <= 0.0 and site.original_height_m <= 15.0
    )
    meg_grade_d = 0.0 if is_level_or_downhill_meg else 0.08
    plan_d = ConstructionPlan(
        plan_id=f"{site.site_id}--D-iron-capstan-rig",
        site_id=site.site_id,
        mode="mode_a_sandbox",
        description="Hardened-alloy Roman compound capstan & iron-pulley tackle (Adam 1977, MA=6x, 1,000 t rated)",
        disputed_assumptions=DisputedAssumptions(
            max_duration_years=27.0,
            peak_workforce=25000,
            working_days_per_year=300,
            effective_shift_hours=8.5,
            shifts_per_day=1,
            labor_regime="permanent_professionals",
            allowed_tech_tiers=[
                "old_kingdom_attested",
                "unpreserved_bronze_age_wood_rope",
                "hardened_alloy_mechanical",
            ],
        ),
        novel_assumptions=[
            NovelAssumption(
                id="roman_iron_capstan_gantry",
                category="lifting",
                summary="Roman compound wooden capstans + iron-sheave polyspaston tackle (Adam 1977, MA=6x)",
                physical_mechanism="Multi-capstan compound pulley tackle on paved/roller trackways (mu_k=0.05)",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=max(1_000_000.0, max_meg_kg * 1.1),
                    effective_friction_mu_k=0.05,
                    breakaway_friction_mu_s=0.08,
                    cycle_time_s=180.0,
                    lane_width_m=max(4.5, max_meg_w + 1.5),
                    turn_pad_min_m=max(6.0, max_meg_w * 2.0),
                    mechanical_efficiency=0.78,
                    safety_factor_min=2.0,
                    rope_count=24,
                    rope_diameter_m=0.09,
                    drive_mode="capstan_winch",
                    ballast_mode="none",
                    # v3.2: 800 t Baalbek crushes bare wood rollers (~23 MPa > 15.5 MPa oak perp bearing);
                    # Adam (1977) used greased heavy oak sledges/skids (flat_sledge) on timber rails!
                    contact_type="flat_sledge",
                    mechanical_advantage=6.0,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Lewis holes, iron dowel/clamp sockets, and capstan anchor pits along stone causeway"
                ],
            )
        ],
        lifting_phases=[
            LiftingPhase(
                name="mechanized_gantry_all",
                course_start=1,
                course_end=n_c,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="roman_iron_capstan_gantry",
                active_faces=["south", "west", "east"],
                grade_tan_theta=1.0,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=max(5.0, lane_w),
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=24,
                rope_diameter_m=0.09,
                runaway_arrest="ratchet_timber_posts",
            )
        ],
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.NOVEL_EDGE,
            handover_elevation_m=max_meg_z,
            final_lift_mechanism=EdgeType.NOVEL_EDGE,
            novel_assumption_ref="roman_iron_capstan_gantry",
            grade_tan_theta=meg_grade_d,
            # v3.2: Realistic multi-row Roman capstan workyard width (>=24 m, Fontana 1586 / Adam 1977)
            corridor_width_m=max(24.0, max_meg_w * 5.0),
            has_90deg_turns=False,
            rope_redirection="rotating_sheave",
            rope_count=32,
            rope_diameter_m=0.10,
            runaway_arrest="ratchet_timber_posts",
            bridging_over_grand_gallery=site.has_grand_gallery,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=4, has_internal_or_notched_sightlines=True
        ),
    )

    # Since v4.11 widths are checked at the tip, so every template finishes it with levers, as A does
    apex_c = max(ramp_cap_c + 1, int(n_c * 0.84))
    if apex_c < n_c:
        plan_b, plan_c, plan_d = (
            with_lever_top(p, apex_c) if p.lifting_phases[-1].course_start < apex_c else p
            for p in (plan_b, plan_c, plan_d)
        )

    return [
        ("A_attested_ramp", plan_a),
        ("B_houdin_2shift", plan_b),
        ("C_rosell_roig_ier", plan_c),
        ("D_iron_capstan", plan_d),
    ]


def run_cross_site_validation(base_dir: Path | None = None) -> tuple[Path, Path, list[dict[str, Any]]]:
    """Run Simulator v2 across all sites in evidence/sites/ and write Phase 6 reports."""
    root = base_dir or repo_root()
    prims = load_primitives(root)
    cfg = SimulatorConfig(
        supply_mode="coupled", run_micro_des=True, stochastic_runs=DEFAULT_SHOCK_RUNS, seed=42
    )

    # Order chronologically: 7 Egyptian pyramids + Giza 200-400 t temples, then 3 non-Egyptian stress tests
    preferred_order = [
        "saqqara-djoser",
        "meidum-sneferu",
        "dashur-bent",
        "dashur-red",
        "giza-khufu",
        "giza-khafre",
        "giza-menkaure",
        "giza-khafre-temple",
        "baalbek-trilithon",
        "tiwanaku-puma-punku",
        "cusco-sacsayhuaman",
    ]
    available = set(list_sites(root))
    ordered_sites = [s for s in preferred_order if s in available] + sorted(available - set(preferred_order))

    matrix_rows: list[str] = []
    detail_rows: list[str] = []
    json_records: list[dict[str, Any]] = []

    for sid in ordered_sites:
        site = load_site(sid, root)
        gf = compute_gravity_floor(site, prims)
        max_meg_t = max((m.unit_mass_central_kg / 1e3 for m in site.megaliths), default=0.0)
        archetypes = build_site_archetype_plans(site)

        cells: dict[str, str] = {}
        site_res: dict[str, Any] = {
            "site_id": sid,
            "name": site.name,
            "height_m": site.original_height_m,
            "gross_volume_m3": site.gross_volume_m3,
            "lifted_mass_mt": round(gf.lifted_masonry_mass_mt, 2),
            "gravity_floor_tj": round(gf.e_total_stone_gravity_tj, 3),
            "max_megalith_t": round(max_meg_t, 1),
            "archetypes": {},
        }

        for arch_key, plan in archetypes:
            rep = evaluate_plan(site, prims, plan, cfg)
            ss = rep.stochastic_summary
            e2 = rep.engine2_report
            assert ss is not None and e2 is not None
            fails = [k for k, g in rep.gates.items() if g.status.value == "HARD_FAIL"]
            if rep.micro_des_audit and rep.micro_des_audit.deadlocks_detected > 0:
                fails.append("DES")
            if rep.possible:
                cells[arch_key] = (
                    f"**{rep.overall_physics_verdict}** ({rep.estimated_years_total:.1f}y / {ss.on_time_probability * 100:.0f}%)"
                )
            else:
                cells[arch_key] = f"FAIL ({','.join(fails)})"

            site_res["archetypes"][arch_key] = {
                "verdict": rep.overall_physics_verdict,
                "years_base": rep.estimated_years_total,
                "p90_years": ss.p90_years,
                "on_time_probability": ss.on_time_probability,
                "headcount": e2.peak_total_headcount_required,
                "granite_prep_years": e2.granite_prep_years,
                "granite_stall_years": e2.granite_stall_years,
                "temp_fill_m3": rep.total_temp_fill_m3,
                "energy_tj": rep.embodied_mechanical_energy_tj,
                "failing_gates": fails,
                "top_bottleneck": rep.bottleneck_summary[0] if rep.bottleneck_summary else "",
            }

            if arch_key in ("A_attested_ramp", "D_iron_capstan"):
                fail_reason = (
                    rep.bottleneck_summary[0] if rep.overall_physics_verdict != "PASS" else "All G1–G7 pass"
                )
                detail_rows.append(
                    f"| `{sid}` | `{arch_key}` | **{rep.overall_physics_verdict}** | "
                    f"{rep.estimated_years_total:.1f} yr | {ss.p90_years:.1f} yr | "
                    f"{e2.peak_total_headcount_required:,} | {e2.granite_prep_years:.1f} yr "
                    f"(stall {e2.granite_stall_years:.1f}) | {fail_reason} |"
                )

        matrix_rows.append(
            f"| `{sid}` | {site.original_height_m:.1f} m | {site.gross_volume_m3 / 1e3:,.0f}k m³ | "
            f"{max_meg_t:.0f} t | {gf.e_total_stone_gravity_tj:.3f} TJ | "
            f"{cells['A_attested_ramp']} | {cells['B_houdin_2shift']} | "
            f"{cells['C_rosell_roig_ier']} | {cells['D_iron_capstan']} |"
        )
        json_records.append(site_res)

    reports_dir = root / "reports"
    reports_dir.mkdir(parents=True, exist_ok=True)
    md_path = reports_dir / "phase6-cross-site-matrix.md"
    json_path = reports_dir / "phase6-cross-site-results.json"

    md_lines = [
        "# Phase 6 Cross-Site Validation Matrix (11 Monuments, Simulator v4.16)",
        "",
        "Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: "
        "every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and "
        "is evaluated through Simulator v4.16 (Gates `G1–G7`, 2D Micro-DES, 10,000 correlated shock runs).",
        "",
        "## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + Giza Temples + 3 Megalithic Stress Tests)",
        "",
        "| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |",
        "|---|---:|---:|---:|---:|---|---|---|---|",
        *matrix_rows,
        "",
        "## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)",
        "",
        "| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |",
        "|---|---|---|---:|---:|---:|---|---|",
        *detail_rows,
        "",
    ]
    md_path.write_text("\n".join(md_lines), encoding="utf-8")
    json_path.write_text(json.dumps(json_records, indent=2) + "\n", encoding="utf-8")
    return md_path, json_path, json_records
