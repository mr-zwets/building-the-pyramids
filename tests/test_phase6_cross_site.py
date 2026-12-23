"""Phase 6 tests: cross-site validation across 10 Egyptian & non-Egyptian megalithic monuments."""

from __future__ import annotations

from pyramids.analysis.cross_site import build_site_archetype_plans, run_cross_site_validation
from pyramids.core.loaders import list_sites, load_primitives, load_site
from pyramids.core.schemas import GateStatus, SimulatorConfig
from pyramids.engine1.simulator import evaluate_plan


def test_all_10_sites_load_and_validate_cleanly() -> None:
    sites = list_sites()
    expected = {
        "saqqara-djoser",
        "meidum-sneferu",
        "dashur-bent",
        "dashur-red",
        "giza-khufu",
        "giza-khafre",
        "giza-menkaure",
        "baalbek-trilithon",
        "tiwanaku-puma-punku",
        "cusco-sacsayhuaman",
    }
    assert expected.issubset(set(sites))
    for sid in expected:
        s = load_site(sid)
        assert len(s.courses) >= 5
        assert s.gross_volume_m3 > 0


def test_baalbek_800t_breaks_bronze_age_and_needs_roman_iron_capstan() -> None:
    """800 t Trilithon monoliths MUST break Bronze-Age plant ropes/human ramps (G4/G5) while
    Roman iron-pulley capstans (Archetype D) pass cleanly!"""
    site = load_site("baalbek-trilithon")
    prims = load_primitives()
    plans = dict(build_site_archetype_plans(site))
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=25, seed=42)

    rep_bronze = evaluate_plan(site, prims, plans["A_attested_ramp"], cfg)
    assert rep_bronze.overall_physics_verdict == "HARD_FAIL"
    assert (
        rep_bronze.gates["G4"].status == GateStatus.HARD_FAIL
        or rep_bronze.gates["G5"].status == GateStatus.HARD_FAIL
    )

    rep_roman = evaluate_plan(site, prims, plans["D_iron_capstan"], cfg)
    assert rep_roman.possible, f"Baalbek Roman capstan failed: {rep_roman.bottleneck_summary}"


def test_menkaure_16course_granite_casing_creates_real_granite_bottleneck() -> None:
    """Tiny Menkaure (233k m3) has 16 courses of Aswan granite casing -> real granite prep & stall!"""
    site = load_site("giza-menkaure")
    prims = load_primitives()
    plans = dict(build_site_archetype_plans(site))
    cfg = SimulatorConfig(supply_mode="coupled", run_micro_des=False, stochastic_runs=0)

    rep = evaluate_plan(site, prims, plans["A_attested_ramp"], cfg)
    assert rep.engine2_report is not None
    assert rep.engine2_report.granite_prep_years > 15.0
    assert rep.engine2_report.granite_stall_years > 5.0


def test_phase6_cross_site_report_runs_end_to_end() -> None:
    md_path, json_path, records = run_cross_site_validation()
    assert md_path.exists() and json_path.exists()
    assert len(records) >= 10
    by_id = {r["site_id"]: r for r in records}
    # Djoser's terraces carry a wrap-around ramp. On the smooth-sided pyramids the same ramp has no
    # declared seating, so it slides (v4.1).
    assert by_id["saqqara-djoser"]["archetypes"]["A_attested_ramp"]["verdict"] != "HARD_FAIL"
    for sid in ("meidum-sneferu", "dashur-bent", "dashur-red"):
        assert by_id[sid]["archetypes"]["A_attested_ramp"]["verdict"] == "HARD_FAIL"
