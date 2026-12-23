# Trace: levers for the blocks, a ramp for the granite

Made on 2026-12-23 by Claude, at the owner's request, as a fairer test of building with levers. It is not a Pharaoh Agent run and was not blind.

## The design in plain words

Every ordinary block goes up step by step with levers, on the north, east and west faces, from the first course to the last. A straight ramp on the south
side, 17 m wide and 65 m high, carries only the granite. The plan is baseline `07-herodotus-levers-only` with two changes, fixed before the first run:

1. The granite route is copied unchanged from `2026-12-22-mode-a-engineer`.
2. Levers use three faces instead of four, because the ramp covers the south one.

Workforce (35,000), time limit (27 years) and quarry settings are those of the baseline. The design was run once and not tuned.

## Result (first run on `v4.9`; same times on `v4.10`)

`BUDGET_EXCEEDED` at the central lever time: 41.5 years against 27. Nothing physical blocks it.

| Minutes per lever step | 3.7 | 15 | 20 | 25 | 30 | 45 (central) | 90 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Years | 18.5 | 18.5 | 20.0 | 24.3 | 28.6 | 41.5 | 80.2 |

- It fits in 27 years up to **28.1 minutes** per step. Below about 18 minutes the quarry sets the pace, not the levers.
- With random delays, 93% of runs finish in time at 20 minutes and 27% at 25.
- Lever stations are limited by room along the faces up to about 37 m, and by people above that.
- Conditions: levers work from steps far shallower than they need (0.43 m at the narrowest, against 1.26 m), and fuel use is 145 kt against a ceiling of 140.

## Simulator Audit & Loophole Disclosure

- **Headcount, fixed in `v4.10`.** On `v4.9` `src/pyramids/engine1/g6_throughput.py` reserved 14 people per step for each lever lane but reported 45% of them: 8,734 on the
  levers and 18,373 on site. The corrected figures are 19,250 and 33,029, close to the 35,000 cap. Times did not change.
- **Shallow steps are only a condition.** No course has a step as deep as its block, taking blocks as cubes. We first wrote that the step is less than half the block's depth in 9 of
  the 210 courses. **Corrected on 2026-12-23:** that depends on the block shape: 15 courses for cubes, 140 for a square footprint, 175 for the code's default width of 1.30 m. The square footprint is the one our block masses were generated from. Such blocks could not balance on the step. The staging this needs is neither designed nor charged.
- **Lanes in the plan are ignored.** For levers the engine works out the number of stations itself, one per 16 m of face.

## Modeling Dissent & Feedback Box

- The central lever time of 45 minutes is a judgement. The verdict flips inside the measured range, so the central verdict should not be quoted alone.
- The timed trials used 6 to 10 people per station, not 14. Smaller crews would allow more stations above 37 m.
- Blocks of the first course are charged a lever step although they lie on the ground.
- One lever time is used for all blocks, although they get lighter and thinner towards the top.

## Reproduce

`uv run python scripts/lever_time_limits.py` and
`uv run pyramids eval plans/agent-runs/2026-12-23-levers-granite-ramp/plan.yaml --micro-des --shocks 100`
