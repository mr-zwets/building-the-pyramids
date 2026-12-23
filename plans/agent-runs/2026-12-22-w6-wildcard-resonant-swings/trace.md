> Archived unchanged from the agent's own run. Every result below was computed with engine v4.1, before the
> v4.2 rule changes this trace helped to cause. For the same plan under the current rules see `report.json`
> here and the v4.2 entry in `docs/findings.md`. Local file paths were shortened; nothing else was edited.

# Pharaoh 4, "the Dreamer": the resonant swing stair

Final plan: `plan.yaml` (`p4-dreamer-resonant-swing-stair`), Mode B, worldview W6. Simulator verdict: **PASS**, 21.8 years.
This is dependence on a set of free choices and unmeasured inputs. It is not evidence that the pyramid was built this way.

## 1. Five ideas, with estimates

Common scale: raising the monument's stone takes about 1.95 TJ (simulator gravity floor). About 1.84 million blocks are placed. A 2.5 t block weighs 24.5 kN.

1. **Swelling-wood jacks.** Dry wood swells across the grain when wetted. A 1 m stack swelling 4 % (unsourced) lifts a 60 t beam 40 mm and does 24 kJ of work. The pressure needed over 5 m2 is only 0.12 MPa. The sun pays, by drying the wood. One cycle takes about a day, so 60 m needs about 1,500 cycles per 1 m stack. For ordinary blocks, at 1 MPa and 4 %, one cubic metre gives about 40 kJ a day; 1.95 TJ over 6,000 days needs about 8,000 m3 of wood cycling every day. Rejected for bulk; too slow for beams unless many stacks work together.
2. **Self-filling sand lift.** A platform in a shaft is rocked and dry sand runs under the raised edge, so it climbs on its own sand. Rocking a 60 t beam about one end needs about 295 kN at the free end, about 1,550 men at 190 N, or 194 men with 8:1 levers. At 50 mm a rock and 60 s a rock, 60 m takes about 20 hours. It needs a shaft and leaves a sand column of about 600 m3 for each 10 m2 shaft. Promising for a few beams, not for 1.84 million blocks.
3. **Shrinking wet ropes.** Plant-fibre rope shortens when wetted. At 3 MPa and 3 % (both unsourced) a cubic metre of rope does about 45 kJ of useful work per wet-dry cycle. At one cycle a day, bulk lifting needs about 7,200 m3 of rope, over 5,000 t. Rejected on material.
4. **Rain ballast from the pyramid's own faces.** In a wetter climate, 0.5 m of rain a year on 53,000 m2 gives 26,000 m3. Falling 40 m it yields 10 GJ a year, or 0.2 TJ in 20 years. That is 10 % of the lift at perfect efficiency. Rejected on energy.
5. **Resonant swings (chosen).** A loaded swing is pumped in rhythm until it is high enough to step off. A 5 t block rises 1.32 m, which needs 64.5 kJ. Two teams of 24 do it in about 76 s, pulling with 4.6 kN on a load of 55 kN including the platform.

Checked against `docs/theories.md`, `plans/wildcards/`, `plans/agent-runs/` and `plans/baselines/`: no plan there uses a swing or resonance. Related modern prior art exists: the "Murphy Mover", in which a hanging block is rocked so that its frame walks forward ([Boing Boing, 2007](https://boingboing.net/2007/01/23/was-a-murphy-mover-u.html); seen only as a search summary, the page refused access). It moves a frame along; it does not store swing height and step the block off at the top. I do not claim that nobody has proposed swing lifting before.

## 2. The chosen design in plain words

A child's swing goes high because small pushes arrive at the right moment. Church bells of several tonnes are raised the same way. At Exeter Cathedral the 72 cwt (about 3.7 t) tenor bell "needs to be raised by three people before it can be rung" ([Exeter Cathedral](https://exeter-cathedral.org.uk/?p=15066)). A bell is an easier case, because its centre of mass is close to its pivot; it shows the principle, not this machine.

1. A block sits on a level platform hung 4.5 m below a greased timber shaft.
2. Two teams pull in turn on short arms, 1.2 m from the shaft. Each pull adds a little swing.
3. At 45 degrees the platform is 1.32 m higher and, for a moment, not moving. A toothed catch holds it there.
4. The block is slid about 2.6 m sideways and 1.0 m inward on greased level skids, onto the next swing, which goes the other way.
5. The chain climbs straight up the face. There are three lines per face to Course 110. Above that, smaller 3 m swings (rise 0.88 m) use two lines per face to Course 150, then one to Course 186.
6. Courses 187 to 210 are placed with levers.
7. The granite beams never climb a face. They wait on the open working deck. 10 m swings lift them 0.60 m at a time, onto each new course, as the building rises.

No ramp, pulley or counterweight is used. The thickest rope is 0.08 m.

## 3. Hand mechanics

Scripts: `swing_physics.py` (time-stepped pendulum), `layout_check.py`, `hand_checks.py`.

| Quantity | Bulk swing, 6.34 t | Small swing, 2.1 t | Beam swing, 60 t (72 t) |
|---|---|---|---|
| Hanger length, angle, rise | 4.5 m, 45 deg, 1.32 m | 3.0 m, 45 deg, 0.88 m | 10 m, 20 deg, 0.60 m |
| Men per team (two teams) | 30 | 14 | 200 (240) |
| Weight / pull of one team | 11.9 | 8.8 | 16.5 (16.3) |
| Time, half swings | 76 s, 35 | 35 s, 20 | 44 s, 14 (41 s, 13) |
| Useful / crew energy | 0.53 | 0.58 | 0.71 (0.79) |
| Peak hanger tension | 108 kN, 1.59 x weight | 37 kN | 705 kN, 1.13 x weight (829 kN) |
| Peak sideways force | 41 kN | 14 kN | 204 kN (239 kN) |
| Average power per man | 34 W | 32 W | 28 W (27 W) |

Strength, with a further 1.25 surge factor. Bulk: rope backing 2.68 (2.34 with one rope lost), shaft bending 2.12, shaft bearing 12.3, catch tooth 2.1 on 100 cm2. Beams: rope 3.06 at 60 t and 2.60 at 72 t.

Stability: the frame needs 4.25 t of ballast against sliding (safety factor 1.5, friction 0.6) and 3.9 t against tipping. 4.5 t is specified, normally waiting blocks.

Layout: neighbouring swings clear each other by 0.13 to 0.20 m, but only if they never move together. The clearance is thin.

Labour: one crew serves two swings. The relay needs about 1,830 people on average and 3,220 at the peak (Course 35). The simulator charges 7,603 for stacking, so its labour figure covers mine.

Capacity: 12 lines at one block per 240 s give about 1,000 blocks a day at every height. The simulator uses a slower rate that falls with height.

Timber: about 1,100 frames at an estimated 4.2 and 2.2 m3 each, about 4,000 m3 before replacements (unsourced estimate).

Beams on the deck: about 9,500 separate lifts. At 30 minutes each (unsourced) that is about 620 working days for one rig, or 210 days for three. The simulator charges 0.40 years (128 days). Even three rigs exceed that by about 80 days. Sliding a 60 t beam sideways needs 106 kN, about 560 men at 190 N, so crews must be pooled or use levers. All beams must reach the deck while it is low, or climb by some other route; that delivery is not solved here.

## 4. What was tried and what failed

18 of 60 evaluations were used. Order of `evals.log`; full output in `runs/`.

| Run | Change | Result |
|---|---|---|
| v01 | 4 lines per face, 5.2 t rating, crew-winch category | Blocked, G4 at z = 0 m: Course 1 blocks weigh 6.34 t. G2 margin only 0.04 at z = 129 m |
| v02 | Rating raised to 6.8 t after rechecking forces; smaller upper swings | Pass, 21.7 yr |
| v03 | Bulk swing entered as `direct_haul`, the harsher category | Pass, 21.7 yr. Kept, because it does not skip the traction check |
| v04 | Arid climate, 2560 BCE | G7 fail: billed timber 99,276 m3 against 35,000 m3. All other gates pass |
| v05 | Arid, one line per face, two shifts | 42.3 yr; G6 and G7 fail (time, fuel, timber) |
| v06 | Shaft 0.20 to 0.24 m (hand bending factor was 1.22); beam ropes 32 to 48; levers from Course 191 | Pass, 21.7 yr |
| none | Hand layout check | v01 to v06 are not buildable: planes step inward only 1.04 m per stage, so neighbouring platforms collide by 0.46 m. The simulator did not see it. Lines widened from 12 to 15 m, and beams moved to the working deck |
| v07, v08, v10 | Corrected layout, 4 lines per face below, 3 then 1 above (v08: W6 calendar; v10: bulk entered as a counterweight, no effect) | G7 fail: billed timber 131,387 m3 against 120,000 m3 |
| v09 | The same, arid | G7 fail, timber |
| v11, v13 | One upper line per face, with 4 or 3 below | Pass; 25.9 yr, and 29.0 yr (marginal) |
| v14 | 4 lines below, 2 then 1 above | Pass, 21.3 yr, timber margin only 0.06 |
| v12 | 3 lines below, 2 then 1 above | Pass, 24.4 yr |
| v15, v18 | v12 with the W6 preset calendar (9 h, 320 days). v18 corrects wording only | **Pass, final** |
| v16 | Final plan, arid 2560 BCE | G7 fail: timber 97,955 m3 against 35,000 m3. All other gates pass |
| v17 | Final plan, seasonal Nile | Pass, 21.8 yr |

## 5. Final result

| Item | Value |
|---|---|
| Verdict | PASS, W6 compliant; concordance TENSIONED |
| Years, base / P50 / P90 | 21.8 / 24.3 / 27.2 (P99 35.9; 98 % within 30 years) |
| Headcount | 17,021 of 25,000 |
| Temporary fill | 62,000 m3 (the simulator's flat minimum per face and phase, not a computed amount) |
| G1 / G2 / G3 | +0.98 / +0.32 / +1.99 |
| G4 / G5 / G6 / G7 | +1.99 / +0.31 / +0.27 / +0.18 (timber) |
| Micro-DES | 0 deadlocks, peak use 0.92 |
| Robustness to engine constants, 400 draws | 65.2 % (the CLI's 100-draw figure is 74 %) |
| All measured inputs at their unfavourable end | Fails: 72 t beam rope factor 1.29 (needs 1.50) and beam crew 2,511 (space for 2,080) |

Most robustness failures (138 of 139) come from the summit levers: 129 when the unsourced height above which narrow ledges are allowed is drawn high, 9 when the minimum step width is. The swings cause none.

## 6. Assumptions

| Assumption | Value | Basis |
|---|---|---|
| Greased wooden shaft friction | 0.20 | Handbook: greased oak on oak 0.072, dry 0.32 to 0.62 ([Engineering Toolbox](https://engineeringtoolbox.com/friction-coefficients-d_778.html)). 0.20 is my margin, unsourced. **At about 0.37 the swing never reaches its landing** |
| Pull per man | 190 N, falling to zero at 2.5 m/s of rope speed | 190 N from `evidence/primitives.yaml`; the fall-off is unsourced. If pull vanishes at 1.5 m/s, 24 men per side fail |
| Wood, rope and joint strengths | Repository values | `evidence/primitives.yaml`, `evidence/engine-constants.yaml` |
| Skid friction | 0.18 | Repository value for wet clay track |
| Swing cycle | 240 s | About 76 s pumping plus my estimate for loading, sliding and return; unsourced |
| Hanger length, angle, shaft and arm sizes | As in section 3 | Calculated here |
| Frame timber | 4.2 and 2.2 m3 | My estimate, unsourced |
| Swinging loads push hard on frames | 1.6 x weight here | Full-circle bells reach about 4.25 x vertically and 2.5 x sideways; timber bell frames loosen with use ([Building Conservation](https://buildingconservation.com/articles/bell-frames/bell-frames.htm)) |
| Era and climate | 4500 BCE, wet Sahara | Free choice, made for the timber limit. The wet period ended about 5,500 years ago ([overview](https://www.wikipedia.org/wiki/Wet_Sahara)) |
| Year-round canal | W6 preset | Not needed: v17 passes with the seasonal Nile |
| Quarry benches 3, donkeys 600, workforce cap 25,000 | Free choices | Unsourced |
| `face_interface_cohesion_pa` | Not used | The frames stand on level course steps. The simulator does not test their footing |

Weakest assumption: the shaft friction. A dry or gritty shaft stops the machine. With dry oak at 0.48, 36 men per side are needed instead of 24.

## 7. Predicted traces

| Trace | Found at Giza? |
|---|---|
| Pairs of shallow foot sockets on course steps, about 15 m apart, repeating every 1.32 m (0.88 m above Course 110) | None known to me; excavation reports were not searched systematically. Absence on exposed core would count against the idea |
| Shafts about 0.24 m thick, polished over a 90 degree arc | None known to me |
| Toothed catch arcs of about 4 m radius | None known to me |
| Bruised course edges below each socket pair | Not checked |
| No ramp foundation serving the upper courses | Not a distinguishing test |
| A date near 4500 BCE | Contradicted by mortar radiocarbon dates of about 2850 to 2550 BCE and by the Merer papyri |

## Simulator Audit & Loophole Disclosure

Too lenient:

1. **No layout check between neighbouring lifting stations.** `src/pyramids/engine1/g2_geometry.py` compares total line width with face width only (check course chosen at line 126). v02, v03 and v06 passed although adjacent swings collide by 0.46 m.
2. **Entering a machine as a winch or gantry skips the bulk traction check.** `g5_traction.py` lines 197 to 206. I moved the bulk swing to `direct_haul` to avoid this. The beam swing still uses `gantry_crane`, whose crew check assumes 160 people per 3 m of width; I needed `corridor_width_m: 40` to hold 1,542 simulated operators, although my calculation needs 400 to 480.
3. **No footing or tipping check for novel edges.** `g3_geotech.py` tests ramps only. My frames need 4.25 t of ballast each, and nothing asks for it. The bulk swing's 41 kN sideways force is not tested.
4. **Dynamic load is understated.** `g4_rigging.py` uses a 1.25 surge factor on the slope pull, about 72 kN for a 6.34 t block plus some rope weight. The real swing peak is 108 kN. The beam peak (705 kN) is close to the simulator's 772 kN.
5. **Anchor and cross-beam checks apply only if `rope_redirection` is set** (`g4_rigging.py` line 206). A swing has no redirected rope, so its shaft was never tested; my first shaft had a bending factor of 1.22.
6. **Beam time is a fixed 2.5 days, scaled by mass** (`g6_throughput.py` line 336), whatever the machine. My deck lift needs about 620 rig-days against 128 charged.
7. **The summit width test looks at 88 % of the height**, not at the last course served (`g2_geometry.py` line 126). By hand, the single upper line plus return line (19 m) fits the 23 m usable width near Course 186.

Avoided: a higher mechanical advantage and a lighter crew charge. My measured force gain of 9 to 16 was not claimed.

## Modeling Dissent & Feedback Box

Too strict or missing:

1. **Timber is billed at 2,800 m3 per line**, times a height factor, times faces, and again for each separately named device (`src/pyramids/engine2/supply.py` lines 306, 308 and 347). The plan is charged 97,955 m3; my estimate is about 4,000 m3 in frames. This alone decides whether the design works in 2560 BCE. Suggested fix: a declared timber volume per device, checked against its loads.
2. **A chain of stations is treated as one lift.** `g6_throughput.py` lines 195 to 203 make each line wait while one load travels from the ground and back: 480 s at 35 m and 890 s at 72 m. A relay delivers one block per station cycle (240 s) at any height. Bulk stacking of 19.1 years is therefore conservative for this machine.
3. **Labour is charged as if ballast were carried up stairs.** `direct_haul` is multiplied by 0.34 (line 162) and billed a ballast-reset crew (lines 303 to 309), although there is no ballast. This gives 7,603 stackers against my average of 1,830.
4. **Resonance cannot be expressed.** The schema has mechanical advantage, capped at 2.5 without metal parts, but no way to add energy over many small strokes. A `resonant` drive mode would need length, angle, pivot friction and pull radius.
5. **Course 1 blocks must be within a machine's rating** (`g4_rigging.py` line 72), but G5 exempts them because they are set at ground level (`g5_traction.py` line 75). The two gates should agree. This forced a 6.8 t rating where 5.0 t would do.
6. **Beams rising with the deck cannot be expressed.** They are charged as a 51.8 degree face lift.

## Reproduce

```bash
P=plans/agent-runs/2026-12-22-w6-wildcard-resonant-swings
uv run pyramids eval $P/plan.yaml --micro-des --shocks 100
uv run python $P/robust.py $P/plan.yaml why          # 400-draw robustness and failure reasons
python3 $P/swing_physics.py; python3 $P/layout_check.py
PYTHONPATH=$P uv run python $P/hand_checks.py $P/plan.yaml
```
