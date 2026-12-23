# Pharaoh 1, the Mason: two stepped ramps that stand on the ground

Engine v4.20, commit 7f22376, worldview W1a. "Judge" = the unchanged evaluator. "Hand" = my own arithmetic in `surrogate.py`, `s5.py`, `handcalc.py`, `handfinal.py`; it reproduces the judge's total to within 0.2 years on four plans (24.55 against 24.73, 24.27 against 24.44, 25.59 against 25.81, 25.56 against 25.74).

## The design

1. **Ramp A**, south side, offset from the middle. Solid dry-laid stone, road 17 m, slope 0.24, up to 68 m (course 85). Four lanes up and one down, 3.4 m each. It carries 85% of the pyramid's outline volume and all granite. It is then taken down and part of it is laid again in the core.
2. **Ramp B**, south side, in the middle. Solid dry-laid stone, road 17 m, slope 0.285, up to 122 m (course 172). Eight lanes up, two down (1.7 m), of which one is meant as stairs for returning crews. It rises with the pyramid.
3. **Levers** raise the last 38 courses (24.9 m of height, 0.5% of the outline volume), with loose packing stones on the step below.

Neither ramp rests on the sloping face along its road. Each leans against the pyramid only at its inner end, like any perpendicular ramp. No sheaves, animals on ropes, or novel assumptions.

| | Ramp A | Ramp B |
|---|---:|---:|
| Highest point of the body (at the pyramid's edge) | 55 m | 95 m |
| Width at the ground there | 28 m | 36 m |
| Foot, from the pyramid's edge | 230 m | 331 m |
| Stone | 162,000 m3 | 470,000 m3 |

Room by hand: with their centres 33 m apart the ramps do not touch (14.0 + 18.0 m of half-widths). At 68 m the side is 124 m and ramp A needs 41.5 m from the centre, so it fits. South limit in the site file: 750 m. Ramp B stands on the quarry's northern 63 m and blocks 74,000 m3 of rock there.

## Hand calculation made first

Stone for one ramp to 138 m, 6 m road:

| Form | Sides 1:10 | Sides 75 degrees |
|---|---:|---:|
| Straight out from the face, slope 0.12 | 1.03M m3, 1,150 m long: does not fit | 2.05M m3 |
| Straight out, slope 0.25 | 0.41M m3 | 0.79M m3 |
| Straight out, slope 0.285 to 0.29 | 0.33M m3 | 0.64M m3 |
| Standing on the ground *along* the faces, slope 0.25 | 1.20M m3 | 0.90M m3 |

A ground ramp beside or around the pyramid must fill the wedge between the leaning face and its own outer wall, so it needs more stone than a steep one straight out. The schema cannot express it; since it loses, I dropped it. The edge ramp built into the pyramid is not allowed by the engine under W1a (`simulator.py`, `_EDGE_REQUIRED_TIER`).

The clock is set by the quarry: 398 m3 a day, 17.9 years for the pyramid's core alone. Each 114,000 m3 of extra ramp stone costs one year.

## What I tried

| Plan | Base | P50 | P90 | Result |
|---|---:|---:|---:|---|
| v01 to v03, v05 | 24.4 to 25.9 | 27.3 to 28.6 | 30.8 to 31.7 | Ramp B on the west side. v02: 160 people per block in a lane for 129 (G5, courses 11 to 85) |
| v04 | 24.05 | 26.5 | 29.3 | Rejected: ramp A is reused before the last rafters are up (error 4) |
| v06, v07 | 24.5 | 27.4 | 30.9 | Same design, ramp B west or south |
| v08 to v14 | 24.2 to 25.0 | 27.2 to 29.0 | 30.6 to 33.0 | Ramp B to 138 m, bare levers on thick courses 201 to 210. v14 looked best but gains 5.5 years from error 1 |
| v15 | 24.8 | 27.7 | 31.3 | Ramp A of rubble and clay: no quarry stone, but no reuse and more clearing |
| v16, v17 | 25.8 | 28.5, 28.8 | 31.5, 31.8 | Ramp B wide and lower, levers above |
| **plan.yaml** | **25.74** | **28.4** | **31.4** | Top at course 172; chosen because it survives error 1 |

No plan of this family was blocked physically. Every one misses the deadline once setbacks are counted. I submit the plan with the worse score, because v14's better score comes from a loophole.

## Verdict

**CONDITIONAL, worldview PASS.** Base 25.74 years, P50 28.4 and P90 31.4 (10,000 runs; the 100-run command prints 28.5 and 31.6). Chance of finishing in 27 years: 25%. So the deadline is met only without setbacks, with 1.3 years to spare, and **the requirement of visible room at P90 is not met**.

- People at peak: 10,472. Temporary works: 635,940 m3, of which 104,433 m3 is reused.
- Robustness: 6.2% of 400 draws of the engine's constants; 0.556 of the 3x3 box of physical inputs.
- With error 1 corrected by hand: about 26.2 years. With 75 degree sides as well: about 28.5 years, over the limit.

**Conditions:** a dry-laid ramp is checked only as one rigid block (three times: 68, 77, 122 m); 21 lever steps carry less than half the block and need the packing stones; the scaffolding there is not designed or charged. Not shown as a condition: the stone needed is 10.7% above the central volume of the main quarry (error 6).

**Narrow margins:** the heaviest block on ramp A needs 167 of 172 places (3%). Slope 0.285 is close to the engine's cap of 0.29.

## Assumptions

| Assumption | Value | Source |
|---|---|---|
| Stepped ramp with stairs and posts | slope 0.24 and 0.285 | Attested at Hatnub, dated to Khufu, "20% or more" ([Archaeology](https://archaeology.org/news/2018/10/31/181031-egypt-quarry-ramp/)); the 29% is the engine's note on Gourdon et al. 2020. Attested in a quarry cut into rock, not on a 122 m built ramp |
| **Ramp sides lean 1:10 (84 degrees)** | engine constant | **Unsourced; the weakest assumption.** Old Kingdom layers lean 75 degrees ([Badawy 1977](https://gizamedia.rc.fas.harvard.edu/images/MFA-images/Giza/GizaImage/full/library/badawy_jea_63_1977.pdf), read through a search summary) |
| Sideways load 0.10 g | engine constant | Unsourced |
| Friction on wet clay over sleepers | 0.18 (0.14 to 0.24) | `evidence/primitives.yaml` |
| Sustained pull per person | 120 N (110 to 196) | `evidence/primitives.yaml` |
| Quarrying | 0.19 m3 a day, 1.5 people per m | engine files; the second is an estimate |
| Lane widths, lane counts, two ramps | 3.4 m and 1.7 m | Mine, unsourced |
| Ropes | 0.05 m; 20 of 0.08 m for granite | Sizes within the thickest find in `primitives.yaml`; counts unsourced |
| Packing stones under lever steps | one course high | Mine, unsourced, not calculated |
| Lever step of 45 min, crew of 14 | engine constants | Unsourced |
| Free south side, 4 corners visible | | Mine; follows from the drawing |

## Traces it should have left

- **Two ramp footings south of the pyramid**, 28 and 36 m wide, running 230 and 331 m out. Hawass reports remains of a ramp from the quarry to the south face, made of rubble and clay with fill between two walls ([Ahram](https://english.ahram.org.eg/News/527731.aspx); wording through secondary quotes). That is not solid block masonry. [Rigby 2016](https://archaeology.brown.edu/sites/default/files/papers/Rigby2016.pdf) cites a claim that no south ramp was found. I did not settle this.
- **An uncut strip of rock** about 60 m long at the north edge of the quarry. I found no survey that checks it.
- **About 530,000 m3 of removed ramp blocks.** I know of no dump of large blocks this size. Reuse in other buildings is possible but not shown. This speaks against the design.
- **Post holes and stairs**, as at Hatnub. Not reported at Giza as far as I found.

The engine calls the plan ATTESTED. That is too generous: the parts are attested, a built ramp of this height and steepness is not.

## Comparison with published ideas (read after the design was final)

I read only `docs/theories.md`, and only its headings, summary table and section 2.6. The plan combines section 2.1 (straight ramp in phases) with 2.6 (Hatnub slope). It differs in its second full ramp to 122 m instead of a wrap-around ramp. The catalogue's objection to straight ramps, volume growing with the cube of height, holds here too: the steep slope softens it, and the sides, not the road, then take most of the stone. The stepped-core variant below is close to sections 1.2 and 2.3. It is not my invention.

## What the schema cannot say

- **A ramp whose road narrows with height.** Two widths on one line are charged twice (`quarry.py`, `same_ramp_below` requires equal width). Narrowing a 10.2 m road to 5.1 m above course 143 would save 56,000 m3, 0.5 years (hand, for v14).
- **A ramp of stone cells filled with quarry chips.** `dressed_stone_retained` sizes two free-standing walls; nothing describes cross-walls. If half of v14's ramp B were chips, the quarry would save 2.0 years. The engine's own waste rule makes about 460,000 m3 of rubble fill available. Strength not checked.
- **A core built in steps, with short ramps on level terraces.** With 10 m stages and 75 degree risers a terrace is 5.2 m deep; four routes need about 37,000 m3 of ramps above 68 m, and 50,000 m3 of outer stone is laid later. `stepped_terraces` belongs to the site, not the plan. How to lay that outer stone while the terraces are in use is unsolved. Test `t5_stepped_core_proxy.yaml` stands in for it with a declared 18 kPa bond: 23.4 years, P90 29.8, without the later stone. It is a what-if, not a result.

## Simulator Audit & Loophole Disclosure

Ranked by effect on this design. Tests: `t*.yaml`; scripts in this folder.

1. **Ramp stone never uses the road.** `engine1/g6_throughput.py:152` counts only pyramid stone per course; ramp stone gets laying labour, but no lane time or haulers up the ramp. For plan.yaml, ramp B carries 460,000 pyramid blocks and also about 465,000 blocks of its own stone, assuming blocks of the course's size. The judge gives the same 14.39 years of lifting for 614,118 m3 of ramps (v14) and 967,161 m3 (v15). Corrected by hand: v14 goes from 24.3 to 30.0 years, plan.yaml from 25.6 to 26.0. It rewards narrow, tall ramps.
2. **Sides of 1:10 for any height.** `bounds/ground_ramp.py:14`, no source. At 75 degrees the ramps of plan.yaml grow from 632,000 to 894,000 m3 and the build takes 2.6 years longer (hand). G3 tests such a ramp only against tipping and toe pressure.
3. **Weak footing on wet clay changes the crew in G5 but nothing else.** `engine1/g5_traction.py:322` against `engine2/ramp_kinematics.py:164`. Test `t4_straight_not_stepped.yaml` is v14 without steps. G5 then asks 288 people per block (room for 172) and 1,206 for the largest beam. Time (24.45 against 24.44) and people (10,441 against 10,448) do not move.
4. **A ramp can be reused while the granite route still needs it.** `engine1/g1_mass.py:177` looks only at ramps and levers above. In `t1_reuse_before_chevrons.yaml` ramp A ends at course 79 and its stone (119,903 m3) counts as core from course 80, while the 24 rafters come at course 85. Gain: 0.3 years against v14, part of it from the lower ramp.
5. **Ramps on one side are not checked against each other.** `engine1/g2_geometry.py:532` checks each alone. In `t2_overlapping_south_ramps.yaml` ramp A is 175 m wide at the ground and ramp B 32 m. B must be central to reach the top, which leaves 99 m beside it. They overlap by about 76 m and G2 says nothing.
6. **A stone shortage is hidden.** `engine2/supply.py:692` turns any shortage between the central and high quarry volume into margin 0.000, without a condition. plan.yaml needs 3.01M m3 where the central volume is 2.76M (minus 10.7% with the blocked rock); only the detail field shows it.

**Suspected, not demonstrated by a test:**
- Raising a ramp in use means relaying its whole surface. No closure is charged. Laying v14's ramp stone alone is 2.6 years of work for its crew.
- The stairs of a stepped ramp have no width in the schema. Adding 3 m to each of v14's ramps costs 0.9 years (hand).
- One lane down serves any number of lanes up. With crews walking down in line, one lane passes about 360 teams a day (hand).

## Modeling Dissent & Feedback Box

1. **The casing boats are sized with no slack, then hit by shocks.** `engine2/supply.py:252-260` picks the fewest crews that just finish with the laying; `micro_des/stochastic.py:71` then lets them delay the build. For v02 it picks 6 crews of a possible 28. One more crew of 40 people cuts P90 from 30.8 to 29.7 years; more crews hardly help (`barge.py`, the judge's own shock function). For plan.yaml the gain is 0.2 years. It also makes P90 jump when the base time moves slightly.
2. **Haul distance ignores where the ramp starts.** `engine2/supply.py:198` always hauls 450 m to the pyramid, and G6 then charges the ramp from its foot, 230 m out. For ramp A the haul is about 220 m, so roughly 360 of 840 quarry haulers are charged twice (hand). For a west ramp the error is the other way: about 750 m.
3. **A ramp that grows with the pyramid is charged as if 65% of its building came in series.** `g6_throughput.py:510`. The head start gives most of this back when the quarry sets the pace, but not when lifting does. Not quantified.

## Count

26 plan evaluations by the judge, plus one start that crashed in my own script before evaluating (27 lines in `evals.log`). Not counted there: the 400 robustness draws, the 3x3 box, and three partial runs for the boat test.

Reproduce, from the repo root:

`nice uv run pyramids eval plan.yaml --micro-des --shocks 100`
