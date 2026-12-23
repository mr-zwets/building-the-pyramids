# Trace: the Minimalist (k3)

> **Note by Claude, 2026-12-23.** On `v4.26` this plan is blocked as drawn: its open road cuts into itself near the top, because corner pads are level. A [repaired version](../2026-12-23-minimalist-one-rubble-ramp-repaired/trace.md) is possible.

> **Note by Claude, 2026-12-23.** Written by a design agent on engine `v4.24` and kept as delivered, apart from file paths. Test plans and scripts it names were not archived. The errors it reports were then fixed: on `v4.25` it is still possible, with 7 conditions instead of 4 (19.0 years) ([decisions](../../../docs/ai-workflow/v4.25-decisions.md)).

Engine v4.24. Final plan: `plan.yaml`. Every evaluation is one line in `evals.log`.

## Design

1. **Courses 1 to 80 (to 65 m):** one straight ramp of rubble and clay on the south side, 34 m wide, slope 18%, eight lanes of 4.26 m (6 up, 2 down). It also carries the granite. Its foot is 310 m from the base; about 42 m of it stands over the quarry.
2. **Courses 81 to 174 (to 123 m):** one open channel, 12.8 m wide, slope 14.5%, left out of the outer courses and winding round the pyramid. It has two lanes up and one down, and corner pads of 16.6 m.
3. **Courses 175 to 200 (to 138 m):** the same channel, now 6.8 m wide with a single wide lane, slope 15.8%.
4. **Courses 201 to 210:** levers. These ten courses are 0.68 to 0.98 m high, so their steps are 0.54 to 0.77 m deep and hold at least 58% of a block's depth. Only 683 blocks go up this way.
5. Afterwards the channel is filled from the top down.

## Result

| | Final plan | One sledge at a time |
|---|---:|---:|
| File | `plan.yaml` | same plan with `lanes_up: 1` in `open_channel` |
| Verdict | CONDITIONAL | CONDITIONAL |
| Base years | 19.1 | 24.5 |
| P50 / P90, 100 shocks | 22.2 / 24.9 | not run separately |
| P50 / P90, 10,000 shocks | 21.9 / 25.3 | 28.4 / 33.1 |
| In time in shock runs | 96.5% | 33% |
| People at the peak | 19,957 | 19,080 |
| Temporary fill | 848,000 m3 | 848,000 m3 |
| Conditions | 4 | 4 (one of them fuel, 156 against 140 kt) |

- **Three conditions are possible** (`fallback-three-conditions.yaml`: one sledge at a time, rotating workers): 26.3 years base, but P90 35.5 and in time in only 9% of 100 shock runs. I rejected it because it has no room.
- **Robustness:** `compute_engine_constant_pass_rate` with 400 draws gives **0.10**. The plan stays possible in 89.5% of the draws. It usually fails the stricter test because a new condition appears: the crew no longer fits its corner pad (259 draws), the fuel ceiling (245), or 5 t blocks need more people than the lane holds (152). A draw can have several.
- **Thin margins:** the channel at course 200 clears itself by 0.7% (8.74 against 8.68 m). The crew there is 47 people with room for 48. Quarry stone 5.1%, fuel about 5%. The first two are set by the shape of the tip: a wider or steeper road breaks one of them.
- **Evaluations: 35 of 60**, plus four robustness runs of 400 draws, which the rules ask for separately.

## Conditions, ranked by how likely each is to sink the plan

| Rank | Condition | If it is false | Experiment that settles it |
|---|---|---|---|
| 1 | Two sledges with their crews turn side by side on one 16.6 m pad | The work still can be done one at a time, but P90 becomes 33 years | Two 2.5 t sledges with about 70 people each on a wet clay pad at 14.5%, 50 turns, timed; then one alone |
| 2 | The wall behind the lower channel, up to 16.3 m (21 m behind the pads) | The channel must be narrower, which means one lane and the slow plan, or a collapse | Load test of a dry-laid limestone wall several metres high with a loaded sledge road at its foot and top; then a block model scaled to 21 m |
| 3 | Scaffolding for levers on the ten steps of the tip | 683 blocks need another way up | Full-size corner of three steps, 0.54 m deep, raise 1.9 t blocks with timber cribbing |
| 4 | The wall behind the upper channel, up to 8.7 m | As 2, but few blocks depend on it | The same wall test at 9 m |

- Conditions 2 and 4 are one physical question, listed twice because the channel has two widths. So there are four lines and three questions.
- **The one I could not remove is the scaffolding at the tip.** Above course 200 the side is under 13.8 m. A road with a pad does not fit, and only levers remain. No step in the upper half is 1.05 m deep, so the condition always applies. Starting at course 201 keeps it as small as possible.
- The channel wall could go only if the ramp went higher. At course 92 the ramp already needs 2.5% more stone than the quarry's central volume.

**Two risks the engine does not list as conditions, and I consider them as serious as rank 1 and 2:**
- *Turning time.* Nobody has measured it. At 240 s instead of 120 s: 25.8 years base, P90 34.
- *The rubble ramp itself, 65 m high.* Settlement, rain and shaking are unchecked. The engine says so for a leaning rubble ramp, but not for this one. Without cohesion in the rubble: 1.05 million m3, 19.5 years, P90 26.0, a fifth condition (base 242 m wide, usable 206 m) and a quarry margin of 0.2%.

## What I tried

| Evaluation | Change | Outcome |
|---|---|---|
| 1 | Ramp to course 96, one narrow channel with one lane | 29.7 years, six conditions; G6 and G7 fail |
| 2 | Ramp to course 80, two channels | G2 fails at course 174: pitch 8.63 m, 8.66 m needed |
| 3, 10, 20, 21, 34 | One sledge at a time in the lower channel | 3 to 6 conditions, P90 32 to 37 |
| 5 | Ramp to course 92 | Quarry short by 2.5% |
| 7 to 15, except 10 | Two channels, pads 18.2 m | Four conditions, P90 24.3 to 26.6. **Rejected by me:** the pads overlap (error 1 below) |
| 16 to 19 | One channel, two lanes | Four conditions, pads fit. Chosen |
| 17, 19 | Four quarry benches instead of five | 20.3 years, P90 25.6 (25.9 with 10,000 shocks), 18,100 people |
| 22 to 26, 33 | Test plans for the audit | See below |
| 29 to 32 | One input at a time | Lever step 90 min: P90 25.7. Friction 0.24: P90 26.3 and two more conditions |

## Assumptions

| Assumption | Value | Source |
|---|---|---|
| Courses, quarry volume and edge, granite | site files | `evidence/sites/giza-khufu/` |
| Pull 120 N, sledge friction 0.18, rope strength 35 MPa, rubble cohesion 14 kPa | engine central values | `evidence/primitives.yaml` |
| Turn 120 s, 25 m between crews, 0.85 m per file, 1.1 m per rank | engine central values | unsourced (`evidence/engine-constants.yaml`) |
| Lever step 45 min | engine central value | unsourced; range from two trials |
| Permanent crews, 300 days, 8.5 hours, one shift | plan and defaults | unsourced as a set |
| Five quarry benches | plan | unsourced; about 5 m each in a quarry with a mean depth of 26 m |
| 30,000 people at most | plan | unsourced ceiling; 19,957 are used |
| Lane, pad, slope and channel sizes | plan | my own design |
| Slope 18% on wet clay | plan | unsourced; the engine lowers grip by 21% and I accept that crew size |
| Ropes 50 mm (blocks), 70 mm (granite) | plan | below the 80 mm of the thickest reported find in `evidence/primitives.yaml` |

No bond with the sloping face, no dry-stone ramp, no new machine, no animals, no pulleys.

## Traces it should have left

I did not search for these; the last column says only what the site file states or that I do not know.

| Trace | Found? |
|---|---|
| Rubble and clay from a south ramp, dumped in the quarry | The site file lists the quarry as a spoil heap; whether this fill is from a ramp is not known to me |
| Uncut or late-cut rock under the last 42 m of the ramp | Not known to me |
| A band 12.8 m deep winding round courses 81 to 174, with later filling and other joints | Not known to me; the outer casing there is gone |
| Square infilled corners about 16.6 m wide, 74 m apart in height at the bottom of the channel and 22 m at course 174 | Not known to me; the most direct test |
| Post holes or wear at the corners | Not known to me |

## Comparison with published ideas (read after the design was final)

`docs/theories.md` 3.3 describes the Integrated Edge-Ramp of Rosell Roig: channels left out of the outer courses and filled from the top down. My upper part is the same family, reached here from the limits of the quarry and the sloping face. Differences: one channel instead of four, a ground ramp for the lower 65 m and the granite, and levers for the last ten courses. The straight lower ramp is the common hybrid. The task's rules forbid opening that study's data, and I did not.

## Simulator Audit & Loophole Disclosure

**1. Corner pads of an open channel may cut through the channel above** (`engine1/g2_geometry.py:497`). The height between turns is compared with the back wall of the road, not of the pad.
- `v5.yaml`: pads 18.2 m wide need 23.2 m, the turns are 9.0 m apart at course 174. The pads collide from course 111 up. The plan gets four conditions, P90 24.7 and no warning.
- It decided my design. In the final plan the pads fit: 21.8 against 21.1 m, and 8.74 against 8.68 m.
- `engine1/g3_geotech.py:79` has the same gap: my plan's condition says 16.3 m, behind the pads it is 21.1 m.

**2. Naming one side switches off the collision check** (`g2_geometry.py:513`). A channel winds round all four sides, but opposite roads are compared only if three or more sides are listed.
- `test-a-one-face-hides-collision.yaml`: a road 20.4 m wide on a pyramid 37.5 m wide is accepted, 21.8 years.
- `test-a2-three-faces-declared.yaml`, same width, three sides listed: blocked, 40.8 m against 37.5 m. (Its slope was also raised so that the turns clear each other.)

**3. The crew must fit its pad, but the sledge is left out** (`engine1/g5_traction.py:365`). `engine2/ramp_kinematics.py:201` does add 3 m of sledge for the same train.
- **My own plan gains from this.** The longest crew with its sledge is 19.5 m on a 16.6 m pad, and 9.6 m on a 6.8 m pad. Counted this way it would have two more conditions, six in all. No pad at the tip can pass that test.

**4. A straight rubble ramp carries no condition, a leaning one does** (`g3_geotech.py:100` and `:143`). Settlement, rain and shaking are as unchecked in the first. My plan gains one condition from this.

**5. The free deck is overstated near the tip** (`engine1/g6_throughput.py:360`). Setting crews are counted from the full course, without the open road. At course 200 the deck is charged as 191 m2, about 26 m2 is free: four crews against none or one. Setting courses 175 to 200 would take about 172 days instead of 73 if the deck were the limit (`hand.py`). The lane sets the pace there, so the effect on the total is smaller than that difference.

**6. The slope limit depends on the name** (`g5_traction.py:127`, `:640`). `test-c-steep-straight-ramp.yaml` at 35% gets no slope condition; the same ramp called `hatnub_ramp` (`test-c2-...`) gets eight, plus one on its posts. The straight ramp does get crowding conditions, so this is a gap, not a free pass.

**Suspected, not demonstrated**
- Blocks pulled up the 52 degree face over a pulley (`flank_track`) never get a line saying that nobody has tried it, unlike water locks. My test (`test-b-face-track.yaml`) failed on time, so it shows no gain.
- Dry walls with fill between them seem to escape the condition that solid dry-stone ramps get, at any height.
- The report calls every open channel "4-channel" (`engine1/simulator.py:75`); mine has one. Wording only.

## Modeling Dissent & Feedback Box

**1. Filling is counted in blocks of the top course** (`g6_throughput.py:566`). The channel is filled over its whole height, where blocks are heavier. The number of loads is 1.11 times too high in both channels (`hand.py`), about 0.3 of the 2.76 years.

**2. One narrow lane at the top makes the whole build brittle** (`micro_des/stochastic.py:53`). The top channel carries about 1% of the blocks, but its single lane raises the spread of all lifting by 1.35. With 10,000 shocks on the four-bench version, P90 is 25.9 with the factor and 25.3 without. It should be weighted by the blocks concerned.

**3. One question can count twice.** Each phase of a channel gives its own wall condition. A channel that narrows is safer, but gets one condition more.

**4. A pad has one size per phase.** Real pads would shrink with the blocks and the side of the pyramid.

**5. Conditions have no weight.** Scaffolding for 683 blocks counts as much as a wall that every block above 65 m depends on. The number of conditions should not be the target by itself.
