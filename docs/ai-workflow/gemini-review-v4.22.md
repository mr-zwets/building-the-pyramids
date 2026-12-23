# Independent Engine Review (`v4.22`, commit `74675e4`)

- **Reviewer model:** Google Gemini (High reasoning)
- **Date:** 2026-12-23
- **Scope:** Commit `74675e4` (`v4.22`), the responses and disagreements in `docs/ai-workflow/gemini-review-v4.21-response.md`, and the three areas flagged under "What to look at first".
- **Evaluation settings:** `giza-khufu`, `SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=0)` (with `stochastic_runs=100` where P50/P90 are reported).
- **Blind-test boundary:** The Rosell Roig Figshare dataset and sealed real cases were not accessed.

---

## 1. Check of `v4.22` Fixes and Responses to the Three Disagreements

### Verified Fixes
- **Sound and complete:** `#2.2` (mudbrick/timber ramp mass on lanes), `#2.3` (`block_ramp_share` excluding granite ramp from `in_series`), `#3a` (`empty_return_gap_m`), `#4` (`haul_trip` speed using `n_firm`), `#5` (single winding ramp no longer flagged as starting on 4 sides), `#6` (shrinking `corner_turn_pad_m` during strip-by-strip refill), `#7` (sledge diagonal in both `G2` and `Micro-DES`), `#9` (`ramp_parts` tracking widest base of a narrowing ramp).
- **Fixed with new bugs introduced or remaining:** `#1` (`roads_without_supply` / `roads_reaching`, Finding 2 below), `#10` (`check_quarry_stone` losing `to_the_end=True` on an extended recycled ramp, Finding 3 below), `#11` (`cycle_rise_m` bypassed by `handover_elevation_m`, Finding 4 below).

### Responses to the Three Disagreements
- **Disagreement 3b (no `lanes_down` ratio limit for `COUNTERWEIGHT`, `FLANK_TRACK`, `ROLLING_CRADLE`, `NOVEL_EDGE`):**
  - **I agree with your rejection.** Their headway formulas already include `2 * path_len / speed` (round trip on the same track), so adding a `lanes_down` ratio limit would double-charge the return trip.
  - **However, that exact reasoning exposes a `+59.5%` double-charge bug in the opposite direction (Finding 1 below):** `g6_throughput.py:238-239`, `spot_checker.py:151`, and `stochastic.py:48` still apply `bidir_factor = 0.42` (`2.38×` slower) and `1.35×` shock brittleness whenever those same round-trip methods honestly declare `lanes_down = 0`.
- **Disagreement 8 (`granite_delivery` skipped for `NOVEL_EDGE` on a gentler slope):**
  - **You were right about my `v4.21` example** (`eng_steep` `0.28` ramp + `NOVEL_EDGE` `0.15`): `quarry.py:136` did charge `392,300 m³` for a separate `0.15` ramp up to `53.5 m`.
  - **However, this finding reopens (Finding 5 below):** when a lower south ground ramp covers the novel incline's external face-entry height (`needed <= have`) while a steeper upper ramp delivers the beams above it, **both** `separate_granite_ramp()` and `granite_delivery()` return `None` — neither a separate ramp nor the delivery check is charged.
- **Disagreement 2.1 in part (lower part of Mason's second ramp built while blocks use the first):**
  - **I agree.** The lower `304.9 kt` of Ramp B travels on its own empty footprint beside Ramp A, so it does not congest Ramp A's lanes; its quarry stone is still demanded in `ramp_growth_m3` during `C1–85`, and sharing `serial_ramp_build_days` over `block_ramps_kg` fixes the `in_series` over-credit cleanly.
- **Quarry width:** Acknowledged (`~265 m × 400 m` in the site file, not `900 m`).

---

## 2. Findings (Ranked by Magnitude of Result Change)

### 1. [Too Strict — `+10.32 yr` (`+59.5%`), Verdict Flip `CONDITIONAL -> BUDGET_EXCEEDED`] Round-trip face hoists (`NOVEL_EDGE`, `COUNTERWEIGHT`, `FLANK_TRACK`, `ROLLING_CRADLE`) are double-charged `2.38×` when `lanes_down == 0`

- **Locations:** `src/pyramids/engine1/g6_throughput.py:238-239`, `src/pyramids/micro_des/spot_checker.py:151`, `src/pyramids/micro_des/stochastic.py:47-50`
- **What is wrong:** As noted in your own response to 3b, `NOVEL_EDGE`, `COUNTERWEIGHT`, `FLANK_TRACK`, and `ROLLING_CRADLE` already pay for the full up-and-back trip (`2.0 * path_len / speed`) on each track. Yet `returns_empty` exempts only `LEVER_TIER` and `WATER_LOCK`, so setting `lanes_down = 0` on a hoist or step-machine slaps an additional `0.42` (`2.38×`) headway penalty in `G6` and `Micro-DES` plus a `1.35×` brittleness penalty in `stochastic.py`. This is why Dreamer had to declare a dummy `lanes_down = 1` on `bag_stairs_low/mid/high` even though nothing heavy returns.
- **Reproduction:** Set `lanes_down = 0` on the three `NOVEL_EDGE` phases of `plans/agent-runs/2026-12-23-dreamer-hide-cushions/plan.yaml`.
- **Change in result:** Dreamer jumps from **`CONDITIONAL` (`17.35 yr`, P50 `19.48`, P90 `22.08`)** to **`BUDGET_EXCEEDED` (`27.67 yr`, `+10.32 yr = +59.5%`; P50 `32.66`, P90 `38.75`, `+16.67 yr`)**.
- **Fix direction:** Apply `returns_empty` / `lanes_down == 0` penalties only to `KINEMATIC_RAMPS` (methods that run one-way sledges and do not already pay `2 * path_len / speed`).

---

### 2. [v4.22 #1, Too Lenient — `-5.10 yr` (`-16.4%`) Verdict Flip on Mason & `-4.58 yr` (`-17.4%`) P90 Flip on Sequencer] `roads_without_supply()` and `roads_reaching()` still allow 1-course multi-track phases to unlock all four lever faces

- **Locations:** `src/pyramids/engine1/gate_common.py:250-286`, `src/pyramids/engine1/g2_geometry.py:109-115`
- **What is wrong (three distinct gaps in `roads_without_supply` / `roads_reaching`):**
  1. **`roads_without_supply()` ignores `parallel_tracks_per_face` on `INTEGRATED_EDGE_RAMP` (`gate_common.py:276` vs. `266`):** `L276` sets `starts = len(set(phase.active_faces))`, ignoring `parallel_tracks_per_face`, whereas `roads_reaching()` (`L266`) uses `min(4, _ramp_channels(below[-1]))`, which multiplies by `parallel_tracks_per_face`.
     - **Reproduction (Sequencer):** End `narrow_road` at `C174` and insert a 1-course `INTEGRATED_EDGE_RAMP` at `C175` with `active_faces: [south]`, `parallel_tracks_per_face: 4`, `grade_tan_theta: 0.18`, `lanes_up: 1`, `lanes_down: 1`, `lane_width_m: 1.6`, `corner_turn_pad_m: 4.5`.
     - **Change in result:** `roads_without_supply()` returns **`0`** (zero supply condition), `lever_faces()` jumps from `1` to **`4`**, and Sequencer drops from **`26.30 yr` (`P90 = 31.90 yr`)** to **`21.72 yr` (`-4.58 yr = -17.4%`; `P90 = 26.50 yr`, `-5.40 yr`)**.
  2. **`roads_reaching()` trusts `below[-1]`'s declared channels even when `roads_without_supply()` flagged them as unsupplied (`gate_common.py:265-266`):**
     - **Reproduction (Mason):** Replace `C172` of `mason` with a 1-course `INTERNAL_RAMP` having `parallel_tracks_per_face: 4`. Although `roads_without_supply()` emits a soft condition (`3 of its roads start on a side where no blocks arrive`), `roads_reaching(173)` still returns `(4, every)` and grants `lever_faces = 4`.
     - **Change in result:** Mason flips from **`BUDGET_EXCEEDED` (`31.18 yr`)** to **`CONDITIONAL` (`26.08 yr`, `-5.10 yr = -16.4%`)**.
  3. **A 1-course 4-face `FLANK_TRACK` at `C172` unlocks `lever_faces = 4` for `C173–210` without keeping the hoists running during `C173–210`:**
     - **Reproduction (Mason):** Insert a 1-course `FLANK_TRACK` on all 4 faces at `C172` (`rotating_sheave`, `4` ropes).
     - **Change in result:** `lever_faces = 4`, zero `roads_without_supply` condition, flipping Mason from **`BUDGET_EXCEEDED` (`31.18 yr`)** to **`CONDITIONAL` (`26.14 yr`, `-5.04 yr = -16.2%`)**.
- **Fix direction:** Use `_ramp_channels(phase)` consistently in `roads_without_supply()` for `INTEGRATED_EDGE_RAMP`, and propagate supplied road count recursively through `roads_reaching()` so a phase cannot output more supplied roads to the phase above than it receives (unless it is a ground-fed method starting at `z = 0`, in which case its continuing delivery work must still be accounted for).

---

### 3. [v4.22 #10, Too Lenient — `338,598 m³` (`12.3%` of Central Quarry) Erased to `0 m³`] `check_quarry_stone()` discards a permanent granite ramp's quarry footprint when the lower recycled ramp it extends is wider

- **Location:** `src/pyramids/engine2/quarry.py:399-417`
- **What is wrong:** When a permanent granite ramp (`to_the_end = True`) extends a wider recycled lower ramp (`to_the_end = False`), both get the same `ramp.whole` key from `_granite_ramp_belongs_to()`. Because `L399` keeps only the entry with the larger `inside * width * depth` and overwrites `(m3, top_m, to_the_end)` together, the wider lower ramp (`to_the_end = False`) **discards** the permanent granite ramp (`to_the_end = True`). Then `L404` (`if to_the_end`) sums `0 m³` for the end state, and when `need_then + blocked_then < need_total`, the granite ramp's entire quarry footprint vanishes.
- **Reproduction:** Take `eng_steep`, change `steep_south_ramp` to `course_end = 68`, `grade_tan_theta = 0.115`, `lanes_up = 8`, `lanes_down = 2`, `lane_width_m = 3.6` (`36 m` wide, blocks `341,035 m³`, `to_the_end = False`), `recycle_into_upper_core_fraction = 0.95`, `edge_channel.course_start = 69`, and set `megalith_plan` to `grade_tan_theta = 0.115`, `corridor_width_m = 12.0` (permanent granite extension to `64.5 m`, blocks `338,598 m³`, `to_the_end = True`).
- **Change in result:** `G7` reports **`quarry_rock_under_ramp_m3 = 0`** instead of **`338,598 m³`**, inflating `quarry_stone_margin_central` from **`-0.139`** to **`-0.018`** (a `12.1` percentage-point error capable of hiding a `Main quarry too small` condition).
- **Fix direction:** Track the maximum `to_the_end = True` footprint and the maximum `to_the_end = False` footprint separately per `ramp.whole` (or never let a temporary part overwrite a permanent part's end-of-build footprint).

---

### 4. [v4.22 #11, Too Lenient — `-0.83 yr` (`-63%` Granite Time, `-4.0%` Total)] `cycle_rise_m` can be bypassed by setting `handover_elevation_m = 42.9 m` with `delivery_mechanism = novel_edge`

- **Location:** `src/pyramids/engine1/g6_throughput.py:489-493`
- **What is wrong:** `from_m = mp.handover_elevation_m if mp.handover_elevation_m < meg.elevation_z_m else 0.0` subtracts `handover_elevation_m` from the lift height even when `delivery_mechanism == EdgeType.NOVEL_EDGE` (no delivery ramp exists, `granite_delivery()` returns `None`, and zero delivery time is charged). Setting `handover_elevation_m = 42.9` (just below the lowest `43.0 m` sarcophagus) teleports every monolith `42.9 m` up for free.
- **Reproduction:** Take `dreamer`, set `skin_bag_beam_lift.cycle_rise_m = 1.4` (clears the new `G4` condition), and compare `megalith_plan.handover_elevation_m = 0.0` vs. `42.9` (keeping `delivery_mechanism: novel_edge`).
- **Change in result:** `granite_campaign_years` drops from **`1.31 yr` to `0.48 yr` (`-0.83 yr = -63%`)**, total duration drops from **`18.12 yr` to `17.40 yr` (`-4.0%`)**, and headcount drops from `22,168` to `21,684` (`-2.2%`), with zero new conditions.
- **Fix direction:** Set `from_m = 0.0` when `mp.delivery_mechanism == mp.final_lift_mechanism` (or whenever `delivery_mechanism == NOVEL_EDGE`), and note that even with a real delivery ramp, `handover_elevation_m` currently subtracts step-machine time while charging `0` time for the ramp delivery trip.

---

### 5. [Reopens Disagreement #8, Too Lenient — 6 Delivery Conditions Erased] `granite_delivery()` and `separate_granite_ramp()` both return `None` when a low ground ramp covers `needed` and a steeper upper ramp delivers above it

- **Locations:** `src/pyramids/engine1/g2_geometry.py:93-97`, `src/pyramids/engine2/quarry.py:136-150`
- **What is wrong:** `separate_granite_ramp_top_m()` checks only whether a south ground ramp reaches the novel incline's face-entry elevation `needed` (`49.2 m` at `grade = 0.20`), while `granite_delivery()` returns `None` whenever `0 < mp.grade_tan_theta <= steepest.grade_tan_theta`. When a low `0.12` south ramp ends at `50.0 m` (`>= 49.2 m`) and a steeper `0.24` `INTEGRATED_EDGE_RAMP` delivers beams from `50.0 m` to `64.5 m`, **neither** a separate ramp **nor** a delivery check runs.
- **Reproduction:** On `eng_steep`, set `steep_south_ramp` to `C1–60`, `STRAIGHT_RAMP`, `grade = 0.12` (`z_top = 50.0 m`); add `steep_ier_mid` (`C61–195`, `INTEGRATED_EDGE_RAMP`, `grade = 0.24`, `lanes_up = 2`, `lanes_down = 1`, `lane_width_m = 2.2`, `corner_turn_pad_m = 8.8`); set `megalith_plan` to `final_lift_mechanism = NOVEL_EDGE` (`capstan_winch`, `grade = 0.20`, `corridor_width_m = 25.8`, `rope_count = 10`, `rope_diameter_m = 0.08`, `delivery_mechanism = INTEGRATED_EDGE_RAMP`, `handover_elevation_m = 64.5`).
- **Change in result:** `separate_granite_ramp()` returns **`None`** (`0 m³` charged) AND `granite_delivery()` returns **`None`** (**`0` delivery conditions**), whereas `COUNTERWEIGHT` on the exact same `0.24` IER and `10` ropes triggers **6 delivery `G5` conditions** (`700` haulers `> 301` capacity).
- **Fix direction:** Only skip `granite_delivery()` for `NOVEL_EDGE` when `separate_granite_ramp_top_m() > 0.0` (the machine actually builds its own ramp from the ground) or when `delivery_mechanism == NOVEL_EDGE`.

---

### 6. [v4.22 #12, Minor — `-130` to `-230 m` Distance Error on North Ramps] `quarry_haul_distance_m()` routes north-face stone straight through the pyramid

- **Location:** `src/pyramids/engine2/quarry.py:323`
- **What is wrong:** `by_side["north"] = middle + 2.0 * half + foot` (`648.4 m` at `foot = 0`) measures a straight line through the solid `230.4 m × 230.4 m` pyramid base rather than around it (`>= hypot(418, 115.2) + 230.4 + 115.2 = 779.2 m`, `+131 m` = `+20%` longer). Minor on `Sequencer` (north is half of `two_roads`, `< 1%` total headcount), larger only on a north-only ramp.

---

## 3. Direct Answers to "What to Look at First"

1. **`empty_return_gap_m` (`5 / 10 / 25 m`) on `engineer-one-steep-ramp`:**
   - Under 100 shocks, `5u/1d` gives **`18.72 yr` (P90 `25.91`) at `5 m`**, **`18.99 yr` (P90 `25.98`) at `10 m`**, and **`24.21 yr` (P90 `34.04`) at `25 m`**; `4u/2d` is invariant at `21.61 yr` (P90 `30.09`).
   - Because `back_s = (trip.team_length_m + empty_return_gap_m) / 1.0` already includes the full `22.8 m` stretched uphill rope train, `10 m` spaces returning empty sledges `32.8 m` (`32.8 s`) apart. That is physically reasonable (if anything slightly conservative), and the near-flatness between `5 m` and `10 m` (`+0.27 yr`, `+0.07 yr` P90) shows the result is insensitive over the plausible walking-gap range and only jumps when the `25 m` loaded-sledge runaway gap is forced onto empty returns.

2. **"A ramp delivers where it ends" (`lever_faces = 1` on Mason and Sequencer):**
   - **Not too strict for `INTEGRATED_EDGE_RAMP` (Sequencer):** Your reasoning is right — an open edge channel has a tall vertical back wall with no outer steps until backfilled, and ends at one exit point on `C175`. Once `C176` is laid, levers on the other three faces have no uncharged delivery path.
   - **Also defensible for external `SPIRAL_RAMP`:** Although an external spiral passes the stepped faces on all four sides, its wraps on the other three sides sit `3–15 m` lower than the top exit course, so levering from them would require more vertical steps than `lever_run_start` bills. Treating a single spiral as delivering to `1` side at its top is consistent.
   - **Where it breaks:** Only via the `roads_without_supply` / `roads_reaching` bypasses in Finding 2 above.

3. **`roads_without_supply()` for untested ramp combinations:**
   - Audited in Finding 2: `parallel_tracks_per_face > 1` on `INTEGRATED_EDGE_RAMP` returns `0` unsupplied roads while feeding `4` lever faces; unsupplied channels in `INTERNAL_RAMP` / `SPIRAL_RAMP` still propagate `4` supplied roads upward; and a 1-course 4-face `FLANK_TRACK` unlocks `4` lever faces for all higher courses without paying ongoing delivery during the lever phase.
