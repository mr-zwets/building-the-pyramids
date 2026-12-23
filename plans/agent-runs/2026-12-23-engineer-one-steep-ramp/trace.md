# Pharaoh 2, the Engineer: one steep stone ramp, then an open channel round the top

> **Note by Claude, 2026-12-23.** On `v4.26` this plan is blocked as drawn: its open road cuts into itself near the top, because corner pads are level. A [repaired version](../2026-12-23-engineer-one-steep-ramp-repaired/trace.md) is possible.

Site giza-khufu, sandbox, 2560 BCE, dry climate, 27-year limit. Engine v4.20, commit 7f22376. Final plan: `plan.yaml` (test name `t16`).

## 1. What limits building at each height (`limits.py`, no plan evaluated)

Straight lane 3.4 m wide, wet clay track (friction 0.18), 120 N per hauler, one 8.5-hour shift, 300 days.

| Height | Side | Mean block | Blocks per metre of height | Crew at 10% / 23% slope | Blocks per lane per day at 10% / 23% | Deck can set per day |
|---:|---:|---:|---:|---:|---:|---:|
| 3 m | 227 m | 5.0 t | 13,100 | 114 / 163 | 156 / 89 | 19,900 |
| 18 m | 203 m | 3.8 t | 23,000 | 87 / 124 | 179 / 104 | 15,900 |
| 52 m | 150 m | 2.2 t | 21,300 | 51 / 73 | 221 / 132 | 8,600 |
| 79 m | 107 m | 2.1 t | 11,600 | 48 / 68 | 228 / 138 | 4,400 |
| 103 m | 68 m | 1.4 t | 7,100 | 33 / 46 | 250 / 157 | 1,800 |
| 127 m | 31 m | 1.4 t | 1,400 | 33 / 47 | 248 / 158 | 350 |
| 136 m | 17 m | 1.1 t | 590 | 26 / 37 | 265 / 167 | 100 |

- **Quarry.** Core stone alone takes 28 / 18 / 13 / 11 / 9 years with 1 to 5 working levels in the quarry. Each 100,000 m3 of ramp stone adds about 0.4 years at five levels. This is the first limit.
- **Ramp.** Its stone grows with height squared, and is about 40% less at 23% than at 15%. A 23% slope needs about 45% more people per block, for half the distance.
- **Corners.** A turn plus clearing it takes about 150 to 200 s, about as long as the gap between teams on a straight lane. A corner fits one team, so a straight ramp gains by adding lanes and a winding one does not.
- **Deck.** Never the limit below 130 m.
- **Granite.** A 60 t beam at 23% needs 1,946 people pulling steadily; there is rope room for about 946. Pulling in heaves from chocks needs about 705, which fits.

**What this chose:** short, steep, straight and wide for the 97% of the stone below 101 m and for all granite. Its foot ends 365 m from the base, about 97 m into the quarry area. Above 101 m little stone is left, and a ramp that high costs too much stone, so one lane winds up in a channel left open in the pyramid's edge.

## 2. The design

| Part | Courses | Height | Details |
|---|---|---|---|
| Steep south ramp | 1-137 | 0-101 m | Slope 22.75%, solid dry-laid stone, steps and posts along the sides, 5 lanes up and 1 down of 4.3 m, 25.8 m wide, 579,500 m3 |
| Open edge channel | 138-200 | 101-138 m | One channel, slope 15.5%, one lane up and one down of 3.2 m, corner pads 5.7 m, filled in from the top down afterwards |
| Levers | 201-210 | 138-147 m | South face only |
| Granite | | 43-64.5 m | On the same ramp while it is 65 m high; whole width; 22 ropes of 0.08 m; pulled in heaves, chocked between |

No ramp rests on the sloping face, so no bond with the face is assumed. There are no draft animals, second shift, novel machine or water lift.

## 3. Result

| | |
|---|---|
| Verdict | CONDITIONAL, no failed gate |
| Years | 16.8 base; P50 20.8 and P90 23.9 (100 runs); P50 20.7 and P90 24.5 (10,000 runs, 98% on time) |
| People | 18,530 at the peak (limit declared 25,000) |
| Temporary fill | 580,570 m3, of which 579,500 m3 quarried stone |
| Robustness, 400 draws | 54.5% keep the same kinds of condition; 96% stay possible; 99.5% finish within 27 years |
| Survival of the 3 x 3 input box | 44%; the all-pessimistic corner adds 21 years |

**Conditions**
1. A dry stone ramp 101 m high is checked as one rigid block. Bulging and settlement are not checked.
2. In the channel, a crew of 56 (21 m long) is longer than the 5.7 m pad. Turning is not measured.
3. Levers near the tip need scaffolding that is not designed.

**Margins that are thin**
- Stone from the main quarry: 3.07M m3 needed plus 0.14M m3 under the ramp, against 2.76M (central) and 3.31M (high). It relies on the upper part of the range, 3% below its end.
- Channel road width at course 200: 5% spare.

### Time against assumptions: the trade-off

| Change | Base | P50 | P90 |
|---|---:|---:|---:|
| Final plan | 16.8 | 20.7 | 24.5 |
| 4 quarry levels instead of 5 (100 runs) | 19.1 | 23.0 | 25.7 |
| 3 quarry levels (100 runs) | 22.5 | 26.1 | 29.1 |
| 4 lanes up, 2 down (`t20`, 100 runs) | 18.7 | 23.6 | 26.7 |
| Turn 240 s instead of 120 s | 19.6 | 23.6 | 27.9 |
| Lever step 90 min instead of 45 | 17.1 | 21.2 | 25.0 |
| Quarry 0.15 m3 per worker-day (central 0.19) | 19.8 | 23.2 | 26.8 |
| Quarry 0.12 | 23.1 | 26.7 | 30.1 |
| Quarry 0.07 (low end) | 35.6 | 40.3 | 45.1 (fails) |
| Friction 0.24 instead of 0.18 | 17.2 | 21.1 | 24.9 |

The goals conflict in one place, the quarry. Several years to spare needs five levels with 4,320 quarrymen. Fewer levels means fewer assumptions but no spare time. Pulling force and friction hardly matter.

## 4. What was tried

| Test | Design | Result | Lesson |
|---|---|---|---|
| t01-t05 | Ramp alone to 106-118 m, levers on four faces | 16.8-21.5 yr, conditional | Fast only because of error 1 below |
| t06 | Extra low ramp, courses 1-18 | 16.4 yr; quarry condition in G7 | No gain: the quarry is the limit |
| t07 | t02 with levers on the south face only | 26.9 yr, P90 38.1 | Levers cannot finish the top 34 m in time |
| t08 | Narrower ramp to 129 m, 25% slope, south levers | 21.9 yr, P90 30.6 | Still too much for levers |
| t09, t11 | Channels on four faces | G2 fails at 132.5 m: pitch 3.4 m (t11: 2.7 m), 6.6 m needed | One channel, not four |
| t12-t15 | One channel, other widths and heights | 16.4-18.4 yr | Wider lanes raise robustness from 22% to about 60% |
| t17 | Ramp to 106 m | 16.3 yr, P90 23.1 | Faster, but almost no quarry stone to spare; not chosen |

## 5. Assumptions and sources

| Assumption | Value | Source |
|---|---|---|
| Quarry working face and levels | 900 m, 5 levels, +55% per level | Face: Lehner 1985 (site file). Number of levels and gain: **unsourced** |
| Quarrying rate | 0.19 m3 per worker-day (0.07-0.35) | Burgos and Laroze 2020, Lehner/NOVA 1997 (`primitives.yaml`) |
| Quarrymen per metre | 1.5 (1.05-2.5) | Bessac; Dubray and Choi; Burgos and Laroze (`engine-constants.yaml`) |
| Ramp slope | 22.75% | Low end of the engine's band for stepped ramps, sourced there to Gourdon et al. 2020 (Hatnub) |
| Solid ramp sides 1:10, dry-laid to 101 m | | **Unsourced** |
| Friction on wet clay and sleepers | 0.18 | Arnold 1991, Lehner 1997; no force measurement found (`primitives.yaml`) |
| Pull per person | 120 N steady, 380 N in heaves | Median of nine values; Gallagher and Unger, Schulze (`primitives.yaml`) |
| Gap between teams, turn time, lever step time | 25 m, 120 s, 45 min | **Unsourced** centres |
| Channel slope, lane and pad | 15.5%, 3.2 m, 5.7 m | Own choice from geometry; **unsourced** |
| Granite ropes | 22 of 0.08 m | Equal to the thickest reported find; safety factor 3.5 or more. The final plan does not exceed 0.08 m |
| Peak workforce, days, hours | 25,000; 300; 8.5 | Engine defaults except the workforce, which is my choice; **unsourced** |

## 6. Traces it should have left

I checked only the repository's documents, not excavation reports.

| Trace | Found? |
|---|---|
| Up to 580,000 m3 of ramp stone, probably thrown into the quarry | The repository describes excavated ramp remains as rubble and clay, not laid stone. This speaks against the design |
| Foot of a 26 m road, 365 m south of the base, with post holes on both sides | I know of none |
| Uncut rock under the ramp's foot in the north part of the quarry | Not checked |
| Channel fill above 101 m: different joints along one winding line | Not checked |

## Simulator Audit & Loophole Disclosure

Too lenient, ranked by effect.

1. **Levers on faces that no block can reach.** `engine1/gate_common.py:314` counts lever lanes on every declared face. Nothing checks that blocks get there. The ramp ends on the south side, and the steps are 0.43 m deep, so blocks cannot be dragged round. `t02` (four faces) takes 16.8 years and P90 23.7; `t07`, the same with the south face only, takes 26.9 and P90 38.1. A level terrace round the pyramid might solve it, but no plan can declare or pay for one.
2. **Distance from the quarry does not depend on where the ramp starts.** `engine2/supply.py:198-200` always charges 450 m. For a ramp foot 365 m west of the base the level distance is about 740 m: 2,290 haulers instead of 1,480 (hand calculation, `checks.py`). The same line is too strict for my plan, see below.
3. **Grip on steep wet clay counts in one gate only.** `engine1/g5_traction.py:322` lowers grip above 12% slope; `engine2/ramp_kinematics.py:164` (pace and headcount) does not. `e3_straight_steep.yaml` at 22.75%: G5 reports 260 haulers per block, G6 and G7 use 163. Years stay at 16.8 and people at 18,537, against 16.8 and 18,530 on steps.
4. **The lane for the way down has no capacity.** `engine1/g6_throughput.py:239` only asks whether there is one. `e4_ten_up_one_down.yaml` has ten lanes up and one down: an empty sledge every 25 s, while one with its crew and the usual 25 m gap needs 73 s. Lifting time falls from 12.1 to 10.5 years. **My own plan is affected:** every 32 s against 47 s needed. It works only if about 8 people bring each sledge down with a 10 m gap (15 s) and the rest use side stairs, which are not charged. With 4 up and 2 down (`t20`) it takes 18.7 years, P90 26.7.
5. **People who set blocks are free when the hauling crew is at its limit.** `engine2/schedule.py:41` caps haulers plus setters at the pool, but `g6_throughput.py:351` already gave the whole pool to hauling. With a 4,000-person limit at course 101: 2,200 haulers plus 180 setters are billed as 2,200. My plan is not at that limit.

Suspected, not demonstrated:
- Raising a steep ramp means relaying the whole road while it is in use. At course 131 that is about 6,600 m3 or 6.3 days of building, while laying the course takes 5.7 days. The total building time is charged, the obstruction is not.
- Days per granite beam do not depend on slope, height or crew.

## Modeling Dissent & Feedback Box

Too strict or missing.

1. **The robustness score drops because a label changes.** `engine1/g2_geometry.py:494-502` prints one of two messages about the same shallow lever steps, depending on `summit_cap_height_frac` (band 0.6-1.0). `core/schemas.py:891` counts the other message as a new condition. For `t06` the score is 40%, and 83% with that one constant held fixed (100 draws).
2. **A ramp that gets narrower is paid for twice.** `engine2/quarry.py:77` treats parts as one ramp only if their width is equal. `e9_narrowing_ramp.yaml` is my plan with only 2 lanes up above 85 m, so it needs less stone. The engine charges 736,900 m3 instead of 579,500, and 18.4 years instead of 16.8.
3. **Stone for a south ramp is hauled too far.** The same `supply.py:198-200`: the foot of my ramp is about 85 m from the middle of the quarry, not 450. That is 466 haulers instead of 1,480 (hand calculation).
4. **A switch without meaning changes the risk.** `micro_des/stochastic.py:46-47` widens the spread of setbacks if any phase has no lane down. Levers need none, as G6 itself says. `t02` and `t10` differ only in that field: P90 24.3 and 23.3 (10,000 runs), P50 20.5 and 20.2.
5. **Missing:** a level terrace that feeds levers on other faces; stairs beside a ramp; a road width that changes with height.

## 7. Evaluations and rule notes

- 25 judged runs with the CLI (`evals.log`, `evals-part2.log`; `t09` twice, once stopped by an error in my generator). 14 more direct evaluations for the 10,000-run and changed-constant tables. `sched.py` and `checks.py` also recomputed gates of the same plans to print schedules. Robustness draws are not counted.
- **Rule broken by mistake:** my script wrote a small log, `evals.log`, into the repository root. I moved it to my folder as `evals-part2.log`; `git status` is clean again.
- **Not fully blind:** the schema offers the open edge channel as a ready type, and comments in the engine name its author. The site file also shows completion odds for two earlier designs. The slope and the split at 101 m came from my calculation.

## 8. Compared with published ideas (read after the design was final)

- The lower part is close to the steep Hatnub ramp with posts (`docs/theories.md` 2.6), used far higher than any find supports.
- The upper part is the edge channel of the integrated edge-ramp idea (3.3), with one channel instead of four and only for the last 3% of the stone.
- Low straight ramp plus a winding upper one is the usual hybrid (2.4). The difference is the slope and that nothing rests on the sloping face.
- `docs/prior-art.md` quotes Dubray and Choi at about 283 m3 per day from the quarry. My plan needs about 820. At 283 the stone alone would take about 32 years, so if they are right this plan fails on the quarry, not on lifting.
