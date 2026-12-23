> Archived unchanged from the agent's own run. Every result below was computed with engine v4.1, before the
> v4.2 rule changes this trace helped to cause. For the same plan under the current rules see `report.json`
> here and the v4.2 entry in `docs/findings.md`. Local file paths were shortened; nothing else was edited.

# Trace: Pharaoh 2, "the Engineer"

Plan: `plan.yaml` (`p2-engineer-ramp-into-summit`). Blind discovery run, `giza-khufu`, `mode_a_sandbox`, 2560 BCE.

## The design in plain words

1. **One straight stone-walled ramp on the south side, rise 0.115 per metre, to 65 m (course 80).** It carries 83% of the
   gross volume and every chamber beam. The slope is set below the lowest friction value in the evidence file (0.14), so a
   loaded sledge stays put if its ropes break. For a 60 t beam that matters more than a shorter ramp.
2. **One open helical channel left in the outer masonry, entered at ground level at the south-west corner.** It climbs the
   west, north and east faces and carries everything above 65 m, up to 138 m. It is cut into the building, so nothing rests on
   the 51.8 degree face and no `face_interface_cohesion_pa` is declared.
3. **The ramp is then taken apart and its wall stone becomes core above 65 m.** This is possible because the channel starts
   at the ground, not at the ramp head. The ramp walls hold 523,000 m3 of cut stone; the core above 65 m needs about 390,000 m3.
4. The channel is filled from the top down. The last ten courses (138 to 146.6 m, 511 m3) are raised by levers from timber
   staging.

### Why these numbers

- Volume falls with the cube of remaining height: 17% of the pyramid lies above 65 m. A straight ramp to the top needs
  7.1 million m3 (eval E), so the ramp must stop once the beams are up.
- Beams set the ramp height. The highest pieces, the 32 t limestone rafters, are at 64.5 m.
- A 60 t beam needs 172 kN of steady pull at 0.115: 454 people at 380 N in short heaves, chocked between heaves, on 18 ropes.
  In 18 files that is about 28 m of people ahead of the beam; there is about 64 m from face to centre at that level.
- Channel route from the south-west corner: west 0 to 24 m, north 24 to 45 m, east 45 to 61 m, then south. It passes the
  centre of the south face at 68.5 m, just above the ramp head at 65 m. It makes 16 legs in total.
- The channel narrows as the building does: 8.1 m (two up, one down) to course 170, 5.4 m to course 185, 4.0 m to course 200.
  At course 200 (side 13.8 m) one lap climbs 6.4 m and the channel back wall is 5.1 m high, so laps clear by 25%.
- Levers start at course 201 because courses 201 to 210 are thick (0.68 to 0.98 m), giving steps of 0.54 to 0.77 m. The
  courses just below give only 0.43 m.

## What was tried

| Eval | Change | Result |
|---|---|---|
| A | Ramp to course 85, 3 lanes up, 1 down; channel above; levers from course 194 | PASS, 23.9 yr, but P50 28.9 and P90 33.5 exceed the 27 yr limit |
| B | As A, mudbrick walls | FAIL G3 at 68 m: wall crushing, FoS 0.42 against 1.20 |
| C | As A, no walls, natural side slopes | FAIL G1 at 68 m: 1.74 million m3 to dispose of against 1.20 (quarry) and 1.60 (all sinks) |
| D | As A, stepped ramp at 0.22 | FAIL G5 at 68 m: 101 haulers per block, lane holds 98 |
| E | Straight ramp to the apex | FAIL G1, G2, G6, G7: 7.1 million m3, 1,275 m run against 750 m, 77.7 yr |
| F | Channel for all bulk courses, ramp for beams only | FAIL G5 at 109 m (heaviest low-course blocks need 76 haulers, lane holds 70); G6 and G7 at 35.8 yr |
| G to L | Four or five up lanes, ramp to course 80, grade 0.115 or 0.12, 3 or 4 quarry benches | All PASS, 19.9 to 22.7 yr |
| M | Stepped ramp at 0.22 with 4.2 m lanes | PASS, 21.9 yr, 443,000 m3 fill; P90 30.1. Rejected: 0.22 is steeper than friction can hold |
| N to Q | Two down lanes; narrow summit channel; ramp stone reuse | PASS; robustness only 60 to 62% (rope and lane limits) |
| R to U | Thicker beam ropes, 3.8 m lanes | PASS; robustness 78 to 80%. T became the final plan |
| V | Ramp only to 50 m, beams raised by levers as the deck rises | FAIL G4, all beams: levers are barred for megaliths. Fill 513,000 m3 |
| W | Ramp to 58 m, beams continue in an open trench in the core | FAIL G5 at 49 m: 907 people required, 288 allowed. Fill 722,000 m3 |
| X | Final plan with channel at 0.10 | PASS, 19.4 yr, no gain |

Considered but not evaluated: raising the apex stones up one face with a crew walking down the other. A 1.9 t stone needs
about 39 people as counterweight, and the last stones leave no crest for the rope to pass over.

## Final verdict

`PASS` in coupled mode, no gate MARGINAL.

| Quantity | Value |
|---|---|
| Years: base / P50 / P90 / P99 | 19.41 / 23.54 / 26.10 / 35.14 (limit 27; 94% of 100 shock runs on time) |
| Split | bulk 12.86 (quarry-bound; lifting alone 12.64), beams 0.69, temporary works and finishing 7.64 (65% serial), transitions 0.90 |
| Headcount | 13,185 (cap 18,000), of which stacking 3,385 |
| Temporary fill | 971,609 m3, of which 523,205 m3 cut-stone walls |
| Micro-DES | 0 deadlocks, 1.023x congestion, 0.38 m smallest corner clearance |
| Copper / timber / fuel | 116.7 of 217.1 t / 13,363 of 35,000 m3 / 75.2 of 140 kt |

| Gate | Margin | Where |
|---|---|---|
| G1 | +0.290 | 65 m, spoil sink |
| G2 | +0.158 | 138 m, summit channel corner pad |
| G3 | +0.557 | 65 m, wall FoS 1.76 against 1.20 |
| G4 | +1.828 | 49 m, 60 t beam ropes FoS 3.33 against 1.50 |
| G5 | +0.395 | 65 m, haulers per lane |
| G6 | +0.289 | schedule |
| G7 | +0.268 | headcount cap |

**Robustness.** `compute_engine_constant_pass_rate(..., n_draws=400)` gives **0.802**. This is dependence on uncertain
constants, not a probability that the method was used. Of the 79 failing draws, 73 include the rule on lever footing at the
summit, which governs 511 m3 of stone. In the same draws base duration runs from 17.8 yr (5th percentile) to 24.8 yr (95th).

**Material corners.** 6 of 9 combinations pass. All three with pessimistic materials fail: beam ropes FoS 0.95 for a 72 t beam,
829 haulers against 774 places, 116 per bulk block against 106, and 29.1 to 32.7 yr. The design does not survive every
friction, rope and pulling-force value being bad at once.

## Assumptions

| Assumption | Value | Source |
|---|---|---|
| Sledge friction on wet clay over sleepers | 0.18 (0.14 to 0.24) | repo `primitives.yaml`, `arnold_1991_lehner_1997` |
| Sustained / peak pull per person | 190 / 380 N | repo `primitives.yaml` |
| Rope strength | 35 MPa (18 to 55) | repo `primitives.yaml` |
| Ropes | 3 x 0.05 m bulk, 18 x 0.07 m beams; both under 0.08 m | thinner than the thickest reported find; sharing load over 18 ropes is unsourced |
| 300 days/yr, 8.5 h, one shift, 3 quarry benches, 18,000 cap, 27 yr | plan choices | unsourced |
| Lane and pad widths, 5 up and 2 down | plan choices | unsourced |
| Channel can stay open for years with a stepped back wall up to 10.3 m high | design | unsourced; no gate checks it |
| Ramp wall blocks can be cut to core size (about 2 t) and reused | design | unsourced |
| Ramp removal can overlap building above 65 m | design | unsourced; not modelled |
| Levers on timber staging for the last 8.5 m | design | unsourced |
| All engine constants | `evidence/engine-constants.yaml` | mostly unsourced, as that file states |

No web search was made.

## Predicted traces

- A diagonal band of later fill about 8 m wide, from the south-west corner up the west, north and east faces, then all faces
  to about 138 m, narrowing to 4 m. It should show joints that do not bond with neighbouring courses. This is the clearest test:
  if exposed backing courses on the west, north and east faces bond through that line, the design is wrong.
- Core above about 65 m with reused blocks: older mortar on hidden faces, wear, or re-cut edges.
- Wall footings or a levelled strip about 566 m long to the south, reaching past the centre of the main quarry (450 m away).
  Either rock was left unquarried under that line or the ramp stood on fill.
- Much less ramp debris than a 0.97 million m3 ramp implies, if the walls were reused.

## Simulator Audit & Loophole Disclosure

Items 1 to 5 help this plan. None was used to turn a failure into a pass, but the margins above are optimistic because of them.

1. **Ramp walls are never fitted against the building face.** `src/pyramids/engine1/g2_geometry.py:116-145` compares only the
   road (26.6 m) with the face. `src/pyramids/bounds/closed_form.py` (`compute_gravity_wall_equilibrium`) needs walls 34.1 m
   thick at the base on each side. The true footprint at 65 m is about 95 m on a 128.6 m face. It fits, but the channel, which
   turns onto the south face at 61.5 m, would have to cut through the ramp's eastern shoulder. G2 sees no conflict.
2. **The open channel is almost free.** `src/pyramids/engine1/gate_common.py:179-184` charges 2.5 m x 15% of the channel
   width. The notch in this plan is about 46,000 m3: 22,400 m3 above 65 m and 23,600 m3 below it. The lower part is mine and not
   represented at all. Refilling it takes about 22,700 blocks, or roughly 0.3 yr at the channel's rate. Back-wall stability is
   not checked in `g3_geotech.py`.
3. **Beam time ignores distance.** `src/pyramids/engine1/g6_throughput.py:336-342` gives a fixed 2.5 days, scaled by mass. The
   granite's climb of about 43 m from the harbour and the walk to the ramp foot are not charged, nor is a 566 m ramp dearer
   than a short one.
4. **Down lanes only need to exist.** `g6_throughput.py:185` tests `lanes_down == 0` and nothing else, so five up lanes can share
   one down lane. I used two down lanes for that reason, at a cost of fill.
5. **Earthworks crew and earthworks speed disagree.** `g6_throughput.py:344-350` builds and clears the ramp in about 1,960 days.
   The worker-days in `src/pyramids/engine2/supply.py:390-397` total about 1.27 million, so that pace needs about 650 people, but G7
   bills 389 because it spreads the work over the whole bulk period.
6. **Found, not used: `internal_masonry` walls on a straight ramp.** `gate_common.py:141-144` books them as non-stone volume, while
   `compute_gravity_wall_equilibrium` gives them stone density and the 8.25 MPa stone crushing limit. A plan could get stone
   strength with zero quarry charge, which here would hide 523,000 m3. My channel phases carry that label, but no gate reads the
   field for that edge type.
7. **The ramp crosses the quarry unchecked.** The site file puts the quarry 450 m to the south and allows a 750 m run. No gate
   tests the overlap.

## Modeling Dissent & Feedback Box

1. **Direct hauling in a trench is treated as a capstan.** `src/pyramids/engine1/g5_traction.py:411-447` sends every
   `novel_edge` beam lift that is not a counterweight or lever through a capstan yard limit, even with `drive_mode: direct_haul`.
   In eval W the 60 t beam needs 907 people against 288 allowed. The same beam, slope and corridor pass as a
   `straight_ramp` with 454 people, because only that branch offers short heaves at 380 N. Ending the ramp at 58 m would cut fill
   from 972,000 to 722,000 m3. `direct_haul` should use the hauling branch at line 500.
2. **Levers are barred for all megaliths, whatever the numbers.** `src/pyramids/engine1/g4_rigging.py:587-593` adds a violation without
   a calculation; it even rejects the 3.75 t sarcophagus. `g2_geometry.py:300-311` also blocks vertical lever lifts. Raising one
   end of a 60 t beam is about 294 kN, or 18 kN on each of 16 levers, the count G4 itself uses. Its own bending and bearing check
   (lines 407-429) could judge that. Jacking beams from 49 to 64.5 m as the deck rises would cut fill to 513,000 m3 (eval V).
3. **Reuse of ramp stone earns no quarry credit.** `g1_mass.py:90-93` caps reuse at 30% of the core above and credits only
   disposal, here 117,000 m3. `supply.py:124` still quarries the full core plus the ramp walls. Reuse up to the 390,000 m3 above
   65 m would cut local extraction by about 15% and save about 10 t of copper. It would save only about 0.2 yr, since lifting
   takes over as the limit.
4. **Lever crews are counted from the ground.** `g6_throughput.py:226` and `:287` use course number x 14 people per lane, so levers at
   course 201 are staffed for 201 relays although the channel delivers to course 200. Ten relays are needed.
5. **The summit footing rule is a step in height.** `g2_geometry.py:199-216` applies a 1.05 m step or none, depending on an
   unsourced fraction of height. It appears in 73 of this plan's 79 failing draws. A rule based on step width plus declared
   staging would judge the actual problem.

## Budget and conduct

- **Plan evaluations: 38 of 60.** 24 design variants, 2 of the final plan (command line and script), 9 material corners, and 3
  pessimistic corners re-run to read the messages. The robustness function's perturbed draws are not included: about 4,500
  across interim and final checks.
- **One breach of the read-only rule.** A helper script wrote `plan.yaml` to the repository root instead of this folder. I moved it
  out in the next command. It was a new, untracked file; nothing was overwritten.
- **Limits on blindness.** The allowed source code names several published proposals in comments and messages, including the
  open-channel ramp (`gate_common.py`, `g2_geometry.py:163`, `simulator.py`). I read these before designing, and I also have
  general prior knowledge. This is not an independent rediscovery.
- **Resemblance, noted after finishing:** the parts resemble Rosell Roig's integrated edge ramp and Houdin's reuse of a lower
  external ramp's stone in the upper pyramid.

### Repository files opened

- `AGENTS.md`, `CLAUDE.md` (supplied in the prompt)
- `src/pyramids/core/schemas.py`
- `src/pyramids/engine1/`: `gates.py`, `simulator.py`, `gate_common.py`, `g1_mass.py`, `g2_geometry.py`, `g3_geotech.py`, `g4_rigging.py`,
  `g5_traction.py`, `g6_throughput.py`
- `src/pyramids/engine2/`: `ramp_kinematics.py`, `supply.py`
- `src/pyramids/micro_des/`: `spot_checker.py`, `stochastic.py`, `geometry.py` (part)
- `src/pyramids/analysis/sensitivity.py`
- `src/pyramids/bounds/closed_form.py` (part), `src/pyramids/cli.py` (part)
- `evidence/engine-constants.yaml`, `evidence/primitives.yaml`
- `evidence/sites/giza-khufu/site.yaml`, `evidence/sites/giza-khufu/courses.csv`
- `plans/baselines/01-straight-ramp-full.yaml`
- `docs/physical-model.md`, `docs/plan-schema-and-agent-protocol.md` (matching lines from a text search only)

## Reproduce

From the repository root:

    uv run pyramids eval plans/agent-runs/2026-12-22-mode-a-engineer/plan.yaml --micro-des --shocks 100

`fin.py` gives the 400-draw robustness and corner results, `diag.py` the failure reasons, `geom.py` the channel geometry, and
`evals.jsonl` logs every design variant.
