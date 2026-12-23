# The Dreamer: no ramp, oxen on the plain, and beams that ride up on wet wood

> **Note by Claude, 2026-12-23.** Written by a design agent on engine `v4.24` and kept as delivered, apart from file paths. Test plans and scripts it names were not archived. The errors it reports were then fixed: on `v4.25` it is blocked as drawn, because its second shift needs 3,216 oxen and it has 3,000 ([decisions](../../../docs/ai-workflow/v4.25-decisions.md)).

Engine v4.24, site `giza-khufu`. Files: `plan.yaml`, `make_plan.py` (writes every variant), `ev.py` (runs one), `evals.log` (count),
`hand.py`, `hand_time.py`, `jack_timeline.py`, `variants.py`, `robust.py`, `final-eval.txt`.

## 1. The design

**There is no ramp.** Two devices replace it.

1. **Edge lines for the blocks.** Greased timber tracks run up the south and north faces beside the pyramid's edges (arrises). An edge rises at
   42 degrees, the face at 52. The rope passes a log roller at the rim of the deck, turns onto the west or east face, comes down, passes a second roller
   at the foot and ends at ox teams that walk away over level ground. No animal climbs, and the rope crosses only a corner of the deck.
   There are 12 lines a face up to course 75, then 8, 6, 4 and 2. From course 176 (about 124 m) levers finish the tip.
2. **Swelling-wood jacks for the 43 granite beams and 24 limestone rafters.** The beams are brought onto the lowest course and rise with the building. Each rests on
   two stone piers. Beside each pier stands a stack of thin, sun-dried planks. Water makes the planks swell and lift the beam a few centimetres. Shims
   go into the piers, the wet planks go out to dry, dry ones go in. The dry desert air is the energy source.

## 2. Verdict

| | Evaluator | With my own correction for late beams (section 5) |
|---|---:|---:|
| Verdict | CONDITIONAL, nothing impossible | Misses the margin unless granite work starts earlier |
| Base time | 19.7 years | 21.2 to 23.5 years |
| P50 / P90, 10,000 runs | 22.6 / 25.7 | about 24 to 26.5 / 27 to 29.5 (correction simply added) |
| P50 / P90, 100 runs (official command) | 22.7 / 25.4 | |
| Chance within 27 years | 96% | not calculated |

- People: 30,747 at the peak, limit 36,000. Two shifts a day, 300 days a year. Oxen: 3,000. Temporary works: 52,666 m3, nearly all the flat charge for cribbing.
- Robustness over the engine's constants, 400 draws: **64%**. Over the 3 x 3 box of physical values: **67%**.
- In the pessimistic corner the plan is **blocked**: rope safety factor 0.89 and rim anchorage 0.99 on the first phase, and 32.5 years.
- With one shift a similar layout takes 25.7 years, P90 33.1 (`t26`). **The deadline depends on working two shifts**, partly in the dark on a 42 degree track.
- With oxen pulling 450 N instead of 750 N the result does not change, because 3,000 animals still cover one shift of teams (section 6, error 1).

**My judgement.** The edge lines are ordinary mechanics and could have worked for ordinary blocks, at a high accident risk. The wood jack is
sound in principle for one beam. For 67 beams at the pace of this building it is unproven and probably too slow without earlier granite deliveries. I do not claim a clean pass.

Conditions the evaluator lists: how both devices work is taken from the plan; ox teams of 25 to 67; staging for levers on steps 0.43 m deep, and 21 steps that hold less than half a block;
crews for the granite machine; fuel 2% over its ceiling.

## 3. Edge lines by hand (`hand.py`)

**Geometry.** tan(arris) = (14/11)/sqrt(2) = 0.900, so 42.0 degrees. The pull is 11% less than on the fall line. The rope turns 148 degrees at the rim, about the half turn the engine assumes.

**Force** = m g (sin a + mu cos a) / eta.

| Block | Engine values: mu 0.18, eta 0.82 | Two rollers, 0.82 x 0.93, mu 0.14 | Bad day: mu 0.24, eta 0.72 x 0.90 | Oxen at 750 N | Oxen at 450 N |
|---|---:|---:|---:|---:|---:|
| 2.2 t | 21.1 kN | 21.8 kN | 28.2 kN | 29 | 47 |
| 2.9 t | 27.8 | 28.8 | 37.1 | 38 | 62 |
| 4.8 t, heaviest above course 16 | 45.8 | 47.4 | 61.2 | 62 | 102 |

The plan has one loss factor for the rim. The foot roller (0.93, unsourced) is covered only if greased rails reach mu 0.14; timber on greased timber is 0.036 to 0.164 in `evidence/primitives.yaml`.

**Energy.** Oxen only; no ballast. FAO gives a sustained pull of 10 to 12% of body weight for bovines ([FAO](https://www.fao.org/4/W0613T/w0613T0g.htm)). For 400 kg animals, an unsourced guess, that is 390 to 470 N, well under the engine's 750 N.
At 450 N an average block (2.9 t) needs 62 oxen: 24 lines x 62 x 2 shifts = 2,976, about the whole herd, with no reserve for illness.

**Size.** Lines 3 m apart. Teams stand abreast in a block, not in one file: 62 oxen are four files of 16, about 45 m long (unsourced spacing). They need up to 185 m of walk plus their own length. West (600 m) and east (350 m) have room, north (70 m to the cliff) does not, so all teams walk west or east.

**Cycle.** Handling 210 s (unsourced), up at 0.5 m/s, back at 0.8 m/s (unsourced): 283 s at 15 m, 453 s at 50 m, 696 s at 100 m. Declared floor 420 s. The engine charges 646 s at 50 m and 1,201 s at 100 m, so it is on the safe side.

**Rope.** Five ropes of 60 mm, below the 80 mm of the thickest find. The working limit is the pessimistic corner above.

**Timber.** Two rails, sleepers and trestles for a line to 124 m: about 32 m3; with ten sets of worn rail faces roughly 200 m3 (unsourced life). Declared: 200 m3 per line and phase, so a long-lived line is billed up to five times.

**Stability.** The rope pulls the rim down and outward with nearly twice its tension. The number of lines falls with height so that the engine's anchorage factor stays at 1.5 or more.
Tying opposite rims together across the deck would cancel much of the outward part; not credited.

**When something breaks.** An unstopped sledge from 100 m reaches about 41 m/s at the foot, so nobody may stand below a line. A pawl that catches only on the next 0.7 m stone step lets a 2.2 t block slide 1.05 m,
to 3.4 m/s and 12.7 kJ: about 140 kN if stopped in 0.10 m. For 6.3 t it is 402 kN. That can chip stone or tear the rail loose. Cleats every 0.15 m cut this to 49 and 140 kN. A 0.15 m square acacia pawl crushes only at about 990 kN,
but its hinge and lashings are not designed. A broken rope whips across the deck corner. Five ropes give a spare; the four left hold the still load in the engine's check.

**Wear.** Rails, grease, rollers and hooves are not simulated. Grease per block is not charged.

## 4. Swelling-wood jack by hand

- **Load.** 60 t is 588 kN. Two stacks of 1.2 m2 carry 0.24 MPa. Ash wood dried in an oven, held and soaked reached 3.4 MPa (radial) and 4.2 MPa (tangential); two thirds or more of that built up in hours, the peak took 15 to 18 h ([Ispas 2013](https://webbut.unitbv.ro/index.php/Series_II/article/download/1129/1009)). Pine at 12 to 15% moisture gave 0.8 to 2.1 MPa (a review found by search, not read in full). So force is not the problem.
- **Stroke.** I assume 3 to 5% free swelling from sun-dry to soaked and 2 MPa at full restraint (both unsourced for sycamore, acacia or cedar). A 1 m stack then gives 26 to 44 mm, a 2 m stack 53 to 88 mm. Reaching 64.5 m takes about 730 to 2,450 strokes.
- **Cycle.** One stroke a day, limited by soaking and drying, not by labour. Planks about 1 cm thick are needed to soak through in hours (unsourced).
- **Energy.** Lifting all 67 heavy pieces takes 1,570 MJ. Water: about 280 kg a stroke for a 1 m stack, so 19 to 37 t a day for all beams. That is 60 to 125 water carriers the evaluator does not charge.
- **Wood.** 2.4 m3 per metre of stack height, three sets, 67 pieces: about 480 m3 for 1 m, 965 m3 for 2 m. The engine bills 1,200 m3 for granite rigging.
- **Wear and creep.** Wood squeezed while wet loses thickness with every cycle. Nobody has measured this over hundreds of cycles; I expect it to set the life of the planks. Safety factor on pressure about 8 at 2 MPa; the real limit is loss of stroke.
- **Stability and failure.** The stacks must swell evenly. A tilt of 5 degrees over 7.5 m is 0.65 m, so the ends are raised in turn by one stroke at most. Shims follow within one stroke, so a collapsed stack drops the beam only a few centimetres. That fall can still crack granite, and a cracked beam at 50 m has no replacement route.
- **Space.** 67 bays take about 5% to 7% of the deck at 50 m (unsourced spacing). Blocks must go round them.

The plan declares a course of 0.7 m as one cycle with 900 s of deck time. The daily strokes run beside the laying work. **This is my claim, not a simulated result.** If every stroke stopped the site for half an hour, the granite would take 23 years (`test-jack-serial-strokes.yaml`: 42.7 years).

## 5. The weakest point: do the beams arrive in time? (`jack_timeline.py`)

The evaluator lets a beam be finished just before its own course. Here it must be on site while the building is still low, then climb. The deck needs the last granite beams in year 5.8. Cutting takes 7.1 years and starts 2 years before the first course.

| Climb per day | Wait with a 2-year lead (engine) | Wait with a 5-year lead |
|---:|---:|---:|
| 30 mm | 6.1 years | 3.1 years |
| 45 mm | 3.8 | 0.8 |
| 60 mm | 2.7 | 0 |
| 90 mm | 1.6 | 0 |

So the design fits only if the granite is started about five years ahead, or if a different design accepts a pause of 2 to 4 years.

## 6. What I tried

1. Six lines a face to course 196: 21.0 years but blocked. Too wide for the face and rim anchorage 0.27 at about 135 m (G2, G4).
2. Two lines higher up: rim holds (1.1 to 1.4), time 26 to 28 years, P90 35 to 38.
3. More lines low down, fewer high up, one shift: 23.8 to 24.3 years, but too few oxen for the lines (G5). With enough oxen P90 is still over 30.
4. Two shifts: 18.3 to 21.5 years. I chose the layout whose rim anchorage stays at 1.5, not the fastest one.

**Evaluations:** 30 of 60 (`evals.log`), besides the required robustness draws and the nine corner runs. The two scripts that call the engine directly are counted.

**Blind rule.** I ran `git log` in my first batch, before I had read that git history was off limits. It showed five commit titles that were already in my context. I also listed the file names under `plans/`. No plan, report or theory document was opened before the design was final.

## 7. Assumptions

| Assumption | Value | Source |
|---|---|---|
| Track friction, start | 0.18, 0.25 | Engine value for sleepers; start value unsourced |
| Roller loss at the rim | 0.82 | Engine; no Old Kingdom rotating roller of this size is known to me |
| Ox pull | 750 N | Engine; FAO suggests less for small animals |
| 24 lines at once, 3 m apart | | Unsourced |
| Two shifts | 1.35 x output | Engine constant, unsourced |
| Handling 210 s, floor 420 s | | Unsourced |
| Wood swelling, daily stroke, plank life | section 4 | Pressure sourced for other species; the rest unsourced |
| Beams rise beside the laying work | | Unsourced claim |

## 8. Traces it should have left

I made no search of excavation reports for these, so "found" below reflects only the repo dossier and general knowledge.

| Trace | Found? |
|---|---|
| No remains of a large ramp for the upper courses | Fits, but absence proves little |
| Grease, wear or sockets on core steps beside the four edges, none in mid-face | Not known to me; the edges are badly damaged |
| Rope wear on corner blocks at every level | Not known to me |
| Worn or strained foot and leg bones of draught cattle, dung layers, ox ground west and east | Cattle at Heit el-Ghurab are described as prime young food animals: against the plan |
| Columns of thin stone shims and water marks beside the King's Chamber | Not known to me; testable by endoscope |
| Crushed or stained zones near both ends of the beams' undersides | Not known to me; testable now in the relieving chambers |

## 9. Compared with published ideas (written after the design was final)

- **Loehner's rope rolls** (`docs/theories.md` 4.3) are the nearest relative: tracks on the face with ropes turned at the top. New here, as far as I know: following the edge, crossing only the corner, and oxen on level ground.
- **Levers and raising in steps** (4.1) share the idea of lifting and shimming. I found no proposal that uses swelling wood as the jack. Wetted wooden pegs are known only as a claimed way to split stone.
- One web search found nothing matching either device. That is weak evidence of novelty.

## Simulator Audit & Loophole Disclosure

Demonstrated, most serious first. Paths are under `src/pyramids/`.

1. **Animals on the bare face pass if the phase is a `novel_edge`.** `engine1/g5_traction.py:226` blocks animals on a steep face only for `flank_track` and `rolling_cradle`; the matching check for people is at line 283. `test-ox-climb-face.yaml` removes the rope turn, so the oxen must climb 42 degrees: still CONDITIONAL, 19.9 years, and the team *falls* from 67 to 55. `test-people-climb-face.yaml` has 328 people a block climbing the same slope: it gets a crowding condition but none about footing, and fails only on headcount (36,026 against 35,000).
2. **The second shift's oxen are free.** `engine1/g5_traction.py:175-176` asks for one team per line whatever the number of shifts, while `engine1/g6_throughput.py:389` gives every animal the working time of both shifts. `t16-earlier-candidate.yaml` with 2,700 oxen and `test-ox-one-shift.yaml` with 1,340: both 19.94 years, P90 26.26. All tests in this section use that slightly smaller layout (10 lines low down). People are counted for both shifts.
3. **Granite can be ready too late for a machine that starts at the ground.** `engine2/supply.py:318-330` compares cutting time with the course where a beam is laid, not with when its lift must begin. For my plan the missing wait is 1.6 to 3.8 years at 90 to 45 mm a day (section 5).
4. **A granite machine has no minimum lifting time.** `engine1/g6_throughput.py:500-510` uses the declared cycle, with no speed limit like the one for blocks at line 296. `test-jack-1s.yaml` declares one second for the whole lift of a 60 t beam: 0.43 years for all beams, against 0.52, and only one extra condition.
5. **A track label changes the ox team by 2.5 times.** `engine1/g5_traction.py:169-173`: with `wetted_tafla_sleepers` the oxen lose 60% of their footing on slopes, even when they walk on level ground; friction itself comes from the plan. `test-label-tafla.yaml`: 166 oxen a team instead of 67, blocked. I use the label `wetted_sand`, which avoids this. Both outcomes rest on a label: too strict for my design, and an easy escape for a design whose oxen do climb.

Suspected, not tested:
- The rim check (`engine1/g4_rigging.py:216-255`) looks only at sliding of the rim blocks, not at a single corner block tipping.
- `engine1/g4_rigging.py:634-641` lowers the reported safety factor when granite bends too much but adds no message, so a cracked beam would not fail a plan.
- Water, grease and ox handlers at the lines are not charged to such machines.

## Modeling Dissent & Feedback Box

1. **People are charged for ballast that does not exist.** `engine1/g6_throughput.py:242-250` cuts the efficiency of any `human_reset_paid` device to a third, and lines 459-463 add crews to carry ballast back up, even with `ballast_mode: none` and `direct_haul`. Only capstans and gantries are exempt. `test-drive-capstan.yaml` changes that one word: headcount 29,917 to 28,260, stacking crew 4,799 to 3,564. (The same change also drops the rim friction from the team, 67 to 55, which is too lenient.) I kept the costlier setting.
2. **Oxen on level ground are held to a hoisting speed for people.** `engine1/g6_throughput.py:288` and 296 give 0.27 m/s both ways. At 100 m that is 1,201 s against 696 s by hand. By my formula the lines above course 100 would take about a third less time.
3. **Teams are assumed to pull in one file.** `engine1/g5_traction.py:182` warns above 24 oxen "in tandem on a 0.90 ramp". Mine stand abreast on level ground.
4. **No way to say that beams rise while blocks are laid.** `engine1/g6_throughput.py:512` puts all machine time in series. The same half-hour stroke is 0 or 23 years depending on what the author declares.
5. **The granite crew is computed for a rope hoist.** `engine1/g5_traction.py:565` asks 3,564 people for the 60 t beam, though a jack needs no pull. It sets part of the headcount at the granite courses.
6. **Tracks along an edge are charged as if they stood out from the face.** `engine1/gate_common.py:258-272`: any novel slope flatter than the face pays for cribbing. That is most of my 52,666 m3 of temporary works.

## Reproduce

From the repo root:
`nice uv run pyramids eval plans/agent-runs/2026-12-23-dreamer-ropes-over-the-edge/plan.yaml --micro-des --shocks 100`
