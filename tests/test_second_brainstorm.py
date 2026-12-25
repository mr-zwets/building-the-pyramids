"""The plans of the second brainstorm (docs/ai-workflow/brainstorm-2-decisions.md)."""

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.core.schemas import ConstructionPlan, FeasibilityReport
from pyramids.engine1.simulator import SimulatorConfig, evaluate_plan

RUNS = repo_root() / "plans" / "agent-runs"


def _plan(name: str) -> ConstructionPlan:
    return load_plan(RUNS / f"2026-12-25-{name}" / "plan.yaml")


def _run(plan: ConstructionPlan) -> FeasibilityReport:
    return evaluate_plan(load_site(), load_primitives(), plan, SimulatorConfig(supply_mode="coupled"))


@pytest.mark.parametrize(
    ("name", "years", "possible"),
    [
        ("steep-ramp-two-roads", 19.9, True),
        ("edge-ramp-granite-from-20m", 35.6, False),
        ("edge-ramp-low-ramp-four-lanes", 26.6, True),
    ],
)
def test_the_plans(name: str, years: float, possible: bool) -> None:
    report = _run(_plan(name))
    assert report.estimated_years_total == pytest.approx(years, abs=0.06)
    assert (report.detailed_verdict == "CONDITIONAL") is possible


@pytest.mark.parametrize("name", ["steep-ramp-two-roads", "edge-ramp-low-ramp-four-lanes"])
def test_the_roads_go_on_for_as_long_as_they_clear_each_other(name: str) -> None:
    plan = _plan(name)
    i = {"steep-ramp-two-roads": 1, "edge-ramp-low-ramp-four-lanes": 2}[name]
    phases = list(plan.lifting_phases)
    phases[i] = phases[i].model_copy(update={"course_end": phases[i].course_end + 1})
    phases[i + 1] = phases[i + 1].model_copy(update={"course_start": phases[i + 1].course_start + 1})
    longer = _run(plan.model_copy(update={"lifting_phases": phases}))
    assert any("overlap" in v for v in longer.gates["G2"].violations)


def test_beams_that_rise_from_20_m_hold_nobody_up() -> None:
    report = _run(_plan("edge-ramp-granite-from-20m")).engine2_report
    assert report is not None and report.granite_stall_years < 0.1
