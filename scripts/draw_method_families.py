"""Draw the two README graphics as static SVG (docs/images/).

- method-families.svg: side views of the four Khufu method families, schematic but to scale for the
  pyramid outline, ramp grades and handover heights used by each family's representative plan.
- stone-by-height.svg: share of the masonry in each height band, computed from courses.csv.

The images carry no simulator results, so they do not go stale when the engine changes.

Usage: uv run python scripts/draw_method_families.py
"""

from __future__ import annotations

import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "docs" / "images"

H, B = 146.6, 115.2  # Khufu height and half-base, m
SCALE, X0, W, TOP, PANEL_H = 2.0, -190.0, 630, 162.0, 350
SKY, INK, GROUND = "#dff3f7", "#10262e", "#b9813a"
STONE, STONE_SHADE, STONE_DARK = "#f6dc94", "#e9c56c", "#d8a94a"
GRANITE, RAMP, PATH = "#c4263a", "#8a5a22", "#0b5a72"

Point = tuple[float, float]


def px(x: float) -> float:
    return round((x - X0) * SCALE, 1)


def py(z: float) -> float:
    return round((TOP - z) * SCALE, 1)


def half_width(z: float) -> float:
    return B * (1 - z / H)


def points(pts: list[Point]) -> str:
    return " ".join(f"{px(x)},{py(z)}" for x, z in pts)


def line(pts: list[Point], colour: str, width: float, extra: str = "") -> str:
    return f'<polyline points="{points(pts)}" fill="none" stroke="{colour}" stroke-width="{width}" {extra}/>'


def polygon(pts: list[Point], fill: str) -> str:
    return f'<polygon points="{points(pts)}" fill="{fill}"/>'


def label(x: float, z: float, text: str) -> str:
    return f'<text x="{px(x)}" y="{py(z)}" font-size="20">{text}</text>'


def pyramid() -> str:
    return polygon([(-B, 0), (0, H), (B, 0)], STONE) + polygon([(0, H), (B, 0), (62, 0)], STONE_SHADE)


def ground_and_granite() -> str:
    beams = "".join(
        f'<rect x="{px(-9)}" y="{py(z + 1.4)}" width="24" height="4" fill="{GRANITE}"/>'
        for z in (49, 52.5, 56, 59, 61.5)
    )
    return beams + f'<rect x="0" y="{py(0)}" width="{W}" height="{PANEL_H - py(0)}" fill="{GROUND}"/>'


def straight_ramp(grade: float, top: float, fill: str) -> str:
    x = -half_width(top)
    return polygon([(X0, 0), (X0, top - grade * (x - X0)), (x, top), (-B, 0)], fill)


def wrapping_path(grade: float, z0: float, z1: float, first_face: int, width: float) -> str:
    """A path climbing at `grade` around the four faces; dashed where it runs on the far side."""
    z, face, out = z0, first_face, ""
    while z < z1 - 0.5:
        rise = grade * 2 * half_width(z)
        end = min(z1, z + rise)
        a, b, k = half_width(z), half_width(end), (end - z) / rise
        if face % 4 == 0:
            out += line([(-a, z), (-a + (a + b) * k, end)], PATH, width)
        elif face % 4 == 2:
            out += line(
                [(a, z), (a - (a + b) * k, end)], PATH, width / 2, 'stroke-dasharray="7 7" opacity=".55"'
            )
        z, face = end, face + 1
    return out


def grand_gallery() -> str:
    return line([(45, 21.3), (1, 42.9)], GRANITE, 9) + line([(1, 42.9), (-5, 49)], GRANITE, 3)


def funicular() -> str:
    out = ""
    for i, x in enumerate((-34, -20, -6, 8)):
        out += line([(x, 2), (x * 0.62, 71)], PATH, 4)
        cx, cz = x * (0.72 if i % 2 else 0.9) - 3.5, 52 if i % 2 else 20
        fill = INK if i % 2 else STONE_DARK
        out += (
            f'<rect x="{px(cx)}" y="{py(cz)}" width="14" height="12" fill="{fill}" '
            f'stroke="{INK}" stroke-width="2"/>'
        )
    return out


def families() -> list[tuple[str, str]]:
    hatnub_x = -half_width(65)
    return [
        (
            "1. Ramp outside",
            straight_ramp(0.2, 65, STONE_DARK)
            + straight_ramp(0.12, 43, RAMP)
            + pyramid()
            + wrapping_path(0.12, 43, 132, 0, 8)
            + line([(X0, 65 - 0.2 * (hatnub_x - X0)), (hatnub_x, 65), (-6, 65)], GRANITE, 4)
            + label(-184, 72, "Granite ramp")
            + label(36, 122, "Wrapping ramp"),
        ),
        (
            "2. Ramp inside",
            straight_ramp(0.085, 49.6, RAMP)
            + pyramid()
            + wrapping_path(0.07, 49.6, 138, 0, 5)
            + grand_gallery()
            + label(38, 118, "Spiral tunnel")
            + label(-184, 72, "Lower ramp")
            + label(50, 14, "Grand Gallery"),
        ),
        (
            "3. Ramp in the edge",
            pyramid()
            + "".join(wrapping_path(0.12, 0, 138, i, 6) for i in range(4))
            + grand_gallery()
            + label(38, 118, "Four channels")
            + label(50, 12, "Grand Gallery"),
        ),
        (
            "4. Human counterweights",
            straight_ramp(0.094, 43, RAMP)
            + pyramid()
            + funicular()
            + "".join(wrapping_path(0.105, 71, 138, i, 5) for i in range(4))
            + line([(-72, 54.9), (-6, 64)], GRANITE, 5)
            + label(38, 118, "Edge channels")
            + label(24, 26, "Sledge tracks")
            + label(-184, 80, "Lower ramp"),
        ),
    ]


def svg(width: float, height: float, title: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {width} {height}" role="img" '
        f'font-family="Verdana, DejaVu Sans, sans-serif" fill="{INK}"><title>{title}</title>'
        f'<rect width="{width}" height="{height}" rx="14" fill="{SKY}"/>{body}</svg>\n'
    )


def legend(x: float, y: float) -> str:
    items = (
        (RAMP, "Ramp for ordinary blocks"),
        (PATH, "Path of the blocks (dashed: far side)"),
        (GRANITE, "Granite beams and their route"),
    )
    out = ""
    for i, (colour, text) in enumerate(items):
        cx = x + i * 420
        out += (
            f'<rect x="{cx}" y="{y - 13}" width="30" height="12" fill="{colour}"/>'
            f'<text x="{cx + 40}" y="{y}" font-size="19">{text}</text>'
        )
    return out


def draw_families() -> str:
    gap, head = 24, 44
    cell_w, cell_h = W + gap, PANEL_H + head + gap
    body = ""
    for i, (name, art) in enumerate(families()):
        x, y = gap + (i % 2) * cell_w, (i // 2) * cell_h
        body += (
            f'<text x="{x}" y="{y + 36}" font-size="26" font-weight="bold">{name}</text>'
            f'<svg x="{x}" y="{y + head}" width="{W}" height="{PANEL_H}" viewBox="0 0 {W} {PANEL_H}">'
            f"{art}{ground_and_granite()}</svg>"
        )
    body += legend(gap, 2 * cell_h + 14)
    return svg(
        2 * cell_w + gap, 2 * cell_h + 40, "Side views of four ways to raise the Great Pyramid's stone", body
    )


def draw_stone_by_height() -> str:
    path = ROOT / "evidence" / "sites" / "giza-khufu" / "courses.csv"
    with path.open(encoding="utf-8") as f:
        rows = [r for r in csv.DictReader(line for line in f if not line.startswith("#"))]
    cuts = [0.0, 43.0, 65.0, H]
    volume = [0.0, 0.0, 0.0]
    for r in rows:
        z0, z1 = float(r["z_bottom_m"]), float(r["z_top_m"])
        for i in range(3):
            lo, hi = max(z0, cuts[i]), min(z1, cuts[i + 1])
            if hi > lo:
                # Solid of the square section between lo and hi (bedrock core not deducted).
                a, b = 2 * half_width(lo), 2 * half_width(hi)
                volume[i] += (hi - lo) * (a * a + a * b + b * b) / 3
    share = [v / sum(volume) for v in volume]
    s, w, h = 2.4, 760.0, 380.0

    def at(x: float, z: float) -> Point:
        return round(w / 2 + x * s, 1), round(h - 14 - z * s, 1)

    body = ""
    for i, fill in enumerate((STONE, STONE_SHADE, STONE_DARK)):
        corners = [
            at(-half_width(cuts[i]), cuts[i]),
            at(-half_width(cuts[i + 1]), cuts[i + 1]),
            at(half_width(cuts[i + 1]), cuts[i + 1]),
            at(half_width(cuts[i]), cuts[i]),
        ]
        body += f'<polygon points="{" ".join(f"{x},{y}" for x, y in corners)}" fill="{fill}"/>'
        x, y = at(0, (18, 50.5, 76)[i])
        text = f"{share[i]:.0%} of the volume" if i == 0 else f"{share[i]:.0%}"
        body += f'<text x="{x}" y="{y}" font-size="20" text-anchor="middle">{text}</text>'
        x, y = at(-half_width(cuts[i + 1]) - 4, cuts[i + 1] - (0 if i < 2 else 6))
        body += f'<text x="{x}" y="{y}" font-size="17" text-anchor="end">{cuts[i + 1]:.0f} m</text>'
    return svg(w, h, "Most of the pyramid's volume is near the ground", body)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    for name, content in (
        ("method-families.svg", draw_families()),
        ("stone-by-height.svg", draw_stone_by_height()),
    ):
        (OUT / name).write_text(content, encoding="utf-8")
        print(f"wrote {OUT / name}")


if __name__ == "__main__":
    main()
