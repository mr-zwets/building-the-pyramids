# Engine Review: The Assumptions That Decide the Results

**For:** a civil, geotechnical or heavy-lifting engineer, or an AI model that is not Claude. **Time:** 30 to 60 minutes.
**Status (2026-12-26, engine `v4.30`):** Google Gemini reviewed `v4.10` to `v4.29`. The six errors it found in `v4.28` and `v4.29` are fixed in `v4.30` and changed no verdict ([answer](ai-workflow/gemini-review-v4.29-response.md)). The two material errors it found in `v4.26` are fixed, and it found only small ones in `v4.27` ([review](ai-workflow/gemini-review-v4.27.md)). In [the sealed test](ai-workflow/sealed-test/results.md) the engine failed on building time and on speed by height. No human outside this project has reviewed it.
Claude models wrote the engine, the plans and all earlier reviews.

## What we need from you

The simulator checks whether a building plan for Khufu's pyramid is physically possible. The two ramp plans below miss their 27 years as drawn, one of them by 0.7 years; the road of the other also overlaps itself near the top. Four later plans fit under conditions, three of them after a repair of their open road ([results](key-insights-and-caveats.md)). Each also has a version with [designed scaffolding](ai-workflow/staged-levers-design.md) for its levers; the third, the Dreamer, also needs staging for its levers that it does not declare. We want to know
whether those conditions, and the checks behind them, are reasonable. For each question, please say: **agree, too strict, too lenient, or wrong method**, and
give a better number or formula if you have one. A short answer to questions 1 to 3 helps more than a full review of the rest.

| Plan | How it lifts | Years | Stays possible when 42 engine constants vary |
|---|---|---:|---:|
| Engineer | 11.5% stone ramp to 65 m, then a channel left open in the pyramid's edge | 35 (27.5 with 8.4 m pads and two teams at once) | Blocked as drawn since `v4.26` |
| Traditionalist | 22% stone ramp to 65 m, then narrow ramps clinging to the faces | 27.7 | 45% |
| Dreamer | Chains of large timber swings, no ramp; needs a wetter climate for the timber | 25 | Blocked as drawn |

**Changed since `v4.4`:** limits without a source no longer fail a plan; they are conditions (questions 1, 3, 4, 6 and 7). The engine was compared with 24
real jobs and missed most measured times ([real-cases.md](real-cases.md)). Where a question below says a plan "fails", read: it gets a condition. Numbers
in questions 1 to 4 and 6 to 9 are from `v4.4`.

## How the questions were ranked

`scripts/verdict_tipping_points.py` moved 88 ranges one at a time on `v4.6`. No range makes a plan impossible; nine
add a condition, mostly pulling, friction, quarry output, crew spacing and the rule for the top of the pyramid. Questions 1 to 4 come first because
they concern the **method**, where a wrong choice matters more than a wrong number.

## Questions

### 0. How many people can haul on one rope, and how do they get round a bend? (new in `v4.7`)
- **Decides:** crew room for both ramp plans. At 120 N per person their main ramps need 120 and 160 people.
- **What we do:** 43 people per rope file, from one Egyptian scene of a statue being hauled. Until `v4.5` we used 28 per metre of lane, without a source;
  that limit (106 and 137) would have been exceeded. Crews longer than a turning pad only get a condition.
- **Our doubt:** one picture of a level haul may not apply to a 22% ramp. We charge 2 minutes per right-angle turn, which nobody has measured; the plans break their limit
  above 1.0 and 2.0 minutes. We do not charge the extra people. How long would you allow?
- **Code:** `src/pyramids/engine1/g5_traction.py`, search for `files_in_lane` and `BEND_ANGLE_RAD`.

### 1. Can a dry-laid stone ramp stand 65 m high with sides leaning only 1:10?
- **Decides:** Engineer and Traditionalist. No tested alternative rescues both (question 2).
- **What we do:** treat the ramp as one rigid block, 27 or 39 m wide on top. Check overturning under a sideways load of 0.10 g and
  toe pressure against 15% of the limestone's strength. Safety factors: 6.1 and 8.0; toe pressure about 1.8 MPa.
- **What we found:** the 0.10 g has no source but hardly matters; the Engineer still passes at 0.4 g.
- **Our doubt:** a pile of blocks is not one rigid block. We do not check bulging, sliding between layers, or settlement.
- **Code:** `src/pyramids/engine1/gate_common.py`, `stone_ramp_section` and `solid_ramp_stability`.

### 2. How strong is a ramp of limestone rubble and desert clay?
- **Decides:** whether the ramps work in the material excavators actually found at Giza.
- **What we do:** size the side slopes with a log-spiral slip surface, safety factor 1.3, friction 35°, cohesion 0, 14 or 50 kPa.
- **What we found:** at 14 kPa all three ramp plans tested fail. The Engineer passes from about 35 kPa. The Traditionalist fails at
  any strength, because its rope posts need solid stone.
- **Our doubt:** the range comes from a table for other soils. Walls built inside the ramp could allow steeper sides.
- **Code:** `src/pyramids/bounds/slope_stability.py`, `src/pyramids/bounds/rubble_ramp.py`.

### 3. What holds a narrow ramp on a 51.8° face?
- **Decides:** Traditionalist, and every older plan with a wrap-around ramp.
- **What we do:** slide a triangular ramp body on a plane: `FoS = mu / tan(face) + c L / (W sin(face))`, `mu = 0.6`, minimum 1.2.
  Friction alone gives 0.47. The plan declares a bond of 31 kPa from stepped seating and needs between 22 and 25 kPa.
- **Our doubt:** we have no measured value, and a stepped seat may carry load by bearing, not by bond.
- **Code:** `src/pyramids/bounds/closed_form.py`, `compute_face_wedge_sliding`.

### 4. Should a stone shortage of 5 to 9% fail a plan?
- **Decides:** Engineer and Traditionalist. They need 3.00M and 2.90M m³; about 2.76M m³ was removed from the main quarry.
- **What we do:** warn above 2.76M m³, fail above 3.31M m³ (20% more). While a ramp covers the quarry, the rock under it is unavailable.
- **Our doubt:** the 20% is our own choice. With no margin, both plans fail. Other quarries existed but have no measured volume.
- **Code:** `src/pyramids/engine2/quarry.py`.

### 5. How hard can a hauler pull all day?
- **Decides:** crew sizes. The times barely change between 118 and 190 N.
- **What we do:** 120 N per person, range 110 to 196 N, the median of nine published values. Friction 0.18 on wet clay and timber.
- **Our doubt:** we found no instrumented measurement of a full day of hauling, and no force measurement for wet clay on timber.
- **Code:** `evidence/primitives.yaml`, `src/pyramids/engine1/g5_traction.py`.

### 6. Can levers finish the top 20% from steps 0.35 m deep?
- **Decides:** all three. Raising the 80% height limit to 89–96% fails every one of them.
- **What we do:** below 80% of the height, levers need a step at least 1.05 m deep. Above it, 0.35 m is enough.
- **Our doubt:** neither number has a source. We do not charge the scaffolding a crew would need there.
- **Code:** `src/pyramids/engine1/g2_geometry.py`, search for `is_summit_cap`.

### 7. Do the timber swings work?
- **Decides:** Dreamer.
- **What the plan claims:** two teams of 24 to 30 people pump a 5 to 6 t load on 4.5 m hangers to 45° in about 76 seconds. A catch
  holds it at the top and the block slides to the next swing, 1.32 m higher.
- **Our doubt:** a Claude agent designed it, and no gate models a swing. The engine charges it as a lift along the face at
  50% efficiency. Timing, catching the load and fatigue rest on the agent's own calculation.
- **Code:** `plans/agent-runs/2026-12-22-w6-wildcard-resonant-swings/plan.yaml` and `trace.md`.

### 8. How much stone can one quarry worker cut per day?
- **Decides:** Traditionalist, which fails below about 0.24 m³ per day.
- **What we do:** 0.35 m³ per worker per day, range 0.20 to 0.55.
- **Code:** `evidence/primitives.yaml`, `src/pyramids/engine2/supply.py`.

### 9. What have we missed?
Which real failure would stop one of these plans that no check above covers? This may be the most useful answer of all.

## Also useful

- **Too strict matters as much as too lenient.** Older rules that block unusual methods are in
  [the longer review sheet](human-engineer-review-sheet.md).
- **All rules and equations:** [physical-model.md](physical-model.md). **Known gaps:**
  [findings.md](findings.md), entries `v4.2` to `v4.4`.
- **Run it** (Python 3.12 and [uv](https://docs.astral.sh/uv/)): `uv run pytest`, then
  `uv run pyramids eval plans/agent-runs/2026-12-22-mode-a-engineer/plan.yaml --micro-des --shocks 100`.

## Your answers

| # | Agree / too strict / too lenient / wrong method | Better value or method | Source or reasoning |
|---:|---|---|---|
| 1 | | | |
| 2 | | | |
| 3 | | | |
| 4 | | | |
| 5 | | | |
| 6 | | | |
| 7 | | | |
| 8 | | | |
| 9 | | | |

Your field and experience (optional): ______
