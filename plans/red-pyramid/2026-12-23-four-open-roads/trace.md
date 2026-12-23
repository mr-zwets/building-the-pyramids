# Red Pyramid, free method: short ramps, then roads left open in the edge

> **Note by Claude, 2026-12-23.** Written by a design agent on engine `v4.24` and kept as delivered, apart from file paths. Test plans and scripts it names were not archived. The errors it reports were then fixed: on `v4.25` it is blocked as drawn, because its corner pads cut into the road above ([decisions](../../../docs/ai-workflow/v4.25-decisions.md)).

Site `dashur-red`, engine v4.24. Plan files: `plan.yaml` (up to 20,000 people), `plan-15k.yaml`, `plan-10k.yaml`.

## Design

1. Courses 1-30 (to 21.7 m): four rubble-and-clay ramps, one per side, slope 0.12, three lanes up and one down, 3 m lanes, 12 m road.
2. Courses 31-108 (to 78.2 m): four roads left open in the outer masonry, one starting from each ramp and winding round the pyramid. Slope 0.12, two lanes up and one down, 2 m lanes, 12.5 m corner pads.
3. Courses 109-130 (to 94.1 m): two such roads, one lane up and one down, 6 m pads.
4. Courses 131-145: levers from step to step on two sides, no added staging.
5. After the last course the open roads are filled from the top down, then the ramps go and the casing is dressed.

What the gentle slope gives:

- The wall behind an open road of width w is w x tan(slope) high: 0.945 w here, 1.273 w at 51.84 degrees. Four roads of 6 m fit up to 78 m with 20% to spare.
- A step 0.724 m high is 0.77 m deep, so 64% of a 1.2 m deep block is supported. The levers need no `step_staging`.
- It does not make a clinging ramp stable: friction 0.6 / 0.945 gives a safety factor of 0.63 (hand calculation, not run). None is used.

Granite: `megalith_plan` is left out, so the schema default applies. The site has no megaliths, and the granite time is 0.0 years.

## Final verdict

| | about 17,000 | about 15,000 | about 10,000 |
|---|---|---|---|
| File | plan.yaml | plan-15k.yaml | plan-10k.yaml |
| Workforce cap / benches | 20,000 / 5 | 17,000 / 4 | 11,000 / 2 |
| People needed at the peak | 16,878 | 15,400 | 9,381 |
| Verdict | CONDITIONAL | CONDITIONAL | CONDITIONAL |
| Years base / P50 / P90 | 10.70 / 12.5 / 14.9 | 11.53 / 13.3 / 15.6 | 16.83 / 18.5 / 21.1 |
| Last course laid, years after the first | 8.6 | 9.4 | 14.7 |
| Robustness, 400 draws | 63% | 58% | 51% |

Only cap and benches differ between the three. Temporary fill 165,000 m3. No gate fails. Lifting alone would take 5.98 years in all three; the quarry sets the pace of the lower half.

Conditions (6): two sledges turning on one pad; levers on 0.77 m steps; strength of the wall behind the edge roads (up to 5.7 m) and behind the top roads (up to 3.8 m); crews longer than the pad, on the edge roads and on the top roads. On the edge roads pulling round a post would take 91 people where 86 fit, so levers must finish those turns.

What went wrong in a sample of 100 draws of plan.yaml: headcount over the cap 23, top-road crew longer than a side 18, edge-road crew over the lane capacity 17 (one draw can have several).

## Share of all stone laid

Method (`shares.py`): `evaluate_engine2_supply` returns the build schedule in course order. No course ends before its lifting time or before its stone is cut, pauses are included, and the crew is levelled as in G7. Time 0 is the first course. Within a course stone is laid evenly. The 2.8% left out for the open roads counts only when refilled, after the last course.

| Years from first course | 1 | 2 | 3 | 4 | 6 | 8 |
|---|---|---|---|---|---|---|
| 16,878 people, quarry included | 21.0% | 36.9% | 48.5% | 63.0% | 91.1% | 97.2% |
| 15,400 people, quarry included | 17.4% | 30.5% | 43.7% | 53.0% | 81.5% | 97.0% |
| 9,381 people, quarry included | 10.2% | 17.9% | 25.5% | 33.2% | 48.5% | 63.2% |
| Lifting only, all three | 42.1% | 56.4% | 71.8% | 86.2% | 97.1% | 97.2% |

Course 30 spans 21.00 to 21.72 m and is finished after 2.7, 3.4 and 6.0 years. The site file gives all 145 courses the same height, 0.724 m. They are generated, not measured, so "course 30" is not the real thirtieth course.

## What was tried and why it was dropped

- Two roads instead of four above the ramps: 11.2-11.5 years, slow above 45 m (v05-v09). v10 had four roads fed by two ramps, 11.16 years.
- v01: roads too close together, 5.28 m at course 131 where 5.67 m is needed, G2.
- One leaning rubble ramp with `stands_on_ground` (v04): 29.6 years, and 68 m of road did not fit, G2 to 80 m. One road brings about 200 blocks a day.
- Sledges pulled straight up the face over sheaves (v20): 15.5 years and G4 fails at the top rim (safety factor 0.96 at course 131). The crew also does not fit the lane.
- No ground ramps at all, four edge roads from the ground (v16): 10.07 years and only 9,000 m3 of fill. Nearly equal; I kept the short ramps because they halve the lifting time of the lower courses.
- The fastest possible plan (v14, 10.06 years) uses slopes of 0.15, where the turning crews fit less well. v21 (10.40 years) had 37% robustness because of its 4.5 m pads; 6 m pads and earlier levers cost 0.3 years.

## Every variant run

| Run | Cap / benches | Verdict | Years | P50 | P90 | People | Lifting | Quarry | Channel refill | Fill (1000 m3) | What changed |
|---|---|---|---|---|---|---|---|---|---|---|---|
| v01-2ramps50-chan2-lev | 20000 / 5 | PHYSICALLY_BLOCKED | 12.01 | 14.0 | 16.39 | 18792 | 8.16 | 6.79 | 0.6 | 809 | two rubble ramps to 50 m, two edge roads, levers |
| v02-2ramps40-chan2-lev | 20000 / 5 | PHYSICALLY_BLOCKED | 12.41 | 14.48 | 16.82 | 18213 | 8.3 | 6.45 | 0.73 | 521 | ramps only to 40 m |
| v03-2ramps60-chan2-lev | 20000 / 5 | PHYSICALLY_BLOCKED | 12.48 | 14.83 | 16.98 | 19203 | 8.42 | 7.44 | 0.48 | 1373 | ramps to 60 m |
| v04-1ramp-lean-lev | 20000 / 5 | PHYSICALLY_BLOCKED | 29.63 | 34.82 | 39.51 | 16793 | 25.77 | 7.43 | 0.0 | 1372 | one wide ramp to 35 m, leaning rubble ramp to 80 m, levers |
| v05-ramps45w-chan-top | 20000 / 5 | CONDITIONAL | 11.36 | 13.14 | 15.56 | 19310 | 5.81 | 6.63 | 0.79 | 671 | wider ramps to 45 m, bigger corner pads, narrow top road |
| v06-ramps40 | 20000 / 5 | CONDITIONAL | 11.48 | 13.4 | 15.76 | 18720 | 6.18 | 6.41 | 0.86 | 485 | as v05, ramps to 40 m |
| v07-ramps50 | 20000 / 5 | CONDITIONAL | 11.38 | 13.07 | 15.58 | 19668 | 5.54 | 6.89 | 0.73 | 900 | as v05, ramps to 50 m |
| v08-grade16 | 20000 / 5 | CONDITIONAL | 11.2 | 12.97 | 15.38 | 19232 | 6.08 | 6.5 | 0.79 | 563 | as v05, ramp slope 0.16 |
| v09-4lanes-up | 20000 / 5 | CONDITIONAL | 11.34 | 13.45 | 15.64 | 18422 | 7.34 | 6.5 | 0.79 | 561 | as v05, 4 up 1 down |
| v10-4chan | 20000 / 5 | CONDITIONAL | 11.16 | 12.93 | 15.36 | 19346 | 5.81 | 6.63 | 0.59 | 672 | as v05, 4 edge roads to course 105 |
| v11-4ramps40-4roads | 20000 / 5 | CONDITIONAL | 10.35 | 11.9 | 14.3 | 19245 | 5.33 | 6.63 | 0.63 | 671 | four ramps to 40 m, four edge roads, two top roads |
| v12-4ramps45 | 20000 / 5 | CONDITIONAL | 10.75 | 12.28 | 14.72 | 19532 | 5.38 | 6.95 | 0.57 | 952 | as v11, ramps to 45 m |
| v13-4ramps35 | 20000 / 5 | CONDITIONAL | 10.09 | 11.68 | 14.06 | 18700 | 5.35 | 6.38 | 0.68 | 453 | as v11, ramps to 35 m |
| v14-4ramps30 | 20000 / 5 | CONDITIONAL | 10.06 | 11.72 | 14.09 | 17226 | 5.38 | 6.23 | 0.73 | 290 | as v11, ramps to 30 m |
| v15-steeper | 20000 / 5 | CONDITIONAL | 10.29 | 11.9 | 14.33 | 18141 | 6.08 | 6.26 | 0.63 | 352 | as v13, all slopes 0.18 |
| v16-noramp | 20000 / 5 | CONDITIONAL | 10.07 | 12.23 | 14.3 | 17423 | 7.12 | 6.23 | 1.15 | 9 | no ground ramps at all: four edge roads from the ground |
| v17-ramps30-g12 | 20000 / 5 | CONDITIONAL | 10.15 | 11.86 | 14.24 | 17958 | 5.09 | 6.3 | 0.81 | 388 | as v14, all slopes 0.12 so the crew fits round a post at bends |
| v18-ramps22-g12 | 20000 / 5 | CONDITIONAL | 10.17 | 11.84 | 14.27 | 17127 | 5.41 | 6.23 | 0.9 | 165 | as v17, ramps to 22 m |
| v19-ramps30-lanes42 | 20000 / 5 | CONDITIONAL | 10.24 | 11.94 | 14.34 | 18374 | 4.66 | 6.39 | 0.81 | 465 | as v17, 4 up 2 down on the ramps |
| v20-facetracks | 20000 / 5 | PHYSICALLY_BLOCKED | 15.45 | 18.21 | 20.32 | 15502 | 11.12 | 6.3 | 0.0 | 403 | sledges pulled straight up the 43 degree faces over wooden sheaves |
| v21-final-20k | 20000 / 5 | CONDITIONAL | 10.4 | 12.16 | 14.53 | 17004 | 5.67 | 6.23 | 0.85 | 165 | as v18, edge roads end lower for 20% more height between turns |
| v22-20k-4b | 20000 / 4 | CONDITIONAL | 11.22 | 12.87 | 15.29 | 15565 | 5.67 | 7.53 | 0.85 | 165 | 4 benches |
| v23-15k-4b | 15000 / 4 | BUDGET_EXCEEDED | 11.22 | 12.87 | 15.29 | 15565 | 5.67 | 7.53 | 0.85 | 165 | 4 benches, cap 15000 |
| v24-15k-3b | 15000 / 3 | CONDITIONAL | 13.16 | 14.71 | 17.23 | 12551 | 5.67 | 9.5 | 0.85 | 165 | 3 benches, cap 15000 |
| v25-10k-2b | 10000 / 2 | CONDITIONAL | 16.51 | 18.16 | 20.76 | 9439 | 5.67 | 12.87 | 0.85 | 165 | 2 benches, cap 10000 |
| v26-10k-3b | 10000 / 3 | BUDGET_EXCEEDED | 13.16 | 14.71 | 17.23 | 12551 | 5.67 | 9.5 | 0.85 | 165 | 3 benches, cap 10000 |
| v27-15k-4b | 16000 / 4 | CONDITIONAL | 11.22 | 12.87 | 15.29 | 15565 | 5.67 | 7.53 | 0.85 | 165 | 4 benches, cap 16000 |
| d1-blockmass | 20000 / 5 | CONDITIONAL | 8.69 | 9.88 | 12.39 | 18380 | 3.46 | 6.23 | 0.44 | 165 | DEMO block mass made equal to the block size in the same file |
| d2-quarry1500m | 20000 / 5 | BUDGET_EXCEEDED | 10.4 | 12.16 | 14.53 | 21213 | 5.67 | 6.23 | 0.85 | 165 | DEMO quarry 1500 m away |
| d3-tura180km | 20000 / 5 | CONDITIONAL | 10.4 | 12.16 | 14.53 | 17004 | 5.67 | 6.23 | 0.85 | 165 | DEMO Tura 10x further and lower |
| d4-face450 | 20000 / 5 | CONDITIONAL | 16.11 | 17.73 | 20.33 | 9712 | 5.67 | 12.47 | 0.85 | 165 | DEMO quarry face 450 m |
| d5-tinyquarry | 20000 / 5 | CONDITIONAL | 10.4 | 12.16 | 14.53 | 17004 | 5.67 | 6.23 | 0.85 | 165 | DEMO quarry rock only 100,000 m3 but no edge position |
| v28-20k | 20000 / 5 | CONDITIONAL | 10.7 | 12.52 | 14.88 | 16878 | 5.98 | 6.23 | 0.86 | 165 | v21 with 6 m pads on the top roads, which end at course 130 |
| v29-15k | 17000 / 4 | CONDITIONAL | 11.53 | 13.25 | 15.64 | 15400 | 5.98 | 7.53 | 0.86 | 165 | v28 with 4 benches, cap 17000 |
| v30-10k | 11000 / 2 | CONDITIONAL | 16.83 | 18.5 | 21.09 | 9381 | 5.98 | 12.87 | 0.86 | 165 | v28 with 2 benches, cap 11000 |

d1-d5 are error demonstrations: `plan.yaml` as it was at v21, with an altered copy of the site in memory.
Total: 35 runs here plus 2 runs of the `eval` command = 37 evaluations. Not counted: robustness draws (400 for each of 3 plans, done for v21, v27, v25 and again for the final three), 400 draws to find the causes, the draws inside `eval`, engine calls that only print courses or shares of plans already run, and volume tables from component functions (`parts.py`). `pyramids sensitivity` was tried once and stopped before evaluating.

## Assumptions and sources

Engine primitives and constants are used as they are, with their sources in `evidence/`. No web source was used. My own inputs:

| Input | Value | Source |
|---|---|---|
| Working year / day | 300 days / 8.5 h, one shift | schema default, unsourced |
| Labour | rotating corvee plus professionals | schema default |
| Quarry benches | 5 / 4 / 2 on a 900 m face | unsourced; the most important number |
| Lane widths, lanes, pads, slopes | as above | unsourced design choices |
| Ropes | 4 x 0.05 m | schema default, below the 0.08 m find |
| Lane availability | 0.90 | schema default, unsourced |
| Sightlines | 2 corners exposed, notched sights | unsourced design choice |

Expected traces: seams or a change of bedding in bands about 6 m wide winding up all four sides behind the casing; larger patches at the corners; ramp footings and up to 165,000 m3 of rubble on four sides. I have not checked whether any of these were found at Dahshur.

## Building time from memory, and its influence

Written after the plan was final. From training I remember dates painted on casing and backing blocks, usually read as about 17 years in total, with about 30 courses in 2 to 4 years, and shorter readings of 10 to 11 years. I am not certain of the details.

Two disclosures. While comparing with published ideas after the final run, but before I wrote this section, a search in `docs/findings.md` showed me a line with "about 17 years, or 10 to 11 in a shorter reading". And I knew the rough figure from training throughout. I chose variants by engine years, failing gates and robustness, never by closeness to that figure. The ramp top at course 30 was one of the heights I tested because the task mentions course 30; 30 and 41 differed by 0.02 years.

## Comparison with published ideas

The upper part is close to the edge ramp of Rosell Roig (four roads left open and filled from the top down), which the engine names itself. I knew that idea from the engine code, so this is not an independent discovery. The differences are the four short ground ramps, fewer roads near the top, and levers at the tip.

## Simulator Audit & Loophole Disclosure

Demonstrated:

1. **Block weight and block size disagree** (`evidence/sites/dashur-red/courses.csv`; `scripts/generate_cross_site_dossiers.py:95`). A block of 2.0 x 1.2 x 0.724 m is listed at 2,400 kg at the base and 1,100 kg at the top, which means 1,381 and 633 kg/m3 instead of 2,250. Lifting uses the weight; turning and lever checks use the size. With weights that match the size (d1): 8.69 instead of 10.40 years, crews of 96 where 86 fit. The error works in both directions.
2. **The quarry at Dahshur is never checked** (`engine2/quarry.py:366` and `:251`). The rock volume check is skipped without any message when the quarry's edge is not in the site file. A quarry holding only 100,000 m3 (d5) gives the same verdict and years. The haul is 450 m whichever side the ramp is on; the same ramp at Giza gives 204 to 999 m.
3. **The quarry face decides the result and has the same value as at Giza**: 900 m long, 450 m away in both files. Half the face (d4) gives 16.11 instead of 10.40 years. A quarry at 1,500 m (d2) needs 21,213 people instead of 17,004 and breaks the cap.
4. **Distance and climb from Tura have no effect** (`engine2/supply.py:252`). Ten times further and ten times lower (d3) changes nothing. Hauling the casing from the landing place to the pyramid is not charged; over 1 km (unsourced) that is about 150 people by hand calculation.
5. **`pyramids sensitivity <plan>` always loads Khufu** (`cli.py:243`). With this plan it stops with "65 courses uncovered".

Suspected, not demonstrated:

- Limits on copper, timber, fuel and fodder are schema defaults set for Khufu (`core/schemas.py:238-240` and below); 28 boat crews and the "Khufu branch" flood season also apply at Dahshur (`supply.py:253`).
- Dressing the casing is scaled from Khufu's 320 days by casing volume, not by surface, and does not depend on the workforce (`g6_throughput.py:531`). By surface (0.78 instead of 0.86) it would be about 0.06 years less.
- The site gives a slope of 43.37 degrees, but 105 m on a 220 m base is 43.67.

## Modeling Dissent & Feedback Box

1. **Ramp work takes a full year however small it is** (`g6_throughput.py:154-160`). The crew is limited to the work divided by one working year. v13, v14, v17, v18 and v21 have 165,000 to 453,000 m3 of fill and all get exactly 1.96 years of temporary work and finishing. For 165,000 m3 the engine uses 687 people for 300 days; the 2,000 it allows elsewhere would need about 103 days. That is about 0.43 years too slow.
2. **Refilling the open roads uses the weight of the topmost block** (`g6_throughput.py:566`). For the edge roads 1,434 kg instead of an average of 1,782 kg: 216 days instead of 184 (component calculation for v21), about 0.1 years too slow.
3. The quarry can only open benches in whole numbers up to 5, and stone is not stocked before the work on the ramps begins. A stock would shorten the first years, where this plan waits for stone.
