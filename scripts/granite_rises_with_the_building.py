"""Rough sums for an idea by Astra: the granite beams lie on the pyramid from the start and rise with it.

    uv run python scripts/granite_rises_with_the_building.py

Hand calculation, not a simulation. Every input marked (guess) has no source.
"""

from __future__ import annotations

import math

G = 9.81
BEAMS = 43
BEAM_KG = 70_000.0  # the heaviest are usually put at 60 to 80 t
LIFT_M = 0.05  # per bite of the levers (guess)
POINTS = 8  # levers per beam (guess)
RATIO = 10.0  # long arm to short arm (guess)
PUSH_N = 500.0  # a person leaning on a lever for a moment (guess)
PAD_M2 = 0.16  # packing under each point (guess)
YEARS, DAYS = 6.0, 300.0  # until the deck passes the chamber (guess, from the four main plans)
BASE_M, HEIGHT_M = 230.4, 146.6


def deck_m2(z_m: float) -> float:
    return (BASE_M * (1.0 - z_m / HEIGHT_M)) ** 2


def main() -> None:
    weight = BEAM_KG * G
    people = math.ceil(weight / RATIO / PUSH_N)
    print(
        f"People on the levers for one beam: {people} at {POINTS} points of {weight / POINTS / 1000:.0f} kN"
    )
    print(f"Pressure under the packing: {weight / POINTS / PAD_M2 / 1e6:.2f} MPa")
    for z in (43.0, 61.0):
        bites = z / LIFT_M
        print(
            f"To {z:.0f} m: {bites:.0f} bites per beam, {BEAMS * bites / (YEARS * DAYS):.0f} a day for all beams; "
            f"room for the beams {BEAMS * 10.0 * 5.5:.0f} of {deck_m2(z):.0f} m2"
        )


if __name__ == "__main__":
    main()
