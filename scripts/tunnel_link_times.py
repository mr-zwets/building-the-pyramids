"""How long would tunnels at Giza take? Separate from the gates; changes no plan and no verdict.

Assumptions, written before running:
- Rate per rock face comes from G8 for Khufu's known works (one face, natural draught), in m/day.
- Every face advances at that rate. This ignores the extra loss of air and the longer haul in dead
  ends over 140 m, so the time for a link dug only from its two ends is a lower bound.
- A shaft is sunk 30 m at the same rate, then two faces leave it. All shafts are sunk at once.
- The 2,000 m link is imagined. No such tunnel is known.

Run: uv run python scripts/tunnel_link_times.py
"""

from __future__ import annotations

from pyramids.core.loaders import load_plan, load_primitives, load_site, repo_root
from pyramids.engine2.subterranean import evaluate_subterranean_works

LINK_M = 2000.0
SHAFT_DEPTH_M = 30.0
PLAN = "plans/agent-runs/2026-12-23-engineer-staged/plan.yaml"


def link_years(rate_m_per_year: float, spacing_m: float | None) -> float:
    """Years to finish the link from its two ends, or from shafts `spacing_m` apart."""
    if spacing_m is None:
        return LINK_M / 2.0 / rate_m_per_year
    return (SHAFT_DEPTH_M + spacing_m / 2.0) / rate_m_per_year


def main() -> None:
    plan = load_plan(repo_root() / PLAN)
    site = load_site("giza-khufu")
    result = evaluate_subterranean_works(site, load_primitives(), plan, 16.6, 17.2)
    assert result is not None and site.subterranean_works is not None
    audit = result[0]
    length_m = site.subterranean_works.mapped_tunnel_length_m.central
    rate = length_m / audit.tunnel_excavation_years
    days = plan.disputed_assumptions.working_days_per_year
    print(
        f"Khufu: tunnels {audit.tunnel_excavation_years:.1f} yr + room {audit.cavern_excavation_years:.1f} yr"
    )
    print(
        f"Advance per face: {100 * rate / days:.1f} cm per working day, {100 * rate / 365:.1f} per calendar day"
    )
    print(f"2 km link from two ends: at least {link_years(rate, None):.0f} yr")
    for spacing in (50.0, 100.0, 200.0):
        print(f"2 km link, shaft every {spacing:.0f} m: {link_years(rate, spacing):.1f} yr")


if __name__ == "__main__":
    main()
