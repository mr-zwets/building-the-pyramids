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
    """Pharaoh Agent #1 (Mode A Blind Discovery — Round 2 Hard Realism Comeback)."""
    plan = ConstructionPlan(
        plan_id="agent1-blind-balanced-funicular-v2b",
        site_id="giza-khufu",
        mode="mode_a_sandbox",
        worldview_id=None,
        description=(
            "Blind first-principles 3-phase Hard Realism v2b (copper-paced): 4-up/2-down (20 m wide) "
            "8.5% dressed-stone South straight ramp (Courses 1-50), one continuous ground-fed 3-face "
            "(E/W/N, 8-track) Living-Weight Balanced Flank Funicular phase (Courses 51-180, "
            "eliminating transition downtime & vertical-extension timber surcharge), 2-face cedar "
            "lever tiers (Courses 181-210), and a recessed straight South core megalith spine — "
            "all under strict arid seasonal Nile inundation & 300 d/yr calendar."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=2560,
            climate_regime="late_ahp_arid",
            max_duration_years=26.0,
            peak_workforce=30000,
            working_days_per_year=300,
            effective_shift_hours=8.5,
            shifts_per_day=2,
            labor_regime="rotating_corvee_plus_pros",
            quarry_active_benches=5,
            nile_access="khufu_branch_seasonal",
            stone_form="solid_quarried",
            draft_animals=DraftAnimalConfig(donkeys=0, oxen=0, elephants=0),
            allowed_tech_tiers=[
                "old_kingdom_attested",
                "unpreserved_bronze_age_wood_rope",
            ],
        ),
        novel_assumptions=[
            NovelAssumption(
                id="living_weight_counterweight_funicular_v2",
                category="lifting",
                summary="Ground-fed 3-face (E/W/N, 8-track) tallow-lubricated 51.84-deg cedar flank slideways powered by alternating 48-worker stair-climbing ballast crews over rotating hardwood sheaves",
                physical_mechanism="Human leg-climbing potential energy (human_reset_paid, mu_k=0.08, avail=0.78) converted into straight-line flank hoisting with 0.4 m ratchet pawls",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=2500.0,
                    effective_friction_mu_k=0.08,
                    breakaway_friction_mu_s=0.12,
                    # 8 tracks (3 E, 3 W, 2 N) at 455 s == 9 schema tracks (3x3) at 511.9 s
                    cycle_time_s=511.9,
                    lane_width_m=3.2,
                    turn_pad_min_m=5.0,
                    mechanical_efficiency=0.90,
                    safety_factor_min=2.0,
                    rope_count=4,
                    rope_diameter_m=0.05,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Mid-face stepped timber anchor sockets on E/W/N faces along Courses 51-180 while all 4 corner arrises stay undisturbed",
                    "Ground-level E/W/N apron postholes (<=15 m north projection << 70 m North cliff)",
                    "Low net ramp spoil (~0.19M m3 after 50% South ramp recycling into upper core)",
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
                    cycle_time_s=14400.0,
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
                name="phase-1-south-straight-ramp-4lane",
                course_start=1,
                course_end=50,
                edge_type=EdgeType.STRAIGHT_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.085,
                lanes_up=4,
                lanes_down=2,
                lane_width_m=3.33,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.50,
            ),
            LiftingPhase(
                name="phase-2-continuous-3face-8track-flank-funiculars",
                course_start=51,
                course_end=180,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="living_weight_counterweight_funicular_v2",
                active_faces=["east", "west", "north"],
                grade_tan_theta=1.273,
                lanes_up=3,
                lanes_down=3,
                lane_width_m=3.2,
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=4,
                rope_diameter_m=0.05,
                runaway_arrest="ratchet_timber_posts",
                availability=0.78,
            ),
            LiftingPhase(
                name="phase-3-apex-2face-cedar-lever-tiers",
                course_start=181,
                course_end=210,
                edge_type=EdgeType.LEVER_TIER,
                active_faces=["east", "west"],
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
    trace = """# Agent #1 Trace — Blind Mode A First-Principles Discovery (Round 1 -> Round 2 Hard Realism Comeback)

- **Information barrier:** Withheld `docs/theories.md`, `docs/prior-art.md`, and `plans/baselines/` across both rounds.
- **Round 1 (`agent1-blind-balanced-funicular-hybrid`) under Hard Realism:**
  - Independently discovered the `z = 43.0 m` ramp cap, zero 90-deg turns, mid-face balanced flank funiculars, and recessed straight South core megalith spine.
  - Under the Hard Realism Stress Pack, Round 1 dropped from `100%` to **`12%` on-time (`20.2 yr` base, `P90 = 31.9 yr`)** with `32,390 m3` structural timber pressing against arid Egypt's `35,000 m3` Byblos ceiling.
- **Round 2 Hard Realism Comeback (`agent1-blind-balanced-funicular-v2`):**
  1. Consolidated 4 phases -> **3 phases** (merged Courses `51..90` and `91..175` into one continuous `51..180` ground-fed flank funicular phase), eliminating a `0.60 yr` transition stall and the `+25%` vertical-extension timber penalty.
  2. Concentrated funiculars onto **3 faces** (`E/W/N`, `8` parallel tracks) instead of 4 faces, cutting timber well below the `35,000 m3` arid ceiling while keeping all 4 corners exposed.
  3. Widened Phase 1 South straight ramp (`3 -> 5` up-lanes, `8.5%` grade, `24 m` wide, `506 m` run) and tightened `nile_access` from `year_round_canal` down to strict **`khufu_branch_seasonal`** (`324 d/yr`, `8.5 h` shifts) — which actually ran *too fast* (`11.6 yr` base, `P90 = 20.7 yr`), pushing Sinai copper abrasion to `8.9 t/yr > 8.5 t/yr` (`G7 HARD_FAIL`)!
- **Round 2b Copper-Paced Refinement (`agent1-blind-balanced-funicular-v2b`):**
  - Trimmed `working_days_per_year: 324 -> 300` and Phase 1 ramp to `4 up / 2 down` (`20 m` wide), intentionally pacing base duration to `~13.8 yr` so annual Sinai copper loss drops safely below `8.5 t/yr` while cutting ramp fill to `~0.30M m3` and maintaining `~98%+` on-time!
"""
    return "2026-12-21-mode-a-blind-funicular-hybrid", plan, trace


def build_agent2_wildcard() -> tuple[str, ConstructionPlan, str]:
    """Pharaoh Agent #2 (Wildcard W6 — Round 2 Hard Realism Comeback)."""
    plan = ConstructionPlan(
        plan_id="agent2-wildcard-hydro-roll-pendulum-v2",
        site_id="giza-khufu",
        mode="mode_b_worldview",
        worldview_id="W6",
        description=(
            "Wildcard W6 zero-ramp 3-stage Hard Realism v2: runs natively on ONE daylight shift "
            "(10.0 h x 305 d/yr) with 100% human_reset_paid energy (works identically in arid Egypt "
            "or Green Sahara): 8-track (S/E/W) 20-deg octagonal cedar rolling-drum funiculars "
            "(Courses 1-50, mu_k=0.058), one continuous twin-bay climbing counterweight hoist-tower "
            "phase on S+W 51.84-deg captive acacia-roller face skidways (Courses 51-180 + all 43 "
            "granite beams), and cascaded shadoof-derricks (Courses 181-210)."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=6500,
            climate_regime="green_sahara_wet",
            max_duration_years=25.0,
            peak_workforce=14500,
            working_days_per_year=305,
            effective_shift_hours=10.0,
            shifts_per_day=1,
            labor_regime="permanent_professionals",
            quarry_active_benches=3,
            nile_access="year_round_canal",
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
                summary="2.2 m segmented cedar rolling-drum cradles on 20-deg twin-rail S/E/W flank tracks (8 tracks) driven by human-loaded water/sand ballast cars (mu_k=0.058, human_reset_paid)",
                physical_mechanism="Rolling hardwood drums (dust-floored mu_k=0.058, avail=0.78) + off-track pre-cradling bays + dual-exit 8.5 m receiving aprons (zero rainfall dependency)",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=4000.0,
                    effective_friction_mu_k=0.058,
                    breakaway_friction_mu_s=0.095,
                    # 8 tracks (3 S, 3 E, 2 W) at 195 s == 9 schema tracks (3x3) at 219.4 s
                    cycle_time_s=219.4,
                    lane_width_m=4.8,
                    turn_pad_min_m=8.5,
                    mechanical_efficiency=0.74,
                    safety_factor_min=2.5,
                    rope_count=4,
                    rope_diameter_m=0.055,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Twin sleeper-trench sockets & sawtooth arrester postholes within 120 m of S/E/W bases",
                    "Curvilinear cedar-clamp wear on Course 1-50 core blocks & Nile water-draw sumps",
                    "Near-zero (<0.02M m3) mudbrick/rubble ramp spoil in South quarry sink",
                ],
            ),
            NovelAssumption(
                id="modular_pendulum_counterweight_gantry_tower",
                category="lifting",
                summary="External climbing timber-cribbed twin-bay counterweight hoist-towers (2 South + 1 West) on 51.84-deg captive acacia-roller face skidways (65 t ballast, 20x85mm hawsers, mu_k=0.058)",
                physical_mechanism="Human-carried ballast reset on shaded stairways (human_reset_paid, avail=0.78) + base oxen-capstan trim + dry quartz-sand-box megalith lowering",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=75000.0,
                    effective_friction_mu_k=0.058,
                    breakaway_friction_mu_s=0.095,
                    # 3 tracks (2 S, 1 W) at 160 s == 4 schema tracks (2x2) at 213.3 s
                    cycle_time_s=213.3,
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
                    "Capstan bollard sockets & drop-pit cuts 15-40 m south of base",
                    "Dry quartz-sand residues & plugged bleed ports beneath King's Chamber relieving-beam ledges",
                ],
            ),
        ],
        lifting_phases=[
            LiftingPhase(
                name="phase-1-octagonal-roll-funicular",
                course_start=1,
                course_end=50,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="octagonal_timber_roll_cradle_hydro_funicular",
                active_faces=["south", "east", "west"],
                grade_tan_theta=0.364,  # 20 deg
                lanes_up=3,
                lanes_down=3,
                lane_width_m=4.8,
                corner_turn_pad_m=8.5,
                retaining_wall_type="dressed_stone_retained",
                lubricant="rolling_wood",
                rope_redirection="rotating_sheave",
                rope_count=4,
                rope_diameter_m=0.055,
                runaway_arrest="ratchet_timber_posts",
                recycle_into_upper_core_fraction=0.80,
                availability=0.78,
            ),
            LiftingPhase(
                name="phase-2-twin-bay-climbing-counterweight",
                course_start=51,
                course_end=180,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="modular_pendulum_counterweight_gantry_tower",
                active_faces=["south", "west"],
                grade_tan_theta=1.273,
                lanes_up=2,
                lanes_down=2,
                lane_width_m=4.8,
                corner_turn_pad_m=9.5,
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=20,
                rope_diameter_m=0.085,
                runaway_arrest="ratchet_timber_posts",
                availability=0.78,
            ),
            LiftingPhase(
                name="phase-3-cascaded-shadoof-summit",
                course_start=181,
                course_end=210,
                edge_type=EdgeType.LEVER_TIER,
                active_faces=["south"],
                grade_tan_theta=1.273,
                lanes_up=2,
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
    trace = """# Agent #2 Trace — Wildcard W6 Out-of-the-Box Invention (Round 1 -> Round 2 Hard Realism Comeback)

- **Mission:** Anti-overconformity pure invention avoiding standard external ramps, Houdin spirals, Scheuring Grand Gallery hoists, and Rosell Roig edge ramps.
- **Round 1 (`agent2-wildcard-hydro-roll-pendulum`) under Hard Realism:**
  - Achieved `0.02M m3` fill and `2.8 TJ`, but Hard Realism knocked it from `100%` down to **`45%` on-time (`19.9 yr` base, `P90 = 30.4 yr`)**.
- **Round 2 Hard Realism Comeback (`agent2-wildcard-hydro-roll-pendulum-v2`):**
  1. Switched to **native single daylight shift (`shifts_per_day: 1`, `10.0 h x 305 d/yr`)** — zero 2nd-shift twilight/heat penalty and immune to the 1-shift tightening ratchet!
  2. Replaced rainfall-dependent Green-Sahara aqueduct ballast with **`human_reset_paid`** across all 3 phases so the mechanism works identically in arid Egypt.
  3. Merged Phases 2 & 3 into one continuous twin-bay climbing counterweight phase (`Courses 51..180`, kept honestly on `EdgeType.NOVEL_EDGE` with `0.78` availability & `mu_k = 0.058`), scaled Phase 1 to `8` steeper `20-deg` rolling tracks with off-track pre-cradling bays, and cut structural timber below arid Egypt's `35,000 m3` cap.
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
