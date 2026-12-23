"""The scaffolded versions of the two possible plans (docs/ai-workflow/staged-levers-design.md)."""

from __future__ import annotations

import importlib
import sys
from typing import Any

import pytest

from pyramids.analysis.sensitivity import with_time_limit
from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root

sys.path.insert(0, str(repo_root() / "scripts"))
lib: Any = importlib.import_module("step_staging_design")
RUNS = repo_root() / "plans/agent-runs"
SITE, PRIMS = load_site("giza-khufu"), load_primitives()
PAIRS = (
    ("2026-12-22-mode-a-engineer", "2026-12-23-engineer-staged"),
    ("2026-12-22-strict-w1a-traditionalist", "2026-12-23-traditionalist-staged"),
)


@pytest.mark.parametrize(("old", "new"), PAIRS)
def test_only_the_scaffolding_differs(old: str, new: str) -> None:
    before = load_plan(RUNS / old / "plan.yaml")
    after = load_plan(RUNS / new / "plan.yaml")
    phases = [p.model_copy(update={"step_staging": ""}) for p in after.lifting_phases]
    assert after.model_copy(update={"plan_id": before.plan_id, "lifting_phases": phases}) == before


@pytest.mark.parametrize("name", [new for _, new in PAIRS])
@pytest.mark.parametrize("thin", [False, True])
def test_scaffolding_holds_with_and_without_thin_top_courses(name: str, thin: bool) -> None:
    plan = load_plan(RUNS / name / "plan.yaml")
    site = lib.thin_top(SITE) if thin else SITE
    cribs, rep = lib.design(site, PRIMS, plan), lib.evaluate(site, PRIMS, plan)
    assert cribs.holds
    broken = [v for g in ("G1", "G2", "G3", "G4", "G5") for v in rep.gates[g].violations]
    assert all("channels overlap" in v for v in broken)  # the Engineer's road, since v4.26
    assert cribs.build_years < 1.0
    assert rep.engine2_report.timber_m3_required + cribs.timber_m3 < SITE.regional_timber_ceiling_arid_m3


def test_the_originals_depend_on_the_assumed_heights() -> None:
    for old, _ in PAIRS:
        plan = with_time_limit(load_plan(RUNS / old / "plan.yaml"), 40.0)  # one is too slow since v4.16
        found = lib.evaluate(SITE, PRIMS, plan).gates["G2"].violations
        assert all("channels overlap" in v for v in found)  # the Engineer's road, since v4.26
        thin = lib.evaluate(lib.thin_top(SITE), PRIMS, plan).gates["G2"].violations
        assert any("tips off" in v for v in thin)
