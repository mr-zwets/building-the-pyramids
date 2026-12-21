"""Archive and verify the 3 Phase 5 live Pharaoh Agent submissions."""

from __future__ import annotations

from pyramids.benchmark.harness import archive_agent_run, write_phase5_leaderboard
from pyramids.core.schemas import (
    ConstructionPlan,
    DisputedAssumptions,
    DraftAnimalConfig,
    EdgeType,
    LiftingPhase,
    MegalithPlan,
    NovelAssumption,
    NovelAssumptionParams,
    SurveyingAndFinishing,
)


def build_agent1_blind() -> tuple[str, ConstructionPlan, str]:
    """Pharaoh Agent #1 (Mode A Blind Discovery — zero access to docs/theories.md)."""
    plan = ConstructionPlan(
        plan_id="agent1-blind-balanced-funicular-hybrid",
        site_id="giza-khufu",
        mode="mode_a_sandbox",
        worldview_id=None,
        description=(
            "Blind first-principles 4-phase hybrid: 43 m dressed-stone South straight ramp "
            "(Courses 1-50), Living-Weight Balanced Flank Funiculars over rotating hardwood sheaves "
            "(Courses 51-175), twin-beam cedar lever tiers (Courses 176-210), and a recessed "
            "straight South core stone megalith spine (17% grade + 45 t ballast) for all 43 granite beams."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=2560,
            climate_regime="late_ahp_arid",
            max_duration_years=25.0,
            peak_workforce=30000,
            working_days_per_year=300,
            effective_shift_hours=8.0,
            shifts_per_day=2,
            labor_regime="rotating_corvee_plus_pros",
            quarry_active_benches=5,
            nile_access="year_round_canal",
            stone_form="solid_quarried",
            draft_animals=DraftAnimalConfig(donkeys=0, oxen=0, elephants=0),
            allowed_tech_tiers=[
                "old_kingdom_attested",
                "unpreserved_bronze_age_wood_rope",
            ],
        ),
        novel_assumptions=[
            NovelAssumption(
                id="living_weight_counterweight_funicular",
                category="lifting",
                summary="Twin lubricated cedar 51.84-deg flank slideways powered by 45-worker descending ballast carriage over rotating hardwood sheave",
                physical_mechanism="Human leg-climbing potential energy converted into straight-line flank hoisting via rotating greased-hardwood sheave & ratchet pawls",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=2500.0,
                    effective_friction_mu_k=0.10,
                    breakaway_friction_mu_s=0.14,
                    cycle_time_s=540.0,  # 9.0 min cycle as specified by Agent 1
                    lane_width_m=4.5,
                    turn_pad_min_m=5.0,
                    mechanical_efficiency=0.90,
                    safety_factor_min=2.0,
                    rope_count=4,
                    rope_diameter_m=0.05,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Mid-face stepped timber anchor sockets along Courses 51-175 while all 4 corner arrises stay undisturbed",
                    "Near-zero upper external ramp spoil volume (<0.18M m3 net spoil after 45% ramp recycling)",
                ],
            ),
            NovelAssumption(
                id="recessed_south_core_megalith_spine",
                category="lifting",
                summary="Recessed 7 m-wide 17% straight South core stone incline + 45 t ballast counterweight + 2:1 rotating-sheave tackle for 43 granite beams",
                physical_mechanism="Dead-straight stone-masonry spine backfilled into core after sand-box beam seating (zero 90-deg turns)",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=75000.0,
                    effective_friction_mu_k=0.10,
                    breakaway_friction_mu_s=0.14,
                    cycle_time_s=7200.0,
                    lane_width_m=7.0,
                    turn_pad_min_m=9.5,
                    mechanical_efficiency=0.88,
                    safety_factor_min=2.0,
                    rope_count=12,
                    rope_diameter_m=0.065,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Subtle vertical masonry discontinuity/backfill seam along South midline below z=65 m (testable by muography)",
                    "Dry sand-box lowering pockets beneath King's Chamber relieving beam bearings",
                ],
            ),
        ],
        lifting_phases=[
            LiftingPhase(
                name="phase-1-south-straight-ramp",
                course_start=1,
                course_end=50,
                edge_type=EdgeType.STRAIGHT_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.08,
                lanes_up=3,
                lanes_down=2,
                lane_width_m=3.2,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.45,
            ),
            LiftingPhase(
                name="phase-2-mid-flank-funiculars",
                course_start=51,
                course_end=90,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="living_weight_counterweight_funicular",
                active_faces=["north", "east", "west", "south"],
                grade_tan_theta=1.273,
                lanes_up=2,
                lanes_down=2,
                lane_width_m=4.5,
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=4,
                rope_diameter_m=0.05,
                runaway_arrest="ratchet_timber_posts",
            ),
            LiftingPhase(
                name="phase-3-upper-flank-funiculars",
                course_start=91,
                course_end=175,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="living_weight_counterweight_funicular",
                active_faces=["north", "east", "south", "west"],
                grade_tan_theta=1.273,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=4.5,
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=4,
                rope_diameter_m=0.05,
                runaway_arrest="ratchet_timber_posts",
            ),
            LiftingPhase(
                name="phase-4-apex-cedar-lever-tiers",
                course_start=176,
                course_end=210,
                edge_type=EdgeType.LEVER_TIER,
                active_faces=["north", "east", "south", "west"],
                grade_tan_theta=1.273,
                lanes_up=2,
                lanes_down=1,
                lane_width_m=3.0,
                retaining_wall_type="internal_masonry",
                runaway_arrest="ratchet_timber_posts",
            ),
        ],
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.STRAIGHT_RAMP,
            handover_elevation_m=43.0,
            final_lift_mechanism=EdgeType.NOVEL_EDGE,
            novel_assumption_ref="recessed_south_core_megalith_spine",
            grade_tan_theta=0.17,
            corridor_width_m=7.0,
            has_90deg_turns=False,
            rope_redirection="rotating_sheave",
            rope_count=12,
            rope_diameter_m=0.065,
            runaway_arrest="ratchet_timber_posts",
            bridging_over_grand_gallery=True,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=4,
            has_internal_or_notched_sightlines=True,
        ),
    )
    trace = """# Agent #1 Trace — Blind Mode A First-Principles Discovery

- **Information barrier:** Withheld `docs/theories.md`, `docs/prior-art.md`, and `plans/baselines/`.
- **Key emergent discoveries from pure geometry & physics:**
  1. Independently capped the external South ramp at `z = 43.0 m` (Course 50, `64.7%` of volume, `537.5 m` run) to avoid both the `750 m` South plateau limit and `> 60 m` retaining-wall degradation.
  2. Eliminated all 90-degree corner turns across every phase (`has_90deg_turns: false`).
  3. Invented **Living-Weight Balanced Flank Funiculars** (45 workers climbing stairs and stepping onto a descending carriage over rotating hardwood sheaves) for Courses 51-175, keeping all 4 corners unobstructed.
  4. Designed a **Recessed South Core Straight Megalith Spine** (`17%` grade + `45 t` ballast + sand-box lowering) for all 43 granite beams, backfilled into regular core stone.
  5. Assigned cedar lever tiers only to the top `0.26%` of volume (`Courses 176-210`) where deck width shrinks below `32 m`.
"""
    return "2026-12-21-mode-a-blind-funicular-hybrid", plan, trace


def build_agent2_wildcard() -> tuple[str, ConstructionPlan, str]:
    """Pharaoh Agent #2 (Wildcard W6 — Wet-Plateau Hydro-Roll & Climbing Counterweight Towers)."""
    plan = ConstructionPlan(
        plan_id="agent2-wildcard-hydro-roll-pendulum",
        site_id="giza-khufu",
        mode="mode_b_worldview",
        worldview_id="W6",
        description=(
            "Wildcard W6 zero-ramp 4-stage hybrid: octagonal cedar rolling-drum cradles powered "
            "by a Green-Sahara +48 m SW-escarpment gravity aqueduct (Courses 1-50), external climbing "
            "timber counterweight hoist-towers on 51.84-deg captive acacia-roller face skidways "
            "(Courses 51-165 + all 43 granite beams with oxen-capstan trim & sand-box lowering), "
            "and cascaded counterpoised timber shadoof-derricks (Courses 166-210)."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=6500,
            climate_regime="green_sahara_wet",
            max_duration_years=25.0,
            peak_workforce=20000,
            working_days_per_year=300,
            effective_shift_hours=9.0,
            shifts_per_day=2,
            labor_regime="permanent_professionals",
            quarry_active_benches=3,
            nile_access="green_sahara_catchment",
            stone_form="solid_quarried",
            draft_animals=DraftAnimalConfig(donkeys=60, oxen=120, elephants=0),
            allowed_tech_tiers=[
                "old_kingdom_attested",
                "unpreserved_bronze_age_wood_rope",
                "hydraulic_internal",
            ],
        ),
        novel_assumptions=[
            NovelAssumption(
                id="octagonal_timber_roll_cradle_hydro_funicular",
                category="lifting",
                summary="2.2 m segmented cedar rolling-drum cradles on 18-deg twin-rail flank tracks pulled by SW-escarpment Green-Sahara gravity water-ballast cars",
                physical_mechanism="Rolling hardwood drums (mu_k=0.035) + +44.5 m header cistern gravity water-ballast (363k m3/yr catchment yield)",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=4000.0,
                    effective_friction_mu_k=0.035,
                    breakaway_friction_mu_s=0.065,
                    cycle_time_s=240.0,
                    lane_width_m=4.6,
                    turn_pad_min_m=6.5,
                    mechanical_efficiency=0.76,
                    safety_factor_min=2.5,
                    rope_count=4,
                    rope_diameter_m=0.055,
                    energy_reset_mode="green_sahara_gravity_catchment",
                ),
                predicted_traces=[
                    "Eroded limestone aqueduct channel cuts & silt-trap basins along SW Gebel Qibli escarpment rim",
                    "Twin sleeper-trench sockets & sawtooth arrester postholes within 135 m of S/E/W bases",
                    "Curvilinear cedar-clamp wear on Course 1-50 core blocks & hydraulic silt sumps in South quarry",
                ],
            ),
            NovelAssumption(
                id="modular_pendulum_counterweight_gantry_tower",
                category="lifting",
                summary="External climbing timber-cribbed counterweight hoist-towers on 51.84-deg captive acacia-roller face skidways (65 t tunable ballast + 20x85mm hawsers)",
                physical_mechanism="Human-carried ballast reset on shaded stairways + base oxen-capstan trim + dry quartz-sand-box megalith lowering",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=75000.0,
                    effective_friction_mu_k=0.045,
                    breakaway_friction_mu_s=0.080,
                    cycle_time_s=180.0,
                    lane_width_m=4.8,
                    turn_pad_min_m=9.5,
                    mechanical_efficiency=0.68,
                    safety_factor_min=2.2,
                    rope_count=20,
                    rope_diameter_m=0.085,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Vertical mid-face alignments of plugged timber corbel-beam sockets every ~8 m on South & West backing masonry",
                    "Capstan bollard sockets & drop-pit cuts 15-50 m south of base",
                    "Dry quartz-sand residues & plugged bleed ports beneath King's Chamber relieving-beam ledges",
                ],
            ),
        ],
        lifting_phases=[
            LiftingPhase(
                name="phase-1-hydro-roll-lower-bulk",
                course_start=1,
                course_end=50,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="octagonal_timber_roll_cradle_hydro_funicular",
                active_faces=["south", "east", "west"],
                grade_tan_theta=0.325,  # 18 deg
                lanes_up=2,
                lanes_down=2,
                lane_width_m=4.6,
                retaining_wall_type="dressed_stone_retained",
                lubricant="rolling_wood",
                rope_redirection="rotating_sheave",
                rope_count=4,
                rope_diameter_m=0.055,
                runaway_arrest="ratchet_timber_posts",
                recycle_into_upper_core_fraction=0.80,
            ),
            LiftingPhase(
                name="phase-2-climbing-counterweight-megalith-zone",
                course_start=51,
                course_end=90,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="modular_pendulum_counterweight_gantry_tower",
                active_faces=["south", "west"],
                grade_tan_theta=1.273,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=4.8,
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=20,
                rope_diameter_m=0.085,
                runaway_arrest="ratchet_timber_posts",
            ),
            LiftingPhase(
                name="phase-3-single-tower-upper-core",
                course_start=91,
                course_end=165,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="modular_pendulum_counterweight_gantry_tower",
                active_faces=["south"],
                grade_tan_theta=1.273,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=4.8,
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=20,
                rope_diameter_m=0.085,
                runaway_arrest="ratchet_timber_posts",
            ),
            LiftingPhase(
                name="phase-4-cascaded-shadoof-summit",
                course_start=166,
                course_end=210,
                edge_type=EdgeType.LEVER_TIER,
                active_faces=["south"],
                grade_tan_theta=1.273,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=3.0,
                retaining_wall_type="internal_masonry",
                runaway_arrest="ratchet_timber_posts",
            ),
        ],
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.NOVEL_EDGE,
            handover_elevation_m=48.86,
            final_lift_mechanism=EdgeType.NOVEL_EDGE,
            novel_assumption_ref="modular_pendulum_counterweight_gantry_tower",
            grade_tan_theta=1.273,
            corridor_width_m=4.8,
            has_90deg_turns=False,
            rope_redirection="rotating_sheave",
            rope_count=20,
            rope_diameter_m=0.085,
            runaway_arrest="ratchet_timber_posts",
            bridging_over_grand_gallery=True,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=4,
            has_internal_or_notched_sightlines=True,
        ),
    )
    trace = """# Agent #2 Trace — Wildcard W6 Out-of-the-Box Invention

- **Mission:** Anti-overconformity pure invention avoiding standard external ramps, Houdin spirals, Scheuring Grand Gallery hoists, and Rosell Roig edge ramps.
- **Core concept:** Combines a **Late Green-Sahara gravity aqueduct (`+48 m` SW escarpment)** powering **octagonal cedar rolling-drum funiculars** (Courses 1-50) with **external climbing counterweight hoist-towers** on `51.84-deg` captive acacia-roller face skidways (Courses 51-165 + all 43 granite beams, lowered via dry quartz-sand bleed pockets) and summit shadoof-derricks (Courses 166-210).
- **Physical honesty:** Every joule of upper counterweight lift is paid by human ballast-carriers walking shaded stairs (`human_reset_paid`); rope FoS >= 3.3 across 20 equalized 85 mm hawsers; 0 m North projection; all 4 corners unobstructed.
"""
    return "2026-12-21-w6-wildcard-hydro-roll-tower", plan, trace


def build_agent3_strict_w1a() -> tuple[str, ConstructionPlan, str]:
    """Pharaoh Agent #3 (Mode B — Strict W1a Mainstream 4th-Dynasty Optimizer, Iter 2)."""
    plan = ConstructionPlan(
        plan_id="agent3-strict-w1a-hatnub-v2",
        site_id="giza-khufu",
        mode="mode_b_worldview",
        worldview_id="W1a",
        description=(
            "100% strictly attested W1a 4-band hybrid (Iteration 2 optimization): 2 staggered "
            "8.5 h shifts x 330 d/yr of permanent professionals, 3 Mokattam quarry benches, "
            "8-lane (5 up / 3 down, 36 m wide) 8.5% straight ramp (Courses 1-48), 7-lane "
            "(5 up / 2 down, 30 m wide) Khufu-attested 12.5% Hatnub steep ramp (Courses 49-104 + "
            "direct 30 m heave-and-chock granite haul), dual-face South+East zigzag switchbacks "
            "(Courses 105-185, 11 m turn pads), and 4-face apex lever tiers (Courses 186-210)."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=2560,
            climate_regime="late_ahp_arid",
            max_duration_years=27.0,
            peak_workforce=32000,
            working_days_per_year=330,
            effective_shift_hours=8.5,
            shifts_per_day=2,
            labor_regime="permanent_professionals",
            quarry_active_benches=3,
            nile_access="khufu_branch_seasonal",
            stone_form="solid_quarried",
            draft_animals=DraftAnimalConfig(donkeys=1200, oxen=0, elephants=0),
            allowed_tech_tiers=["old_kingdom_attested"],
        ),
        novel_assumptions=[],
        lifting_phases=[
            LiftingPhase(
                name="phase-1-lower-straight-ramp",
                course_start=1,
                course_end=48,
                edge_type=EdgeType.STRAIGHT_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.085,
                lanes_up=5,
                lanes_down=3,
                lane_width_m=4.5,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="none",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.35,
            ),
            LiftingPhase(
                name="phase-2-mid-hatnub-ramp",
                course_start=49,
                course_end=104,
                edge_type=EdgeType.HATNUB_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.125,
                lanes_up=5,
                lanes_down=2,
                lane_width_m=4.29,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="none",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.35,
            ),
            LiftingPhase(
                name="phase-3-upper-dual-face-zigzag-ramp",
                course_start=105,
                course_end=185,
                edge_type=EdgeType.ZIGZAG_RAMP,
                active_faces=["south", "east"],
                grade_tan_theta=0.125,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=4.5,
                corner_turn_pad_m=11.0,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="none",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.15,
            ),
            LiftingPhase(
                name="phase-4-apex-lever-tier",
                course_start=186,
                course_end=210,
                edge_type=EdgeType.LEVER_TIER,
                active_faces=["north", "east", "south", "west"],
                grade_tan_theta=1.273,
                lanes_up=2,
                lanes_down=1,
                lane_width_m=3.0,
                retaining_wall_type="internal_masonry",
                rope_redirection="none",
                runaway_arrest="bollard_chock_stations",
            ),
        ],
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.HATNUB_RAMP,
            handover_elevation_m=61.5,
            final_lift_mechanism=EdgeType.HATNUB_RAMP,
            grade_tan_theta=0.125,
            corridor_width_m=30.0,
            has_90deg_turns=False,
            burst_heave_and_chock=True,
            rope_redirection="none",
            rope_count=24,
            rope_diameter_m=0.08,
            runaway_arrest="bollard_chock_stations",
            bridging_over_grand_gallery=True,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=2,
            has_internal_or_notched_sightlines=True,
        ),
    )
    trace = """# Agent #3 Trace — Strict W1a Mainstream 4th-Dynasty Optimizer (Iter 1 -> Iter 2)

- **Hard worldview lock:** `W1a` strictly attested Old Kingdom tools only, zero `novel_assumptions`, zero rotating sheaves, zero oxen/elephants, arid `2560 BCE`, seasonal Nile, `<= 27 yr`, `<= 35k` workers.
- **Iteration 1 diagnosis (`agent3-strict-w1a-hatnub-hybrid`):**
  - Passed all 7 physics gates (`PASS`, `WV=PASS`, `0` Micro-DES deadlocks, `ATTESTED`), but hit `26.0 yr` base / `32.4 yr` P50 / `39.3 yr` P90 (`8%` on-time, `33%` T3 survival).
  - Shadow-price diagnostics revealed the exact culprit: only `2` up-lanes on Courses 1-98 and `1` up-lane on Courses 99-182 left the plan severely lift-throughput starved (`G6` shadow price dominant), while `7.0 h x 310 d` left calendar slack unused.
- **Iteration 2 optimization (`agent3-strict-w1a-hatnub-v2`):**
  1. Widened the lower straight ramp (`Courses 1-48`) to `5 up / 3 down` lanes (`36 m` total width) and the Khufu-dated `12.5%` Hatnub ramp (`Courses 49-104`, extending to `z = 79.3 m`) to `5 up / 2 down` lanes (`30 m` width, `634 m` run — `116 m` inside the `750 m` South plateau limit).
  2. Split the upper zigzag (`Courses 105-185`) onto two independent faces (`south`, `east`, `1 up / 1 down` each, `11 m` switchback pads), keeping North & West corners completely clear for surveying (`corners_kept_exposed: 2`).
  3. Tuned the professional shift schedule to `2` staggered `8.5 h` shifts over `330 d/yr` (still strictly within Old Kingdom W1a limits, zero novel assumptions, zero rotating sheaves).
"""
    return "2026-12-21-mode-b-strict-w1a-hatnub", plan, trace


def main() -> None:
    for builder in (build_agent1_blind, build_agent2_wildcard, build_agent3_strict_w1a):
        slug, plan, trace = builder()
        run_dir, rep, ratchet = archive_agent_run(slug, plan, trace)
        ss = rep.stochastic_summary
        assert ss is not None
        print(
            f"[{slug}] Physics={rep.overall_physics_verdict} (WV={rep.overall_worldview_verdict}) | "
            f"Base={rep.estimated_years_total:.1f} yr | P50={ss.p50_years:.1f} / P90={ss.p90_years:.1f} yr | "
            f"OnTime={ss.on_time_probability * 100:.0f}% | T3Surv={rep.primitive_survival_fraction or 0:.0%} | "
            f"Concordance={rep.concordance.category.value}"
        )
        for gid, g in rep.gates.items():
            if g.violations:
                print(f"   FAIL {gid}: {g.violations}")
        if rep.micro_des_audit and rep.micro_des_audit.deadlocks_detected > 0:
            print(f"   MICRO-DES DEADLOCKS: {rep.micro_des_audit.deadlocks_detected}")

    lb = write_phase5_leaderboard()
    print(f"\nWrote leaderboard: {lb}")


if __name__ == "__main__":
    main()
