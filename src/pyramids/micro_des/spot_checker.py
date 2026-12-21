"""2D SimPy Discrete-Event Spot-Checker on sampled bottleneck courses (Phase 2).

Compiles 3-5 critical courses into a 2-day discrete-event simulation tracking
individual sledges, bidirectional lane contention, serial corner turning pads,
summit placement deck queues, and seeded rope/sledge breakdowns.
"""

from __future__ import annotations

from collections.abc import Generator
from typing import Any

import numpy as np
import simpy

from pyramids.core.schemas import (
    ConstructionPlan,
    CourseDesDetail,
    EdgeType,
    LiftingPhase,
    MicroDesAudit,
    PrimitiveSet,
    SiteDossier,
)
from pyramids.micro_des.geometry import check_corner_swept_path


def _phase_for_course(plan: ConstructionPlan, course_num: int) -> LiftingPhase:
    for p in plan.lifting_phases:
        if p.course_start <= course_num <= p.course_end:
            return p
    raise KeyError(f"No lifting phase covers course {course_num}")


def _simulate_single_course_des(
    site: SiteDossier,
    plan: ConstructionPlan,
    course_num: int,
    seed: int,
) -> CourseDesDetail:
    c = site.courses[course_num - 1]
    phase = _phase_for_course(plan, course_num)
    rng = np.random.default_rng(seed + course_num * 97)

    # 1. Cached 2D shapely swept-path corner clearance check
    has_corners = phase.edge_type in (
        EdgeType.SPIRAL_RAMP,
        EdgeType.ZIGZAG_RAMP,
        EdgeType.INTERNAL_RAMP,
        EdgeType.INTEGRATED_EDGE_RAMP,
    )
    if has_corners:
        turn_deg = 180 if phase.edge_type == EdgeType.ZIGZAG_RAMP else 90
        sp = check_corner_swept_path(
            block_length_m=2.2,
            block_width_m=1.3,
            corridor_width_m=phase.lane_width_m,
            turn_pad_m=phase.corner_turn_pad_m,
            turn_deg=turn_deg,
        )
        corner_clearance = sp.min_clearance_m
        deadlocked = sp.collides
    else:
        corner_clearance = phase.lane_width_m
        deadlocked = False

    # 2. SimPy 2-day (2 x net shift) discrete-event traffic & congestion simulation
    shift_s = plan.disputed_assumptions.effective_shift_hours * 3600.0 * 0.85
    sim_horizon_s = 2.0 * shift_s

    n_faces = len(phase.active_faces)
    raw_lanes = max(1, phase.lanes_up * n_faces * phase.parallel_tracks_per_face)

    # For lever_tier, enforce realistic multi-tier simultaneous crew staffing!
    if phase.edge_type == EdgeType.LEVER_TIER:
        avail_stack_workers = int(plan.disputed_assumptions.peak_workforce * 0.55)
        workers_per_tier_lane = 14
        max_staffed_lanes = max(1, avail_stack_workers // max(1, course_num * workers_per_tier_lane))
        perim_lanes = max(1, int((4.0 * c.side_length_m) / 16.0))
        lanes_cap = max(1, min(perim_lanes, max_staffed_lanes))
    else:
        lanes_cap = raw_lanes

    # Base transit headway & corner pivot dwell
    if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
        base_service_s = plan.get_novel_assumption(
            phase.novel_assumption_ref
        ).quantitative_params.cycle_time_s
    elif phase.edge_type in (EdgeType.STRAIGHT_RAMP, EdgeType.HATNUB_RAMP):
        base_service_s = 180.0
    elif phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP):
        base_service_s = 220.0
    elif phase.edge_type == EdgeType.INTERNAL_RAMP:
        base_service_s = 320.0
    elif phase.edge_type == EdgeType.ZIGZAG_RAMP:
        base_service_s = 260.0
    elif phase.edge_type == EdgeType.COUNTERWEIGHT:
        base_service_s = 420.0
    elif phase.edge_type == EdgeType.WATER_LOCK:
        base_service_s = 900.0
    elif phase.edge_type == EdgeType.LEVER_TIER:
        base_service_s = 1800.0
    else:
        base_service_s = 250.0

    # Single-lane bidirectional convoy penalty (uphill + empty return share one lane)
    if phase.lanes_down == 0 and phase.edge_type not in (EdgeType.WATER_LOCK, EdgeType.LEVER_TIER):
        base_service_s *= 2.25

    corner_dwell_s = (
        160.0
        if phase.edge_type == EdgeType.ZIGZAG_RAMP
        else 140.0
        if phase.edge_type == EdgeType.INTERNAL_RAMP
        else 95.0
        if phase.edge_type in (EdgeType.SPIRAL_RAMP, EdgeType.INTEGRATED_EDGE_RAMP)
        else 0.0
    )

    deck_crews_cap = max(1, int(c.area_m2 / 45.0))
    setting_dwell_s = 1200.0  # 20 min placement & mortar bedding dwell

    if deadlocked:
        return CourseDesDetail(
            course=course_num,
            elevation_m=round(0.5 * (c.z_bottom_m + c.z_top_m), 2),
            edge_type=phase.edge_type.value,
            blocks_placed_2d=0,
            queue_utilization=1.0,
            mean_wait_to_service_ratio=99.0,
            corner_clearance_m=corner_clearance,
            deadlocked=True,
        )

    env = simpy.Environment()
    lane_res = simpy.Resource(env, capacity=lanes_cap)
    # Serial corner/switchback pad capacity per independent active face/channel
    corner_cap = max(
        1,
        n_faces if phase.edge_type in (EdgeType.INTEGRATED_EDGE_RAMP, EdgeType.ZIGZAG_RAMP) else 1,
    )
    corner_res = simpy.Resource(env, capacity=corner_cap)
    deck_res = simpy.Resource(env, capacity=deck_crews_cap)

    placed = 0
    total_wait = 0.0
    total_service = 0.0
    busy_lane_time = 0.0

    # Scheduled platoon arrival rate (~86% of nominal bottleneck; Erlang-4 rather than chaotic Poisson)
    nom_lane_rate = lanes_cap / base_service_s
    nom_deck_rate = deck_crews_cap / setting_dwell_s
    target_rate = min(nom_lane_rate, nom_deck_rate) * 0.86
    mean_interarrival = max(5.0, 1.0 / max(target_rate, 1e-6))

    # Breakdown probability per block derived from availability A = MTBF/(MTBF+MTTR)
    mttr_s = 1500.0  # 25 min to clear snapped rope / re-seat sledge
    fail_prob = max(0.0, min(0.25, (1.0 - phase.availability) * (base_service_s / mttr_s) * 2.0))

    def move_block() -> Generator[simpy.Event, Any, None]:
        nonlocal placed, total_wait, total_service, busy_lane_time
        t_arrive = env.now
        with lane_res.request() as req_lane:
            yield req_lane
            t_lane_start = env.now
            wait_l = t_lane_start - t_arrive
            svc_l = float(base_service_s * rng.uniform(0.88, 1.15))
            if rng.random() < fail_prob:
                svc_l += float(mttr_s * rng.uniform(0.6, 1.5))
            yield env.timeout(svc_l)
            busy_lane_time += svc_l

        wait_c = 0.0
        svc_c = 0.0
        if has_corners and corner_dwell_s > 0.0:
            t_c0 = env.now
            with corner_res.request() as req_c:
                yield req_c
                wait_c = env.now - t_c0
                svc_c = float(corner_dwell_s * rng.uniform(0.85, 1.25))
                yield env.timeout(svc_c)

        t_d0 = env.now
        with deck_res.request() as req_d:
            yield req_d
            wait_d = env.now - t_d0
            svc_d = float(setting_dwell_s * rng.uniform(0.85, 1.20))
            yield env.timeout(svc_d)

        placed += 1
        total_wait += wait_l + wait_c + wait_d
        total_service += svc_l + svc_c + svc_d

    def block_generator() -> Generator[simpy.Event, Any, None]:
        while env.now < sim_horizon_s:
            env.process(move_block())
            # Erlang-4 scheduled platoon cadence (CV = 0.5 vs. chaotic Poisson CV = 1.0)
            dt = float(rng.gamma(4.0, mean_interarrival / 4.0))
            yield env.timeout(max(2.0, dt))

    env.process(block_generator())
    env.run(until=sim_horizon_s)

    util = min(1.0, busy_lane_time / max(lanes_cap * sim_horizon_s, 1.0))
    wait_ratio = total_wait / max(total_service, 1.0)
    # Detect severe queue runaway/starvation (zero placed or extreme wait blowup)
    if placed == 0 or wait_ratio > 8.0:
        deadlocked = True

    return CourseDesDetail(
        course=course_num,
        elevation_m=round(0.5 * (c.z_bottom_m + c.z_top_m), 2),
        edge_type=phase.edge_type.value,
        blocks_placed_2d=placed,
        queue_utilization=round(util, 3),
        mean_wait_to_service_ratio=round(wait_ratio, 3),
        corner_clearance_m=round(corner_clearance, 3),
        deadlocked=deadlocked,
    )


def run_micro_des_audit(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    courses: list[int] | None = None,
    seed: int = 42,
) -> MicroDesAudit:
    """Run the 2D SimPy + shapely spot-checker across critical courses."""
    del primitives  # reserved for phase-3 material wear coupling
    n_courses = len(site.courses)
    sample = courses or [1, 50, 75, 130, 195]
    valid_courses = sorted({max(1, min(n_courses, c)) for c in sample})

    details = [_simulate_single_course_des(site, plan, c, seed) for c in valid_courses]

    # Also run cached 2D shapely check on the 60-70 t granite beam if megalith_plan has 90-deg turns
    mp = plan.megalith_plan
    heaviest = max(site.megaliths, key=lambda m: m.unit_mass_central_kg)
    deadlocks = sum(1 for d in details if d.deadlocked)
    min_clearance = min(d.corner_clearance_m for d in details)

    if mp.has_90deg_turns:
        sp_meg = check_corner_swept_path(
            block_length_m=heaviest.length_m,
            block_width_m=heaviest.width_m,
            corridor_width_m=mp.corridor_width_m,
            turn_pad_m=mp.turn_pad_width_m,
            turn_deg=90,
            crew_margin_m=0.40,
        )
        min_clearance = min(min_clearance, sp_meg.min_clearance_m)
        if sp_meg.collides:
            deadlocks += 1

    worst = max(
        details, key=lambda d: (1 if d.deadlocked else 0, d.mean_wait_to_service_ratio, d.queue_utilization)
    )
    mean_wait = sum(d.mean_wait_to_service_ratio for d in details) / max(len(details), 1)
    # Calibrated congestion penalty: clean multi-lane ramps stay ~1.03-1.15x;
    # congested single-lane / serial-corner plans climb toward 1.35-1.60x
    congestion_penalty = round(1.0 + min(0.60, max(0.0, mean_wait - 0.10) * 0.25), 3)

    return MicroDesAudit(
        courses_checked=valid_courses,
        deadlocks_detected=deadlocks,
        max_queue_utilization=round(max(d.queue_utilization for d in details), 3),
        worst_course=worst.course,
        mean_wait_to_service_ratio=round(mean_wait, 3),
        congestion_penalty_applied=congestion_penalty,
        min_corner_clearance_m=round(min_clearance, 3),
        course_details=details,
    )
