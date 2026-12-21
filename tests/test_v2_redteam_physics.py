"""Dedicated regression tests for Simulator v2 red-team physics & loophole closures."""

from __future__ import annotations

from pyramids.bounds.closed_form import compute_gravity_wall_equilibrium
from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    DisputedAssumptions,
    DraftAnimalConfig,
    EdgeType,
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

    # 3. Packing 60 x 95 mm sheaves into a 5.2 m Grand Gallery MUST fail G4 corridor clearance
    houdin = load_plan(repo_root() / "plans" / "baselines" / "04b-houdin-steelman-2shift.yaml")
    packed = houdin.model_copy(
        update={
            "megalith_plan": houdin.megalith_plan.model_copy(
                update={"rope_count": 60, "rope_diameter_m": 0.095}
            )
        }
    )
    rep_pack = evaluate_plan(khufu, prims, packed)
    assert rep_pack.gates["G4"].status == GateStatus.HARD_FAIL
    assert any("sheaves need" in v for v in rep_pack.gates["G4"].violations)

    # 4. v2.2: Bronze-Age compound capstan MA > 2.5 MUST fail G4 (anachronistic multi-fall polyspaston)
    #    and megalith straight-ramp extension MUST charge Rankine retaining-wall masonry!
    strict = load_plan(repo_root() / "plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml")
    rep_strict = evaluate_plan(khufu, prims, strict, SimulatorConfig(supply_mode="coupled"))
    assert rep_strict.engine2_report is not None
    assert rep_strict.engine2_report.ramp_masonry_volume_m3 > 350_000.0  # Full 65 m Rankine walls charged!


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
                lanes_up=3,
                lanes_down=2,
                retaining_wall_type="dressed_stone_retained",
            ),
            LiftingPhase(
                name="upper_spiral",
                course_start=56,
                course_end=210,
                edge_type=EdgeType.SPIRAL_RAMP,
                active_faces=["south", "west", "north", "east"],
                lanes_up=1,
                lanes_down=1,
                corner_turn_pad_m=4.2,
                retaining_wall_type="dressed_stone_retained",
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
    assert rep.overall_physics_verdict == "PASS"
