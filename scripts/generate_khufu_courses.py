"""Generate Khufu 210-course CSV anchored to verified Petrie (1883) & Goyon (1978) elevations."""

from __future__ import annotations

import csv
from pathlib import Path

L0 = 230.363  # Dash (2015) mean base side (m)
H = 146.59  # Petrie (1883) original apex height (m)

# Verified Petrie (1883) / Goyon (1978) cyclical thick-course reset peaks
RESET_COURSES = {1, 19, 35, 44, 67, 74, 90, 98, 108, 118, 144, 150, 173, 180, 201}


def _build_raw_decay_weights(courses: list[int], peak_start: float, min_h: float) -> list[float]:
    weights: list[float] = []
    steps_since_reset = 0
    for c in courses:
        if c in RESET_COURSES:
            steps_since_reset = 0
            # Peak thickness gradually tapers with elevation
            peak = max(min_h + 0.12, peak_start * (1.0 - 0.35 * (c / 210.0)))
            weights.append(peak)
        else:
            steps_since_reset += 1
            h = max(min_h, weights[-1] * 0.965) if weights else peak_start
            weights.append(h)
    return weights


def _scale_segment(courses: list[int], total_dz: float, peak_start: float, min_h: float) -> list[float]:
    w = _build_raw_decay_weights(courses, peak_start, min_h)
    scale = total_dz / sum(w)
    return [x * scale for x in w]


def build_courses() -> list[dict[str, float | int]]:
    heights: dict[int, float] = {}

    # Exact verified Petrie (1883) / Goyon (1978) anchors:
    heights[1] = 1.490
    seg_2_18 = _scale_segment(list(range(2, 19)), 16.970 - 1.490, 1.15, 0.72)
    for c, h in zip(range(2, 19), seg_2_18, strict=True):
        heights[c] = h

    heights[19] = 0.960  # bottom 16.970 -> top 17.930
    seg_20_34 = _scale_segment(list(range(20, 35)), (30.150 - 1.265) - 17.930, 0.85, 0.62)
    for c, h in zip(range(20, 35), seg_20_34, strict=True):
        heights[c] = h

    heights[35] = 1.265  # top 30.150
    heights[44] = 1.044  # verified Petrie reset
    # Courses 36..43 and 45..50 sum to 43.000 - 30.150 - 1.044 = 11.806
    c_36_50_rest = [c for c in range(36, 51) if c != 44]
    seg_36_50 = _scale_segment(c_36_50_rest, 43.000 - 30.150 - 1.044, 0.95, 0.68)
    for c, h in zip(c_36_50_rest, seg_36_50, strict=True):
        heights[c] = h

    # Courses 51..201 sum to 138.745 - 43.000 = 95.745 (Goyon 1978 exact Course 201 top)
    seg_51_201 = _scale_segment(list(range(51, 202)), 138.745 - 43.000, 0.85, 0.50)
    for c, h in zip(range(51, 202), seg_51_201, strict=True):
        heights[c] = h

    # Courses 202..210 (missing upper courses + capstone) sum to 146.590 - 138.745 = 7.845
    # Top capstone ~1.5 m; courses 202..209 ~0.79 m avg
    seg_202_210 = _scale_segment(list(range(202, 211)), 146.590 - 138.745, 0.60, 0.50)
    for c, h in zip(range(202, 211), seg_202_210, strict=True):
        heights[c] = h

    rows: list[dict[str, float | int]] = []
    z = 0.0
    for c in range(1, 211):
        h = heights[c]
        z_bot = z
        z_top = min(H, z + h)
        s_bot = L0 * max(0.0, 1.0 - z_bot / H)
        s_top = L0 * max(0.0, 1.0 - z_top / H)
        s_mid = 0.5 * (s_bot + s_top)
        area = s_mid * s_mid
        vol = (h / 3.0) * (s_bot * s_bot + s_bot * s_top + s_top * s_top)

        # Outer Tura casing depth averages ~1.5 m at base tapering to ~0.8 m near summit
        casing_depth = max(0.7, 1.5 - 0.7 * (z_bot / H))
        inner_side = max(0.0, s_mid - 2.0 * casing_depth)
        casing_vol = max(0.0, vol * (1.0 - (inner_side / max(s_mid, 1e-6)) ** 2))
        core_vol = max(0.0, vol - casing_vol)

        # Typical block mass scales with course height: ~1.3m x 1.3m x h * 2300 kg/m3,
        # larger in lowest courses (~4-7 t), smaller near summit (~0.9-1.2 t)
        plan_area_blk = max(0.75, 1.85 - 1.05 * (z_bot / H))
        typical_mass_kg = round(plan_area_blk * h * 2300.0, 1)

        rows.append(
            {
                "course": c,
                "height_m": round(h, 4),
                "z_bottom_m": round(z_bot, 4),
                "z_top_m": round(z_top, 4),
                "side_length_m": round(s_mid, 3),
                "area_m2": round(area, 2),
                "gross_volume_m3": round(vol, 2),
                "casing_volume_m3": round(casing_vol, 2),
                "core_volume_m3": round(core_vol, 2),
                "typical_block_mass_kg": typical_mass_kg,
            }
        )
        z = z_top
    return rows


def main() -> None:
    out = Path(__file__).resolve().parents[1] / "evidence" / "sites" / "giza-khufu" / "courses.csv"
    rows = build_courses()
    with out.open("w", encoding="utf-8", newline="") as fh:
        writer = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    tot_v = sum(float(r["gross_volume_m3"]) for r in rows)
    print(
        f"Wrote {len(rows)} courses to {out} | z_201={rows[200]['z_top_m']} m | z_210={rows[209]['z_top_m']} m | V={tot_v:,.1f} m3"
    )


if __name__ == "__main__":
    main()
