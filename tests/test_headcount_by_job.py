"""The headcount is split by job, and the parts add up to it."""

from __future__ import annotations

from pathlib import Path

import pytest

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.engine1.simulator import SimulatorConfig, evaluate_plan

COUPLED = SimulatorConfig(supply_mode="coupled")
RUNS = repo_root() / "plans" / "agent-runs"
PLANS = [
    *(p / "plan.yaml" for p in sorted(RUNS.iterdir()) if (p / "plan.yaml").exists()),
    *sorted((repo_root() / "plans" / "baselines").glob("*.yaml")),
]


@pytest.mark.parametrize("path", PLANS, ids=lambda p: p.parent.name if p.stem == "plan" else p.stem)
def test_jobs_add_up_to_the_headcount(path: Path) -> None:
    engine2 = evaluate_plan(load_site(), load_primitives(), load_plan(path), COUPLED).engine2_report
    assert engine2 is not None
    assert min(engine2.headcount_by_job.values()) >= 0
    assert sum(engine2.headcount_by_job.values()) == engine2.peak_total_headcount_required
