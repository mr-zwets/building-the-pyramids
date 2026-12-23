"""2D SimPy Discrete-Event Spot-Checker on sampled bottleneck courses (Simulator v2).

Upgrades from red-team audit:
- Fixes supercritical arrival bug (scales nom_lane_rate by eff_avail and uses true
  (1-A)/A renewal breakdown probability instead of uncalibrated 2*(1-A))
- Applies shifts_per_day, labor_regime, kinematic NOVEL_EDGE floor & 0.78 availability cap
- Cross-site relative quantile course sampling + guards empty site.megaliths
- Multi-switchback zigzag corner dwell proportional to course height band.
"""

from __future__ import annotations

import math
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
from pyramids.engine1.gate_common import lever_faces, lever_run_start, lever_stations
from pyramids.engine2.ramp_kinematics import (
    KINEMATIC_RAMPS,
    _effective_mu_k,
    _ramp_channels,
    _ramp_headway_parts_s,
    face_track_headway_s,
)
from pyramids.engine2.supply import labor_regime_factors
from pyramids.micro_des.geometry import check_corner_swept_path

TURNING = (
    EdgeType.SPIRAL_RAMP,
    EdgeType.ZIGZAG_RAMP,
    EdgeType.INTERNAL_RAMP,
    EdgeType.INTEGRATED_EDGE_RAMP,
)


def _phase_for_course(plan: ConstructionPlan, course_num: int) -> LiftingPhase:
    for p in plan.lifting_phases:
        if p.course_start <= course_num <= p.course_end:
            return p
    raise KeyError(f"No lifting phase covers course {course_num}")


def _simulate_single_course_des(
    site: SiteDossier,
    primitives: PrimitiveSet,
    plan: ConstructionPlan,
    course_num: int,
    seed: int,
) -> CourseDesDetail:
    ec = primitives.engine
    c = site.courses[course_num - 1]
    phase = _phase_for_course(plan, course_num)
    rng = np.random.default_rng(seed + course_num * 97)
    labor_prof = labor_regime_factors(plan.disputed_assumptions.labor_regime)
    has_hardened_tech = "hardened_alloy_mechanical" in plan.disputed_assumptions.allowed_tech_tiers

    # 1. Cached 2D shapely swept-path corner clearance check (using site block dimensions!)
    has_corners = phase.edge_type in TURNING
    if has_corners:
        turn_deg = 180 if phase.edge_type == EdgeType.ZIGZAG_RAMP else 90
        sp = check_corner_swept_path(
            block_length_m=max(c.typical_block_length_m, ec.sledge_length_m.central),
            crew_margin_m=0.0,  # room for the crew is a condition in G2 (v4.22)
            block_width_m=c.turning_width_m,
            corridor_width_m=phase.lane_width_m,
            turn_pad_m=phase.corner_turn_pad_m,
            turn_deg=turn_deg,
        )
        corner_clearance = sp.min_clearance_m
        deadlocked = sp.collides
    else:
        corner_clearance = phase.lane_width_m
        deadlocked = False

    # 2. SimPy 2-day discrete-event simulation (consistent shifts_per_day & heat derating!)
    shifts = plan.disputed_assumptions.shifts_per_day
    heat_f = (
        ec.shift_productive_frac_1shift.central if shifts == 1 else ec.shift_productive_frac_2shift.central
    )
    shift_mult = 1.0 if shifts == 1 else ec.two_shift_daily_multiplier.central
    daily_s = plan.disputed_assumptions.effective_shift_hours * 3600.0 * heat_f * shift_mult
    sim_horizon_s = 2.0 * daily_s

    raw_lanes = max(1, phase.lanes_up * _ramp_channels(phase))

    if phase.edge_type == EdgeType.LEVER_TIER:
        avail_stack_workers = (
            int(plan.disputed_assumptions.peak_workforce * ec.stack_workforce_frac.central) // shifts
        )
        lanes_cap, _, lever_pace = lever_stations(
            phase,
            course_num,
            c.side_length_m,
            avail_stack_workers,
            lever_run_start(plan, phase),
            lever_faces(plan, phase),
        )
    else:
        lanes_cap = raw_lanes
        lever_pace = 1.0

    z_mid = 0.5 * (c.z_bottom_m + c.z_top_m)
    theta = math.atan(
        math.tan(math.radians(min(site.slope_deg, 80.0)))
        if phase.edge_type in (EdgeType.FLANK_TRACK, EdgeType.ROLLING_CRADLE)
        else phase.grade_tan_theta
    )
    path_len = max(z_mid / max(math.sin(theta), 0.05), 10.0)

    # Unified headway constants matching Engine 1 G6 (v2.3 vertical hoist cap + living-climber dwell)
    corner_dwell_s = 0.0
    if phase.edge_type == EdgeType.NOVEL_EDGE and phase.novel_assumption_ref:
        na_p = plan.get_novel_assumption(phase.novel_assumption_ref).quantitative_params
        if has_hardened_tech:
            v_max = 1.5
        else:
            v_max = min(0.45, 0.18 / max(math.sin(theta), 0.15)) * labor_prof.power_multiplier
        t_board = 90.0
        if not has_hardened_tech and na_p.ballast_mode == "living_climbers":
            mu_est = max(na_p.effective_friction_mu_k, 0.14)
            n_r = math.ceil(
                (c.typical_block_mass_kg * (math.sin(theta) + mu_est * math.cos(theta)))
                / (70.0 * max(math.sin(theta) - mu_est * math.cos(theta), 0.05))
            )
            t_board = 60.0 + 2.0 * n_r
        base_service_s = max(na_p.cycle_time_s, t_board + (2.0 * path_len) / max(v_max, 0.08))
    elif phase.edge_type in KINEMATIC_RAMPS:
        mu_k = _effective_mu_k(
            phase.lubricant, phase.edge_type, plan, phase.novel_assumption_ref, primitives, "central"
        )
        if not has_hardened_tech:
            mu_k = max(mu_k, 0.055)
        if phase.haul_unit in ("oxen_team", "elephant_team"):
            mu_k += 0.04
        base_service_s, corner_dwell_s = _ramp_headway_parts_s(primitives, plan, phase, c, mu_k, "central")
    elif phase.edge_type == EdgeType.COUNTERWEIGHT:
        base_service_s = max(420.0, 90.0 + (2.0 * path_len) / 0.40)
    elif phase.edge_type == EdgeType.WATER_LOCK:
        base_service_s = 900.0
    elif phase.edge_type == EdgeType.LEVER_TIER:
        base_service_s = ec.lever_step_cycle_s.central / lever_pace
    else:
        base_service_s = face_track_headway_s(
            path_len,
            theta,
            has_hardened_tech,
            labor_prof.power_multiplier,
            240.0 if phase.edge_type == EdgeType.FLANK_TRACK else 260.0,
        )

    if phase.lanes_down == 0 and phase.edge_type not in (EdgeType.WATER_LOCK, EdgeType.LEVER_TIER):
        base_service_s *= 2.38
        corner_dwell_s *= 2.38

    deck_crews_cap = max(1, min(int(c.area_m2 / 45.0), int(plan.disputed_assumptions.peak_workforce * 0.08)))
    setting_dwell_s = 1500.0  # 25 min horizontal drag + placement & mortar bedding dwell

    if deadlocked:
        return CourseDesDetail(
            course=course_num,
            elevation_m=round(z_mid, 2),
            edge_type=phase.edge_type.value,
            blocks_placed_2d=0,
            queue_utilization=1.0,
            mean_wait_to_service_ratio=99.0,
            corner_clearance_m=corner_clearance,
            deadlocked=True,
        )

    env = simpy.Environment()
    lane_res = simpy.Resource(env, capacity=lanes_cap)
    # corner_dwell_s already shares a small pad between lanes, so every lane has its own corner server
    corner_cap = lanes_cap
    corner_res = simpy.Resource(env, capacity=corner_cap)
    deck_res = simpy.Resource(env, capacity=deck_crews_cap)

    placed = 0
    total_wait = 0.0
    total_service = 0.0
    busy_lane_time = 0.0

    # Honest availability & subcritical renewal breakdown calibration (fixes rho > 1.0 bug!)
    eff_avail = min(1.0, phase.availability * labor_prof.availability_multiplier)
    if phase.edge_type == EdgeType.NOVEL_EDGE and not has_hardened_tech:
        eff_avail = min(eff_avail, 0.78)
    mttr_s = 1500.0
    fail_prob = max(0.0, min(0.25, ((1.0 - eff_avail) / max(eff_avail, 0.15)) * (base_service_s / mttr_s)))
    eff_mean_service_s = base_service_s + fail_prob * mttr_s * 1.05

    # Same lane rate as G6: the slower of straight and corner
    nom_lane_rate = lanes_cap / max(eff_mean_service_s, corner_dwell_s)
    nom_deck_rate = deck_crews_cap / setting_dwell_s
    # v2.3: lift self-throttling cap so genuinely overloaded upper decks queue realistically
    target_rate = min(nom_lane_rate * 0.90, nom_deck_rate * 0.96)
    mean_interarrival = max(5.0, 1.0 / max(target_rate, 1e-6))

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
            dt = float(rng.gamma(4.0, mean_interarrival / 4.0))
            yield env.timeout(max(2.0, dt))

    env.process(block_generator())
    env.run(until=sim_horizon_s)

    util = min(1.0, busy_lane_time / max(lanes_cap * sim_horizon_s, 1.0))
    wait_ratio = total_wait / max(total_service, 1.0)
    if placed == 0 or wait_ratio > 6.0:
        deadlocked = True

    return CourseDesDetail(
        course=course_num,
        elevation_m=round(z_mid, 2),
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
    n_courses = len(site.courses)
    if courses is not None:
        sample = courses
    else:
        # Relative quantiles work cleanly on Khufu (210 courses), Djoser (60), or Baalbek (10)!
        quantiles = [0.0, 0.24, 0.36, 0.62, 0.93]
        sample = [max(1, min(n_courses, int(round(1 + q * (n_courses - 1))))) for q in quantiles]
    valid_courses = sorted(set(sample))

    details = [_simulate_single_course_des(site, primitives, plan, c, seed) for c in valid_courses]

    mp = plan.megalith_plan
    deadlocks = sum(1 for d in details if d.deadlocked)
    min_clearance = min(d.corner_clearance_m for d in details)
    # The corners of phases without a sampled course (v4.20)
    for phase in plan.lifting_phases:
        if phase.edge_type not in TURNING or any(
            phase.course_start <= c <= phase.course_end for c in valid_courses
        ):
            continue
        block = site.courses[phase.course_start - 1]
        corner = check_corner_swept_path(
            block_length_m=max(block.typical_block_length_m, primitives.engine.sledge_length_m.central),
            crew_margin_m=0.0,
            block_width_m=block.turning_width_m,
            corridor_width_m=phase.lane_width_m,
            turn_pad_m=phase.corner_turn_pad_m,
            turn_deg=180 if phase.edge_type == EdgeType.ZIGZAG_RAMP else 90,
        )
        min_clearance = min(min_clearance, corner.min_clearance_m)
        deadlocks += int(corner.collides)

    if site.megaliths and mp.has_90deg_turns:
        heaviest = max(site.megaliths, key=lambda m: m.unit_mass_central_kg)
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
    congestion_penalty = round(1.0 + min(0.75, max(0.0, mean_wait - 0.10) * 0.25), 3)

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
