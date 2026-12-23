"""Unit, invariant, closed-form, and Engine 1 gate tests (Phase 0 + Phase 1)."""

from __future__ import annotations

import pytest

from pyramids.bounds.closed_form import (
    compute_gravity_floor,
    compute_haul_force_bound,
    compute_hydrostatic_bound,
    compute_straight_ramp_volume,
    min_corner_turn_pad_m,
)
from pyramids.core.invariants import (
    InvariantError,
    check_course_coverage,
    check_mass_conservation,
    check_non_negative,
    check_volume_identity,
)
from pyramids.core.loaders import (
    load_plan,
    load_primitives,
    load_site,
    load_worldviews,
    repo_root,
)
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    GateStatus,
    LiftingPhase,
    MegalithPlan,
    SimulatorConfig,
)
from pyramids.engine1.simulator import evaluate_plan


def test_e1_site_courses_match_verified_petrie_goyon_anchors() -> None:
    site = load_site("giza-khufu")
    assert len(site.courses) == 210
    # Course 1 = 1.49 m (Petrie 1883 / Goyon 1978)
    assert abs(site.courses[0].z_top_m - 1.49) < 0.01
    # Course 19 = 16.97 -> 17.93 m (Petrie 1883 entrance threshold)
    assert abs(site.courses[18].z_bottom_m - 16.97) < 0.02
    assert abs(site.courses[18].z_top_m - 17.93) < 0.02
    # Course 35 = 1.265 m reset ending ~30.15 m
    assert abs(site.courses[34].height_m - 1.265) < 0.01
    assert abs(site.courses[34].z_top_m - 30.15) < 0.02
    # Course 50 top = 43.00 m (King's Chamber floor)
    assert abs(site.courses[49].z_top_m - 43.00) < 0.02
    # Course 201 top = 138.745 m (Goyon 1978 BIFAO 78)
    assert abs(site.courses[200].z_top_m - 138.745) < 0.02
    # Integrated course volumes match gross volume within 0.5%
    integrated = sum(c.gross_volume_m3 for c in site.courses)
    assert abs(integrated - site.gross_volume_m3) / site.gross_volume_m3 < 0.005


def test_invariants_catch_seeded_violations() -> None:
    with pytest.raises(InvariantError):
        check_volume_identity(1000.0, 100.0, 800.0, 99.0)
    with pytest.raises(InvariantError):
        check_mass_conservation(1000.0, 900.0, 50.0, 0.0, 49.0)
    with pytest.raises(InvariantError):
        check_non_negative(clearance_m=-0.01)

    site = load_site("giza-khufu")
    gap_plan = ConstructionPlan(
        plan_id="gap-test",
        lifting_phases=[
            LiftingPhase(name="p1", course_start=1, course_end=100, edge_type=EdgeType.STRAIGHT_RAMP),
            LiftingPhase(name="p2", course_start=102, course_end=210, edge_type=EdgeType.SPIRAL_RAMP),
        ],
    )
    with pytest.raises(InvariantError, match="uncovered"):
        check_course_coverage(site, gap_plan)


def test_closed_form_physics_sensitivities() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()

    grav = compute_gravity_floor(site, prims)
    # Lifted masonry mass sits in realistic ~4.4-5.2 Mt band (after bedrock knoll & voids)
    assert 4.2 <= grav.lifted_masonry_mass_mt <= 5.4
    assert grav.e_quarry_to_base_tj > 0.3
    assert grav.e_harbor_to_plateau_tj > 0.05
    assert grav.e_total_stone_gravity_tj > grav.e_monument_above_base_tj

    # Straight full-height ramp at 8% overflows Giza south plateau and exceeds pyramid volume
    rv_full = compute_straight_ramp_volume(site, prims, 146.59, 0.08, 12.0, "south")
    assert not rv_full.fits_face_run_limit
    assert rv_full.ratio_unretained_to_pyramid > 1.0

    # North face strictly rejects even a modest 10 m straight ramp at 8% (70 m cliff limit!)
    rv_north = compute_straight_ramp_volume(site, prims, 10.0, 0.08, 10.0, "north")
    assert not rv_north.fits_face_run_limit

    # Hauling force increases with friction and mass
    hf_wet = compute_haul_force_bound(2500.0, 0.085, prims.sledge_mu_k_wet_sand.central, prims)
    hf_dry = compute_haul_force_bound(2500.0, 0.085, prims.sledge_mu_k_dry_sand.central, prims)
    assert hf_dry.steady_pull_n > hf_wet.steady_pull_n * 1.4

    # 8 m granite beam needs > 8.5 m turning pad
    assert min_corner_turn_pad_m(7.5, 1.3) > 8.5

    # 50 m water head exerts ~0.49 MPa outward pressure and breaches 4 m unreinforced limestone wall
    hb = compute_hydrostatic_bound(50.0, 4.0, site, prims)
    assert 0.45 < hb.pressure_mpa < 0.52
    assert hb.unreinforced_masonry_sliding_fos < 0.5


def test_engine1_catches_physical_failures_and_passes_viable_hybrids() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    bdir = repo_root() / "plans" / "baselines"

    # Full straight ramp must HARD_FAIL G1 (spoil) & G2 (plateau overflow)
    rep_straight = evaluate_plan(site, prims, load_plan(bdir / "01-straight-ramp-full.yaml"))
    assert rep_straight.overall_physics_verdict == "HARD_FAIL"
    assert rep_straight.gates["G1"].conditions
    assert rep_straight.gates["G2"].status == GateStatus.HARD_FAIL

    # Water lock elevator must HARD_FAIL G4 (hydrostatic burst + karst seepage + granite buoyancy)
    rep_water = evaluate_plan(site, prims, load_plan(bdir / "08-water-lock-elevator.yaml"))
    assert rep_water.overall_physics_verdict == "HARD_FAIL"
    assert rep_water.gates["G4"].status == GateStatus.HARD_FAIL

    # Pure levers: far over time since a step takes 45 min (v4.6), and G4 lists the 60 t beams
    rep_levers = evaluate_plan(site, prims, load_plan(bdir / "07-herodotus-levers-only.yaml"))
    assert rep_levers.detailed_verdict == "PHYSICALLY_BLOCKED"  # v4.7: crew cannot stand in its corridor
    assert rep_levers.gates["G4"].conditions

    # v4.1: the wrap-around ramp slides on the face, and two-way 7.2 m edge channels overlap near the top
    rep_hybrid = evaluate_plan(site, prims, load_plan(bdir / "02-hybrid-external-ramp.yaml"))
    assert [g for g, r in rep_hybrid.gates.items() if r.violations] == [
        "G2",
        "G3",
        "G6",
    ]  # G2: bare levers, v4.14

    rep_ier = evaluate_plan(site, prims, load_plan(bdir / "06b-rosell-roig-steelman.yaml"))
    assert [g for g, r in rep_ier.gates.items() if r.violations] == ["G2"]
    assert rep_ier.concordance.category.value == "NOVEL_COMPATIBLE"

    # Byte-identical determinism check
    rep_ier_2 = evaluate_plan(site, prims, load_plan(bdir / "06b-rosell-roig-steelman.yaml"))
    assert rep_ier.model_dump_json() == rep_ier_2.model_dump_json()


def test_worldviews_and_granite_corner_collision_check() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    wvs = load_worldviews()
    assert {"W1a", "W1b", "W2", "W3", "W4", "W5", "W6"}.issubset(wvs.keys())

    # Tight 4 m corner turn pad for 7.5 m granite beam must HARD_FAIL G2
    bad_turn = ConstructionPlan(
        plan_id="bad-granite-turn",
        lifting_phases=[
            LiftingPhase(
                name="spiral_all",
                course_start=1,
                course_end=210,
                edge_type=EdgeType.SPIRAL_RAMP,
                active_faces=["south", "west", "north", "east"],
                corner_turn_pad_m=4.5,
                retaining_wall_type="dressed_stone_retained",
            )
        ],
        megalith_plan=MegalithPlan(
            delivery_mechanism=EdgeType.SPIRAL_RAMP,
            final_lift_mechanism=EdgeType.SPIRAL_RAMP,
            has_90deg_turns=True,
            turn_pad_width_m=4.5,
        ),
    )
    rep = evaluate_plan(site, prims, bad_turn, SimulatorConfig())
    assert rep.gates["G2"].status == GateStatus.HARD_FAIL
