"""Does the Dreamer's swing reach its angle with friction in one or two sets of joints? (v4.11)

The platform hangs level on parallel hangers, so it turns at both ends of them. Integrates the motion directly.
Run: uv run python scripts/swing_two_joints.py
"""

from __future__ import annotations

import math

G = 9.793


def swing(force_n: float, joints: int, mu: float = 0.2) -> str:
    """The plan's 5 t stage: 4.5 m hangers, 24 people pushing at 1.2 m, 45 degrees needed."""
    mass, length, people, arm, pin_r = 5600.0, 4.5, 24, 1.2, 0.12
    dt, goal, push_speed = 0.001, math.radians(45.0), 2.5
    angle, rate, t, side = 0.02, 0.0, 0.0, -1.0
    peaks: list[float] = []

    def accel(a: float, w: float) -> float:
        tension = mass * G * math.cos(a) + mass * length * w * w
        push = people * force_n * max(0.0, 1.0 - abs(w) * arm / push_speed)
        torque = side * (push * arm - joints * mu * tension * pin_r)
        return (torque - mass * G * length * math.sin(a)) / (mass * length**2)

    while t < 900.0:
        mid = rate + accel(angle, rate) * dt / 2
        new_rate = rate + accel(angle + rate * dt / 2, mid) * dt
        angle += mid * dt
        t += dt
        if abs(angle) >= goal:
            return f"45 deg after {t:.0f} s"
        if new_rate * rate < 0.0:
            side = -1.0 if angle > 0.0 else 1.0
            peaks.append(abs(angle))
            if len(peaks) > 60 and peaks[-1] - peaks[-21] < 1e-4:
                break
        rate = new_rate
    return f"stalls at {math.degrees(peaks[-1]):.1f} deg"


if __name__ == "__main__":
    for force in (120.0, 190.0, 240.0, 300.0):
        print(f"{force:.0f} N: one set {swing(force, 1)}; two sets {swing(force, 2)}")
    print(f"190 N, two sets, joint friction 0.1: {swing(190.0, 2, mu=0.1)}")
