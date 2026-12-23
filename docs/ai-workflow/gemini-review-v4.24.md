# Independent Engine Review (`v4.23` and `v4.24`)

Pasted by the owner on 2026-12-23. The text is unchanged, except that local file paths were turned into links within this repository; two that pointed to the wrong folder were corrected.

*Reviewer: Google Gemini*

## Bottom line

**No material engine errors were found in `v4.23` or `v4.24` that change the verdict, conditions, duration (>2%), or headcount (>2%) of any archived plan.** All six `v4.23` fixes from the `v4.22` review are verified complete and sound, and the `v4.24` leaning-ramp model is algebraically clean and geotechnically conservative on its two-wedge slip check.

The most important item to fix before running the sealed test is in [`blind-test-predictions-draft.md`](blind-test-predictions-draft.md): locking `U2` unconditionally to `bulk_stacking_years` (`13.6 yr` on `06b`) creates a `3.2–5.5 yr` definition trap — and reverses the slope trend for `U2c` — because `bulk_stacking_years` excludes the `channel_refill_years` notch blocks.

---

## Verification of `v4.23` fixes

All six fixes in `v4.23` (`tests/test_v423_gemini_review.py` + `tests/test_v424_leaning_ramp.py`: 18/18 passing) work as intended:
1. `returns_empty` restricted to `KINEMATIC_RAMPS` ([`g6_throughput.py`](../../src/pyramids/engine1/g6_throughput.py), [`spot_checker.py`](../../src/pyramids/micro_des/spot_checker.py), [`stochastic.py`](../../src/pyramids/micro_des/stochastic.py)): verified (`Dreamer` with `lanes_down=0` now `17.4 yr`).
2. Recursive `roads_reaching()`, `roads_without_supply()` counting `_ramp_channels`, and `top_lane_rate` cap on `LEVER_TIER` ([`gate_common.py`](../../src/pyramids/engine1/gate_common.py), [`g6_throughput.py:370-376`](../../src/pyramids/engine1/g6_throughput.py#L370-L376)): verified (blocks Sequencer 4-track IER and Mason 4-track tunnel).
3. `check_quarry_stone()` keying `under` by `(ramp.whole, ramp.to_the_end)` ([`quarry.py`](../../src/pyramids/engine2/quarry.py)): verified (`338,598 m³` granite ramp footprint preserved).
4. `cycle_rise_m` only subtracting `handover_elevation_m` for `CARRYING_RAMPS` ([`g6_throughput.py:504-508`](../../src/pyramids/engine1/g6_throughput.py#L504-L508)): verified.
5. `granite_delivery()` skipping `NOVEL_EDGE` only when `by in ABUTTING_RAMPS` or `separate_granite_ramp_top_m() > 0.0` ([`gate_common.py`](../../src/pyramids/engine1/gate_common.py)): verified.
6. `quarry_haul_distance_m()` routing `"north"` around the base: verified.

---

## Answers to the four questions

### 1. The two wedges in [`leaning_section()`](../../src/pyramids/bounds/leaning_ramp.py#L49-L71)

- **Is the frictionless vertical boundary on the safe side?** **Yes, strictly.** Downward inter-wedge shear simultaneously unloads the upper wedge and adds normal force to the lower wedge. At `z = 86 m`, `road = 18 m`, `cot = 1.536`, `mu = 0.600`:
  - `mu_int = 0.0` (engine): `FoS = 1.267`
  - `mu_int = 0.5 * mu`: `FoS = 1.411`
  - `mu_int = 1.0 * mu`: `FoS = 1.546`
- **Does any internal bilinear slip surface undercut basal sliding (`y0 = 0`)?** **No.** I scanned both horizontal internal cuts (`y0 = 1..85 m`) and downhill toe-exiting bilinear surfaces (down the `51.8°` pyramid face to `y0`, then straight through the rubble to the outer toe) using the actual rubble shear strength (`c`, `phi`) on the internal lower plane and `mu_face` (`c = 0`) on the pyramid face, plus the `15 kPa` road surcharge:

| Corner (`z = 86 m, road = 18 m`) | `leaning_cot` (`rubble_cot`) | Engine `FoS_base` | With `15 kPa` surcharge | Min horizontal cut (`y0 > 0`) | Min toe-exiting bilinear (`y0 > 0`) |
| --- | --- | --- | --- | --- | --- |
| Central (`c=14 kPa, φ=35°, μ=0.60`) | `1.536` (`1.536`) | `1.267` | `1.263` | `1.405` (`y0=1 m`) | `1.300` (`y0=35 m`) |
| Pessimistic (`c=0 kPa, φ=32°, μ=0.50`) | `2.080` (`2.080`) | `1.388` | `1.383` | `1.589` (`y0=1 m`) | `1.441` (`y0=85 m`) |
| Optimistic (`c=50 kPa, φ=38°, μ=0.70`) | `1.234` (`0.980`) | `1.200` | `1.196` | `1.358` (`y0=1 m`) | `1.298` (`y0=19 m`) |

  On `central` and `pessimistic`, `rubble_side_cot` (`FoS = 1.30`) governs; on `optimistic`, basal sliding (`FoS = 1.20`) governs and flattens the slope from `0.980` to `1.234`. The `15 kPa` road surcharge shifts `FoS` by only `-0.004` (`-0.3%`).
- **Any failure mode missed that could decide the size?** Two minor/geotechnical caveats, neither changing an archived plan:
  1. **Convex `90°` SE corner & `14%` longitudinal grade:** `leaning_section()` is 2D plane-strain perpendicular to one face. Around the convex corner the outer fill flares radially with less lateral confinement, and the `14%` road grade adds a small longitudinal shear component (`~1%` vector resultant).
  2. **Wetting / cohesion loss & plateau-edge foundation:** Dropping `c` from `14 kPa` to `0` (`pessimistic`) expands the foot from `82.6 m` to `129.3 m` and increases cross-section area by `+47%`. Base bearing pressure at `z = 86 m` is `~1.56 MPa` (fine on intact Giza Mokattam bedrock, not on loose sand/quarry fill). Both settlement/wetting and plateau obstacles (Queens' pyramids / Eastern field) are already transparently noted in the `G3` condition and `trace.md`.
- **Archived-plan impact:** None.

---

### 2. The fill rule in [`g1_mass.py:187-202`](../../src/pyramids/engine1/g1_mass.py#L187-L202)

- **Accounting:** Clean, no double-counting across `ramp_rubble_vol`, `block_ramps_kg`, and `ramp_growth`. On [`2026-12-23-leaning-rubble-ramp/plan.yaml`](../../plans/agent-runs/2026-12-23-leaning-rubble-ramp/plan.yaml), `low_v = 1,001,889 m³` (`95.4%`) goes on courses `1..80` (`0..65.7 m`) and `above_start_m3 = 48,271 m³` (`4.6%`) stays on courses `81..112` (`65.7..86 m`), giving `25.62 yr` (`ramp_stone_on_lanes_years = 3.66 yr`).
- **Is it fair that 95% comes up the stone ramp, and does it interfere with blocks?**
  - Moving the `0..65.7 m` foundation off `C81–112` is physically necessary (the base must exist before the upper road opens).
  - Putting all `1.00M m³` on `south-stepped-stone-ramp`'s lanes (`C1–80`) **does** charge full lane interference with core blocks (`+3.66 yr` on lanes). In fact, it is *conservative* for the `~70%` of the leaning body resting on the east face, which in practice could be built up directly from the east ground on its own rubble slopes (like Mason's Ramp B) without sharing the south stone ramp — though if it *did* come up the south ramp, the extra lateral haul around the SE corner onto the east flank is not billed. Overall, charging it to the south ramp's lanes is a reasonable, slightly conservative simplification.
- **Two small code edge cases (do not affect any archived plan):**
  1. `g1_mass.py:187-196` always charges `low_v` to `below[-1]` even if `below[-1]` is a non-ground ramp (e.g., an `INTEGRATED_EDGE_RAMP`, where dumping `1M m³` of rubble onto narrow internal channels makes no physical sense; tested — yields `55.1 yr`, `BUDGET_EXCEEDED`, so not exploitable).
  2. [`g6_throughput.py:404`](../../src/pyramids/engine1/g6_throughput.py#L404) sets `way = 0.5` when `phase.stands_on_ground`, even though `above_start_m3` sits at `65.7..86 m` and is hauled from `z = 0` (`way ≈ 0.85–1.0`). Because `above_start_m3` is only `4.6%` (`48k m³`), the difference is `< 0.05 yr`.
- **Archived-plan impact:** None. `leaning-rubble-ramp` already gains essentially nothing over omitting the leaning ramp (`25.62 yr` vs `25.8 yr`) and exceeds `27 yr` at P50/P90 (`28.7 / 31.5 yr`) and with 2 quarry benches.

---

### 3. Face tracks timber & Mason + 1-course 4-face `FLANK_TRACK`

- **Is the timber of four full tracks up to course 172 charged in full?** **Yes.** Verified in [`supply.py:415-425`](../../src/pyramids/engine2/supply.py#L415-L425) by inserting a 1-course (`C172`), 4-face, `lanes_up=1`, `lanes_down=0` `FLANK_TRACK` into [`2026-12-23-mason-two-stone-ramps/plan.yaml`](../../plans/agent-runs/2026-12-23-mason-two-stone-ramps/plan.yaml):
  - `Mason` base: `31.18 yr`, `BUDGET_EXCEEDED`, `timber = 11,685 m³`
  - `Mason + 1-course 4-face FLANK_TRACK (1u)`: `26.19 yr`, `CONDITIONAL`, `timber = 29,359 m³` (**`+17,674 m³`**)
    - `north`, `east`, `west` (no lower ramp): each gets full height `121.7 / 65.0 = 1.872 → 5,242 m³ × 3 = 15,727 m³`.
    - `south` (`south_b_high` reaches `121.1 m`): gets `max(0.7, 0.6/65) = 0.7 → 1,960 m³`.
  - With `lanes_up = 2`: `timber = 47,047 m³`, exceeding the `35,000 m³` arid timber ceiling (triggers a `G7` timber condition).
- **What about operating crew and deck geometry?**
  - Lift energy for `C173–210` levers is still computed from `z = 0`, so `haul_ppl/blk_day ≈ 1.72` (`128–150` haulers at `61 blk/day`, negligible vs `11,010` peak headcount).
  - `G5` catches and flags the real physical problem as a **condition**: `448 concurrent deck haulers (61.6 m rope train) exceeding Course 172 deck capacity (547 workers, 39.5 m side)`.
- **Verdict on whether this is a loophole:** With `+17,674 m³` of cedar billed and the `61.6 m > 39.5 m` deck-width `G5` condition attached, the engine is already being honest about the cost: you only get `26.19 yr` (`CONDITIONAL`) if you build three full `122 m` cliff timber sledways on top of two stone ramps and somehow fit a `61.6 m` rope train onto a `39.5 m` deck. The only soft spot is that `61.6 m > 39.5 m` at `C172` is a `G5` condition rather than a hard fail, and `29,359 m³` sits just under the `35,000 m³` arid cap.
- **Archived-plan impact:** None (no archived plan uses a 1-course face-track feeder).

---

### 4. Review of [`blind-test-predictions-draft.md`](blind-test-predictions-draft.md)

The draft is unusually disciplined: diagnosing why the earlier `U1–U4` limits were too easy, adding `U1b / U2b / U2c`, specifying the split/SHA-256/freeze workflow, and stating plainly what the test cannot prove are all strong. I also verified every `06b` number quoted in the draft (`supply_mode="infinite_base"`): `409.1 / 449.7 / 376.5 blk/day`, `13.60 yr` stacking, `3.43 yr` channel refill, `18.93 yr` total.

Five concrete issues to tighten **before** freezing and opening the data:

#### 4.1 (Most important) The `U2` / `U2c` stacking-years vs. channel-refill trap
Running the `7%–13%` slope sweep on [`06b-rosell-roig-steelman.yaml`](../../plans/baselines/06b-rosell-roig-steelman.yaml) (`supply_mode="infinite_base"`) reveals a critical divergence between `bulk_stacking_years` and `bulk_stacking_years + channel_refill_years`:

| Edge-ramp slope | `bulk_stacking_years` | `channel_refill_years` | `stacking + refill` | `total` (`infinite_base`) |
| --- | --- | --- | --- | --- |
| `7%` | `12.00 yr` | `5.49 yr` | `17.49 yr` | `19.39 yr` |
| `8%` | `12.37 yr` | `4.90 yr` | `17.27 yr` | `19.16 yr` |
| `9%` | `12.70 yr` | `4.39 yr` | `17.09 yr` | `18.98 yr` |
| `10%` | `13.01 yr` | `3.98 yr` | `16.99 yr` | `18.90 yr` |
| `11%` | `13.31 yr` | `3.65 yr` | `16.96 yr` | `18.86 yr` |
| `12%` | `13.60 yr` | `3.43 yr` | `17.03 yr` | `18.93 yr` |
| `13%` | `14.01 yr` | `3.18 yr` | `17.19 yr` | `19.09 yr` |

Look at why `bulk_stacking_years` drops at `7%` (`12.00 yr`): in `v4.21+`, `bulk_stacking_years` subtracts the open-channel notch blocks (`refilled_later`) and defers them to `channel_refill_years` (`5.49 yr` at `7%` vs `3.18 yr` at `13%`).
- If Rosell Roig's Figshare duration (`13.8–20.6 yr` in his paper) measures **whole-pyramid completion** (either including top-down channel backfilling or simulating full-course block counts without a separate refill phase), locking `U2` to `bulk_stacking_years` (`13.6 yr`) will compare a **~75%-built pyramid** against a **100%-built pyramid** (`3.2–5.5 yr` systematic gap) **and** flip the sign of the slope sensitivity between `7%` and `11%` (`U2c`)!
- **Fix before freezing:** Pre-register an objective, metadata-driven mapping rule to be applied in Step 2 (from column names/README only, before seeing results):
  - If Figshare's duration excludes channel backfilling → compare against `bulk_stacking_years`.
  - If Figshare's duration includes closing/refilling the channels → compare against `bulk_stacking_years + channel_refill_years`.
  - If Figshare's model stacks 100% of course blocks with no separate refill phase → compare against `bulk_stacking_years + channel_refill_years` (or record both `stacking` and `stacking + refill` as pre-registered primary/secondary before opening `results`).

#### 4.2 `U1` with three bands has only four possible Spearman values
With `n = 3` bands (`C1–50`, `C51–140`, `C141–210`), Spearman's `rho` can only take values in `{-1.0, -0.5, +0.5, +1.0}`, so `rho >= 0.85` is literally exact rank order (`rho = 1.0`: `C51–140 > C1–50 > C141–210`). That's actually a clean, non-trivial prediction (middle band fastest), so state that explicitly — and pre-specify whether `U1` and `U1b` will be computed on **these exact 3 bands** even if Figshare publishes per-course or 10-band numbers, so there is no researcher degree of freedom at Step 3.

#### 4.3 `U2b` null baseline (`16.5 yr`) can be too lenient if Figshare's cases are shifted or narrow
Beating a hardcoded `16.5 yr` constant is easy if Figshare's cases happen to average `14 yr` or `20 yr`, and hard if they cluster around `16.5 yr`. Keep `16.5 yr` as the pre-registered literature midpoint, **and** add a second domain-neutral baseline when `n >= 4`: beating Figshare's own sample mean (`MAE(engine) < MAD(Figshare)` / `R^2 > 0`). Also, if Figshare only has 2–3 configurations (`U2c` doesn't trigger), add a simple directional check: does the engine predict the same sign of duration change between the fastest and slowest configurations?

#### 4.4 Lock unspecified translation parameters in Step 3
Step 3 says *"His inputs become our plans."* Pre-specify that every parameter **not** present in Figshare's input files (`working_days_per_year`, `effective_shift_hours`, `availability`, `corner_turn_pad_m`, `lubricant`, `supply_mode="infinite_base"`) stays fixed at `06b` / engine defaults with zero tuning, and that any mapping judgment is frozen and hashed before `results` is opened.

#### 4.5 Two small sharpenings for the "What we will say afterwards" table
The table is fair and refreshingly modest. Two additions would close the only gaps:
1. **Add a row for `U2` and `U2b` pass, but `U2c` fails** (right now `U2c` has no explicit outcome row): *"Average duration is in range, but the engine mispredicts how duration responds as ramp geometry changes."*
2. **Clarify the `All pass` row:** State explicitly that passing under `supply_mode="infinite_base"` validates **Engine 1's edge-ramp geometry and transport rates**, not Engine 2's quarry/supply/headcount limits, `G3` ramp stability, or megalith lifting.
