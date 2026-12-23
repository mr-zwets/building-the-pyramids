"""Predict measured hauling jobs with the engine's own force, crew and speed rules.

Run before any outcome is opened. Conditions a source does not report are filled with the ranges stated here.
"""

from __future__ import annotations

import hashlib
import json
import math
from pathlib import Path
from typing import Literal

from pyramids.core.loaders import load_primitives, repo_root
from pyramids.core.schemas import BoundedValue

CORNERS: tuple[Literal["optimistic", "central", "pessimistic"], ...] = (
    "optimistic",
    "central",
    "pessimistic",
)
FLAT = (0.0, 0.0, 0.03)  # slope not reported, ground described as roughly level
PRIMS = load_primitives()
SLEEPERS = "timber sleepers, lubricated"
ROLLERS = "wooden rollers"
SAND = "dry sand"
Triple = tuple[float, float, float]


def friction(surface: str) -> Triple:
    if surface == ROLLERS:
        return (0.08, 0.11, 0.15)  # ramp_kinematics._effective_mu_k, rolling_wood
    band = PRIMS.sledge_mu_k_dry_sand if surface == SAND else PRIMS.sledge_mu_k_tafla_sleepers
    return (band.pick("optimistic"), band.pick("central"), band.pick("pessimistic"))


def pull_n(mass: Triple, slope: Triple, mu: Triple) -> Triple:
    out = [
        m * PRIMS.gravity_m_s2.central * (math.sin(math.atan(s)) + f * math.cos(math.atan(s)))
        for m, s, f in zip(mass, slope, mu, strict=True)
    ]
    return (out[0], out[1], out[2])


def crew(force: Triple) -> Triple:
    out = [math.ceil(f / PRIMS.human_sustained_pull_n.pick(c)) for f, c in zip(force, CORNERS, strict=True)]
    return (out[0], out[1], out[2])


def speed_m_s(force: Triple, haulers: int, slope: Triple) -> Triple:
    """Slowest, central and fastest, with the engine's walking-speed cap and power balance."""
    ec = PRIMS.engine
    caps = (ec.max_haul_speed_m_s.high, ec.max_haul_speed_m_s.central, ec.max_haul_speed_m_s.low)
    v = [
        min(
            cap,
            PRIMS.human_sustained_power_w.pick(c)
            / max(
                f / haulers
                + ec.hauler_body_mass_kg.central * PRIMS.gravity_m_s2.central * math.sin(math.atan(s)),
                60.0,
            ),
        )
        for f, c, s, cap in zip(force, CORNERS, slope, caps, strict=True)
    ]
    return (v[2], v[1], v[0])


def build() -> list[dict[str, object]]:
    rows: list[dict[str, object]] = []

    def add(case: str, quantity: str, unit: str, band: Triple, note: str = "") -> None:
        rows.append(
            {
                "case": case,
                "quantity": quantity,
                "unit": unit,
                "low": round(band[0], 3),
                "central": round(band[1], 3),
                "high": round(band[2], 3),
                "informative": band[2] <= 4.0 * band[0],
                "note": note,
            }
        )

    h02: Triple = (41_000.0, 41_000.0, 41_000.0)
    for sub, s in (("up", 0.05), ("down", -0.05)):
        f = pull_n(h02, (s, s, s), friction(SLEEPERS))
        add(
            f"H02/{sub}",
            "haulers",
            "people",
            crew(f),
            "greased timber rails; nearest engine surface is sleepers",
        )

    h09: Triple = (16_000.0, 17_200.0, 18_000.0)  # 14 t block + 2.0/3.2/4.0 t sledge
    for sub, surface, note in (
        ("a", SAND, "engine has no bare-soil value; dry sand used"),
        ("b", SLEEPERS, "engine has no dry-timber value; lubricated sleepers used"),
        ("c", SLEEPERS, ""),
        ("d", ROLLERS, ""),
    ):
        add(f"H09/{sub}", "haulers", "people", crew(pull_n(h09, FLAT, friction(surface))), note)
    r, sand = friction(ROLLERS), friction(SAND)
    add(
        "H09/d:a",
        "pull on rollers / pull on ground",
        "ratio",
        (r[0] / sand[2], r[1] / sand[1], r[2] / sand[0]),
    )

    stone: Triple = (11_000.0, 11_000.0, 11_000.0)
    add(
        "H04",
        "pullers, best conditions",
        "people",
        crew(pull_n(stone, FLAT, friction(ROLLERS))),
        "mass is doubtful",
    )
    ucl: Triple = (1_000.0, 1_100.0, 1_200.0)
    ucl_f = pull_n(ucl, FLAT, friction(SLEEPERS))
    add("H08", "haulers", "people", crew(ucl_f), "log surface; engine has no dry-timber value")
    japan_mu: Triple = (friction(SLEEPERS)[0], friction(SLEEPERS)[1], sand[2])
    japan: Triple = (140_600.0, 140_600.0, 161_500.0)
    add(
        "H07",
        "haulers",
        "people",
        crew(pull_n(japan, FLAT, japan_mu)),
        "surface unknown: sleepers to dry sand",
    )

    for sub, m in (("stoneboat", 556.0), ("tongs", 476.0), ("choker", 476.0)):
        f = pull_n((m, m, m), FLAT, sand)
        add(
            f"H10/{sub}",
            "mean pull",
            "N",
            f,
            "engine has no forest-soil value; dry sand used, hitch angle ignored",
        )

    block: Triple = (4_200.0, 4_200.0, 4_200.0)
    block_f = pull_n(block, FLAT, friction(ROLLERS))
    add(
        "H11",
        "speed with 30 people",
        "m/s",
        speed_m_s(block_f, 30, FLAT),
        "engine has no roller-carrying time",
    )
    add("H11", "haulers needed", "people", crew(block_f), "30 were present")

    hill: Triple = (0.03, 0.07, 0.15)
    v = speed_m_s(pull_n((90.0, 100.0, 110.0), hill, sand), 4, hill)
    minutes: Triple = (995.0 / v[2] / 60.0, 995.0 / v[1] / 60.0, 995.0 / v[0] / 60.0)
    add(
        "H12",
        "time for 995 m, 4 people",
        "min",
        minutes,
        "slope assumed 3/7/15%; dry sand for soil; no rests",
    )
    return rows


def build_building() -> list[dict[str, object]]:
    """The six building cases the engine has a matching work rate for. A3 and E2 have none."""
    rows: list[dict[str, object]] = []
    ec = PRIMS.engine

    def add(case: str, quantity: str, unit: str, band: Triple, note: str) -> None:
        rows.append(
            {
                "case": case,
                "quantity": quantity,
                "unit": unit,
                "low": round(band[0], 3),
                "central": round(band[1], 3),
                "high": round(band[2], 3),
                "informative": band[2] <= 4.0 * band[0],
                "note": note,
            }
        )

    # A1: 3 cm removed (the engine's default dressing depth) by pounding; a face is 0.25 x 0.30 m
    pound = PRIMS.dolerite_pound_granite_cm3_per_hr
    for quantity, faces in (("time for one dressed face", 1.0), ("time for three faces", 3.0)):
        cm3 = faces * 25.0 * 30.0 * 3.0
        hours: Triple = (cm3 / pound.high, cm3 / pound.central, cm3 / pound.low)
        add("A1", quantity, "h", hours, "andesite as granite; edges ignored")

    rate = PRIMS.limestone_quarry_m3_per_worker_day
    yd3 = 0.764555
    days: Triple = (yd3 / rate.high, yd3 / rate.central, yd3 / rate.low)
    add(
        "A2/dimension",
        "labour per cubic yard, all trades",
        "days",
        days,
        "limestone rate for gneiss; no powder",
    )
    add("A2/rubble", "labour per cubic yard, all trades", "days", days, "the engine has one rate for both")

    loose = ec.earthwork_loose_m3_per_worker_day
    turfs: Triple = (loose.low / 0.0194 / 10.0, loose.central / 0.0194 / 10.0, loose.high / 0.0194 / 8.0)
    add("B1", "turfs cut, moved and placed", "per man-hour", turfs, "8 to 10 h day assumed")
    gang: Triple = (14.0 * loose.low, 14.0 * loose.central, 14.0 * loose.high)
    add("B2", "daily volume of the gang of 14", "m3/day", gang, "the engine ignores haul length")
    v = ec.max_haul_speed_m_s
    trip: Triple = (2 * 63.4 / v.high / 60.0, 2 * 63.4 / v.central / 60.0, 2 * 63.4 / v.low / 60.0)
    add("B2", "round trip", "min", trip, "walking only, at the engine's top speed; no loading")

    laid = ec.earthwork_masonry_m3_per_worker_day
    wall: Triple = (19.0 * laid.low, 19.0 * laid.central, 19.0 * laid.high)
    add("C2", "masonry laid per day by the gang of 19", "m3/day", wall, "10 h day")

    # g6_throughput: one lever step 1800 s, scaled by worker power; 1500 s to place a block
    ref = PRIMS.human_sustained_power_w.central
    lift = [30.0 * (0.65 + 0.35 * ref / PRIMS.human_sustained_power_w.pick(c)) for c in CORNERS]
    add("D2", "time to lift 0.75 m", "min", (lift[0], lift[1], lift[2]), "engine: one course step, any mass")
    total: Triple = (lift[0] + 25.0 * 0.85, lift[1] + 25.0, lift[2] + 25.0 * 1.20)
    add("D2", "time to lift and place", "min", total, "")
    return rows


def build_held_out() -> list[dict[str, object]]:
    """The final test. E1 and the calendar time of C1 depend on tides and cannot be expressed."""
    rows: list[dict[str, object]] = []
    ec = PRIMS.engine
    g = PRIMS.gravity_m_s2.central

    def bounds(value: BoundedValue) -> Triple:
        return (value.pick("optimistic"), value.pick("central"), value.pick("pessimistic"))

    def add(case: str, quantity: str, unit: str, band: Triple, note: str = "") -> None:
        rows.append(
            {
                "case": case,
                "quantity": quantity,
                "unit": unit,
                "low": round(band[0], 3),
                "central": round(band[1], 3),
                "high": round(band[2], 3),
                "informative": band[2] <= 4.0 * band[0],
                "note": note,
            }
        )

    def people(mass: Triple, slope: Triple, mu: BoundedValue, pull: BoundedValue, share: Triple) -> Triple:
        force, one = pull_n(mass, slope, bounds(mu)), bounds(pull)
        out = [float(math.ceil(f / (p * s))) for f, p, s in zip(force, one, share, strict=True)]
        return (out[0], out[1], out[2])

    burst, hours = PRIMS.human_peak_pull_n, PRIMS.human_sustained_pull_n
    mixed: Triple = (1.0, 0.915, 0.83)
    adults: Triple = (1.0, 1.0, 1.0)
    moai: Triple = (10_000.0, 11_000.0, 12_000.0)
    ladder: Triple = (0.08, 0.08, 0.08)
    walk: Triple = (ec.max_haul_speed_m_s.low, ec.max_haul_speed_m_s.central, ec.max_haul_speed_m_s.high)
    add(
        "H01/a",
        "haulers",
        "people",
        people(moai, FLAT, PRIMS.roller_mu_on_rails, burst, mixed),
        "roller tenders not counted",
    )
    add("H01/a", "speed", "m/s", walk, "roller handling not modelled")
    add("H01/b", "haulers", "people", people(moai, FLAT, PRIMS.timber_mu_k_dry, burst, mixed))
    add("H01/b", "friction coefficient", "ratio", bounds(PRIMS.timber_mu_k_dry))
    add(
        "H01/c",
        "haulers",
        "people",
        people(moai, ladder, PRIMS.sledge_mu_k_tafla_sleepers, burst, mixed),
        "wet rungs",
    )
    add("H01/c", "time for 20 m", "s", (20 / walk[2], 20 / walk[1], 20 / walk[0]), "without pauses")
    for name, kg in (("A", 3000.0), ("B", 1000.0)):
        for ground in ("gravel", "asphalt"):
            share = mixed if name == "A" and ground == "gravel" else adults
            n = people((kg, kg, kg), FLAT, PRIMS.roller_mu_on_ground, burst, share)
            add(f"H03/{name}-{ground}", "pullers", "people", n, "children pulled; adults assumed")
    rough: Triple = (0.0, 0.02, 0.05)
    for name, kg in (("Anakalang", 10_000.0), ("Wainyapu", 5_000.0)):
        load: Triple = (kg, 1.1 * kg, 1.2 * kg)
        n = people(load, rough, PRIMS.roller_mu_on_ground, hours, adults)
        add(f"H05/{name}", "people pulling", "people", n, "slope assumed 0/2/5%; ceremonial crew")
    naga: Triple = (14_600.0, 14_600.0, 14_600.0)
    n = people(naga, (0.0, 0.03, 0.08), PRIMS.sledge_mu_k_ground, hours, adults)
    add("H06", "people", "people", n, "slope assumed 0/3/8%; ceremonial crew")
    add(
        "H06",
        "duration",
        "h",
        (3000 / walk[2] / 3600, 3000 / walk[1] / 3600, 3000 / walk[0] / 3600),
        "no pauses",
    )

    loose = ec.earthwork_loose_m3_per_worker_day
    dug: Triple = (loose.low, loose.central, loose.high)
    add(
        "B3/1", "loam per worker-day, diggers and carriers", "m3/day", dug, "the engine ignores haul and lift"
    )
    add(
        "B3/2", "loam per worker-day, diggers and carriers", "m3/day", dug, "the engine ignores haul and lift"
    )
    for case, stones in (("C1/1", 400), ("C1/2", 136)):
        h = stones * 1500.0 / 2.0 / 3600.0
        add(case, "building time with two cranes", "h", (0.85 * h, h, 1.2 * h), "25 min per block and crane")

    # Lever inching: g5_traction, leverage 8/6/4 at 85% efficiency, at least 8 people
    lard, one = bounds(PRIMS.timber_mu_k_greased), bounds(burst)
    for name, s in (("steepest", 0.25), ("level", 0.0)):
        f = [12_800.0 * g * (math.sin(math.atan(s)) + mu * math.cos(math.atan(s))) for mu in lard]
        c = [
            float(max(8, math.ceil(x / (p * ma * 0.85)))) for x, p, ma in zip(f, one, (8, 6, 4), strict=True)
        ]
        add(f"D1/{name}", "people on levers", "people", (c[0], c[1], c[2]), "lever length not reported")
    climb = 16.8 / 0.05 * 42.0 / 3600.0
    frac = ec.shift_productive_frac_1shift
    add(
        "D1",
        "climb time",
        "h",
        (climb / frac.high, climb / frac.central, climb / frac.low),
        "turn at the top excluded",
    )
    return rows


def main() -> None:
    jobs = (
        ("hauling", "v4.5", "correction", build),
        ("building", "v4.5", "correction", build_building),
        ("held-out", "v4.6", "held out", build_held_out),
    )
    for name, version, group, rows in jobs:
        out: Path = repo_root() / f"evidence/real-cases/{name}-predictions-{version}.json"
        if out.exists():
            print(f"{out.name} exists: predictions are written once and never overwritten")
            continue
        text = json.dumps({"engine_version": version, "set": group, "predictions": rows()}, indent=2) + "\n"
        out.write_text(text, encoding="utf-8")
        print(out.name, "sha256", hashlib.sha256(text.encode()).hexdigest())


if __name__ == "__main__":
    main()
