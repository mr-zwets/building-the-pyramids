# Pharaoh 4, the Dreamer: stairs of air-filled ox-hide cushions

## Six ideas, before choosing

Monument lifting work is about 1.6 TJ. Building in 17 years needs roughly 330 blocks of 2.3 t a day. All estimates are mine unless linked.

1. **Air-filled hide cushions (chosen).** A flat ox-hide bag under a block is pumped by people treading on small skin bellows. A 2.3 t block on 0.5 m2 needs only 45 kPa. One stroke lifts 0.28 m, takes 6.3 kJ of useful work and about 48 s of pumping by four people. A 1.4 m step takes about 13 minutes.
2. **Shrinking ropes.** Plant ropes shorten when wetted and lengthen when dried by the sun. At an assumed 2 MPa and 4% this gives 80 kJ/m3, about 60 J per kg of rope per cycle, one cycle a day. The blocks would need about 4,500 t of rope in use for 20 years. The granite alone (about 1.4 GJ) needs only about 12 t over six years. Too slow for blocks; possible for beams.
3. **Swelling wood.** Dry wedges are soaked and swell with megapascals of pressure, but only about 5%. A 1 m stack rises 5 cm in hours or days, so 60 m takes about 1,200 cycles per block. Fails on time.
4. **Walking stones.** Blocks are rocked and waddled up a ramp, as in the [moai trial](https://www.eurekalert.org/news-releases/1101043): 4.35 t, 100 m, 40 minutes, 18 people. That is about 100 person-seconds per tonne-metre, against about 37 for a sledge on the flat. It still needs a full ramp, so it saves nothing.
5. **Heavy mud bath.** In a clay and iron-ore slurry denser than 2.2 t/m3 limestone floats. A shaft 60 m high would press outward with about 1.3 MPa, and the pit needs thousands of tonnes of ore. It is also close to the excluded water locks. Dropped.
6. **Sand jacking.** A block is rocked and sand is rammed under the raised edge, 3 to 5 cm at a time. About 25 rocks per 1 m, 1 to 2 minutes each, so 30 to 50 minutes per metre. It works, but it is about four times slower than cushions, and sand creeps out of the sides.

## The design

- Eight stairs per face, on all four faces, up to course 110. Six per face to course 165 and three to course 195. Levers with timber staging finish the tip.
- In each stair every second course is left back, so a step is about 1.4 m high and 1.1 m deep. On normal steps only 35 to 46% of a block's depth is supported; on double steps 70 to 90%.
- On each step a crew of six pumps a cushion under the block, pushes timber cribs under it after every stroke, lets the air out and repeats this five times. Then the block is slid onto the next step on greased planks.
- Every step has its own crew, so many blocks climb each stair together. Nothing heavy returns.
- The granite beams rise the same way, lying along the face, in strokes of 0.25 m on double-layer cushions.
- Era 2560 BCE and dry climate. Hides rot in a wet climate, and the hides come from the builders' own meat.

## Hand calculation (`hand.py`)

| | 2.3 t block | 5.0 t (course 2) | 60 t beam | 72 t beam |
|---|---:|---:|---:|---:|
| Contact at full stroke, m2 | 0.50 | 0.77 | 6.09 | 6.09 |
| Pressure, kPa | 45 | 63 | 96 | 116 |
| Stress in hide, MPa | 1.56 | 2.21 | 1.51 | 1.81 |
| Safety factor | 2.3 | 1.6 | 2.4 | 2.0 |

- **Cycle:** 5 x (48 s pumping + 70 s cribbing and deflating) + 180 s sliding = 771 s; 900 s declared.
- **Pumping power:** a treader delivers about 154 Wh a day on average, below the [250 Wh a day in FAO's guide](https://www.fao.org/4/y5891e/y5891e08.htm).
- **Crew:** six people on every step need 11.4 person-days per block at 60 m. `mechanical_efficiency` 0.085 makes the engine bill 13.0. With the bare pumping efficiency of 0.45 it would bill 2.5.
- **Hides:** about 2.7e8 strokes in all. The camp ate an estimated [11 cattle a day per 10,000 people](https://www.livescience.com/28961-ancient-giza-pyramid-builders-camp-unearthed.html). For 21,279 people over 17 years that is about 145,000 hides, one per cushion. **Each cushion must last about 1,800 strokes.** Nobody has tested this.
- **Granite:** about 806 crew-days, or 0.9 years with three crew sets. The engine charges 0.43 years, so add about 0.5 years.
- **Stair gaps:** at most about 7,000 m3 to fill afterwards, 0.3% of the masonry. Not charged by the engine.

## What was tried

| Plan | Years | P50 / P90 | Result |
|---|---:|---:|---|
| 6 stairs per face (`v1`) | 19.5 | 22.3 / 25.0 | possible, little room |
| 4 stairs (`lanes4`) | 23.6 | 27.9 / 31.3 | P90 too late |
| 6 stairs, 1,800 s cycle (`slow`) | 29.2 | 33.8 / 38.7 | fails G6 and G7 on time |
| 8 stairs, 2,700 s cycle (`half`) | 34.8 | 40.3 / 46.2 | fails G6 and G7 on time |
| Same as final, 4 quarry benches, 25,000 cap (`c1`) | 15.4 | 17.5 / 19.9 | faster, pass rate only 30% because headcount is near the cap |
| **Final (`plan`)** | **17.4** | **19.8 / 22.5** | possible |
| Final, 1,350 s cycle (`s_1350`) | 18.8 | 21.7 / 23.9 | possible |
| Final, 1,800 s cycle (`s_1800`) | 22.4 | 26.7 / 29.7 | base in time, P90 too late |
| Final, granite on a ramp (`s_ramp`) | 19.3 | 21.9 / 24.6 | possible |

The time failures are for the whole project and have no failing height; G6 prints z = 0.7 m only as its busiest course. For `slow` and `half` the crew efficiency was not lowered with the longer cycle, so their headcounts are too low. In the `s_` rows it was.

## Final verdict

`CONDITIONAL`: nothing impossible was found, but it depends on the conditions below.

- **Time:** 17.35 years; P50 19.8, P90 22.5 with 100 runs. With 10,000 runs P50 19.7, P90 22.6, 99% within 27 years. With the granite correction, about 18 years and P90 about 23.
- **People:** 21,279 at the peak, under a declared cap of 30,000.
- **Temporary fill:** 62,000 m3, a flat charge by the engine for timber and cribs. No ramp.
- **Robustness:** 68.5% of 400 draws of the engine's constants; primitive survival 66.7%.
- **Conditions:** the motion of both cushion devices is not simulated (4 messages); too many rope operators for the beams (6 messages, an artefact explained below); 5 tip steps support less than half a block; the tip scaffolding is not designed.

## Assumptions

| Assumption | Value | Source |
|---|---|---|
| Leather strength | 24 MPa | About 24 to 25 MPa in a [2024 tanning study](https://ajol.info/index.php/csj/article/view/289021/272057), read only in a search summary because the page refused access. Not Egyptian leather |
| Seam factor 0.3, wear factor 0.5 | | unsourced |
| Hide 4 mm, one hide per cushion | | unsourced |
| Pressure range | 20 to 100 kPa | Modern [low-pressure lifting bags](https://image-ppubs.uspto.gov/dirsearch-public/print/downloadPdf/5938179) use 0.2 to 1.0 bar (search summary). The 72 t beam at 116 kPa is above this |
| Pump and leakage efficiency 0.5 | | unsourced |
| Cycle 900 s, crew of six | | unsourced; no trial |
| Cushion life 1,800 strokes needed | | unsourced |
| Skin bellows | | Painted in [Rekhmire's tomb](https://library.biblicalarchaeology.org/images/bsba100404510ljpg/), 15th century BCE, about a thousand years after Khufu |
| Friction 0.18 when sliding | | the engine's sledge value |
| Timber 250 m3 per stair | | unsourced: about 0.6 m3 of posts and cribs per step, 100 steps, four sets |
| Workforce cap 30,000, 3 quarry benches, 300 days | | unsourced |
| Ropes 6 x 0.05 m and 44 x 0.07 m | | safety lines; the cushions need none. The engine demands them |

## Traces it should have left

- Pairs of post sockets on every second course, in vertical lines: not found, as far as I know, but I did not search for it.
- Large dumps of cut and stitched ox hide with nozzles and valves: none known to me. Leather rarely survives, but 145,000 cushions should have left something.
- Vertical strips of casing set last, from the top down: cannot be checked, the casing is gone.
- Many cattle bones: found, but explained by food alone.
- No large ramp: this conflicts with the ramp remains reported near the quarry.

## Comparison with published ideas (read after the design was final)

`docs/theories.md` has no air cushion. Inflated skins appear there only as floats in water shafts (5.3). A web search found no air-cushion lift for the pyramid; one 2025 paper listing (Tulane) proposes water-filled cushions for moving blocks over land. The nearest relative is lifting by levers from step to step (4.1). `docs/findings.md` lists a 1989 lever trial of 200 s for 0.81 m. That is faster per metre than my 900 s for 1.4 m. The cushion's advantages are deeper steps and that it also carries the beams, not speed.

## Simulator Audit & Loophole Disclosure

Test plans are `test_*.yaml`; `tests.py` prints all numbers. They change one thing in `c1.yaml`.

1. **Granite time ignores the declared machine** (`engine1/g6_throughput.py:426-432`). Declaring a beam step of 116 days (`cycle_time_s` 1e7) still gives 0.43 years for the granite and 15.35 in total. Neither the height nor the crew counts either.
2. **Step support is checked only for levers** (`engine1/g2_geometry.py:466`). The same courses declared as levers are `PHYSICALLY_BLOCKED`: on 64 + 48 + 23 steps less than half the block is supported, worst 36%. As a novel machine they pass without a message. My double steps are the answer, but the engine did not ask for them.
3. **Micro-DES and G6 disagree on face tracks** (`micro_des/spot_checker.py:151`). At course 150 G6 needs 1,299 s per trip, the Micro-DES uses 260 s. It places 1,222 blocks in two days, several times what G6 allows. The rolling cradle uses the same line.
4. **The Micro-DES gives stone softening a fast hoist** (`micro_des/spot_checker.py:67-68`). Adding the tier `novel_stone_manipulation` raises course 150 from 624 to 1,024 blocks in two days. The gates separated these tiers in v2.7; total years do not change.
5. **Declared timber is taken as given** (`engine2/supply.py:409`). 50 m3 per line gives 13,415 m3, 250 gives 27,015, no figure gives 195,323. Documented, but it decides a supply condition.
6. **Crews of a stepwise machine are not staffed per step.** With efficiency 0.45 instead of 0.085 the same plan needs 14,088 people instead of 21,279 (`s_eta45.yaml`). I used the higher figure.

## Modeling Dissent & Feedback Box

1. **Rope strength is required of a machine without ropes** (`engine1/g4_rigging.py:137`). With one 0.02 m line the plan is `PHYSICALLY_BLOCKED` at safety factor 0.09, although the cushion carries the load. Levers and water locks are exempt.
2. **Stations in a row are timed as one long hoist** (`engine1/g6_throughput.py:257`). The time between blocks is at least the full trip from the ground and back. At 100 m that is about 1,200 s, whatever each step takes. Declaring 1 s instead of 900 s saves only 0.24 years (15.11 against 15.35), because this floor and the quarry already set the pace.
3. **Mechanical advantage is capped at 2.5 for every machine** (`engine1/g5_traction.py:565-568`). It is meant for rope tackle. For a cushion it is an area ratio: 0.5 m2 against a foot bellows of about 0.017 m2 is about 30. This causes the "3,907 operators" condition; by energy 60 treaders lift 60 t by 0.25 m in 90 s.
4. **Consumables cannot be declared.** Hides decide this design and no field exists for them.
5. **Availability is capped at 0.78** (`engine1/g6_throughput.py:331`) even when a line has many independent stations.

## Suspected only

- The timber and crib fill of a novel machine is a flat 5,000 m3 per face (`engine1/gate_common.py:258-264`), whether it has one line or 16.
- The Micro-DES leaves out the pace factor that G6 applies to novel machines (`engine1/g6_throughput.py:321`).

## Evaluations and housekeeping

28 entries in `evals.log`, of a budget of 60. The first failed because the plan file was missing; 9 are error tests. The 400 robustness draws and the survival box are not counted.

My first run wrote `v1.yaml` into the repo root by mistake. I moved it to this folder at once; no tracked file changed. `evals.log` in the repo root belongs to another agent and I left it there.

Reproduce, from the repo root:

    nice uv run pyramids eval plan.yaml --micro-des --shocks 100
    uv run python robust.py
