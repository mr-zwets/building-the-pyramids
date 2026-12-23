"""v4.10: every step of a lever lane has a full crew, counted from the start of the lever phase."""

from __future__ import annotations

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import SimulatorConfig
from pyramids.engine1.gate_common import LEVER_CREW_PER_STEP, lever_stations
from pyramids.engine1.simulator import evaluate_plan

RUNS = repo_root() / "plans/agent-runs"
LEVERS = load_plan(RUNS / "2026-12-23-levers-granite-ramp/plan.yaml")
ENGINEER = load_plan(RUNS / "2026-12-22-mode-a-engineer/plan.yaml")


def test_each_step_of_the_phase_needs_one_crew() -> None:
    phase = LEVERS.lifting_phases[0]
    assert lever_stations(phase, 100, 100.0, 10**9) == (18, 100 * LEVER_CREW_PER_STEP, 1.0)  # 3 faces / 16 m
    lanes, people, _ = lever_stations(phase, 100, 100.0, 7_000)
    assert (lanes, lanes * people) == (5, 7_000)


def test_levers_near_the_top_need_no_crews_below_their_first_step() -> None:
    phase = ENGINEER.lifting_phases[-1]
    assert lever_stations(phase, phase.course_start, 20.0, 10_000)[1] == LEVER_CREW_PER_STEP


def test_reported_people_match_the_crews_that_set_the_pace() -> None:
    rep = evaluate_plan(
        load_site("giza-khufu"), load_primitives(), LEVERS, SimulatorConfig(supply_mode="coupled")
    )
    assert rep.peak_total_stacking_workers > 0.95 * 0.55 * LEVERS.disputed_assumptions.peak_workforce
