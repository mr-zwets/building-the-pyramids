"""Phase 2 tests: 2D shapely swept-path geometry, SimPy Micro-DES & Monte Carlo shocks."""

from __future__ import annotations

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    EdgeType,
    LiftingPhase,
    MegalithPlan,
    SimulatorConfig,
)
from pyramids.engine1.simulator import evaluate_plan
from pyramids.micro_des.geometry import check_corner_swept_path


def test_shapely_swept_path_catches_collisions_and_uses_cache() -> None:
    check_corner_swept_path.cache_clear()

    # Standard 2.2 x 1.3 m sledge clears 4.2 m turning pad, collides in 2.4 m pad
    ok_sledge = check_corner_swept_path(2.2, 1.3, 3.0, 4.2, turn_deg=90)
    assert not ok_sledge.collides
    assert ok_sledge.min_clearance_m > 0.2

    bad_sledge = check_corner_swept_path(2.2, 1.3, 2.0, 2.4, turn_deg=90)
    assert bad_sledge.collides
    assert bad_sledge.min_clearance_m < 0.0

    # 7.5 x 1.25 m Aswan granite beam collides in 6.0 m pad, clears 10.5 m pad
    bad_granite = check_corner_swept_path(7.5, 1.25, 5.0, 6.0, turn_deg=90, crew_margin_m=0.4)
    assert bad_granite.collides
    assert bad_granite.min_clearance_m < 0.0

    ok_granite = check_corner_swept_path(7.5, 1.25, 5.0, 10.5, turn_deg=90, crew_margin_m=0.4)
    assert not ok_granite.collides
    assert ok_granite.min_clearance_m > 0.5

    # Repeat call hits LRU cache
    _ = check_corner_swept_path(7.5, 1.25, 5.0, 10.5, turn_deg=90, crew_margin_m=0.4)
    assert check_corner_swept_path.cache_info().hits >= 1


def test_micro_des_catches_corner_deadlock_and_is_deterministic() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    bdir = repo_root() / "plans" / "baselines"

    # Tight corner pad (2.4 m) must trigger Micro-DES deadlock and HARD_FAIL verdict
    tight_plan = ConstructionPlan(
        plan_id="tight-corner-deadlock",
        lifting_phases=[
            LiftingPhase(
                name="tight_spiral",
                course_start=1,
                course_end=210,
                edge_type=EdgeType.SPIRAL_RAMP,
                active_faces=["south", "west", "north", "east"],
                lane_width_m=2.0,
                corner_turn_pad_m=2.4,
                retaining_wall_type="dressed_stone_retained",
            )
        ],
        megalith_plan=MegalithPlan(has_90deg_turns=False),
    )
    cfg = SimulatorConfig(run_micro_des=True, stochastic_runs=100, seed=42)
    rep_bad = evaluate_plan(site, prims, tight_plan, cfg)
    assert rep_bad.micro_des_audit is not None
    assert rep_bad.micro_des_audit.deadlocks_detected > 0
    assert rep_bad.overall_physics_verdict == "HARD_FAIL"

    # Viable hybrid plan passes Micro-DES with zero deadlocks and byte-identical determinism
    plan_ok = load_plan(bdir / "10-wildcard-novel-cradle.yaml")
    rep1 = evaluate_plan(site, prims, plan_ok, cfg)
    rep2 = evaluate_plan(site, prims, plan_ok, cfg)
    assert rep1.model_dump_json() == rep2.model_dump_json()
    assert rep1.micro_des_audit is not None
    assert rep1.micro_des_audit.deadlocks_detected == 0
    assert rep1.micro_des_audit.congestion_penalty_applied >= 1.0
    assert rep1.stochastic_summary is not None
    assert (
        rep1.stochastic_summary.p50_years
        <= rep1.stochastic_summary.p90_years
        <= rep1.stochastic_summary.p99_years
    )


def test_lever_tier_multi_tier_crew_cap_prevents_unrealistic_speed() -> None:
    site = load_site("giza-khufu")
    prims = load_primitives()
    bdir = repo_root() / "plans" / "baselines"
    rep_lev = evaluate_plan(
        site,
        prims,
        load_plan(bdir / "07-herodotus-levers-only.yaml"),
        SimulatorConfig(run_micro_des=True, stochastic_runs=50),
    )
    # With honest simultaneous multi-tier crew staffing, pure levers are far slower than naive 4.1 yr
    assert rep_lev.estimated_years_bulk_stacking > 5.0
    assert rep_lev.detailed_verdict == "PHYSICALLY_BLOCKED"
