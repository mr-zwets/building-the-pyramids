"""Timber cribs for the lever steps of the two possible plans: size, strength, timber and time.

Design and limits: docs/ai-workflow/staged-levers-design.md, written before the first run.
Run: uv run python scripts/step_staging_design.py
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from pyramids.core.loaders import load_plan, load_primitives, load_site, load_worldviews, repo_root
from pyramids.core.schemas import (
    ConstructionPlan,
    CourseSpec,
    EdgeType,
    FeasibilityReport,
    PrimitiveSet,
    SimulatorConfig,
    SiteDossier,
)
from pyramids.engine1.gate_common import LEVER_LANE_SPACING_M
from pyramids.engine1.simulator import evaluate_plan

PLANS = ("2026-12-23-engineer-staged", "2026-12-23-traditionalist-staged")

# Judgements without a source, on the unfavourable side
MIN_PLATFORM_M = 1.05
BEAM_SIDE_M = 0.15
CRIB_FILL = 0.5  # share of a crib's outline that is timber
DECK_M = 0.08
REPLACED = 2.0  # all timber bought twice
PERSON_DAYS_PER_M3 = 30.0
BUILDERS = 20
STRENGTH_SHARE = 0.40  # of clear-wood strength, as in evidence/primitives.yaml


@dataclass(frozen=True)
class Staging:
    min_platform_m: float
    min_spare_m: float  # platform depth minus the depth it must have
    max_steps_covered: int
    timber_m3: float
    build_years: float
    bending_mpa: float
    bearing_mpa: float
    allowed_bending_mpa: float
    allowed_bearing_mpa: float

    @property
    def holds(self) -> bool:
        return (
            self.min_spare_m >= 0.0
            and self.bending_mpa <= self.allowed_bending_mpa
            and self.bearing_mpa <= self.allowed_bearing_mpa
        )


def thin_top(site: SiteDossier) -> SiteDossier:
    """The site with every course above 200 as thin as Course 200, and its blocks lighter to match."""
    thin = site.courses[199].height_m
    courses: list[CourseSpec] = [
        c
        if c.course <= 200
        else c.model_copy(
            update={"height_m": thin, "typical_block_mass_kg": c.typical_block_mass_kg * thin / c.height_m}
        )
        for c in site.courses
    ]
    return site.model_copy(update={"courses": courses})


def design(site: SiteDossier, prims: PrimitiveSet, plan: ConstructionPlan) -> Staging:
    tan_face = math.tan(math.radians(site.slope_deg))
    rho = site.core_density_kg_m3.central
    g = prims.gravity_m_s2.central
    timber, platforms, spares, covered, loads, spans = 0.0, [], [], [], [], []
    for phase in plan.lifting_phases:
        if phase.edge_type != EdgeType.LEVER_TIER:
            continue
        for c in site.courses[phase.course_start - 1 : phase.course_end]:
            need = max(MIN_PLATFORM_M, c.block_depth_m(rho))
            depth = c.height_m / tan_face
            length = min(LEVER_LANE_SPACING_M, c.side_length_m) * len(phase.active_faces)
            drop, k = 0.0, c.course - 1  # height from the platform down to the next step below
            n = 1
            while depth < need:
                drop += site.courses[k].height_m
                k -= 1
                tread = site.courses[k].height_m / tan_face
                timber += drop * tread * length * CRIB_FILL
                spans.append(tread)
                depth += tread
                n += 1
            timber += depth * length * DECK_M
            platforms.append(depth)
            spares.append(depth - need)
            covered.append(n)
            loads.append(c.typical_block_mass_kg * g)
    # The whole block on one pair of beams, at mid-span, and on the four crossings under that pair
    per_beam = max(loads) / 2.0
    bending = per_beam * max(spans) / 4.0 / (BEAM_SIDE_M**3 / 6.0)
    bearing = max(loads) / (4.0 * BEAM_SIDE_M**2)
    total = timber * REPLACED
    return Staging(
        min_platform_m=min(platforms),
        min_spare_m=min(spares),
        max_steps_covered=max(covered),
        timber_m3=total,
        build_years=total * PERSON_DAYS_PER_M3 / BUILDERS / plan.disputed_assumptions.working_days_per_year,
        bending_mpa=bending / 1e6,
        bearing_mpa=bearing / 1e6,
        allowed_bending_mpa=STRENGTH_SHARE * prims.cedar_bending_mpa.low,
        allowed_bearing_mpa=STRENGTH_SHARE * prims.cedar_perp_bearing_mpa.low,
    )


def evaluate(site: SiteDossier, prims: PrimitiveSet, plan: ConstructionPlan) -> FeasibilityReport:
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=10_000, seed=42)
    worldview = load_worldviews().get(plan.worldview_id) if plan.worldview_id else None
    return evaluate_plan(site, prims, plan, cfg, worldview=worldview)


def main() -> None:
    site, prims = load_site("giza-khufu"), load_primitives()
    for name in PLANS:
        plan = load_plan(repo_root() / "plans/agent-runs" / name / "plan.yaml")
        for label, s in (("assumed top courses", site), ("thin top courses", thin_top(site))):
            d, rep = design(s, prims, plan), evaluate(s, prims, plan)
            assert rep.stochastic_summary is not None and rep.engine2_report is not None
            print(f"{name}, {label}: {'HOLDS' if d.holds else 'FAILS'}; simulator {rep.detailed_verdict}")
            print(
                f"  platform at least {d.min_platform_m:.2f} m over up to {d.max_steps_covered} steps, "
                f"{d.min_spare_m:.2f} m to spare"
            )
            print(
                f"  bending {d.bending_mpa:.1f} of {d.allowed_bending_mpa:.1f} MPa, "
                f"bearing {d.bearing_mpa:.2f} of {d.allowed_bearing_mpa:.2f} MPa"
            )
            used, ceiling = rep.engine2_report.timber_m3_required, site.regional_timber_ceiling_arid_m3
            print(f"  timber {d.timber_m3:.0f} m3 on top of {used:,.0f}, of {ceiling:,.0f} m3")
            p90 = rep.stochastic_summary.p90_years
            print(
                f"  time {rep.estimated_years_total:.1f} and P90 {p90:.1f} yr, plus {d.build_years:.2f} yr, "
                f"of {plan.disputed_assumptions.max_duration_years:g} yr"
            )


if __name__ == "__main__":
    main()
