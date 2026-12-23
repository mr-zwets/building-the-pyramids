# What Was Fixed After the Four Reviews of `v4.15`

Written by Claude on 2026-12-23, for engine `v4.16`. The findings are in [the review](claude-review-v4.15.md); the decisions were written down [before the plans were run](v4.16-decisions.md).

## Effect

| Plan | `v4.15` | `v4.16` | `P90` | People | Verdict |
|---|---:|---:|---:|---:|---|
| Engineer, as drawn | 16.6 yr | 33.6 yr | 42.1 | 17,810 | Over its 27 years |
| Engineer with 9 m corner pads (not a new plan, only a test) | – | 25.3 yr | 31.8 | 17,982 | Conditional |
| Traditionalist | 18.7 yr | 26.9 yr | 33.2 | 14,899 | Conditional, 10% of shock runs on time |

- **The Engineer's result hangs on one metre of pad.** With one 3.0 m sledge length everywhere, two sledges no longer fit side by side on its 8 m pads. The plan was not changed.
- **The Traditionalist has no room left.** The scaffolding for its levers takes about 0.7 years more, which the engine does not charge. With it the plan needs 27.6 years.
- **The quarry decides.** Years for other quarry rates, everything else equal (m³ per worker-day; 0.19 is used):

| Rate | 0.07 | 0.13 | 0.19 | 0.26 | 0.35 |
|---|---:|---:|---:|---:|---:|
| Traditionalist | 56.7 | 34.4 | 26.9 | 22.6 | 19.5 |
| Engineer, 9 m pads | – | 31.6 | 25.3 | – | 19.2 (over its people limit) |

## Findings

| Finding | Outcome |
|---|---|
| Quarry and lifting compared as totals | Fixed: `engine2/schedule.py`, used by the simulator, `G7`, the granite deadline and the shock runs |
| Quarry rate and workers per metre | Changed together, by the merging rule: 0.35 to 0.19 and 1.05 to 1.5 |
| Empty sledges at corners | Fixed: 25% of a loaded turn where they have no place of their own (no source) |
| Crews without their own climb | Fixed on ramps where people pull: loaded trip, turns and walk back |
| Absurd plan passes | It is now rejected when it is loaded |
| Sledge length 3.0 and 2.2 m | One value, 3.0 m, also for the pad size |
| Split lever phase, repeated names, file order | Fixed |
| One ground ramp charged twice | Fixed: volumes equal; time within 0.1 yr |
| Peaks from different times, 100 shock runs | Fixed: busiest course; 10,000 runs |
| Channel stone lifted twice | Fixed |
| Elephants, worldview labour | Fixed; `pyramids eval` now shows the worldview verdict |
| Lanes narrower than a block, pads of any size, granite without a route | Fixed (`G2`) |
| Finished complex also uses quarry time | Added to the [calculation](../finished-complex.md) |
| Surge factor for granite crews | Not a load on the crew; documents corrected |
| Granite sizes against masses, 2D check not independent, stronger pull lowering speed, lever time without block mass | Not changed; reasons in the [decisions](v4.16-decisions.md) or listed as open |

## A hint in the other direction

Both plans now lay stone more slowly (77,000 to 96,000 m³ a year) than the Red Pyramid's dated blocks suggest for the same builders (100,000 to 161,000). No value was changed because of this. The engine may now be too strict, most likely on the quarry.

## Please check

1. `engine2/schedule.py`: may the quarry stockpile without limit, and does the head start (65% of ramp building) make sense?
2. `ramp_kinematics.py`, `_pad_places`: a place needs the sledge length plus 1.5 m, at least 3.5 m. This rule has no source and doubles the Engineer's time on the channel.
3. `supply.py`, peak headcount: which crews work at the same time?
4. The quarry sources. Is a median of two numbers for the rate good enough, and does 1.5 people per metre fit with it?
5. `gate_common.py`, `corner_pad_extra_m3`, and `g2_geometry.py`, `_granite_route_gap`.
6. Can you still build a plan that passes and should not?
7. Is anything now too strict?
