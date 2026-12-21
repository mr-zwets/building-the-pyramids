"""Generate cited Phase 6 cross-site dossiers (site.yaml + courses.csv) for 9 additional monuments.

6 Egyptian evolution sites:
  - saqqara-djoser   (Step Pyramid of Djoser, ~2670 BCE)
  - meidum-sneferu   (Meidum Pyramid, ~2600 BCE)
  - dashur-bent      (Bent Pyramid of Sneferu, dual-slope 54.45 -> 43.37 deg, ~2595 BCE)
  - dashur-red       (Red Pyramid of Sneferu, 43.37 deg, ~2585 BCE)
  - giza-khafre      (Pyramid of Khafre, 53.13 deg, ~2530 BCE)
  - giza-menkaure    (Pyramid of Menkaure, 16 granite lower casing courses, ~2500 BCE)

3 non-Egyptian megalithic stress-test sites:
  - baalbek-trilithon    (Baalbek Temple of Jupiter Podium, 800 t Trilithon, ~1st c. CE)
  - tiwanaku-puma-punku  (Puma Punku Terraced Platform, 131 t sandstone slabs, ~600 CE)
  - cusco-sacsayhuaman   (Sacsayhuaman Cyclopean Zigzag Walls, 125-200 t monoliths, ~1450 CE)
"""

from __future__ import annotations

import csv
import math
from typing import Any

import yaml

from pyramids.core.loaders import repo_root


def _bounded(
    low: float,
    central: float,
    high: float,
    unit: str,
    source_id: str,
    tier: str = "T1",
    lock_status: str = "BOUNDED_ESTIMATE",
    notes: str = "",
) -> dict[str, Any]:
    return {
        "low": low,
        "central": central,
        "high": high,
        "unit": unit,
        "source_id": source_id,
        "tier": tier,
        "lock_status": lock_status,
        "notes": notes,
    }


def _build_pyramid_courses(
    base_side_m: float,
    height_m: float,
    n_courses: int,
    casing_thickness_m: float,
    blk_mass_base_kg: float,
    blk_mass_top_kg: float,
    blk_len_m: float = 2.0,
    blk_wid_m: float = 1.2,
    bend_z_m: float | None = None,
    lower_slope_deg: float | None = None,
    upper_slope_deg: float | None = None,
) -> tuple[list[dict[str, Any]], float]:
    """Generate exact frustum-integrated courses for regular or dual-slope (Bent) pyramids."""
    dh = height_m / n_courses
    rows: list[dict[str, Any]] = []
    total_v = 0.0

    def side_at(z: float) -> float:
        if bend_z_m is not None and lower_slope_deg is not None and upper_slope_deg is not None:
            tan_l = math.tan(math.radians(lower_slope_deg))
            tan_u = math.tan(math.radians(upper_slope_deg))
            side_bend = base_side_m - 2.0 * (bend_z_m / tan_l)
            if z <= bend_z_m:
                return max(0.5, base_side_m - 2.0 * (z / tan_l))
            return max(0.5, side_bend - 2.0 * ((z - bend_z_m) / tan_u))
        return max(0.5, base_side_m * (1.0 - z / height_m))

    for i in range(1, n_courses + 1):
        zb = (i - 1) * dh
        zt = min(height_m, i * dh)
        sb = side_at(zb)
        st = side_at(zt)
        smid = 0.5 * (sb + st)
        area = smid * smid
        # Exact square frustum volume
        gv = (dh / 3.0) * (sb * sb + sb * st + st * st)
        if casing_thickness_m > 0.0:
            inner_s = max(0.0, smid - 2.0 * casing_thickness_m)
            cv = max(0.0, (smid * smid - inner_s * inner_s) * dh)
            cv = min(cv, gv)
        else:
            cv = 0.0
        core_v = max(0.0, gv - cv)
        frac = (i - 1) / max(n_courses - 1, 1)
        bmass = blk_mass_base_kg * (1.0 - frac) + blk_mass_top_kg * frac
        c_slope = (
            lower_slope_deg
            if (bend_z_m is not None and lower_slope_deg is not None and zt <= bend_z_m)
            else upper_slope_deg
        )
        row: dict[str, Any] = {
            "course": i,
            "height_m": round(dh, 4),
            "z_bottom_m": round(zb, 4),
            "z_top_m": round(zt, 4),
            "side_length_m": round(smid, 3),
            "area_m2": round(area, 2),
            "gross_volume_m3": round(gv, 2),
            "casing_volume_m3": round(cv, 2),
            "core_volume_m3": round(core_v, 2),
            "typical_block_mass_kg": round(bmass, 1),
            "typical_block_length_m": blk_len_m,
            "typical_block_width_m": blk_wid_m,
            "course_slope_deg": c_slope if c_slope is not None else "",
        }
        rows.append(row)
        total_v += gv
    return rows, round(total_v, 1)


def _build_terrace_courses(
    base_side_m: float,
    height_m: float,
    n_courses: int,
    slope_deg: float,
    target_volume_m3: float,
    blk_mass_kg: float,
    blk_len_m: float,
    blk_wid_m: float,
) -> tuple[list[dict[str, Any]], float]:
    """Generate courses for terraced megalithic platforms / cyclopean walls."""
    dh = height_m / n_courses
    tan_s = math.tan(math.radians(min(slope_deg, 85.0)))
    raw_vols: list[float] = []
    sides: list[float] = []
    for i in range(1, n_courses + 1):
        zmid = (i - 0.5) * dh
        s = max(10.0, base_side_m - 2.0 * (zmid / tan_s))
        sides.append(s)
        raw_vols.append(s * s * dh)
    scale = target_volume_m3 / max(sum(raw_vols), 1.0)
    rows: list[dict[str, Any]] = []
    tot = 0.0
    for i in range(1, n_courses + 1):
        zb = (i - 1) * dh
        zt = i * dh
        smid = sides[i - 1]
        gv = raw_vols[i - 1] * scale
        rows.append(
            {
                "course": i,
                "height_m": round(dh, 4),
                "z_bottom_m": round(zb, 4),
                "z_top_m": round(zt, 4),
                "side_length_m": round(smid, 3),
                "area_m2": round(smid * smid, 2),
                "gross_volume_m3": round(gv, 2),
                "casing_volume_m3": 0.0,
                "core_volume_m3": round(gv, 2),
                "typical_block_mass_kg": round(blk_mass_kg, 1),
                "typical_block_length_m": blk_len_m,
                "typical_block_width_m": blk_wid_m,
                "course_slope_deg": slope_deg,
            }
        )
        tot += gv
    return rows, round(tot, 1)


def _write_site(site_id: str, meta: dict[str, Any], courses: list[dict[str, Any]]) -> None:
    sdir = repo_root() / "evidence" / "sites" / site_id
    sdir.mkdir(parents=True, exist_ok=True)
    (sdir / "site.yaml").write_text(yaml.safe_dump(meta, sort_keys=False), encoding="utf-8")
    fieldnames = [
        "course",
        "height_m",
        "z_bottom_m",
        "z_top_m",
        "side_length_m",
        "area_m2",
        "gross_volume_m3",
        "casing_volume_m3",
        "core_volume_m3",
        "typical_block_mass_kg",
        "typical_block_length_m",
        "typical_block_width_m",
        "course_slope_deg",
    ]
    with (sdir / "courses.csv").open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(courses)


def main() -> None:
    limestone_core = _bounded(2100.0, 2250.0, 2400.0, "kg/m3", "klemm_2008_egypt_limestone")
    tura_casing = _bounded(2400.0, 2500.0, 2600.0, "kg/m3", "klemm_2008_tura")
    granite_rho = _bounded(
        2630.0, 2650.0, 2670.0, "kg/m3", "aswan_granite_astm", lock_status="LOCKED_UNDISPUTED"
    )

    # 1. Step Pyramid of Djoser (~2670 BCE, Saqqara)
    c_dj, v_dj = _build_pyramid_courses(
        base_side_m=114.8,
        height_m=62.5,
        n_courses=108,
        casing_thickness_m=0.8,
        blk_mass_base_kg=450.0,
        blk_mass_top_kg=250.0,
        blk_len_m=0.85,
        blk_wid_m=0.50,
    )
    _write_site(
        "saqqara-djoser",
        {
            "site_id": "saqqara-djoser",
            "name": "Step Pyramid of Djoser (Saqqara, ~2670 BCE)",
            "base_side_m": 114.8,
            "original_height_m": 62.5,
            "slope_deg": 47.4,
            "orientation_error_arcmin": 180.0,
            "base_leveling_spread_m": 0.15,
            "gross_volume_m3": v_dj,
            "bedrock_volume_fraction": _bounded(0.01, 0.02, 0.04, "fraction", "lauer_1936"),
            "internal_void_and_porosity_fraction": _bounded(0.04, 0.06, 0.09, "fraction", "lauer_1936"),
            "core_density_kg_m3": limestone_core,
            "casing_density_kg_m3": tura_casing,
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 3.0,
            "megaliths": [],
            "quarries": [
                {
                    "id": "saqqara_dry_moat",
                    "name": "Saqqara Dry Moat Local Limestone Quarry",
                    "lithology": "saqqara_limestone",
                    "distance_m": 300.0,
                    "elevation_below_base_m": 8.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 600.0,
                    "source_id": "lauer_1936_lehner_1997",
                },
                {
                    "id": "tura_maasara",
                    "name": "Tura Fine Limestone Quarries",
                    "lithology": "tura_limestone",
                    "distance_m": 16000.0,
                    "elevation_below_base_m": 32.0,
                    "transport_mode": "river_plus_escarpment",
                    "max_working_face_m": 400.0,
                    "source_id": "klemm_2008",
                },
            ],
            "plateau": {
                "base_elevation_asl_m": 50.0,
                "nile_floodplain_asl_m": 18.0,
                "max_ramp_run_by_face_m": {"north": 500.0, "east": 450.0, "south": 600.0, "west": 600.0},
                "spoil_sinks_m3": {"saqqara_moat_sink": 800000.0},
                "source_id": "lehner_1997",
            },
        },
        c_dj,
    )

    # 2. Meidum Pyramid (Sneferu, ~2600 BCE)
    c_md, v_md = _build_pyramid_courses(
        base_side_m=144.32,
        height_m=91.65,
        n_courses=130,
        casing_thickness_m=1.4,
        blk_mass_base_kg=2200.0,
        blk_mass_top_kg=1000.0,
        blk_len_m=1.8,
        blk_wid_m=1.1,
    )
    _write_site(
        "meidum-sneferu",
        {
            "site_id": "meidum-sneferu",
            "name": "Meidum Pyramid (Sneferu, ~2600 BCE)",
            "base_side_m": 144.32,
            "original_height_m": 91.65,
            "slope_deg": 51.8444,
            "orientation_error_arcmin": 24.0,
            "base_leveling_spread_m": 0.08,
            "gross_volume_m3": v_md,
            "bedrock_volume_fraction": _bounded(0.01, 0.02, 0.04, "fraction", "petrie_1892"),
            "internal_void_and_porosity_fraction": _bounded(0.04, 0.06, 0.09, "fraction", "lehner_1997"),
            "core_density_kg_m3": limestone_core,
            "casing_density_kg_m3": tura_casing,
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 4.0,
            "megaliths": [],
            "quarries": [
                {
                    "id": "meidum_local_quarry",
                    "name": "Meidum Plateau Local Limestone Quarry",
                    "lithology": "local_limestone",
                    "distance_m": 400.0,
                    "elevation_below_base_m": 10.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 700.0,
                    "source_id": "petrie_1892",
                },
                {
                    "id": "tura_maasara",
                    "name": "Tura Fine Limestone Quarries",
                    "lithology": "tura_limestone",
                    "distance_m": 60000.0,
                    "elevation_below_base_m": 25.0,
                    "transport_mode": "river_plus_escarpment",
                    "max_working_face_m": 400.0,
                    "source_id": "klemm_2008",
                },
            ],
            "plateau": {
                "base_elevation_asl_m": 44.0,
                "nile_floodplain_asl_m": 19.0,
                "max_ramp_run_by_face_m": {"north": 650.0, "east": 600.0, "south": 750.0, "west": 750.0},
                "spoil_sinks_m3": {"meidum_quarry_depression": 1000000.0},
                "source_id": "lehner_1997",
            },
        },
        c_md,
    )

    # 3. Bent Pyramid of Sneferu (~2595 BCE, Dashur — famous dual-slope 54.45 -> 43.37 deg!)
    c_bn, v_bn = _build_pyramid_courses(
        base_side_m=189.43,
        height_m=104.71,
        n_courses=140,
        casing_thickness_m=1.6,
        blk_mass_base_kg=2500.0,
        blk_mass_top_kg=1100.0,
        blk_len_m=2.0,
        blk_wid_m=1.2,
        bend_z_m=47.04,
        lower_slope_deg=54.45,
        upper_slope_deg=43.37,
    )
    _write_site(
        "dashur-bent",
        {
            "site_id": "dashur-bent",
            "name": "Bent Pyramid of Sneferu (Dashur, dual-slope 54.45->43.37 deg)",
            "base_side_m": 189.43,
            "original_height_m": 104.71,
            "slope_deg": 48.0,  # average effective slope; exact per-course slopes in courses.csv
            "orientation_error_arcmin": 9.0,
            "base_leveling_spread_m": 0.12,
            "gross_volume_m3": v_bn,
            "bedrock_volume_fraction": _bounded(0.01, 0.02, 0.04, "fraction", "dorner_1986"),
            "internal_void_and_porosity_fraction": _bounded(0.04, 0.07, 0.10, "fraction", "lehner_1997"),
            "core_density_kg_m3": limestone_core,
            "casing_density_kg_m3": tura_casing,
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 4.0,
            "megaliths": [],
            "quarries": [
                {
                    "id": "dashur_local_quarry",
                    "name": "Dashur Desert Limestone Quarries",
                    "lithology": "dashur_limestone",
                    "distance_m": 500.0,
                    "elevation_below_base_m": 10.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 850.0,
                    "source_id": "stadelmann_1983",
                },
                {
                    "id": "tura_maasara",
                    "name": "Tura Fine Limestone Quarries",
                    "lithology": "tura_limestone",
                    "distance_m": 18000.0,
                    "elevation_below_base_m": 28.0,
                    "transport_mode": "river_plus_escarpment",
                    "max_working_face_m": 450.0,
                    "source_id": "klemm_2008",
                },
            ],
            "plateau": {
                "base_elevation_asl_m": 46.0,
                "nile_floodplain_asl_m": 18.0,
                "max_ramp_run_by_face_m": {"north": 700.0, "east": 650.0, "south": 800.0, "west": 800.0},
                "spoil_sinks_m3": {"dashur_quarry_basin": 1400000.0},
                "source_id": "lehner_1997",
            },
        },
        c_bn,
    )

    # 4. Red Pyramid of Sneferu (~2585 BCE, Dashur — gentle 43.37 deg slope)
    c_rd, v_rd = _build_pyramid_courses(
        base_side_m=220.0,
        height_m=105.0,
        n_courses=145,
        casing_thickness_m=1.6,
        blk_mass_base_kg=2400.0,
        blk_mass_top_kg=1100.0,
        blk_len_m=2.0,
        blk_wid_m=1.2,
    )
    _write_site(
        "dashur-red",
        {
            "site_id": "dashur-red",
            "name": "Red Pyramid of Sneferu (Dashur, 43.37 deg)",
            "base_side_m": 220.0,
            "original_height_m": 105.0,
            "slope_deg": 43.37,
            "orientation_error_arcmin": 8.7,
            "base_leveling_spread_m": 0.05,
            "gross_volume_m3": v_rd,
            "bedrock_volume_fraction": _bounded(0.01, 0.03, 0.05, "fraction", "stadelmann_1983"),
            "internal_void_and_porosity_fraction": _bounded(0.04, 0.06, 0.09, "fraction", "lehner_1997"),
            "core_density_kg_m3": limestone_core,
            "casing_density_kg_m3": tura_casing,
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 5.0,
            "megaliths": [],
            "quarries": [
                {
                    "id": "dashur_red_quarry",
                    "name": "Dashur Red Limestone Quarry",
                    "lithology": "red_limestone",
                    "distance_m": 450.0,
                    "elevation_below_base_m": 12.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 900.0,
                    "source_id": "stadelmann_1983",
                },
                {
                    "id": "tura_maasara",
                    "name": "Tura Fine Limestone Quarries",
                    "lithology": "tura_limestone",
                    "distance_m": 18000.0,
                    "elevation_below_base_m": 28.0,
                    "transport_mode": "river_plus_escarpment",
                    "max_working_face_m": 450.0,
                    "source_id": "klemm_2008",
                },
            ],
            "plateau": {
                "base_elevation_asl_m": 46.0,
                "nile_floodplain_asl_m": 18.0,
                "max_ramp_run_by_face_m": {"north": 750.0, "east": 650.0, "south": 800.0, "west": 800.0},
                "spoil_sinks_m3": {"dashur_north_sink": 1500000.0},
                "source_id": "lehner_1997",
            },
        },
        c_rd,
    )

    # 5. Pyramid of Khafre (~2530 BCE, Giza — steeper 53.13 deg + Course 1 Aswan granite casing)
    c_kf, v_kf = _build_pyramid_courses(
        base_side_m=215.25,
        height_m=143.5,
        n_courses=198,
        casing_thickness_m=1.8,
        blk_mass_base_kg=3200.0,
        blk_mass_top_kg=1200.0,
        blk_len_m=2.2,
        blk_wid_m=1.3,
    )
    # Course 1 is Aswan granite (not Tura limestone) — avoid double-counting casing volume
    c_kf[0]["core_volume_m3"] = round(c_kf[0]["gross_volume_m3"], 2)
    c_kf[0]["casing_volume_m3"] = 0.0
    _write_site(
        "giza-khafre",
        {
            "site_id": "giza-khafre",
            "name": "Pyramid of Khafre (Giza, 53.13 deg)",
            "base_side_m": 215.25,
            "original_height_m": 143.5,
            "slope_deg": 53.13,
            "orientation_error_arcmin": 5.5,
            "base_leveling_spread_m": 0.03,
            "gross_volume_m3": v_kf,
            "bedrock_volume_fraction": _bounded(0.05, 0.08, 0.12, "fraction", "petrie_1883_lehner_1997"),
            "internal_void_and_porosity_fraction": _bounded(0.04, 0.07, 0.10, "fraction", "lehner_1997"),
            "core_density_kg_m3": limestone_core,
            "casing_density_kg_m3": tura_casing,
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 10.0,
            "megaliths": [
                {
                    "id": "khafre_granite_base_casing",
                    "name": "Course 1 Aswan Pink Granite Base Casing (~861 m perimeter, 270 blocks)",
                    "lithology": "aswan_granite",
                    "elevation_z_m": 1.5,
                    "count": 270,
                    "unit_mass_low_kg": 14000.0,
                    "unit_mass_central_kg": 20000.0,
                    "unit_mass_high_kg": 28000.0,
                    "length_m": 3.2,
                    "width_m": 1.6,
                    "height_m": 1.5,
                    "clear_span_m": 0.0,
                    "enclosing_course_min": 1,
                    "enclosing_course_max": 2,
                    "dressed_face_fraction": 0.40,
                    "saw_fraction": 0.05,
                    "dressing_depth_cm": 1.5,
                    "source_id": "petrie_1883_lehner_1997",
                }
            ],
            "quarries": [
                {
                    "id": "khafre_giza_quarry",
                    "name": "Khafre West/North Giza Plateau Quarry",
                    "lithology": "mokattam_limestone",
                    "distance_m": 350.0,
                    "elevation_below_base_m": 10.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 950.0,
                    "source_id": "lehner_1985",
                },
                {
                    "id": "tura_maasara",
                    "name": "Tura Fine Limestone Quarries",
                    "lithology": "tura_limestone",
                    "distance_m": 14500.0,
                    "elevation_below_base_m": 52.0,
                    "transport_mode": "river_plus_escarpment",
                    "max_working_face_m": 500.0,
                    "source_id": "klemm_2008",
                },
            ],
            "plateau": {
                "base_elevation_asl_m": 70.0,
                "nile_floodplain_asl_m": 17.5,
                "max_ramp_run_by_face_m": {"north": 400.0, "east": 500.0, "south": 750.0, "west": 650.0},
                "spoil_sinks_m3": {"giza_khafre_sink": 1500000.0},
                "source_id": "lehner_1985",
            },
        },
        c_kf,
    )

    # 6. Pyramid of Menkaure (~2500 BCE, Giza — 16 lower courses of Aswan granite casing to z~15.5 m!)
    c_mk, v_mk = _build_pyramid_courses(
        base_side_m=103.4,
        height_m=65.5,
        n_courses=96,
        casing_thickness_m=1.6,
        blk_mass_base_kg=3000.0,
        blk_mass_top_kg=1200.0,
        blk_len_m=2.0,
        blk_wid_m=1.2,
    )
    # Bottom ~15.5 m (courses 1-22 in 0.68 m discretization = 16 actual ~0.97 m granite courses)
    # is Aswan granite casing, NOT Tura limestone — zero out Tura casing_volume_m3 to avoid double-count!
    for row in c_mk:
        if row["z_top_m"] <= 15.5:
            row["core_volume_m3"] = round(row["gross_volume_m3"], 2)
            row["casing_volume_m3"] = 0.0
    _write_site(
        "giza-menkaure",
        {
            "site_id": "giza-menkaure",
            "name": "Pyramid of Menkaure (Giza, 16 Granite Lower Casing Courses)",
            "base_side_m": 103.4,
            "original_height_m": 65.5,
            "slope_deg": 51.34,
            "orientation_error_arcmin": 14.0,
            "base_leveling_spread_m": 0.04,
            "gross_volume_m3": v_mk,
            "bedrock_volume_fraction": _bounded(0.02, 0.04, 0.06, "fraction", "petrie_1883"),
            "internal_void_and_porosity_fraction": _bounded(0.04, 0.06, 0.09, "fraction", "lehner_1997"),
            "core_density_kg_m3": limestone_core,
            "casing_density_kg_m3": tura_casing,
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 5.0,
            "megaliths": [
                {
                    "id": "menkaure_16course_granite_casing",
                    "name": "16 Lower Courses of Aswan Pink Granite Casing (~10,500 m3, ~3,500 blocks, rough outer bosses)",
                    "lithology": "aswan_granite",
                    "elevation_z_m": 15.5,
                    "count": 3500,
                    "unit_mass_low_kg": 4000.0,
                    "unit_mass_central_kg": 7200.0,
                    "unit_mass_high_kg": 14000.0,
                    "length_m": 2.0,
                    "width_m": 1.5,
                    "height_m": 1.0,
                    "clear_span_m": 0.0,
                    "enclosing_course_min": 1,
                    "enclosing_course_max": 22,
                    "dressed_face_fraction": 0.38,
                    "saw_fraction": 0.05,
                    "dressing_depth_cm": 1.2,
                    "source_id": "petrie_1883_lehner_1997_arnold_1991",
                }
            ],
            "quarries": [
                {
                    "id": "menkaure_giza_quarry",
                    "name": "Menkaure South Giza Quarry",
                    "lithology": "mokattam_limestone",
                    "distance_m": 300.0,
                    "elevation_below_base_m": 8.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 500.0,
                    "source_id": "lehner_1985",
                },
                {
                    "id": "aswan_granite",
                    "name": "Aswan Pink Granite Quarries",
                    "lithology": "aswan_granite",
                    "distance_m": 860000.0,
                    "elevation_below_base_m": 50.0,
                    "transport_mode": "river_plus_escarpment",
                    "max_working_face_m": 250.0,
                    "source_id": "klemm_2008",
                },
            ],
            "plateau": {
                "base_elevation_asl_m": 68.0,
                "nile_floodplain_asl_m": 17.5,
                "max_ramp_run_by_face_m": {"north": 450.0, "east": 450.0, "south": 600.0, "west": 600.0},
                "spoil_sinks_m3": {"menkaure_quarry_sink": 600000.0},
                "source_id": "lehner_1985",
            },
        },
        c_mk,
    )

    # 7. Baalbek Temple of Jupiter Podium (Lebanon, ~1st c. CE Roman — 800 t Trilithon!)
    c_bb, v_bb = _build_terrace_courses(
        base_side_m=65.0,
        height_m=13.5,
        n_courses=9,
        slope_deg=85.0,
        target_volume_m3=57000.0,
        blk_mass_kg=18000.0,
        blk_len_m=4.5,
        blk_wid_m=2.0,
    )
    _write_site(
        "baalbek-trilithon",
        {
            "site_id": "baalbek-trilithon",
            "name": "Baalbek Temple of Jupiter Podium (800 t Trilithon, ~1st c. CE)",
            "base_side_m": 65.0,
            "original_height_m": 13.5,
            "slope_deg": 85.0,
            "orientation_error_arcmin": 60.0,
            "base_leveling_spread_m": 0.05,
            "gross_volume_m3": v_bb,
            "bedrock_volume_fraction": _bounded(0.05, 0.10, 0.15, "fraction", "adam_1977_baalbek"),
            "internal_void_and_porosity_fraction": _bounded(
                0.03, 0.05, 0.08, "fraction", "adam_1977_baalbek"
            ),
            "core_density_kg_m3": _bounded(2500.0, 2600.0, 2680.0, "kg/m3", "rupprich_baalbek_limestone"),
            "casing_density_kg_m3": _bounded(2500.0, 2600.0, 2680.0, "kg/m3", "rupprich_baalbek_limestone"),
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 2.0,
            "regional_copper_annual_ceiling_t": 50.0,
            "regional_copper_stockpile_t": 200.0,
            "regional_timber_ceiling_arid_m3": 120000.0,
            "regional_fuel_ceiling_arid_kt": 250.0,
            "regional_forage_ceiling_kt": 40.0,
            "megaliths": [
                {
                    "id": "baalbek_trilithon",
                    "name": "Trilithon Limestone Monoliths (3 x ~800 t at z = 7 m)",
                    "lithology": "beqaa_limestone",
                    "elevation_z_m": 7.0,
                    "count": 3,
                    "unit_mass_low_kg": 750000.0,
                    "unit_mass_central_kg": 800000.0,
                    "unit_mass_high_kg": 860000.0,
                    "length_m": 19.1,
                    "width_m": 4.2,
                    "height_m": 3.6,
                    "clear_span_m": 0.0,
                    "enclosing_course_min": 5,
                    "source_id": "adam_1977_dai_baalbek",
                },
                {
                    "id": "baalbek_sub_trilithon",
                    "name": "Sub-Trilithon Podium Course Blocks (~350 t)",
                    "lithology": "beqaa_limestone",
                    "elevation_z_m": 3.5,
                    "count": 6,
                    "unit_mass_low_kg": 300000.0,
                    "unit_mass_central_kg": 350000.0,
                    "unit_mass_high_kg": 400000.0,
                    "length_m": 10.0,
                    "width_m": 4.0,
                    "height_m": 3.3,
                    "clear_span_m": 0.0,
                    "enclosing_course_min": 3,
                    "source_id": "adam_1977_dai_baalbek",
                },
            ],
            "quarries": [
                {
                    "id": "baalbek_hajar_al_hibla_quarry",
                    "name": "Baalbek SW Quarry (Hajar al-Hibla, slightly uphill/level with podium)",
                    "lithology": "beqaa_limestone",
                    "distance_m": 900.0,
                    "elevation_below_base_m": -2.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 400.0,
                    "source_id": "adam_1977_ruprechtsberger_1999",
                }
            ],
            "plateau": {
                "base_elevation_asl_m": 1170.0,
                "nile_floodplain_asl_m": 1170.0,
                "max_ramp_run_by_face_m": {"north": 500.0, "east": 500.0, "south": 900.0, "west": 900.0},
                "spoil_sinks_m3": {"beqaa_valley_fill": 800000.0},
                "source_id": "adam_1977_dai_baalbek",
            },
        },
        c_bb,
    )

    # 8. Puma Punku (Tiwanaku, Bolivia, ~600 CE — 131 t red sandstone slabs dragged 10 km!)
    c_pp, v_pp = _build_terrace_courses(
        base_side_m=139.0,
        height_m=5.0,
        n_courses=5,
        slope_deg=70.0,
        target_volume_m3=45000.0,
        blk_mass_kg=5000.0,
        blk_len_m=2.5,
        blk_wid_m=1.5,
    )
    _write_site(
        "tiwanaku-puma-punku",
        {
            "site_id": "tiwanaku-puma-punku",
            "name": "Puma Punku Terraced Platform (Tiwanaku, 131 t slabs, ~600 CE)",
            "base_side_m": 139.0,
            "original_height_m": 5.0,
            "slope_deg": 70.0,
            "orientation_error_arcmin": 30.0,
            "base_leveling_spread_m": 0.04,
            "gross_volume_m3": v_pp,
            "bedrock_volume_fraction": _bounded(
                0.55,
                0.65,
                0.75,
                "fraction",
                "vranich_2006",
                notes="Compacted earthen terraced mound comprises ~65% of volume; stone revetments & slabs ~35%.",
            ),
            "internal_void_and_porosity_fraction": _bounded(
                0.03, 0.05, 0.08, "fraction", "protzen_nair_2013"
            ),
            "core_density_kg_m3": _bounded(2300.0, 2400.0, 2550.0, "kg/m3", "protzen_nair_2013_sandstone"),
            "casing_density_kg_m3": _bounded(2550.0, 2650.0, 2750.0, "kg/m3", "protzen_nair_2013_andesite"),
            "granite_density_kg_m3": _bounded(2550.0, 2650.0, 2750.0, "kg/m3", "protzen_nair_2013_andesite"),
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 2.0,
            "regional_copper_annual_ceiling_t": 10.0,
            "regional_copper_stockpile_t": 40.0,
            "regional_timber_ceiling_arid_m3": 15000.0,
            "regional_fuel_ceiling_arid_kt": 120.0,
            "regional_forage_ceiling_kt": 20.0,
            "megaliths": [
                {
                    "id": "puma_punku_sandstone_slabs",
                    "name": "Red Sandstone Megalithic Platform Slabs (~131 t)",
                    "lithology": "red_sandstone",
                    "elevation_z_m": 3.0,
                    "count": 4,
                    "unit_mass_low_kg": 115000.0,
                    "unit_mass_central_kg": 131000.0,
                    "unit_mass_high_kg": 145000.0,
                    "length_m": 7.8,
                    "width_m": 5.2,
                    "height_m": 1.1,
                    "clear_span_m": 0.0,
                    "enclosing_course_min": 3,
                    "saw_fraction": 0.0,
                    "source_id": "protzen_nair_2013",
                },
                {
                    "id": "puma_punku_andesite_hblocks",
                    "name": "Precision-Cut Andesite H-Blocks (~0.6 t) & Monolithic Gateways (~10 t)",
                    "lithology": "tiwanaku_andesite",
                    "elevation_z_m": 4.0,
                    "count": 40,
                    "unit_mass_low_kg": 500.0,
                    "unit_mass_central_kg": 800.0,
                    "unit_mass_high_kg": 10000.0,
                    "length_m": 1.0,
                    "width_m": 0.99,
                    "height_m": 0.55,
                    "clear_span_m": 0.0,
                    "enclosing_course_min": 4,
                    "saw_fraction": 0.0,
                    "source_id": "protzen_nair_2013",
                },
            ],
            "quarries": [
                {
                    "id": "kimsachata_sandstone_quarry",
                    "name": "Kimsachata Red Sandstone Quarry (10 km South)",
                    "lithology": "red_sandstone",
                    "distance_m": 10000.0,
                    "elevation_below_base_m": 0.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 300.0,
                    "source_id": "vranich_2006_protzen_2013",
                },
                {
                    "id": "cerro_ccapia_andesite_quarry",
                    "name": "Cerro Ccapia / Copacabana Andesite Quarry (~90 km across Lake Titicaca)",
                    "lithology": "tiwanaku_andesite",
                    "distance_m": 90000.0,
                    "elevation_below_base_m": 38.0,
                    "transport_mode": "river_plus_escarpment",
                    "max_working_face_m": 200.0,
                    "source_id": "protzen_nair_2013",
                },
            ],
            "plateau": {
                "base_elevation_asl_m": 3850.0,
                "nile_floodplain_asl_m": 3812.0,
                "max_ramp_run_by_face_m": {"north": 800.0, "east": 800.0, "south": 800.0, "west": 800.0},
                "spoil_sinks_m3": {"altiplano_fill_basin": 500000.0},
                "source_id": "vranich_2006",
            },
        },
        c_pp,
    )

    # 9. Sacsayhuaman Cyclopean Walls (Cusco, Peru, ~1450 CE — 3 stepped zigzag tiers, ~120-128 t max!)
    c_sh, v_sh = _build_terrace_courses(
        base_side_m=120.0,
        height_m=12.0,
        n_courses=9,
        slope_deg=75.0,
        target_volume_m3=52000.0,
        blk_mass_kg=10000.0,
        blk_len_m=3.0,
        blk_wid_m=1.8,
    )
    _write_site(
        "cusco-sacsayhuaman",
        {
            "site_id": "cusco-sacsayhuaman",
            "name": "Sacsayhuaman Cyclopean Terrace Walls (Cusco, ~125 t max, ~1450 CE)",
            "base_side_m": 120.0,
            "original_height_m": 12.0,
            "slope_deg": 75.0,
            "orientation_error_arcmin": 90.0,
            "base_leveling_spread_m": 0.10,
            "gross_volume_m3": v_sh,
            "bedrock_volume_fraction": _bounded(0.20, 0.30, 0.40, "fraction", "protzen_1993"),
            "internal_void_and_porosity_fraction": _bounded(0.02, 0.04, 0.07, "fraction", "protzen_1993"),
            "core_density_kg_m3": _bounded(2500.0, 2620.0, 2700.0, "kg/m3", "protzen_1993_yucay_limestone"),
            "casing_density_kg_m3": _bounded(2500.0, 2620.0, 2700.0, "kg/m3", "protzen_1993_yucay_limestone"),
            "granite_density_kg_m3": granite_rho,
            "has_grand_gallery": False,
            "bedrock_knoll_max_z_m": 4.0,
            "regional_copper_annual_ceiling_t": 12.0,
            "regional_copper_stockpile_t": 45.0,
            "regional_timber_ceiling_arid_m3": 30000.0,
            "regional_fuel_ceiling_arid_kt": 150.0,
            "regional_forage_ceiling_kt": 25.0,
            "megaliths": [
                {
                    "id": "sacsayhuaman_cyclopean_monoliths",
                    "name": "Tier-1 Cyclopean Polygonal Limestone Bastion Monoliths (~90-128 t)",
                    "lithology": "yucay_limestone",
                    "elevation_z_m": 2.5,
                    "count": 18,
                    "unit_mass_low_kg": 85000.0,
                    "unit_mass_central_kg": 120000.0,
                    "unit_mass_high_kg": 128000.0,
                    "length_m": 8.5,
                    "width_m": 4.2,
                    "height_m": 3.5,
                    "clear_span_m": 0.0,
                    "enclosing_course_min": 2,
                    "saw_fraction": 0.0,
                    "source_id": "protzen_1993",
                }
            ],
            "quarries": [
                {
                    "id": "sacsayhuaman_local_outcrop",
                    "name": "Rodadero / Suchuna & Muyucmarca Limestone Outcrops (0.5-3 km)",
                    "lithology": "yucay_limestone",
                    "distance_m": 1500.0,
                    "elevation_below_base_m": 0.0,
                    "transport_mode": "overland",
                    "max_working_face_m": 450.0,
                    "source_id": "protzen_1993",
                }
            ],
            "plateau": {
                "base_elevation_asl_m": 3700.0,
                "nile_floodplain_asl_m": 3690.0,
                "max_ramp_run_by_face_m": {"north": 600.0, "east": 600.0, "south": 600.0, "west": 600.0},
                "spoil_sinks_m3": {"cusco_terrace_fill": 600000.0},
                "source_id": "protzen_1993",
            },
        },
        c_sh,
    )

    print("Generated 9 cross-site dossiers under evidence/sites/ successfully.")


if __name__ == "__main__":
    main()
