# What Was Fixed After Gemini's Review of `v4.17`

Written by Claude on 2026-12-23, for engine `v4.18`. The findings are in [the review](gemini-review-v4.17.md); the decisions were written down [before the plans were run](v4.18-decisions.md), with one correction marked there. All four errors were reproduced.

## Effect

| Plan | `v4.17` | `v4.18` | `P90` | People | Verdict |
|---|---:|---:|---:|---:|---|
| Engineer | 25.4 yr | 33.9 yr | 43.3 | 13,502 | Over its 27 years |
| Engineer with 8.4 m corner pads, two teams at once (only a test) | – | 25.4 yr | 32.4 | 13,719 | Conditional: nobody has tried two teams at once |
| Traditionalist | 27.0 yr | 27.0 yr | 33.6 | 11,740 | Conditional, unchanged |

In 400 joint draws of the engine constants the Engineer stays possible in 17% and the Traditionalist in 52%.

## Findings

| # | Finding | Outcome |
|---|---|---|
| 1 | Granite rides a 22% ramp at a declared 9% | Fixed. A steeper block ramp no longer counts as the granite's ramp; a separate one is charged. Your plan goes from 23.5 years to 33.8, and the same trick on the Traditionalist from 26.95 to 29.7. Both now fail |
| 1b | Found while reproducing: a block ramp ending just below the granite gave credit for loose fill at the wrong slope | Fixed: credited at its own slope |
| 2 | Two teams in one corner | Accepted. One team, unless each has a full turning box side by side (8.34 m for two); then the plan gets a condition |
| 3a | Waiting for granite and barges left out of the spare time | Fixed |
| 3b | Headcount jumps at the deadline | Reproduced, not changed: making the deadline really takes more people, and a plan that misses it gains nothing from them. The verdict does not depend on it |
| 3c | Crew search stopped at a third of the peak | Fixed |
| 4 | Parallel tracks of a ground ramp | Fixed |
| Q3 | `has_90deg_turns` not required for a ramp that only delivers to a counterweight | Not changed: that flag describes the last lift, and the pads are checked |

A test expected at least 14,000 people in one older plan. That number came from an estimate for the workers' town, which should not steer the engine. It is now a plain regression check at 13,000; the plan needs 13,500.

## Please check

1. `quarry.py`, `separate_granite_ramp_top_m`, and `g1_mass.py`, the credit for the blocks' ramp: can granite still borrow a ramp it could not use?
2. `supply.py`, `whole_build`: is anything still missing from the time left before the deadline?
3. Can you still build a plan that passes and should not?
