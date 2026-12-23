"""Dedicated regression tests for Simulator v2 red-team physics & loophole closures."""

from __future__ import annotations

import pytest

from pyramids.analysis.sensitivity import (
    with_face_seating,
    with_lever_top,
    with_step_staging,
    with_time_limit,
)
from pyramids.bounds.closed_form import compute_gravity_wall_equilibrium
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    DisputedAssumptions,
    DraftAnimalConfig,
    EdgeType,
    FeasibilityReport,
    GateStatus,
    LiftingPhase,
    MegalithPlan,
    SimulatorConfig,
)
from pyramids.engine1.simulator import evaluate_plan


def test_gravity_wall_uncapped_cubic_scaling_and_mudbrick_crushing() -> None:
    """v2.1: zero artificial width caps; dressed stone scales cubically while mudbrick crushes >35-40 m."""
    gw43 = compute_gravity_wall_equilibrium(43.0, "dressed_stone_retained", 1850.0, 2250.0, 0.6109, 0.60)
    gw81 = compute_gravity_wall_equilibrium(80.9, "dressed_stone_retained", 1850.0, 2250.0, 0.6109, 0.60)
    assert gw43.min_fos >= 1.50
    assert gw81.min_fos >= 1.50  # Uncapped Rankine equilibrium holds!
    assert gw81.actual_wall_base_m > 38.0  # Base width scales proportionally (~0.48*H -> cubic V explosion)

    # Attested cellular mudbrick ramps pass at 20 m and physically crush above ~40 m
    mb20 = compute_gravity_wall_equilibrium(20.0, "tafla_mudbrick_cellular", 1850.0, 2250.0, 0.6109, 0.60)
    mb45 = compute_gravity_wall_equilibrium(45.0, "tafla_mudbrick_cellular", 1850.0, 2250.0, 0.6109, 0.60)
    assert mb20.min_fos >= 1.20
    assert mb45.min_fos < 1.20


def test_v21_peer_review_loophole_closures() -> None:
    """Lock in v2.1 peer-review fixes: podium deck_side_m, upper-beam G2, sheave packing, anchor continuity."""
    # 1. Vertical podium deck_side_m interpolates from courses.csv (not pyramid taper)
    baalbek = load_site("baalbek-trilithon")
    assert baalbek.deck_side_m(7.0) > 60.0  # Was falsely 31.3 m under pyramid taper!

    # 2. Stopping a straight megalith ramp below z=56 m while upper phase has 4.5 m pads MUST fail G2
    khufu = load_site("giza-khufu")
    prims = load_primitives()
    base = load_plan(repo_root() / "plans" / "baselines" / "02-hybrid-external-ramp.yaml")
    short_meg = base.model_copy(
        update={"megalith_plan": base.megalith_plan.model_copy(update={"handover_elevation_m": 49.0})}
    )
    rep_short = evaluate_plan(khufu, prims, short_meg)
    assert rep_short.gates["G2"].status == GateStatus.HARD_FAIL
    assert any("wellington_ceiling" in v for v in rep_short.gates["G2"].violations)

    # 3. v2.3: Real 2.09 m Grand Gallery width MUST reject 32 x 85 mm sheaves (2.06 m > 1.78 m)
    #    while allowing max-packed 27 x 85 mm in 3 staggered longitudinal tiers (1.68 m <= 1.78 m)!
    houdin = load_plan(repo_root() / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml")
    packed32 = houdin.model_copy(
        update={
            "megalith_plan": houdin.megalith_plan.model_copy(
                update={"rope_count": 32, "rope_diameter_m": 0.085}
            )
        }
    )
    rep_pack32 = evaluate_plan(khufu, prims, packed32)
    assert rep_pack32.gates["G4"].conditions
    assert any("sheaves need" in v for v in rep_pack32.gates["G4"].conditions)

    packed27 = houdin.model_copy(
        update={
            "megalith_plan": houdin.megalith_plan.model_copy(
                update={"rope_count": 27, "rope_diameter_m": 0.085}
            )
        }
    )
    rep_pack27 = evaluate_plan(khufu, prims, packed27)
    assert rep_pack27.gates["G4"].status != GateStatus.HARD_FAIL

    # 4. v2.2/v2.4: Megalith straight/Hatnub ramp extension MUST charge full Rankine retaining-wall masonry!
    strict = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    rep_strict = evaluate_plan(khufu, prims, strict, SimulatorConfig(supply_mode="coupled"))
    assert rep_strict.engine2_report is not None
    assert rep_strict.engine2_report.ramp_masonry_volume_m3 > 200_000.0  # walls to 65 m, sized at the peak

    # 5. v2.3: Coerced slaves MUST genuinely slow lane-bound schedules (fixes power_multiplier cancellation!)
    pros = houdin
    slaves = houdin.model_copy(
        update={
            "disputed_assumptions": houdin.disputed_assumptions.model_copy(
                update={"labor_regime": "coerced_slaves"}
            )
        }
    )
    r_pros = evaluate_plan(khufu, prims, pros, SimulatorConfig(supply_mode="coupled"))
    r_slaves = evaluate_plan(khufu, prims, slaves, SimulatorConfig(supply_mode="coupled"))
    assert r_slaves.estimated_years_total > r_pros.estimated_years_total * 1.25


def test_multi_face_north_cliff_exploit_is_blocked() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    base = load_plan(repo_root() / "plans" / "baselines" / "02-hybrid-external-ramp.yaml")
    ph0 = base.lifting_phases[0].model_copy(update={"active_faces": ["south", "north"]})
    exploit = base.model_copy(update={"lifting_phases": [ph0, *base.lifting_phases[1:]]})
    rep = evaluate_plan(site, prims, exploit, SimulatorConfig(supply_mode="coupled"))
    assert rep.gates["G2"].status == GateStatus.HARD_FAIL
    assert any("north" in v.lower() for v in rep.gates["G2"].violations)


def test_strict_13axis_worldview_compliance_blocks_sneaking() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    w1a = load_worldviews()["W1a"]
    base = load_plan(repo_root() / "plans" / "baselines" / "02-hybrid-external-ramp.yaml")
    # Clean W1a baseline passes worldview compliance
    rep_ok = evaluate_plan(site, prims, base, SimulatorConfig(), worldview=w1a)
    assert rep_ok.overall_worldview_verdict == "PASS"

    # Sneaking elephants or Green Sahara or 2 shifts into W1a MUST trigger WORLDVIEW_FAIL!
    for patch in (
        {"draft_animals": DraftAnimalConfig(donkeys=100, oxen=0, elephants=50)},
        {"climate_regime": "green_sahara_wet"},
        {"shifts_per_day": 2},
        {"working_days_per_year": 330},
    ):
        sneaky = base.model_copy(
            update={"disputed_assumptions": base.disputed_assumptions.model_copy(update=patch)}
        )
        rep_bad = evaluate_plan(site, prims, sneaky, SimulatorConfig(), worldview=w1a)
        assert rep_bad.overall_worldview_verdict == "WORLDVIEW_FAIL", f"Failed to block {patch}"


def test_cross_site_zero_megalith_monument_runs_cleanly() -> None:
    """Phase 6 readiness: a site with zero granite megaliths (like Djoser/Red) must never crash."""
    khufu = load_site("giza-khufu")
    prims = load_primitives()
    no_meg_site = khufu.model_copy(
        update={
            "site_id": "synthetic-no-megalith",
            "name": "Synthetic Step/Red Site",
            "megaliths": [],
            "has_grand_gallery": False,
        }
    )
    plan = ConstructionPlan(
        plan_id="simple-no-meg",
        site_id="synthetic-no-megalith",
        disputed_assumptions=DisputedAssumptions(max_duration_years=30.0, peak_workforce=25000),
        lifting_phases=[
            LiftingPhase(
                name="lower_ramp",
                course_start=1,
                course_end=55,
                edge_type=EdgeType.STRAIGHT_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.085,
                lanes_up=5,
                lanes_down=2,
                lane_width_m=3.4,
                retaining_wall_type="dressed_stone_retained",
            ),
            LiftingPhase(
                name="upper_spiral",
                course_start=56,
                course_end=175,
                edge_type=EdgeType.SPIRAL_RAMP,
                active_faces=["south", "west", "north", "east"],
                grade_tan_theta=0.12,
                lanes_up=2,
                lanes_down=1,
                lane_width_m=3.0,
                corner_turn_pad_m=4.2,
                retaining_wall_type="dressed_stone_retained",
            ),
            LiftingPhase(
                name="apex_levers",
                course_start=176,
                course_end=210,
                edge_type=EdgeType.LEVER_TIER,
                active_faces=["south", "west", "north", "east"],
                grade_tan_theta=1.273,
                lanes_up=2,
                lanes_down=1,
                retaining_wall_type="internal_masonry",
                runaway_arrest="ratchet_timber_posts",
            ),
        ],
        megalith_plan=MegalithPlan(bridging_over_grand_gallery=False),
    )
    rep = evaluate_plan(
        no_meg_site,
        prims,
        plan,
        SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=25),
    )
    assert rep.engine2_report is not None
    assert rep.engine2_report.granite_cutting_worker_years == 0.0
    assert rep.engine2_report.granite_prep_years == 0.0
    # v4.1: the wrap-around ramp slides; v4.14: bare levers; v4.16: too slow (corners and quarry)
    assert {g for g, r in rep.gates.items() if r.violations} == {"G2", "G3", "G6", "G7"}


def test_v24_whistleblower_and_round3_peer_review_closures() -> None:
    """Lock in v2.4 closures: 3D internal slipway geometry, 4-face spiral topology, ground-fed timber & geopolymer G5."""
    khufu = load_site("giza-khufu")
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # 1. Impossible 8-deg (0.14) internal counterweight slipway from z=43 m cannot reach z=64.5 m inside Khufu!
    houdin = load_plan(repo_root() / "plans/baselines/04b-houdin-steelman-2shift.yaml")
    bad_slipway = houdin.model_copy(
        update={
            "megalith_plan": houdin.megalith_plan.model_copy(
                update={"handover_elevation_m": 43.0, "grade_tan_theta": 0.14}
            )
        }
    )
    rep_slip = evaluate_plan(khufu, prims, bad_slipway, cfg)
    assert rep_slip.gates["G2"].status == GateStatus.HARD_FAIL
    assert any("internal counterweight slipway" in v for v in rep_slip.gates["G2"].violations)

    # 2. Continuous 90-deg SPIRAL_RAMP with only 3 active faces (open North) MUST fail G2 topology!
    hybrid = load_plan(repo_root() / "plans/baselines/02-hybrid-external-ramp.yaml")
    bad_phases = [
        p.model_copy(update={"active_faces": ["south", "west", "east"]})
        if p.edge_type == EdgeType.SPIRAL_RAMP
        else p
        for p in hybrid.lifting_phases
    ]
    rep_sp = evaluate_plan(khufu, prims, hybrid.model_copy(update={"lifting_phases": bad_phases}), cfg)
    assert rep_sp.gates["G2"].status == GateStatus.HARD_FAIL
    assert any("requires all 4 faces" in v for v in rep_sp.gates["G2"].violations)

    # 3. Ground-fed funicular on non-ramp face (North/East) MUST pay more timber than same tracks perched on South ramp!
    a1 = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml")
    rep_perched = evaluate_plan(khufu, prims, a1, cfg)
    all_ground_phases = [
        p.model_copy(update={"active_faces": ["north", "east"]}) if p.edge_type == EdgeType.NOVEL_EDGE else p
        for p in a1.lifting_phases
    ]
    rep_ground = evaluate_plan(khufu, prims, a1.model_copy(update={"lifting_phases": all_ground_phases}), cfg)
    assert rep_perched.engine2_report is not None and rep_ground.engine2_report is not None
    assert (
        rep_ground.engine2_report.timber_m3_required > rep_perched.engine2_report.timber_m3_required + 3000.0
    )

    # 4. Cast geopolymer (12) fails cleanly & exclusively on G7 biomass fuel (NOT G5 block traction!)
    geo = load_plan(repo_root() / "plans/baselines/12-w4-cast-geopolymer-core.yaml")
    rep_geo = evaluate_plan(khufu, prims, geo, cfg)
    assert rep_geo.gates["G5"].status != GateStatus.HARD_FAIL
    assert rep_geo.gates["G7"].status == GateStatus.HARD_FAIL


def test_v25_final_whistleblower_and_giza_temple_site() -> None:
    """Lock in v2.5: Giza 200-400 t temple monolith boundary, multi-lane spiral corner_cap & NOVEL_EDGE CW G5."""
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # 1. Site #11 (giza-khafre-temple): 200 t wall blocks PASS on 0% wide tafla apron; 400 t peak monolith FAILS G5!
    temple = load_site("giza-khafre-temple")
    assert len(temple.megaliths) == 3
    temple_200 = temple.model_copy(
        update={"megaliths": [m for m in temple.megaliths if m.unit_mass_central_kg <= 250_000.0]}
    )
    level_plan = ConstructionPlan(
        plan_id="temple-level-test",
        site_id="giza-khafre-temple",
        disputed_assumptions=DisputedAssumptions(max_duration_years=20.0, peak_workforce=25000),
        lifting_phases=[
            LiftingPhase(
                name="podium",
                course_start=1,
                course_end=len(temple.courses),
                edge_type=EdgeType.STRAIGHT_RAMP,
                active_faces=["south"],
                grade_tan_theta=0.025,
                lanes_up=2,
                lanes_down=1,
                lane_width_m=10.0,
                retaining_wall_type="dressed_stone_retained",
            )
        ],
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.STRAIGHT_RAMP,
            handover_elevation_m=3.0,
            final_lift_mechanism=EdgeType.STRAIGHT_RAMP,
            grade_tan_theta=0.025,  # v4.16: a level ramp cannot reach beams at 2.5 to 4.5 m
            corridor_width_m=30.0,
            has_90deg_turns=False,
            burst_heave_and_chock=True,
            rope_count=48,
            rope_diameter_m=0.09,
            bridging_over_grand_gallery=False,
        ),
    )
    assert evaluate_plan(temple_200, prims, level_plan, cfg).possible
    rep_400 = evaluate_plan(temple, prims, level_plan, cfg)
    assert rep_400.gates["G5"].conditions

    # 2. A multi-lane SPIRAL_RAMP with a 4.5 m pad turns one sledge at a time, so it lifts more slowly
    khufu = load_site("giza-khufu")
    a3 = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    narrow_phases = [
        p.model_copy(update={"corner_turn_pad_m": 4.5}) if p.name == "phase-2a-mid-spiral-ramp" else p
        for p in a3.lifting_phases
    ]
    des_cfg = SimulatorConfig(supply_mode="infinite_base", run_micro_des=True, stochastic_runs=0)
    r_wide = evaluate_plan(khufu, prims, a3, des_cfg)
    r_narrow = evaluate_plan(khufu, prims, a3.model_copy(update={"lifting_phases": narrow_phases}), des_cfg)
    assert r_narrow.estimated_years_bulk_stacking > 1.5 * r_wide.estimated_years_bulk_stacking
    assert r_narrow.micro_des_audit is not None and r_narrow.micro_des_audit.deadlocks_detected == 0


def test_v26_targeted_wildcards_and_untested_branches() -> None:
    """Lock in v2.6: Herodotus-Isler Family #5 PASS, Open-Corner Strict W1a PASS, and Oxen multi-yoke G5 FAIL."""
    khufu = load_site("giza-khufu")
    prims = load_primitives()
    wvs = load_worldviews()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=50, seed=42)

    # 1. Family #5 (Herodotus-Isler + Parry Rolling Cradles): v3.2 cold-read physics audit catches
    # 0.51 m step-tread impossibility (G2), loose rolling_wood on 51.84 deg (G5), and real hoist kinematics (G6)!
    hero = load_plan(repo_root() / "plans/wildcards/wildcard-herodotus-isler-steelman-v1.yaml")
    rep_hero = evaluate_plan(khufu, prims, hero, cfg, worldview=wvs["W1b"])
    assert rep_hero.overall_physics_verdict == "HARD_FAIL"
    assert rep_hero.gates["G2"].conditions
    assert rep_hero.gates["G5"].conditions
    assert rep_hero.gates["G6"].status == GateStatus.HARD_FAIL

    # 2. Zero-Sheave 4-Open-Corner Strict W1a: ramps slide (v4.1) and its hairpin legs overlap (v4.2)
    open_w1a = load_plan(repo_root() / "plans/wildcards/wildcard-zero-sheave-open-corners-v1.yaml")
    rep_open = evaluate_plan(khufu, prims, open_w1a, cfg, worldview=wvs["W1a"])
    # v4.23: three of its four hairpin ramps get no blocks, so its levers work on one side: 28.0 years
    assert {g for g, r in rep_open.gates.items() if r.violations} == {"G2", "G3", "G7"}
    rep_seated = evaluate_plan(
        khufu, prims, with_step_staging(with_face_seating(open_w1a)), cfg, worldview=wvs["W1a"]
    )
    assert {g for g, r in rep_seated.gates.items() if r.violations} == {"G2", "G7"}  # late, as above
    assert all("stacked legs overlap" in v for v in rep_seated.gates["G2"].violations)
    assert rep_open.overall_worldview_verdict == "PASS"

    # 3. Arid 2560 BCE Oxen ramp diagnostic passes G7 forage (<15 kt/yr) but FAILS G5 multi-yoke coordination!
    oxen = load_plan(repo_root() / "plans/wildcards/wildcard-arid-oxen-v1.yaml")
    rep_ox = evaluate_plan(khufu, prims, oxen, cfg, worldview=wvs["W1b"])
    # v4.16: 27.1 of 27 years; forage itself is fine
    assert not any("forage" in v for v in rep_ox.gates["G7"].violations + rep_ox.gates["G7"].conditions)
    assert rep_ox.gates["G5"].conditions
    assert any("multi-yoke" in v for v in rep_ox.gates["G5"].conditions)


def test_v27_wave2_wildcards_and_two_sided_feedback_fixes() -> None:
    """Lock in v2.7: Wave-2 Wildcards #4-#7 PASS + whistleblower closures + two-sided modeling dissent fixes."""
    khufu = load_site("giza-khufu")
    temple = load_site("giza-khafre-temple")
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=50, seed=42)
    cfg_fast = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # 1. Wildcard #4: Khafre 400 t Bronze-Age wooden capstan solver — v3.2 realistic 4.5 m capstan
    # sweep-bar circle spacing now blocks 1,890 operators in 54 m yard (matching real Khafre lever-boss evidence!)
    kh400 = load_plan(repo_root() / "plans/wildcards/wildcard-khafre-400t-bronze-age-v1.yaml")
    rep_kh = evaluate_plan(temple, prims, kh400, cfg)
    assert rep_kh.gates["G5"].conditions
    assert any("capstan/gantry" in v for v in rep_kh.gates["G5"].conditions)
    # Whistleblower closure: starving peak_workforce below req_capstan_men MUST fail G5!
    starved = kh400.model_copy(
        update={
            "disputed_assumptions": kh400.disputed_assumptions.model_copy(update={"peak_workforce": 1000})
        }
    )
    assert evaluate_plan(temple, prims, starved, cfg_fast).gates["G5"].status == GateStatus.HARD_FAIL

    # 2. Wildcard #5A: Lower-band z<=51 m lined low-head water-lock hybrid PASSES; arid or z>60 m FAILS G4!
    wlock = load_plan(repo_root() / "plans/wildcards/wildcard-water-lock-rescue-v1.yaml")
    rep_wl = evaluate_plan(khufu, prims, wlock, cfg)
    assert {g for g, r in rep_wl.gates.items() if r.violations} == {
        "G2",
        "G7",
    }  # v4.1 edge channels overlap; v4.25 late
    arid_wlock = wlock.model_copy(
        update={
            "disputed_assumptions": wlock.disputed_assumptions.model_copy(
                update={"climate_regime": "late_ahp_arid"}
            )
        }
    )
    assert evaluate_plan(khufu, prims, arid_wlock, cfg_fast).gates["G4"].status == GateStatus.HARD_FAIL

    # 3. Wildcard #5B: Minimal 2-deviation wet cast geopolymer is stopped by its ramps (v4.1) & novel_stone_manipulation no longer grants 10x granite saws!
    geo_res = load_plan(repo_root() / "plans/wildcards/wildcard-geopolymer-rescue-v1.yaml")
    rep_geo = evaluate_plan(khufu, prims, geo_res, cfg)
    assert {g for g, r in rep_geo.gates.items() if r.violations} == {"G2", "G3", "G6", "G7"}
    geo_plus_nsm = geo_res.model_copy(
        update={
            "disputed_assumptions": geo_res.disputed_assumptions.model_copy(
                update={"allowed_tech_tiers": ["old_kingdom_attested", "novel_stone_manipulation"]}
            )
        }
    )
    rep_nsm = evaluate_plan(khufu, prims, geo_plus_nsm, cfg_fast)
    assert rep_geo.engine2_report is not None and rep_nsm.engine2_report is not None
    assert abs(rep_nsm.engine2_report.granite_prep_years - rep_geo.engine2_report.granite_prep_years) < 0.01

    # 4. Wildcard #6: 20-Year x 1-Bench 2-Shift Speedrun, blocked by overlapping channels
    spd = load_plan(repo_root() / "plans/wildcards/wildcard-20yr-1bench-speedrun-v1.yaml")
    rep_spd = evaluate_plan(khufu, prims, spd, cfg)
    # v4.1 channels overlap; v4.21 fills them strip by strip, which takes it past its own 20 years
    assert {g for g, r in rep_spd.gates.items() if r.violations} == {"G2", "G7"}
    assert 20.0 < rep_spd.estimated_years_total < 23.0

    # 5. Wildcard #7: Ultra-Lean Desert Minimalist — v3.2 cold-read audit catches Grand Gallery 22.9 m
    # geometry bug (G2), loose rolling_wood on 16-22% grade (G4/G5), and 4x quarry-hauler under-billing (G7 > 5,100)!
    lean = load_plan(repo_root() / "plans/wildcards/wildcard-desert-minimalist-v1.yaml")
    rep_lean = evaluate_plan(khufu, prims, lean, cfg)
    assert rep_lean.overall_physics_verdict == "HARD_FAIL"
    assert rep_lean.gates["G2"].status == GateStatus.HARD_FAIL
    assert rep_lean.gates["G5"].conditions
    assert rep_lean.engine2_report is not None
    assert rep_lean.engine2_report.peak_total_headcount_required > 5200


def test_v28_optional_subterranean_toggle_and_scale_sensitivity() -> None:
    """Lock in v2.8: Subterranean G8 is OFF by default, PASSES mapped Khufu/Djoser when ON, and reacts to scale."""
    khufu = load_site("giza-khufu")
    djoser = load_site("saqqara-djoser")
    prims = load_primitives()
    a3 = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")

    # 1. Default OFF: no G8 gate, subterranean_audit is None
    rep_off = evaluate_plan(khufu, prims, a3, SimulatorConfig(supply_mode="coupled"))
    assert "G8" not in rep_off.gates
    assert rep_off.subterranean_audit is None

    # 2. Toggle ON (1x mapped Khufu): G8 appears, passes crown-pillar stability & adds modest leveling prep
    rep_on = evaluate_plan(
        khufu,
        prims,
        a3,
        SimulatorConfig(supply_mode="coupled", include_subterranean_works=True),
    )
    assert "G8" in rep_on.gates
    assert rep_on.subterranean_audit is not None
    assert rep_on.gates["G8"].status != GateStatus.HARD_FAIL
    assert rep_on.subterranean_audit.crown_pillar_fos >= 1.5
    assert rep_on.estimated_years_total > rep_off.estimated_years_total

    # 3. Disputed/unmapped scale sensitivity: 10x subterranean Khufu single-heading tunnel breaks G8!
    rep_10x = evaluate_plan(
        khufu,
        prims,
        a3,
        SimulatorConfig(
            supply_mode="coupled",
            include_subterranean_works=True,
            subterranean_volume_scale=10.0,
        ),
    )
    assert rep_10x.gates["G8"].status == GateStatus.HARD_FAIL

    # 4. Djoser's real 5.7 km subterranean labyrinth takes multiple years even across 12 shafts!
    from pyramids.analysis.cross_site import build_site_archetype_plans

    dj_plan = dict(build_site_archetype_plans(djoser))["A_attested_ramp"]
    rep_dj = evaluate_plan(
        djoser,
        prims,
        dj_plan,
        SimulatorConfig(supply_mode="coupled", include_subterranean_works=True),
    )
    assert rep_dj.subterranean_audit is not None
    assert rep_dj.subterranean_audit.tunnel_volume_m3 > 12_000.0
    assert rep_dj.subterranean_audit.total_subterranean_years > 4.0


def test_v29_wave3_wildcards_and_two_sided_feedback_fixes() -> None:
    """Lock in v2.9: Wave-3 Wildcards #8-#11 PASS + G8 stochastic/pessimistic fixes + bulk MA & signed epoch."""
    khufu = load_site("giza-khufu")
    baalbek = load_site("baalbek-trilithon")
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=50, seed=42)
    cfg_fast = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # 1. Wildcard #8: ATTESTED G1-G8 Khufu champion PASSES even at bedrock_corner="pessimistic" & propagates G8 delay!
    sub_plan = load_plan(repo_root() / "plans/wildcards/wildcard-subterranean-g8-khufu-v1.yaml")
    rep_sub_cen = evaluate_plan(
        khufu,
        prims,
        sub_plan,
        SimulatorConfig(
            supply_mode="coupled",
            run_micro_des=False,
            stochastic_runs=50,
            seed=42,
            include_subterranean_works=True,
        ),
    )
    rep_sub_pess = evaluate_plan(
        khufu,
        prims,
        sub_plan,
        SimulatorConfig(
            supply_mode="coupled",
            bedrock_corner="pessimistic",
            run_micro_des=False,
            stochastic_runs=0,
            include_subterranean_works=True,
        ),
    )
    for rep_sub in (rep_sub_cen, rep_sub_pess):
        # v4.1 face sliding (G3); v4.2 overlapping hairpin legs (G2)
        # v4.17: 18,842 people for a cap of 20,000 once the crew is levelled after the granite
        assert {g for g, r in rep_sub.gates.items() if r.violations} == {"G2", "G3"}
    assert rep_sub_cen.subterranean_audit is not None and rep_sub_pess.subterranean_audit is not None
    # Whistleblower fix: bedrock_corner="pessimistic" now maps to high subterranean volume (not central)!
    assert rep_sub_pess.subterranean_audit.tunnel_volume_m3 > rep_sub_cen.subterranean_audit.tunnel_volume_m3
    # Whistleblower fix: realistic Hoek-Brown/Kirsch crown FoS (no longer inflated 9.93!)
    assert 1.5 <= rep_sub_cen.subterranean_audit.crown_pillar_fos <= 4.0

    # 2. Wildcard #9: Wind-Sail & Treadwheel — v3.2 cold-read audit catches loose rolling_wood on 51.84 deg,
    # unshored step-levers & real hoist kinematics; bulk MA > 2.5x still blocked!
    wind = load_plan(repo_root() / "plans/wildcards/wildcard-wind-treadwheel-v1.yaml")
    rep_wind = evaluate_plan(khufu, prims, wind, cfg)
    assert rep_wind.overall_physics_verdict == "HARD_FAIL"
    assert rep_wind.gates["G5"].conditions
    bad_na = wind.novel_assumptions[0].model_copy(
        update={
            "quantitative_params": wind.novel_assumptions[0].quantitative_params.model_copy(
                update={"mechanical_advantage": 12.0}
            )
        }
    )
    bad_wind = wind.model_copy(update={"novel_assumptions": [bad_na, wind.novel_assumptions[1]]})
    assert evaluate_plan(khufu, prims, bad_wind, cfg_fast).gates["G4"].conditions

    # 3. Wildcard #10: Zero-Evidence Stealth Architect — v3.2 cold-read audit exposes all 4 physical artifacts:
    # Grand Gallery 21.3 m < 41.5 m geography (G2), wood-roller crushing/runaway (G4/G5), 633>270 top-deck
    # crowding (G5), and real FLANK_TRACK hoist kinematics (>45 yr, G6)!
    stealth = load_plan(repo_root() / "plans/wildcards/wildcard-stealth-zero-trace-v1.yaml")
    rep_st = evaluate_plan(
        khufu,
        prims,
        stealth,
        SimulatorConfig(
            supply_mode="coupled",
            run_micro_des=True,
            stochastic_runs=50,
            seed=42,
            include_subterranean_works=True,
        ),
    )
    assert rep_st.overall_physics_verdict == "HARD_FAIL"
    assert rep_st.gates["G2"].conditions
    assert rep_st.gates["G4"].conditions
    assert rep_st.gates["G5"].conditions
    assert rep_st.gates["G6"].status == GateStatus.HARD_FAIL
    assert rep_st.estimated_years_total > 40.0

    # 4. Wildcard #11: Baalbek 1st-c. CE Roman capstan on plain oak rollers now rightly crushes rollers
    # in v3.2 (22.9 MPa > 15.5 MPa, G4), proving Adam (1977) greased oak skids are required for 800 t,
    # while signed CE epoch (-30) stays supported & 1,650 t DAI block still FAILS!
    roman = load_plan(repo_root() / "plans/wildcards/wildcard-baalbek-roman-limit-v1.yaml")
    assert roman.disputed_assumptions.epoch_bce == -30
    rep_rom = evaluate_plan(baalbek, prims, roman, cfg)
    assert rep_rom.gates["G4"].conditions
    assert any("crushes hardwood" in v for v in rep_rom.gates["G4"].conditions)
    dai_1650 = baalbek.model_copy(
        update={
            "megaliths": [
                baalbek.megaliths[0].model_copy(
                    update={
                        "unit_mass_low_kg": 1550000.0,
                        "unit_mass_central_kg": 1650000.0,
                        "unit_mass_high_kg": 1750000.0,
                        "length_m": 19.6,
                        "width_m": 6.0,
                        "height_m": 5.5,
                    }
                )
            ]
        }
    )
    assert evaluate_plan(dai_1650, prims, roman, cfg_fast).gates["G5"].conditions


def test_v31_round5_peer_reviewed_subterranean_g8() -> None:
    """Lock in v3.1 Round 5 Peer Review closures across Egyptology, Physics, and HN lenses."""
    from pyramids.analysis.cross_site import build_site_archetype_plans
    from pyramids.core.schemas import SubterraneanPlan

    khufu = load_site("giza-khufu")
    djoser = load_site("saqqara-djoser")
    prims = load_primitives()
    w1a = load_worldviews()["W1a"]
    a3 = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")

    # 1. Khufu's actual standing 8.3 m Subterranean Chamber MUST NOT fail roof delamination at pessimistic T3!
    r_kh_pess = evaluate_plan(
        khufu,
        prims,
        a3,
        SimulatorConfig(
            supply_mode="coupled", primitive_corner="pessimistic", include_subterranean_works=True
        ),
    )
    assert r_kh_pess.subterranean_audit is not None
    assert r_kh_pess.subterranean_audit.roof_delamination_fos >= 1.05

    # 2. Djoser's 28 m shaft sits bone-dry above the Akhet flood water table (seepage < 5 m3/d, NOT 362 m3/d!)
    dj_a = dict(build_site_archetype_plans(djoser))["A_attested_ramp"]
    r_dj = evaluate_plan(
        djoser, prims, dj_a, SimulatorConfig(supply_mode="coupled", include_subterranean_works=True)
    )
    assert r_dj.subterranean_audit is not None
    assert r_dj.subterranean_audit.karst_seepage_m3_per_day < 5.0

    # 3. 45 m deep speculative Khufu cavern STILL floods honestly in the Nile karst aquifer!
    r_flood = evaluate_plan(
        khufu,
        prims,
        a3,
        SimulatorConfig(
            supply_mode="coupled", include_subterranean_works=True, subterranean_depth_override_m=45.0
        ),
    )
    assert r_flood.gates["G8"].conditions
    assert r_flood.subterranean_audit is not None
    assert r_flood.subterranean_audit.karst_seepage_m3_per_day > 100.0

    # 4. Strict W1a MUST block New Kingdom shaduf, bellows, limestone fire-setting & 32-shaft spam!
    for bad_sp in (
        SubterraneanPlan(dewatering_method="shaduf_staged_lift"),
        SubterraneanPlan(ventilation_strategy="forced_bellows_duct"),
        SubterraneanPlan(excavation_method="fire_setting_spalling"),
        SubterraneanPlan(ventilation_strategy="return_vent_shafts", extra_vent_shafts=32),
    ):
        bad_p = a3.model_copy(update={"subterranean_plan": bad_sp})
        rep_bad = evaluate_plan(
            khufu, prims, bad_p, SimulatorConfig(supply_mode="coupled", include_subterranean_works=True), w1a
        )
        assert rep_bad.overall_worldview_verdict == "WORLDVIEW_FAIL"

    # 5. 32 extra shafts in 140 m tunnel MUST fail G8 spacing even outside W1a; fire-setting fails G8 in limestone!
    p32 = a3.model_copy(
        update={
            "subterranean_plan": SubterraneanPlan(
                ventilation_strategy="return_vent_shafts", extra_vent_shafts=32
            )
        }
    )
    assert (
        evaluate_plan(
            khufu, prims, p32, SimulatorConfig(supply_mode="coupled", include_subterranean_works=True)
        )
        .gates["G8"]
        .conditions
    )

    # 6. Iron chisels (hardened_alloy_mechanical) do NOT synthesize oxygen at 10x blind depth!
    ht = load_plan(repo_root() / "plans/baselines/11-w3-ancient-high-tech-hybrid.yaml")
    r_ht10 = evaluate_plan(
        khufu,
        prims,
        ht,
        SimulatorConfig(
            supply_mode="coupled", include_subterranean_works=True, subterranean_volume_scale=10.0
        ),
    )
    assert r_ht10.subterranean_audit is not None
    assert r_ht10.subterranean_audit.o2_lamp_endurance_hours < 6.0

    # 7. Leveling spoil reuse reduces copper loss (zero double-count!) & does NOT double-count 2-shift dewatering!
    p_reuse = a3.model_copy(
        update={"subterranean_plan": SubterraneanPlan(reuse_leveling_spoil_fraction=0.40)}
    )
    r0 = evaluate_plan(
        khufu, prims, a3, SimulatorConfig(supply_mode="coupled", include_subterranean_works=True)
    )
    r1 = evaluate_plan(
        khufu, prims, p_reuse, SimulatorConfig(supply_mode="coupled", include_subterranean_works=True)
    )
    assert r0.engine2_report is not None and r1.engine2_report is not None
    assert r1.engine2_report.copper_abrasion_loss_tonnes < r0.engine2_report.copper_abrasion_loss_tonnes

    # 8. 2-shift dewatering workers equal 1-shift dewatering workers (no 2x shift double-count!)
    a3_2s = a3.model_copy(
        update={"disputed_assumptions": a3.disputed_assumptions.model_copy(update={"shifts_per_day": 2})}
    )
    r_f1 = evaluate_plan(
        khufu,
        prims,
        a3,
        SimulatorConfig(
            supply_mode="coupled", include_subterranean_works=True, subterranean_depth_override_m=45.0
        ),
    )
    r_f2 = evaluate_plan(
        khufu,
        prims,
        a3_2s,
        SimulatorConfig(
            supply_mode="coupled", include_subterranean_works=True, subterranean_depth_override_m=45.0
        ),
    )
    assert r_f1.subterranean_audit is not None and r_f2.subterranean_audit is not None
    assert r_f1.subterranean_audit.dewatering_workers == r_f2.subterranean_audit.dewatering_workers


def test_v32_cold_read_audit_physics_closures() -> None:
    """Lock in v3.2 cold-read audit closures: cracked-base toe bearing, loose roller slope ban,
    energy-consistent quarry haulers, donkey drovers, and N-1 steep-incline rope redundancy."""
    from pyramids.bounds.closed_form import compute_gravity_wall_equilibrium
    from pyramids.core.schemas import EdgeType

    khufu = load_site("giza-khufu")
    prims = load_primitives()

    # 1. Cracked-base toe bearing (e > B/6) increases toe pressure vs uncracked formula (mudbrick crushes at 25 m)
    gw25 = compute_gravity_wall_equilibrium(
        25.0, "tafla_mudbrick_cellular", 1900.0, 1800.0, 0.56, 0.65, 9.793
    )
    assert gw25.min_fos < 1.25

    # 2. Energy-consistent quarry haulers and camp support are billed
    a3 = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    rep_a3 = evaluate_plan(khufu, prims, a3, SimulatorConfig(supply_mode="coupled"))
    # v4.1 face sliding, v4.14 bare levers; v4.18 27.6 of 27 years
    assert {g for g, r in rep_a3.gates.items() if r.violations} == {"G2", "G3", "G7"}
    assert rep_a3.engine2_report is not None
    # 13.5k at v4.18. A regression check, not a target: the 15-25k estimated for the town must not steer the engine
    assert rep_a3.engine2_report.peak_total_headcount_required >= 13_000

    # 3. Single-line (N-1) snap redundancy blocks 1-rope steep Hatnub incline (>15% grade)
    steep_1r = a3.model_copy(
        update={
            "lifting_phases": [
                a3.lifting_phases[0].model_copy(
                    update={
                        "edge_type": EdgeType.HATNUB_RAMP,
                        "grade_tan_theta": 0.20,
                        "rope_count": 1,
                        "rope_diameter_m": 0.11,
                    }
                ),
                *a3.lifting_phases[1:],
            ]
        }
    )
    rep_s1r = evaluate_plan(khufu, prims, steep_1r, SimulatorConfig(supply_mode="coupled"))
    assert rep_s1r.gates["G4"].conditions
    assert any("N-1" in v for v in rep_s1r.gates["G4"].conditions)


def test_v33_lever_inching_and_whistleblower_closures() -> None:
    """Lock in v3.3: Khafre 400 t strict old_kingdom_attested lever-inching PASSES, Baalbek 800 t
    still fails G5, honest v3.3 low-trace Khufu PASSES G1-G8, and 4 whistleblower bugs stay closed."""
    khufu = load_site("giza-khufu")
    temple = load_site("giza-khafre-temple")
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=50, seed=42)

    # 1. Wildcard #12: Khafre 400 t pure old_kingdom_attested lever-inching PASSES all 7 gates!
    lev = load_plan(repo_root() / "plans/wildcards/wildcard-khafre-400t-lever-inching-v1.yaml")
    rep_lev = evaluate_plan(temple, prims, lev, cfg)
    assert rep_lev.possible, rep_lev.bottleneck_summary
    assert rep_lev.estimated_years_total < 3.0

    # 2. Whistleblower closure: contact_type='iron_wheels' blocked without hardened_alloy_mechanical!
    iron_na = lev.novel_assumptions[0].model_copy(
        update={
            "quantitative_params": lev.novel_assumptions[0].quantitative_params.model_copy(
                update={"contact_type": "iron_wheels", "effective_friction_mu_k": 0.055}
            )
        }
    )
    rep_iron = evaluate_plan(
        temple,
        prims,
        lev.model_copy(update={"novel_assumptions": [iron_na]}),
        SimulatorConfig(supply_mode="coupled"),
    )
    assert rep_iron.gates["G4"].status == GateStatus.HARD_FAIL

    # 3. Whistleblower closure: negative grade_tan_theta blocked on uphill quarry!
    neg_lev = lev.model_copy(
        update={"megalith_plan": lev.megalith_plan.model_copy(update={"grade_tan_theta": -0.05})}
    )
    assert (
        evaluate_plan(temple, prims, neg_lev, SimulatorConfig(supply_mode="coupled")).gates["G5"].status
        == GateStatus.HARD_FAIL
    )

    # 4. Whistleblower closure: under-floor flat_sledge mu_k=0.105 cannot erase pessimistic T3 scaling!
    low_mu_na = lev.novel_assumptions[0].model_copy(
        update={
            "quantitative_params": lev.novel_assumptions[0].quantitative_params.model_copy(
                update={"effective_friction_mu_k": 0.105}
            )
        }
    )
    rep_pess_cheat = evaluate_plan(
        temple,
        prims,
        lev.model_copy(
            update={
                "novel_assumptions": [low_mu_na],
                "megalith_plan": lev.megalith_plan.model_copy(update={"grade_tan_theta": 0.0}),
            }
        ),
        SimulatorConfig(supply_mode="coupled", primitive_corner="pessimistic", bedrock_corner="low"),
    )
    assert rep_pess_cheat.gates["G5"].conditions

    # 5. Wildcard #13: v3.3 low-trace plan; v4.1 finds its open edge channels overlap near the top
    st33 = load_plan(repo_root() / "plans/wildcards/wildcard-stealth-v33-honest-v1.yaml")
    rep_st33 = evaluate_plan(
        khufu,
        prims,
        st33,
        SimulatorConfig(
            supply_mode="coupled",
            run_micro_des=True,
            stochastic_runs=50,
            seed=42,
            include_subterranean_works=True,
        ),
    )
    assert {g for g, r in rep_st33.gates.items() if r.violations} == {"G2"}
    assert rep_st33.engine2_report is not None
    # v4.2: walled fill became a smaller, solid stone ramp
    assert rep_st33.engine2_report.ramp_masonry_volume_m3 < 80_000.0


def test_v40_commit_b_verdict_split_and_pass_rates() -> None:
    """Lock in v4.0 commit B: split HARD_FAIL into BUDGET_EXCEEDED vs PHYSICALLY_BLOCKED and
    compute joint +/-25% engine-constant robustness pass-rates on passing plans."""
    from pyramids.analysis.sensitivity import compute_engine_constant_pass_rate

    khufu = load_site("giza-khufu")
    prims = load_primitives()
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    # 1. Plans with zero categorical physical blockers (only duration/fuel/timber over cap) -> BUDGET_EXCEEDED
    for fname in (
        "plans/baselines/04b-houdin-steelman-2shift.yaml",
        "plans/baselines/05b-scheuring-steelman-4track.yaml",
    ):
        # Levers finish the tip: v4.11 blocks machinery wider than the last courses
        rep = evaluate_plan(khufu, prims, with_lever_top(load_plan(repo_root() / fname), 190), cfg)
        assert rep.overall_physics_verdict == "HARD_FAIL"
        assert rep.detailed_verdict == "BUDGET_EXCEEDED", f"{fname}: got {rep.detailed_verdict}"

    # 2. Plans violating physical/geometry/mechanics rules -> PHYSICALLY_BLOCKED
    for fname in (
        "plans/baselines/01-straight-ramp-full.yaml",
        "plans/baselines/08-water-lock-elevator.yaml",
    ):
        rep = evaluate_plan(khufu, prims, load_plan(repo_root() / fname), cfg)
        assert rep.overall_physics_verdict == "HARD_FAIL"
        assert rep.detailed_verdict == "PHYSICALLY_BLOCKED", f"{fname}: got {rep.detailed_verdict}"

    # 3. Passing plans get detailed_verdict == PASS and measurable robustness pass rate
    a3 = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    rep_a3 = evaluate_plan(khufu, prims, a3, cfg)
    assert rep_a3.detailed_verdict == "PHYSICALLY_BLOCKED"
    a3 = with_time_limit(with_step_staging(with_face_seating(a3)), 30.0)
    assert evaluate_plan(khufu, prims, a3, cfg).detailed_verdict == "CONDITIONAL"
    rob = compute_engine_constant_pass_rate(khufu, prims, a3, supply_mode="coupled", n_draws=50)
    assert 0.10 <= rob <= 0.95


def _edge_ramp_run(deg: float) -> FeasibilityReport:
    import math

    khufu = load_site("giza-khufu")
    prims = load_primitives()
    p06b = load_plan(repo_root() / "plans/baselines/06b-rosell-roig-steelman.yaml")
    cfg = SimulatorConfig(supply_mode="infinite_base", run_micro_des=False, stochastic_runs=0)

    g_tan = math.tan(math.radians(deg))
    p = p06b.model_copy(
        update={"lifting_phases": [p06b.lifting_phases[0].model_copy(update={"grade_tan_theta": g_tan})]}
    )
    return evaluate_plan(khufu, prims, p, cfg)


def test_v40_commit_c_physics_derived_ramp_headways() -> None:
    """Steeper edge ramps are shorter: filled in sooner (v4.2), and more room to set blocks (v4.25)."""
    r4, r7, r10 = (_edge_ramp_run(d) for d in (4.0, 7.0, 10.0))
    assert r4.estimated_years_bulk_stacking > r7.estimated_years_bulk_stacking
    assert r10.estimated_years_bulk_stacking > r7.estimated_years_bulk_stacking  # slower hauling wins here
    refill = [float(r.gates["G6"].details["channel_refill_years"]) for r in (r4, r7, r10)]
    assert refill[0] > refill[1] > refill[2]


@pytest.mark.xfail(
    strict=True,
    reason="Pre-registered S1 (>= 1.15x) not met: 1.14x in v4.1, 1.03x in v4.2. Threshold kept as registered.",
)
def test_preregistered_s1_total_time_ratio() -> None:
    """S1: total duration at 10 deg must be at least 1.15 times that at 4 deg."""
    y4, y10 = (_edge_ramp_run(d).estimated_years_total for d in (4.0, 10.0))
    assert y10 >= 1.15 * y4, (
        f"Expected S1 grade sensitivity >= 1.15x, got {y10:.2f} / {y4:.2f} = {y10 / y4:.3f}x"
    )
