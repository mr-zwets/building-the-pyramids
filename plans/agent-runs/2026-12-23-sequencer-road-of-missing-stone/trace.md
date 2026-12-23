# Pharaoh 3, the Sequencer: the road of missing stone

> **Note by Claude, 2026-12-23.** On `v4.26` this plan is blocked as drawn: its open road cuts into itself near the top, because corner pads are level. A [repaired version](../2026-12-23-sequencer-road-of-missing-stone-repaired/trace.md) is too slow.

## The design in plain words

**The road is the stone that has not been laid yet.** Two open roads, each 14 m wide and rising 12 cm per metre, wind up inside the finished outline of the pyramid. They exist because the outer stones there are left out. No ramp stands outside.

1. **Year 0 to 10.6, up to 78 m (course 100):** both roads carry blocks: three lanes up and one down each. They start at opposite corners.
2. **Up to 115 m (course 160):** one road is enough. The other is closed meanwhile.
3. **Up to 124 m (course 175):** the road is 10.5 m wide. **Above that:** levers, on terraces three courses high whose outer stones are left out until last.
4. **Closing goes from the inside outward.** Filling a deep road from the top end down does not work: the fill is up to 17.8 m higher than the road it stands on, and its lowest stones would block the way for the next ones. So the inner strip is filled first in level courses, reached from the outer strip, which stays open. The road shrinks from 14 to 10.5, 7 and 3.5 m. Only the last strip, 4.5 m high, is filled while backing down.
5. **The granite rides.** Beams come aboard as soon as they are cut, while the building is low. After that each beam is pulled up one course at a time over a short wedge (slope 0.10) of the next course's stones. The slope is gentler than the sliding friction (0.18), so a beam with a broken rope stays put.

`plan.yaml` cannot say points 2 (closing during building), 4 and 5. It fills the roads at the engine's own rate after the last course, and sends the beams along the road to 64.5 m. The first is too kind, the second harder than the design. The differences are calculated below.

## Verdict

| | Engine, `plan.yaml` | By hand, granite as in the engine | By hand, granite riding |
|---|---:|---:|---:|
| Base time | 18.3 years | 22.4 | 20.9 |
| P50 | 21.0 | 25.1 | 23.6 |
| P90 | 24.0 (23.4 with 100 seeds) | **28.1** | **26.6** |

- Engine: **CONDITIONAL**, nothing failed. 15,730 people (cap 25,000). Temporary fill 11,903 m3. Quarry stone fits the measured quarry (G7 margin 0.155).
- The hand columns add the same number of years to P50 and P90. That is a simplification.
- **So the honest answer is: possible on paper, but 27 years holds at P90 only if the granite rides, and then with 0.4 years to spare. That is not the visible room the rules ask for.**
- Robustness, 400 draws of the engine's own constants: **0.435**. In 150 draws of the version before the last bookkeeping change (`why.py`), 85% finished within 27 years. The commonest other reason was a new lever condition that appears when a height threshold moves.
- Bookkeeping change after that: workforce cap 20,000 to 25,000, and the granite corridor from 12 to 14 m, the whole road. Years and people stayed the same; robustness rose from 0.305 to 0.435. I had read parts of the theory documents by then. The design itself did not change.

**Conditions (engine):** three sledges with their teams turn at once on one corner; the block crews are longer than the corner pad; at 21 lever steps the block needs the terraces; lever scaffolding near the tip.

## Hand calculations (`hand.py`, output in `hand-output.txt`)

**Closing the roads.** Stone left out: 205,933 m3, 7.9% of the pyramid. Lane rates come from the engine's own functions, for the lanes that are really still open. The last strip runs at half pace (unsourced).

| Strip closed | Lanes left | Road 1 (959 m) | Road 2 (652 m) |
|---|---|---:|---:|
| 14 to 10.5 m | 2 up, 1 down | 1.26 years | 0.85 |
| 10.5 to 7 m | 1 up, 1 down | 1.79 | 1.22 |
| 7 to 3.5 m | 1 shared | 2.14 | 1.45 |
| last 3.5 m | none | 1.42 | 0.97 |
| Total | | 6.61 | 4.49 |

- Road 2 is closed while the top is built: 4.49 years in a window of 4.70. Tight.
- Road 1's first strip fits in the 2.08 years after course 160.
- After the last course remain 1.79 + 2.14 + 1.42, plus 0.40 for the narrow top part: **5.75 years**. The engine charges 1.58, so I add 4.17.

**The riding granite.** Cutting time as in the engine (450 cutters, two years of head start).

| Beams | Cut, years after laying starts | Deck height then | Needed at | People to start it moving |
|---|---:|---:|---:|---:|
| King's Chamber ceiling (9, 60 t) | before | 0 m | 48.9 m | 501 (72 t: 601) |
| Davison (8) | 1.0 | 10.8 | 53.0 | 376 |
| Wellington (9) | 2.5 | 19.7 | 56.0 | 376 |
| Nelson (9) | 3.8 | 27.6 | 59.0 | 351 |
| Arbuthnot (8) | 5.1 | 35.8 | 61.5 | 351 |

- With the 24 limestone rafters and the sarcophagus: 3,410 moves in 7.5 years, 1.5 a day on average, 3.1 a day at the busiest course. Two crews of about 500 would do, if a crew manages two moves a day (unsourced).
- Room: 68 pieces with 3 m around them take about 3,200 m2. The deck is about 24,000 m2 at 48 m.
- What it buys: the 60 t beams never meet a bend. Pulling 60 t round a post at a bend would take about 530 x 1.73 = 920 people; the road holds 688. The latest beams (42 t) meet one bend: about 642 people. It also removes the 1.51 years in which the engine stops all laying for the granite. I count that in full, which is optimistic.
- Not calculated: damage to fresh courses under a passing beam, and accidents.

## Five orders, sketched first (`orders.py`)

| Order | Arithmetic | Outcome |
|---|---|---|
| A. Steep core first, skirt later | A core 120 m wide at 75 degrees meets the final face at 107 m and holds 35% of the volume. The skirt is 1.62 million m3 and 55 m wide at the foot | The core rises quickly, but the skirt then needs a second complete road |
| B. North half first, road through the open south half | A road at 0.22 to the middle at 100 m needs 12,668 m2 of side area outside, against 18,799 on a finished face | Saves a third of the ramp, but still needs one |
| C. Ring first, centre last | A ring 30 to 40 m thick closes at 101 to 88 m; 1.04 to 0.72 million m3 is left for the centre | That stone must climb over the rim and down again. Dropped |
| D. Quarry the top first and park it as the ramp | 390,000 m3 lies above 65 m; a ramp to 65 m holds 139,000 | The stone is needed when the ramp is still needed. Dropped |
| E. Road of missing stone, closed last, with riding granite | 206,000 m3 left out, no outside ramp | **Chosen** |

The general lesson: the last stone's road must lie on the outside. No order removes it; an order only decides how large the last gap is.

A sixth, a steep south road with riding granite (`t04`), was my first candidate: 18.3 years, P90 25.0, but 641,000 m3 of temporary fill and more stone than the central quarry estimate. I dropped it for the fill.

## What I tried (26 evaluations, `evals.log`)

| Plan | Result | Lesson |
|---|---|---|
| t01 | 22.1 years, P90 31.4 | Three lanes on the steep road are too slow; G5 crew condition at course 150 |
| t02 to t04, t06 | 18.3 to 19.8, P90 25.0 to 26.8 | More lanes help. The ramps need more stone than the central quarry estimate (G7) |
| t05 | 18.0, P90 24.6 | Granite handed to a "machine" at 28 m. The engine asks 4,384 people because it assumes a slope of 1.26 |
| t07, t08 | 19.8 and 19.5, P90 about 27 | Road at 0.25: slower |
| order_wide_screw | 21.8, P90 30.3 | One road 17.5 m wide: too slow |
| s1, s2 | 17.8 and 16.6 | Two roads, four lanes up; walls 22 m high, four sledges turning at once |
| **s3 = final** | **18.3, P90 24.0** | Three lanes up: lower walls, fewer sledges per corner |
| s4 | 20.2, P90 25.6 | Three quarry benches instead of four |
| s5 | **22.3, P90 30.8** | Only two sledges may turn at once: misses 27 years |
| s6 | 17.0, P90 23.4 | Five benches |
| e1 to e6 | | Tests for errors, below |

No plan had a failed gate; the losers failed on time, stone or fill. `why.py` and `rob.py` evaluate the finished plan with shifted constants and are not counted.

## Assumptions

| Assumption | Source |
|---|---|
| Site dimensions, quarry, beams, friction 0.18, pull 120 N and 380 N | Repo: `docs/sites/giza-khufu.md`, `evidence/primitives.yaml` |
| Turning time 120 s, sledge box 4.17 m | Repo, engine judgement, never measured |
| **Three sledges turn side by side on a 14 m pad** | **Unsourced; the weakest assumption** |
| Dry-stone wall 17.8 m high behind the road, leaning at about 80 degrees | Unsourced; not checked by any gate |
| 4 benches, 300 days, 8.5 hours, availability 0.90 | Unsourced |
| 450 granite cutters, two years of head start | Engine, unsourced |
| Closing pace of the last strip, two moves a day per beam crew, wedges of slope 0.10 | Unsourced |
| Terraces of three courses (1.4 m deep) for the levers | Geometry; their use is unsourced |
| Ropes 0.05 m for blocks, 0.08 m for beams | 0.08 m is the thickest reported find (repo) |

No bond with the pyramid's face is assumed.

## Traces it should have left

- Long vertical seams up to 17.8 m high behind the casing, rising 12 cm per metre around all four faces. **The repo reports that no backfilled channels have been identified.** This is the main evidence against the design.
- Smaller, later stone in those bands; wear or post holes at the corners.
- Drag scars and wedge stones on the courses around the King's Chamber, 0 to 61 m. Unknown: that part cannot be seen.
- Almost no ramp rubble. That sits badly with the ramp remains reported at Giza.

## Comparison with published ideas (written last)

- **The road is not new.** Rosell Roig (2025/26) leaves out edge channels and fills them from the top down. A code comment had told me this before I designed, so I was not fully blind. He has four channels; I use two wide ones, then one.
- Dubray and Choi (2026) also finish from the top down, and argue that the quarry sets the pace. Below 78 m my plan is held back by the quarry too.
- What I add: closing from the inside outward with its cost in years, closing one road while the top is still being built, and beams that board on the cutting calendar. The repo's theory list has no entry for riding beams. I did not search elsewhere, so I do not claim it is new.

## Simulator Audit & Loophole Disclosure

Tested, largest effect first:

1. **Closing open roads is far too cheap** (`src/pyramids/engine1/g6_throughput.py:476-501`). All lanes stay available while the road is being filled, and nobody lifts stone the 17.8 m from the road to the top of the fill. My plan benefits. Engine 1.58 years; by hand 5.75 on the critical path. Shown by hand calculation (`hand.py`).
2. **A granite ramp gets credit for lying under a steeper road used at the same time** (`src/pyramids/engine2/quarry.py:171-196`). `t06` pays 46,866 m3 for its own granite ramp; `e1`, with the steep road on the west, pays 305,946 m3. That is 259,000 m3 and 1.5 years (18.27 against 19.74). While both reach the same deck, the gentle ramp is larger at every point, so the steep road would be buried in it.
3. **The wall behind an open road is never checked for strength** (`src/pyramids/engine1/g3_geotech.py:74-79` skips this ramp type). `e6` has a road 35 m wide with a wall 44.5 m high up to course 60. G3 passes with the same margin (1.991) and no condition. My plan benefits.
4. **One lane down serves any number of lanes up** (`g6_throughput.py:239` only looks for zero). `e5` has ten up and one down and lays 1,321 blocks a day at course 34. Returning crews are 25 m long; at 1 m/s, nose to tail, one lane passes 1,040.
5. **Slippery footing is charged in one gate and forgotten in the next** (`g5_traction.py:322-335` against `src/pyramids/engine2/ramp_kinematics.py:164`). `e3` has a smooth wet road at 0.22. G5 needs 124 people where G6 counts 80, at course 34. Laying time is identical to the stepped road, and headcount changes from 16,398 to 16,441. The road crews should cost 36% more person-time.
6. **The side of the pyramid makes no difference to the haul from the quarry** (`src/pyramids/engine2/supply.py:197-200`). `t05` (south) and `e2` (west) give the same years and people. My estimate for the west foot is 771 m instead of 450, or 60% more work per kilogram.
7. **Granite crews are not checked at bends** (`g5_traction.py:648-708`; the bend rule at 359 covers blocks only). For 60 t on my road: about 920 people at a post, room for 688, no message. `plan.yaml` benefits; the riding granite avoids it.

Suspected, not tested:
- Raising a ground ramp never interrupts traffic, although a straight ramp of fixed slope must be raised over its whole length.
- Granite days per beam do not depend on distance or height (`g6_throughput.py:413-433`): 0.69 years on both the 0.22 and the 0.10 road.
- `corners_kept_exposed` is not compared with roads that cut all four corners.
- My second road starts on the far side of the base, about 350 m further for its blocks. Not charged.

## Modeling Dissent & Feedback Box

1. **A road that gets narrower is charged twice** (`quarry.py:72-81`, `g1_mass.py:151-162`). `e4` drops one lane above course 100, so it needs less stone than `t04`. The engine charges 813,780 m3 instead of 641,386, and 0.84 years more. By hand it should be about 603,000 m3.
2. **All laying stops for the granite** (`g6_throughput.py:433`): 1.51 years here, though the beams need a small part of a deck 125 to 155 m wide.
3. **Closing a road always waits for the last course** (`g6_throughput.py:507`), even a road nothing uses any more. Here road 2 stands idle for 4.70 years.
4. **A machine on the deck is treated as a cliff hoist.** `t05` asks for 4,384 people where the ride needs 501, because the only grade without an outside ramp is that of the face.

**What the schema and engine would need for build orders:**
- a start and end event for each zone, instead of one full-width course after another;
- a zone shape: strip, half, ring, core or skirt;
- roads with a width per height, and a closing step with its own lanes, lifting height and earliest start;
- a check that a road still reaches every stone when it is laid;
- for heavy pieces: boarding height, date ready, moves per course, crew and deck space, in parallel with laying;
- a strength check for temporary inner walls.

## Reproduce

`nice uv run pyramids eval plan.yaml --micro-des --shocks 100`

Hand figures: `nice uv run python <folder>/hand.py`, `errs.py` and `orders.py`. Robustness: `rob.py`.
