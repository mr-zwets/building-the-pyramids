> Archived unchanged from the agent's own run. Every result below was computed with engine v4.1, before the
> v4.2 rule changes this trace helped to cause. For the same plan under the current rules see `report.json`
> here and the v4.2 entry in `docs/findings.md`. Local file paths were shortened; nothing else was edited.

# Trace: Pharaoh 1, "the Traditionalist" (strict W1a, 2560 BCE)

## The design in plain words

1. **South ramp, courses 1-80 (z = 0-65.1 m).** One straight ramp of dressed stone, 22% grade, 296 m long, 39 m wide (6 lanes up, 2 down, 4.9 m each), with a stepped roadway and bollard/chock stations of the Hatnub type. It carries about 83% of the pyramid volume and all the granite.
2. **Hairpin ramps, courses 81-150 (z = 65.1-109.1 m).** One narrow ramp on each face: 13% grade, 1 lane up and 1 down, 2.2 m each, 4.4 m in total.
3. **Wrap-around ramp, courses 151-202 (z = 109.1-139.7 m).** One ramp around all four faces: 14% grade, 4.4 m wide.
4. **Levers, courses 203-210 (the last 6.9 m).**

The ramps in 2 and 3 sit on the pyramid face. They hold only because the plan declares a seating: rough casing blocks are set with undressed stock, horizontal ledges about 0.10 m deep are cut in it, and the base stones of the ramp are bedded flat on the ledges. The ledges are dressed away from the top down with the ramp.

Haulage is by people on wetted tafla and sleepers. There are no sheaves, no rope redirection and no novel assumptions. Bulk ropes are 60 mm and granite ropes 63 mm (36 per beam), both under 0.08 m.

## Two outcomes

| | Without the declaration | With the declaration (delivered plan) |
|---|---|---|
| Same design, cohesion 0 | `G3` HARD_FAIL, FoS 0.47 < 1.20 at z = 109.2 m; both upper phases need 22 kPa | PASS, FoS 1.48 with 31 kPa declared |
| Best alternative with nothing on the face | `G1` and `G7` HARD_FAIL, 32.6 years (straight ramp to z = 117.3 m) | not needed |

**No valid design without the declaration was found.** One plan without it is reported as PASS by the evaluator, but only through a loophole (`a2` below), so it does not count.

## What was tried

Files are in `variants/` (`.yaml` and `.out`).

| Plan | Idea | Result |
|---|---|---|
| Archived W1a plan | Reference | `G3` fails, FoS 0.47 at z = 102.9 m, needs 76 kPa; 21.7 yr |
| `a1-straight-to-lever` | Freestanding stone ramp, 28%, 25 m wide, to z = 117.3 m, then levers. No face ramp | `G3` passes (+0.449). `G1` fails at z = 117.3 m: 1.72 Mm3 of spoil against 1.2 Mm3 for the sink. `G7` fails: 32.6 yr against 27 |
| `a3-straight-lean` | Same, 28.5% and 15.6 m wide | `G1` fails (1.51 Mm3); `G6` and `G7` fail (36.9 yr) because two up-lanes are too few |
| `a2-groundzigzag-loophole` | Hairpin ramp on four faces from course 1 to 189 | Evaluator: PASS, 24.4 yr, P90 31.6. **Rejected as a loophole** (see the audit) |
| `b1-4face` | South ramp to z = 65.1 m, 4.4 m face ramps above, 30 kPa | PASS, 21.6 yr, P90 26.9, pass rate 72% |
| `b2-lean`, `b3-4lanes`, `b4-3face` | 5 up-lanes; 4 up-lanes; hairpins on 3 faces | PASS; P90 27.0, 28.7 and 31.0 yr |
| `c1` to `c4` | 6 up-lanes; hairpin height, lane width and a wider top ramp varied | PASS; P90 26.0-26.4 yr |
| `d0-same-no-declaration` | Delivered design with cohesion 0 | `G3` fails, FoS 0.47 at z = 109.2 m |
| `plan.yaml` | Delivered design | PASS |

Why a straight ramp cannot finish under these rules: levers are only allowed above 80% of the height (117.3 m), and the ramp's stone volume grows roughly with the square of its height or faster. At 117.3 m the simulator charges 1.25 Mm3 of retaining wall.

The first drafts used 28 granite ropes of 63 mm. Changing to 36 ropes raised the 400-draw pass rate from 79% to 83%.

## Final verdict

`PASS`, worldview check `PASS`, concordance label `ATTESTED`. That label does not examine the ledges (see the audit).

| Quantity | Value |
|---|---|
| Duration, base / P50 / P90 | 21.6 / 23.8 / 26.4 years (limit 27) |
| P99; on-time share | 34.3 years; 93% of 100 shock runs |
| Headcount | 10,398 (declared cap 25,000) |
| Temporary works | 692,722 m3, of which 314,658 m3 masonry; none assumed recycled |
| Limiting process | Quarry, 16.0 years at 512 m3/day |
| Engine-constant pass rate, 400 draws | 83% (332 of 400) |

| Gate | Reported margin | Governing item |
|---|---|---|
| G1 | +0.512 | Spoil sink, z = 65.1 m |
| G2 | +0.273 | Hairpin turn pad, z = 109.2 m |
| G3 | +0.283 (FoS 1.48 against 1.20) | Sliding on the face; depends on the declaration |
| G4 | +1.962 (FoS 3.46 against 1.50) | Rope, King's Chamber ceiling beams |
| G5 | +0.356 | Haulers per lane, south ramp |
| G6 | +0.325 | Schedule |
| G7 | +0.202 | Coupled schedule |

Micro-DES: 0 deadlocks, highest lane utilisation 0.94 at course 195, smallest corner clearance +0.58 m.

**Robustness.** In the 68 failing draws the violations were: levers starting too low when the allowed start is redrawn above 95% of the height (53), schedule (15), and rope strength (3). A draw can have more than one. This is dependence on uncertain constants, not a probability that the method was used. The draws do not vary the declared seating strength.

**Corner cases.** The plan passes all six combinations of optimistic or central primitives with low, central or high bedrock. It fails all three pessimistic combinations (32-37 years, plus rope and hauler shortfalls), so it survives 6 of 9.

**The P90 is only 0.6 years inside the limit.** That margin is thin.

## The seating mechanism, checked by hand

The simulator only compares a declared number with a required one. These hand calculations use its own geometry (face tangent 1.273, 2300 kg/m3, ramp width 4.4 m).

| Step | Value |
|---|---|
| Ramp weight per metre of run | 278 kN |
| Rough courses in contact (0.65 m each) | 8.6 |
| Load per ledge | 32 kN per metre |
| Bearing stress on a 0.10 m ledge | 0.32 MPa (simulator's rock-mass limit: 8.25 MPa) |
| Average shear through the course height behind the ledge | 0.05 MPa |
| Tread available if a block is left fully square | 0.51 m |

- The stress is low. The weak point is whether such ledges existed, not whether limestone could carry the load.
- The check assumes even bearing. It covers neither eccentric load, chipped edges and poor bedding, nor earthquakes.
- 31 kPa is 1.4 times the 22 kPa needed, and 40% of the 76 kPa the archived plan needs. Demand falls in proportion to ramp width, which is why these ramps are narrow.
- **No source for an achievable value has been collected.**

I also applied one geometric rule that the simulator lacks for hairpins: each leg must rise at least the ramp width times the face tangent (5.6 m), or stacked legs overlap. At course 150 a leg rises 6.6 m. The wrap-around ramp rises 6.5 m per turn at course 202.

## Assumptions and sources

| Assumption | Source |
|---|---|
| Calendar, workforce, shift, donkeys, 27 years | W1a preset, `worldviews/W1a-mainstream-strict.yaml`; workforce cap set lower, at 25,000 |
| Steep ramp with stairs and post holes, 20% or more, Khufu-era | [Live Science](https://www.livescience.com/63978-great-pyramid-ramp-discovered.html), [Archaeology](https://archaeology.org/news/2018/10/31/181031-egypt-quarry-ramp/) (read as search summaries). The repository records about 29% from Gourdon et al. 2020. Hatnub is an alabaster quarry, not Giza |
| A 39 m wide, 65 m high version of that ramp | **Unsourced extrapolation** |
| Ropes up to 63 mm | `rope_thickest_find_m`: Lucas 1948, 63.5 mm. The find dates from ca. 320-20 BCE, so Old Kingdom use is an inference |
| 36 ropes on one beam pulling evenly | **Unsourced**; the simulator applies a load-sharing penalty |
| Friction 0.18, pull 190 N, 80 W, quarry rate | `evidence/primitives.yaml` |
| Stone-on-stone friction 0.6 | `masonry_joint_mu` |
| Casing set rough, then dressed | Rough granite casing survives at [Menkaure's pyramid](https://en.wikipedia.org/wiki/Pyramid_of_Menkaure). That is granite, a later reign, and not a ramp seat |
| Ledges cut in the stock to carry ramps; 31 kPa | **Unsourced** |
| Lane widths, turn pads, 90% availability | **Unsourced** design choices |
| Lever start height, haul speed, lane packing and most engine constants | **Unsourced**, per `evidence/engine-constants.yaml` |

## Predicted traces at Giza

| Trace | Found? |
|---|---|
| Large stone ramp footing south of the pyramid, toward the quarry | Partly. [Hawass](https://english.ahram.org.eg/News/527731.aspx) reports remains of a ramp from the quarry to the south face. They are described as rubble and tafla walls with sand and gypsum fill, [not dressed stone](https://gizamedia.rc.fas.harvard.edu/images/MFA-images/Giza/GizaImage/full/library/hawass_fs_stadelmann.pdf). This conflicts with the wall type used here (both read as search summaries) |
| About 0.69 Mm3 of ramp debris, including 0.31 Mm3 of masonry | Disputed. Quarry fill has been read as dismantled ramps; [a 2026 preprint](https://www.preprints.org/manuscript/202610.0852/v2) reports that others find too little debris (search summary) |
| Bollard or post sockets along the south ramp line | None known to me; not searched systematically |
| Ledge remnants or bedding marks on casing, or horizontal tool bands on backing stones, above z = 65 m | None known to me. Nearly all Khufu casing is gone and final dressing would remove ledges, so absence is weak evidence |
| Casing blocks in later buildings with one horizontal cut across rough stock | Not known to have been looked for. This is the most useful test |

## Simulator Audit & Loophole Disclosure

Paths are relative to `src/pyramids/`.

1. **A hairpin ramp starting at course 1 skips the face-sliding check** (`engine1/g3_geotech.py:93-96`). `a2` passes with FoS 1.75 and no declaration. It is not sound:
   - Leaning on the face at friction 0.6, its toe pushes outward at a ratio of 0.79. The friction-only FoS at the toe is therefore 0.76.
   - Its legs overlap above roughly z = 82 m. `engine1/g2_geometry.py:92-107` only asks for 12 m of straight run, whereas spirals do get a pitch check.
   - Wall height is capped at 35 m (`g3_geotech.py:82`).
2. **The declared cohesion is never tested** (`core/schemas.py`, `face_interface_cohesion_pa`). Any non-empty text unlocks up to 200 kPa. There is no check of ledge size or bearing, no cost and no added time. My pass depends on this field. The robustness test does not vary it either.
3. **The concordance label ignores the seating** (`engine1/simulator.py`, `_classify_concordance`). My plan is labelled `ATTESTED` although its ledges and its large Hatnub-type ramp are not attested at Giza.
4. **Access to the other faces is free.** Hairpins starting at z = 65 m on the north, east and west need a level path around the pyramid from the south ramp. I estimate 510 m and 6,300 m3 (0.9% of temporary works). It is not charged, and neither is its traffic.
5. **Recycling ignores what is still in use** (`engine1/g1_mass.py:90-93`). A lower ramp can be recycled into upper courses while it still feeds them. I set recycling to 0; the archived plan uses 50% and 30%.
6. **`internal_masonry` on a straight ramp appears to avoid quarrying.** `engine1/gate_common.py:141-144` adds its walls to fill but not to masonry. Found by reading, not run and not used.

## Modeling Dissent & Feedback Box

1. **Tall ramps are charged for walls wider than the ramp** (`engine1/gate_common.py:136-140`). This decides the no-declaration case.
   - At z = 117.3 m each side wall has a 60.9 m base, 122 m for the pair, on a ramp 25 m wide. The charge is 1.25 Mm3 of walls plus fill.
   - A solid stone ramp of the same size is 0.48 Mm3.
   - Putting that volume through the simulator's own rates by hand gives about **21.5 years instead of 32.6**. Toe stress would be about 2.6 MPa, and the overturning FoS under a 0.1 g sideways load about 2.1.
   - Suggested change: cap wall volume at the solid prism, and add a slenderness and earthquake check for solid ramps. This is a hand estimate, not an evaluator result, but **a design with nothing on the face might then pass**.
   - The same error affects my lower ramp: 0.27 Mm3 of walls plus fill, against 0.31 Mm3 if solid.
2. **Hairpin volume is overcharged** (`engine1/gate_common.py:170-176`). It uses a mean depth of up to 15.8 m for any width. My 4.4 m ramp is charged 23,500 m3 per face against 4,200 m3 geometrically, or 5.6 times.
3. **A face ramp standing on lower works cannot be described** (`g3_geotech.py:93-96`; `core/invariants.py`, `check_course_coverage`). Phases may not overlap, so a hairpin founded on the ground but used only above course 80 has to be treated as sliding. A check of toe support would be more accurate for that case and for loophole 1.
4. **The lever rule is a step** (`engine1/g2_geometry.py:199`). Levers are banned at 79.9% of the height and allowed at 80.0%, and the constant is unsourced. It causes 53 of my 68 failing draws. A rule based on cribbing height and tread width would be better.
5. **Ramp stone is never reused** (`engine2/supply.py:124`). All 0.31 Mm3 is quarried in addition to the pyramid, even if recycling is declared.

## Evaluation budget

- 16 command-line plan evaluations of 60, including the archived plan and a last run after a wording change in the plan description. `eval_count.log` has three extra entries from a mistyped path that evaluated nothing.
- 24 single API evaluations: nine corner cases and three attribute readings, on two plan versions. Total 40 of 60.
- Not counted against the 60: robustness draws. I ran the 400-draw function and an identical 400-draw run that records reasons, on two plan versions. The `eval` command also runs 100 draws itself for each passing plan.
- Volume, seating and solid-ramp figures come from `wall.py` and `hand.py`, which call closed-form functions only.

## Reproduce

```bash
uv run pyramids eval plans/agent-runs/2026-12-22-strict-w1a-traditionalist/plan.yaml --micro-des --shocks 100
uv run python plans/agent-runs/2026-12-22-strict-w1a-traditionalist/rob.py plans/agent-runs/2026-12-22-strict-w1a-traditionalist/plan.yaml
```

The evaluator ran on the uncommitted working tree on top of `f0c8707`.
