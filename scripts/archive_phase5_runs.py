"""Archive and verify the 3 live Pharaoh Agent submissions (Round 3 Simulator v2 Comeback)."""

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
    """Pharaoh Agent #1 (Mode A Blind Discovery — Round 3 Simulator v2 Comeback)."""
    plan = ConstructionPlan(
        plan_id="agent1-blind-balanced-funicular-v3",
        site_id="giza-khufu",
        mode="mode_a_sandbox",
        worldview_id=None,
        description=(
            "Blind first-principles 3-phase Simulator-v2 hybrid: 43 m Rankine-safe dressed-stone "
            "South straight ramp (5 up / 3 down, 8.5%, Courses 1-50), 6 ground-fed 3.6 t living-weight "
            "flank funicular tracks (3 faces x 2 lanes on E/W/N, Courses 51-170, clearing both 3,327 kg "
            "Course 51 payload & 35k m3 arid timber cap), 2-face cedar lever tiers (Courses 171-210), "
            "and a 75 t recessed straight South core megalith spine (14x65 mm hawsers) under strict "
            "arid seasonal Nile inundation."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=2560,
            climate_regime="late_ahp_arid",
            max_duration_years=26.0,
            peak_workforce=30000,
            working_days_per_year=324,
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
                id="living_weight_counterweight_funicular_v3",
                category="lifting",
                summary="Ground-fed 3-face (E/W/N, 6-track) 3.6 t living-weight lubricated 51.84-deg cedar flank funicular powered by alternating stair-climbing worker crews over rotating hardwood sheaves",
                physical_mechanism="Human leg-climbing potential energy (human_reset_paid, mu_k=0.08, mu_s=0.14, avail=0.78, eta<=0.78) with 4x48 mm flax ropes & 0.4 m ratchet pawls",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=3600.0,
                    effective_friction_mu_k=0.08,
                    breakaway_friction_mu_s=0.14,
                    cycle_time_s=480.0,
                    lane_width_m=3.2,
                    turn_pad_min_m=5.0,
                    mechanical_efficiency=0.78,
                    safety_factor_min=2.0,
                    rope_count=4,
                    rope_diameter_m=0.048,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Mid-face stepped timber anchor sockets on E/W/N faces along Courses 51-170 while all 4 corner arrises stay undisturbed",
                    "Ground-level E/W/N apron postholes (<=15 m north projection << 70 m North cliff)",
                    "Low net ramp spoil (~0.20M m3 after 50% South ramp recycling into upper core)",
                ],
            ),
            NovelAssumption(
                id="recessed_south_core_megalith_spine_v3",
                category="lifting",
                summary="Recessed 7 m-wide 17% straight South core stone incline + 45 t ballast counterweight + 2:1 rotating-sheave tackle (14x65 mm hawsers) for 43 granite beams",
                physical_mechanism="Dead-straight stone-masonry spine backfilled into core after sand-box beam seating (zero 90-deg turns, 75 t rated)",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=75000.0,
                    effective_friction_mu_k=0.10,
                    breakaway_friction_mu_s=0.16,
                    cycle_time_s=14400.0,
                    lane_width_m=7.0,
                    turn_pad_min_m=9.5,
                    mechanical_efficiency=0.75,
                    safety_factor_min=2.0,
                    rope_count=14,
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
                name="phase-1-south-straight-ramp-5lane",
                course_start=1,
                course_end=50,
                edge_type=EdgeType.STRAIGHT_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.085,
                lanes_up=5,
                lanes_down=3,
                lane_width_m=3.0,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_count=4,
                rope_diameter_m=0.05,
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.50,
            ),
            LiftingPhase(
                name="phase-2-continuous-3face-6track-flank-funiculars",
                course_start=51,
                course_end=170,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="living_weight_counterweight_funicular_v3",
                active_faces=["east", "west", "north"],
                grade_tan_theta=1.273,
                lanes_up=2,
                lanes_down=2,
                lane_width_m=3.2,
                retaining_wall_type="internal_masonry",
                rope_redirection="rotating_sheave",
                rope_count=4,
                rope_diameter_m=0.048,
                runaway_arrest="ratchet_timber_posts",
                availability=0.78,
            ),
            LiftingPhase(
                name="phase-3-apex-2face-cedar-lever-tiers",
                course_start=171,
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
            novel_assumption_ref="recessed_south_core_megalith_spine_v3",
            grade_tan_theta=0.17,
            corridor_width_m=7.0,
            has_90deg_turns=False,
            rope_redirection="rotating_sheave",
            rope_count=14,
            rope_diameter_m=0.065,
            runaway_arrest="ratchet_timber_posts",
            bridging_over_grand_gallery=True,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=4,
            has_internal_or_notched_sightlines=True,
        ),
    )
    trace = """# Agent #1 Trace — Blind Mode A First-Principles Discovery (Rounds 1 -> 2 -> 3 Simulator v2)

- **Information barrier:** Withheld `docs/theories.md`, `docs/prior-art.md`, and `plans/baselines/` across all three rounds.
- **Round 1 -> Round 2b:** Independently capped South ramp at `z = 43.0 m` (which passed Simulator v2's real Rankine gravity-wall equilibrium!), eliminated all 90-deg turns, invented mid-face living-weight flank funiculars, and dropped to strict seasonal Nile inundation.
- **Simulator v2 Red-Team Audit on `v2b`:** Caught `max_payload_kg: 2500 < 3327 kg` (Course 51) and `timber = 35,780 m3 > 35,000 m3` arid cap.
- **Round 3 Simulator v2 Comeback (`agent1-blind-balanced-funicular-v3`):**
  1. Raised `max_payload_kg: 3600 kg` (`breakaway_friction_mu_s: 0.14`, physically bounded `eta: 0.78`, `4x48 mm` flax ropes) and ended Phase 2 at Course 170 (`z = 123 m`) for ample top-course anchor pullout margin.
  2. Trimmed Phase 2 from 9 tracks (`3x3`) to **6 tracks (`3 faces x 2 lanes` on E/W/N)**, cutting structural timber by `8,400 m3` cleanly below arid Egypt's `35,000 m3` Byblos ceiling.
  3. Restored Phase 1 to `5 up / 3 down` (`24 m` wide, `43 m` Rankine-safe wall) & `324 d/yr` under v2's stockpile+smelting copper budget, raising megalith rigging to `14x65 mm` hawsers.
"""
    return "2026-12-21-mode-a-blind-funicular-hybrid", plan, trace


def build_agent2_wildcard() -> tuple[str, ConstructionPlan, str]:
    """Pharaoh Agent #2 (Wildcard W6 — Round 3 Simulator v2 Comeback)."""
    plan = ConstructionPlan(
        plan_id="agent2-wildcard-v3",
        site_id="giza-khufu",
        mode="mode_b_worldview",
        worldview_id="W6",
        description=(
            "Wildcard W6 Simulator-v2 comeback: near-zero ramp fill (<0.08M m3), 36.0-deg (grade 0.727 < 0.80) "
            "7.5 t octagonal cedar rolling-drum funiculars on S/E/W (Courses 1-50, clearing 6,340 kg Course 1 "
            "blocks), 36.5-deg (grade 0.740 < 0.80) recessed core-trough wetted-tafla flat-sledge counterweight "
            "chases on S+W (Courses 51-170 + all 43 granite beams at 0.11 MPa bearing stress — eliminating wood "
            "roller crushing & outer-edge anchor pullout!), and apex shadoof-derricks (Courses 171-210)."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=6500,
            climate_regime="green_sahara_wet",
            max_duration_years=25.0,
            peak_workforce=20000,
            working_days_per_year=310,
            effective_shift_hours=8.5,
            shifts_per_day=2,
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
                summary="Heavy-rated 7.5 t segmented cedar octagonal barrel cradles on 36.0-deg (grade 0.727 < 0.80) ground-anchored S/E/W counterweight tracks (mu_k=0.058, human_reset_paid)",
                physical_mechanism="Wide-rim cedar octagonal rolling drums for limestone only (<2 MPa contact) driven by descending 8.5 t ballast cars on 36-deg inclines (zero outer-edge anchor pullout)",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=7500.0,
                    effective_friction_mu_k=0.058,
                    breakaway_friction_mu_s=0.095,
                    cycle_time_s=245.0,
                    lane_width_m=4.8,
                    turn_pad_min_m=8.5,
                    mechanical_efficiency=0.74,
                    safety_factor_min=2.5,
                    rope_count=6,
                    rope_diameter_m=0.060,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Twin sleeper-trench sockets & sawtooth arrester postholes within 65 m of S/E/W bases",
                    "Curvilinear wide-rim cedar cradle wear on Course 1-50 core blocks",
                    "Near-zero (<0.08M m3) earthen ramp spoil in South quarry sink",
                ],
            ),
            NovelAssumption(
                id="recessed_trough_tafla_counterweight_funicular",
                category="lifting",
                summary="Recessed 36.5-deg (grade 0.740 < 0.80) core-trough wetted-tafla flat-sledge counterweight funicular with bedrock drop-pit & 20x85 mm hawsers (75 t rated, zero cylindrical rollers)",
                physical_mechanism="Wide flat twin-runner cedar sledges (0.11 MPa bearing << 11.5 MPa wood crushing) sliding over wetted tafla sleepers inside zippered core chases (compressive anchorage, human_reset_paid)",
                quantitative_params=NovelAssumptionParams(
                    max_payload_kg=75000.0,
                    effective_friction_mu_k=0.085,
                    breakaway_friction_mu_s=0.140,
                    cycle_time_s=420.0,
                    lane_width_m=4.8,
                    turn_pad_min_m=9.5,
                    mechanical_efficiency=0.68,
                    safety_factor_min=2.2,
                    rope_count=20,
                    rope_diameter_m=0.085,
                    energy_reset_mode="human_reset_paid",
                ),
                predicted_traces=[
                    "Vertical masonry seam lines & plugged chase-closure headers along central South & West core axes (Courses 51-170)",
                    "Bedrock-cut counterweight drop-pit trenches & capstan bollard sockets 20-65 m south/west of base",
                    "Dry quartz-sand residues & plugged bleed ports beneath King's Chamber relieving-beam ledges",
                ],
            ),
        ],
        lifting_phases=[
            LiftingPhase(
                name="phase-1-steep-octagonal-roll-funicular",
                course_start=1,
                course_end=50,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="octagonal_timber_roll_cradle_hydro_funicular",
                active_faces=["south", "east", "west"],
                grade_tan_theta=0.727,  # 36.0 deg (< 0.80!)
                lanes_up=3,
                lanes_down=3,
                lane_width_m=4.8,
                corner_turn_pad_m=8.5,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="rotating_sheave",
                rope_count=6,
                rope_diameter_m=0.060,
                runaway_arrest="ratchet_timber_posts",
                recycle_into_upper_core_fraction=0.80,
                availability=0.78,
            ),
            LiftingPhase(
                name="phase-2-recessed-trough-tafla-counterweight",
                course_start=51,
                course_end=170,
                edge_type=EdgeType.NOVEL_EDGE,
                novel_assumption_ref="recessed_trough_tafla_counterweight_funicular",
                active_faces=["south", "west"],
                grade_tan_theta=0.740,  # 36.5 deg (< 0.80!)
                lanes_up=3,
                lanes_down=3,
                lane_width_m=4.8,
                corner_turn_pad_m=9.5,
                retaining_wall_type="internal_masonry",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="rotating_sheave",
                rope_count=20,
                rope_diameter_m=0.085,
                runaway_arrest="ratchet_timber_posts",
                availability=0.78,
            ),
            LiftingPhase(
                name="phase-3-cascaded-shadoof-summit",
                course_start=171,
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
            novel_assumption_ref="recessed_trough_tafla_counterweight_funicular",
            grade_tan_theta=0.740,
            corridor_width_m=4.8,
            has_90deg_turns=False,
            lubricant="wetted_tafla_sleepers",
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
    trace = """# Agent #2 Trace — Wildcard W6 Out-of-the-Box Invention (Rounds 1 -> 2 -> 3 Simulator v2)

- **Mission:** Anti-overconformity pure invention avoiding traditional ramps, Houdin spirals, Scheuring Grand Gallery hoists, and Rosell Roig edge ramps.
- **Simulator v2 Red-Team Audit on `v2`:** Caught `max_payload_kg: 4000 < 6340 kg`, acacia wood-roller perpendicular crushing (`23.4 > 11.5 MPa`), steep `51.84-deg` masonry anchor pullout (`500 > 367 kN`), and kinematic flank cycle time (`25.2 yr`).
- **Round 3 Simulator v2 Comeback (`agent2-wildcard-v3`):**
  1. Upgraded Phase 1 cedar rolling-drum cradles to `max_payload_kg: 7500 kg` (`6x60 mm` hawsers) at `36.0 deg` (`grade = 0.727 < 0.80`), cutting track projection to `59.2 m`.
  2. Completely removed cylindrical wood rollers from Phase 2 & `megalith_plan`, switching all 43 granite beams to **wide flat twin-runner cedar sledges (`0.11 MPa << 11.5 MPa`)** over `wetted_tafla_sleepers`.
  3. Replaced the cantilevered `51.84-deg` hoist tower with **`36.5-deg` (`grade = 0.740 < 0.80`) recessed core-trough counterweight chases** anchored compressively into core masonry and bedrock drop-pits (zero outer-edge anchor pullout), running `2` shifts (`8.5 h x 310 d/yr`) to crush the kinematic round-trip floor.
"""
    return "2026-12-21-w6-wildcard-hydro-roll-tower", plan, trace


def build_agent3_strict_w1a() -> tuple[str, ConstructionPlan, str]:
    """Pharaoh Agent #3 (Mode B — 100% 13-Axis Strict W1a Optimizer, Round 3 Simulator v2)."""
    plan = ConstructionPlan(
        plan_id="agent3-strict-w1a-v3",
        site_id="giza-khufu",
        mode="mode_b_worldview",
        worldview_id="W1a",
        description=(
            "100% genuine 13-axis Strict W1a (1 shift x 8.5 h x 300 d/yr, 2 quarry benches, rotating "
            "corvee+pros for arid biomass fuel closure, zero rotating sheaves, zero novel assumptions): "
            "Rankine-safe 51.5 m wide 8-lane (6 up / 2 down, 12%) dressed-stone Hatnub ramp (Courses 1-61, "
            "72.7% of mass + straight core-crest granite haul), 4-face independent clinging zigzag ramps "
            "(Courses 62-135, 4.5 m pads), 2-face S+E clinging zigzag (Courses 136-182, 20.2 m straight run "
            ">> 12 m!), and 4-face apex lever tiers (Courses 183-210)."
        ),
        disputed_assumptions=DisputedAssumptions(
            epoch_bce=2560,
            climate_regime="late_ahp_arid",
            max_duration_years=27.0,
            peak_workforce=32000,
            working_days_per_year=300,
            effective_shift_hours=8.5,
            shifts_per_day=1,
            labor_regime="rotating_corvee_plus_pros",
            quarry_active_benches=2,
            nile_access="khufu_branch_seasonal",
            stone_form="solid_quarried",
            draft_animals=DraftAnimalConfig(donkeys=1200, oxen=0, elephants=0),
            allowed_tech_tiers=["old_kingdom_attested"],
        ),
        novel_assumptions=[],
        lifting_phases=[
            LiftingPhase(
                name="phase-1-lower-hatnub-ramp",
                course_start=1,
                course_end=61,
                edge_type=EdgeType.HATNUB_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.120,
                lanes_up=6,
                lanes_down=2,
                lane_width_m=4.25,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="none",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.35,
            ),
            LiftingPhase(
                name="phase-2-mid-upper-4face-zigzag-ramp",
                course_start=62,
                course_end=135,
                edge_type=EdgeType.ZIGZAG_RAMP,
                active_faces=["south", "east", "north", "west"],
                grade_tan_theta=0.125,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=4.0,
                corner_turn_pad_m=4.5,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="none",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.30,
            ),
            LiftingPhase(
                name="phase-3-high-upper-2face-zigzag-ramp",
                course_start=136,
                course_end=182,
                edge_type=EdgeType.ZIGZAG_RAMP,
                active_faces=["south", "east"],
                grade_tan_theta=0.125,
                lanes_up=1,
                lanes_down=1,
                lane_width_m=4.0,
                corner_turn_pad_m=4.5,
                retaining_wall_type="dressed_stone_retained",
                lubricant="wetted_tafla_sleepers",
                rope_redirection="none",
                runaway_arrest="bollard_chock_stations",
                recycle_into_upper_core_fraction=0.20,
            ),
            LiftingPhase(
                name="phase-4-apex-lever-tier",
                course_start=183,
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
            handover_elevation_m=51.5,
            final_lift_mechanism=EdgeType.HATNUB_RAMP,
            grade_tan_theta=0.120,
            corridor_width_m=16.0,
            has_90deg_turns=False,
            burst_heave_and_chock=True,
            rope_redirection="none",
            rope_count=24,
            rope_diameter_m=0.08,
            runaway_arrest="bollard_chock_stations",
            bridging_over_grand_gallery=True,
        ),
        surveying_and_finishing=SurveyingAndFinishing(
            corners_kept_exposed=4,
            has_internal_or_notched_sightlines=True,
        ),
    )
    trace = """# Agent #3 Trace — 13-Axis Strict W1a Mainstream Optimizer (Rounds 1 -> 2 -> 3 Simulator v2)

- **Simulator v2 Red-Team Audit on `v2`:** Caught 13-axis `WORLDVIEW_FAIL` (`2 shifts`, `330 d/yr`, `3 benches`), `G3` `80.9 m` gravity-wall collapse (`FoS = 0.76`), and `G2` Course 185 zigzag hairpin collapse (`4.9 m` straight run).
- **Round 3 100% Genuine 13-Axis Strict W1a Redesign (`agent3-strict-w1a-v3`):**
  1. Clamped EVERY disputed axis strictly inside `W1a`: `shifts_per_day: 1`, `working_days_per_year: 300`, `effective_shift_hours: 8.5`, `quarry_active_benches: 2`, `donkeys: 1200`, `oxen: 0`, `elephants: 0`, `novel_assumptions: []`, `rope_redirection: none`, using strictly `{hatnub_ramp, zigzag_ramp, lever_tier}`.
  2. Switched to `rotating_corvee_plus_pros` (`0.55` camp-fuel factor) to keep arid biomass fuel safely below `140 kt`.
  3. Capped the freestanding `dressed_stone_retained` `12.0%` Hatnub ramp at **Course 61 (`z = 51.5 m`, `L = 429 m`, `6 up / 2 down`, `34 m` wide)** — clearing Rankine gravity-wall stability (`G3 PASS`) while handling `72.7%` of volume + granite delivery.
  4. Added **4-face independent clinging zigzags (`Courses 62..135`)** stepping down to **2-face S+E (`Courses 136..182`)** with `4.5 m` inset turn pads (`20.2 m >> 12.0 m` straight run at Course 182!), finishing Courses `183..210` with 4-face timber levers.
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
