"""Hard runtime invariants enforced on every simulation run."""

from __future__ import annotations

from pyramids.core.schemas import ConstructionPlan, SiteDossier


class InvariantError(RuntimeError):
    """Raised when a physical or structural simulator invariant is broken."""


def check_volume_identity(
    v_gross: float,
    v_bedrock: float,
    v_masonry: float,
    v_voids: float,
    rel_tol: float = 1e-6,
) -> None:
    """Enforce V_gross == V_bedrock + V_masonry + V_voids."""
    check_non_negative(v_gross=v_gross, v_bedrock=v_bedrock, v_masonry=v_masonry, v_voids=v_voids)
    total = v_bedrock + v_masonry + v_voids
    if v_gross <= 0:
        raise InvariantError(f"v_gross must be positive, got {v_gross}")
    rel_err = abs(total - v_gross) / v_gross
    if rel_err > rel_tol:
        raise InvariantError(
            f"Volume identity broken: V_bedrock({v_bedrock:.1f}) + V_masonry({v_masonry:.1f}) "
            f"+ V_voids({v_voids:.1f}) = {total:.1f} != V_gross({v_gross:.1f}) "
            f"(rel_err={rel_err:.2e} > {rel_tol:.2e})"
        )


def check_mass_conservation(
    sourced_kg: float,
    placed_kg: float,
    waste_kg: float,
    recycled_kg: float,
    disposed_kg: float,
    inventory_kg: float = 0.0,
    rel_tol: float = 1e-6,
) -> None:
    """Enforce exact mass conservation across sourced, placed, waste, recycled, disposed."""
    check_non_negative(
        sourced_kg=sourced_kg,
        placed_kg=placed_kg,
        waste_kg=waste_kg,
        recycled_kg=recycled_kg,
        disposed_kg=disposed_kg,
        inventory_kg=inventory_kg,
    )
    accounted = placed_kg + waste_kg + recycled_kg + disposed_kg + inventory_kg
    scale = max(sourced_kg, accounted, 1.0)
    rel_err = abs(sourced_kg - accounted) / scale
    if rel_err > rel_tol:
        raise InvariantError(
            f"Mass conservation violated: sourced={sourced_kg:.1f} kg vs "
            f"accounted={accounted:.1f} kg (rel_err={rel_err:.2e})"
        )


def check_non_negative(**quantities: float) -> None:
    for name, val in quantities.items():
        if val < -1e-12:
            raise InvariantError(f"Non-negativity violated: {name}={val}")


def check_course_coverage(site: SiteDossier, plan: ConstructionPlan) -> None:
    """Verify lifting_phases partition every course 1..N without gaps or overlaps."""
    n_courses = len(site.courses)
    covered: dict[int, str] = {}
    for phase in plan.lifting_phases:
        for c in range(phase.course_start, phase.course_end + 1):
            if c < 1 or c > n_courses:
                raise InvariantError(
                    f"LiftingPhase '{phase.name}' references course {c} outside 1..{n_courses}"
                )
            if c in covered:
                raise InvariantError(f"Course {c} overlapped by phases '{covered[c]}' and '{phase.name}'")
            covered[c] = phase.name
    missing = [c for c in range(1, n_courses + 1) if c not in covered]
    if missing:
        raise InvariantError(
            f"Lifting phases leave {len(missing)} courses uncovered (first missing: {missing[0]})"
        )


def check_precedence(site: SiteDossier, plan: ConstructionPlan) -> None:
    """Verify course coverage and that no megalith handover sits above its target elevation."""
    check_course_coverage(site, plan)
    if site.megaliths:
        max_megalith_z = max(m.elevation_z_m for m in site.megaliths)
        if plan.megalith_plan.handover_elevation_m > max_megalith_z + 10.0:
            raise InvariantError(
                f"Megalith handover_elevation_m ({plan.megalith_plan.handover_elevation_m:.1f} m) "
                f"exceeds highest megalith elevation ({max_megalith_z:.1f} m)"
            )
