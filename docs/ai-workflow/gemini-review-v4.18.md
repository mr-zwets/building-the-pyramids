# Independent Review of `v4.18` (`d10efed` / `dc719d1`)

Reviewer model: Google Gemini (High reasoning).

Checked engine commit `d10efed` and report commit `dc719d1` against [gemini-review-v4.17-response.md](gemini-review-v4.17-response.md) and [v4.18-decisions.md](v4.18-decisions.md). Only errors that change a verdict, a condition, or a plan's time or headcount by more than 2% are reported, ordered most serious first, with reproductions.

---

## 1. Verified Material Errors

### Error 1 (Too lenient — Two passing absurd plans) — `separate_granite_ramp_top_m()` ignores ramp width, and `g1_mass.py:222, 301-314` lets a `25 m` granite highway ride on a `2.0 m` or `10.8 m` south ramp with zero walls, quarry stone, or stability checks

- **Location:** `src/pyramids/engine2/quarry.py:119-127` (`separate_granite_ramp_top_m`), `src/pyramids/engine1/g1_mass.py:222-227, 301-314`, `src/pyramids/engine1/g2_geometry.py:91-95`.
- **What is wrong:**
  1. `separate_granite_ramp_top_m()` checks only height (`> have + 1.0`) and slope (`p.grade_tan_theta <= grade + 0.005`), **never width** (`_road_m(p) >= mp.corridor_width_m`).
  2. `_granite_way_up()` (`g2_geometry.py:91-95`) for `ABUTTING_RAMPS` checks only `mp.grade_tan_theta <= 0.0`, **never width**.
  3. In `g1_mass.py:222-227`, `bulk_w` is taken from `_phase_for_course(plan, heaviest_meg.enclosing_course_min)` (Course 50 on Khufu) — not from the ramp that satisfied `separate_granite_ramp_top_m()`. And even when `mp.corridor_width_m > bulk_w + 1.0` fires (`g1_mass.py:301-314`), it adds `rv_extra.retained_volume_m3` only to `total_temp_vol` and `disposed_vol`: **zero `ramp_masonry_vol`, zero `ramp_rubble_vol`, zero `_add_growth` (zero quarry stone), zero `G2` footprint/quarry-overhang width, and zero `G3` retaining-wall stability check**.
- **Passing absurd plan 1A (a `25.0 m`-wide `9%` granite ramp riding a 1-course `2.0 m`-wide `9%` dummy ramp for `0.0 m³` extra stone):**
  - **Reproduce:** Start from `2026-12-23-engineer-staged` (`8.4 m` pads on `edge_lower`). Set `south_ramp` to `C1–79`, `edge_type = HATNUB_RAMP`, `grade_tan_theta = 0.22`, `recycle_into_upper_core_fraction = 0.0`. Add a 1-course `STRAIGHT_RAMP` at `C80` (`lanes_up = 1, lanes_down = 0, lane_width_m = 2.0`, `grade_tan_theta = 0.09`, `retaining_wall_type = "dressed_stone_retained"`, volume `131,931 m³`). Set `megalith_plan` to `final_lift_mechanism = STRAIGHT_RAMP`, `grade_tan_theta = 0.09`, `corridor_width_m = 25.0`, `burst_heave_and_chock = False`, `rope_count = 8`, `rope_diameter_m = 0.06`, `rope_redirection = "none"`. Evaluate with `SimulatorConfig(supply_mode="coupled", run_micro_des=True)`.
  - **Result:** `separate_granite_ramp_top_m` returns `0.0` (the `2.0 m` `C80` ramp satisfies height and `0.09` slope); `bulk_w` reads Course 50 (`26.6 m >= 25.0 m`), so `extra_w = 0.0`. The plan passes as **`CONDITIONAL` (`possible = True`, `24.76 yr`, `12,756` workers, `524,388 m³` fill, `violations = {}`)** — **`-2.6%` faster (`24.76` vs. `25.43 yr`), `-7.0%` fewer people (`12,756` vs. `13,719`), and `-41%` less fill** than honest Engineer (`8.4 m`), while substituting a `2.0 m` ramp (`132k m³`) for a `25.0 m` `9%` granite ramp (`623k m³`).
- **Passing absurd plan 1B (shrinking Traditionalist's south ramp to `10.8 m` while widening `megalith_plan.corridor_width_m` to `25.0 m` — no `8.4 m` pad needed):**
  - **Reproduce:** Start from `2026-12-23-traditionalist-staged`. Change `south-stepped-stone-ramp` from `6u/2d × 4.9 m = 39.2 m` to `3u/1d × 2.7 m = 10.8 m`, and set `megalith_plan.corridor_width_m = 25.0`. Evaluate with `SimulatorConfig(supply_mode="coupled", run_micro_des=True)`.
  - **Result:** **`CONDITIONAL` (`possible = True`, `26.68 yr`, `10,292` workers, `violations = {}`)**. The `14.2 m` granite widening gets zero quarry stone, zero walls, zero `G2` footprint, and zero `G3` checks, cutting Traditionalist's headcount by **`-12.3%` (`11,740 → 10,292`)**, `ramp_masonry_vol` by `-35%` (`206,892 → 133,647 m³`), and `ramp_rubble_vol` by `-99.9%` (`312,518 → 338 m³`).
- **Fix direction:** Include `_road_m(p) >= mp.corridor_width_m - 1.0` in `separate_granite_ramp_top_m()` (so any ramp narrower than `corridor_width_m` enters the full `separate_granite_ramp_top_m > 0.0` branch with walls, rubble, `_add_growth`, `G2` footprint, and `G3` stability, crediting only the narrower `min(mp.corridor_width_m, _road_m(low))` already built).

### Error 2 (Too lenient — Post-run correction in `v4.18-decisions.md:21` has the geometry backwards) — Crediting a gentler lower ramp at its own slope erases `63,884 m³` of steeper granite ramp and flips a `BUDGET_EXCEEDED` plan to `CONDITIONAL`

- **Location:** `src/pyramids/engine1/g1_mass.py:274-305`; `docs/ai-workflow/v4.18-decisions.md:21`.
- **What is wrong:** `v4.18-decisions.md:21` states that a gentler blocks' ramp *"lies wholly inside the granite's"*, so `g1_mass.py:274-305` subtracts `rv_lo` and `wall_lo` at `low.grade_tan_theta`. That is geometrically backwards:
  - A `0.10` straight ramp to `z_lo = 52.3 m` extends **`482 m`** south of the base (`52.3 / 0.10 - 52.3 / 1.273`), whereas a steeper `0.22` granite ramp to `z_hi = 64.5 m` extends only **`243 m`** south (`64.5 / 0.22 - 64.5 / 1.273`).
  - The gentler lower ramp sticks **`239 m` OUTSIDE** the steeper granite ramp's footprint. Subtracting its entire volume (`wall_lo(52.3 m, 0.10) = 279,923 m³`) from the steeper granite ramp (`wall_hi(64.5 m, 0.22) = 176,412 m³`) credits `239 m` of stone lying south of the granite ramp's foot against the `12.2 m` upper wedge (`z = 52.3 → 64.5 m`), yielding **`extra_wall = 0 m³` and `extra_fill = 0 m³`** instead of `wall(64.5, 0.22) - wall(52.3, 0.22) = 176,412 - 112,529 = 63,884 m³`!
- **Verified passing absurd plan & verdict flip:**
  - **Reproduce:** Start from `2026-12-23-engineer-staged` (`8.4 m` pads on `edge_lower`). End `south_ramp` at Course 62 (`z = 52.3 m`, `grade_tan_theta = 0.10`), start `edge_lower` at Course 63, and set `megalith_plan` to `final_lift_mechanism = HATNUB_RAMP`, `grade_tan_theta = 0.22`, `corridor_width_m = 19.0`, `burst_heave_and_chock = True`, `rope_count = 18`, `rope_diameter_m = 0.08`. Evaluate with `SimulatorConfig(supply_mode="coupled", run_micro_des=True)`.
  - **Result:** `separate_granite_ramp_top_m = 64.5 m`, yet `g1` charges **`0 m³`** of extra masonry for extending the granite ramp `12.2 m` higher (`Phase 0` alone = `267,099 m³`; `G1` total masonry = `267,099 m³`). The plan passes as **`CONDITIONAL` (`26.60 yr`, `13,495` workers, `violations = {}`)**; charging the missing `63,884 m³` of masonry adds `~0.42+ yr` of quarry/earthworks time and flips it over `27.0 yr` to **`BUDGET_EXCEEDED`**.
- **Fix:** Credit the overlapping lower ramp at **`max(low.grade_tan_theta, mp.grade_tan_theta)`** (steeper lower ramps lie inside gentler granite ramps and keep `low.grade`; gentler lower ramps are clipped to `mp.grade` inside the granite ramp's footprint).

### Error 3 (Mismatch between `simulator.py` and `supply.py` `whole_build`) — `simulator.py:376` hardcodes `0.65` instead of reading `ec.temp_finish_serial_frac.central`

- **Location:** `src/pyramids/engine1/simulator.py:376` vs. `src/pyramids/engine2/supply.py:332`.
- **What is wrong:** `supply.py:332` (`whole_build`) uses `ec.temp_finish_serial_frac.central`, while `simulator.py:376` still hardcodes `0.65`.
- **Verified reproduction:** Evaluate `2026-12-23-traditionalist-staged` with `temp_finish_serial_frac.central = 0.90` and `SimulatorConfig(supply_mode="coupled")`. `G7` fails with `Coupled schedule (27.5 yr ...) exceeds 27.0 yr limit` (`BUDGET_EXCEEDED`), while `report.estimated_years_total` reports **`26.89 yr`** (`-0.61 yr`, **`-2.2%`** discrepancy, contradicting its own `G7` failure).
- **Fix:** Set `effective_total_years = engine2_rep` / `whole_build(schedule)` (or use `primitives.engine.temp_finish_serial_frac.central` in `simulator.py:376`).

---

## 2. Direct Answers to the Three Questions in `gemini-review-v4.17-response.md`

1. **`quarry.py`, `separate_granite_ramp_top_m`, and `g1_mass.py`, the credit for the blocks' ramp — can granite still borrow a ramp it could not use?**
   - **Yes, in two ways:**
     - **Width bypass (Error 1):** `separate_granite_ramp_top_m()` never checks `_road_m(p) >= mp.corridor_width_m`, allowing a `25 m` granite corridor to borrow a `2.0 m` `C80` dummy ramp for `0 m³` extra stone (or a `10.8 m` south ramp with zero walls, quarry stone, or `G2`/`G3` checks on the `14.2 m` widening).
     - **Gentler-ramp over-credit (Error 2):** Crediting a gentler lower ramp (`low.grade < mp.grade`) at `low.grade` subtracts stone lying hundreds of metres south of the steeper granite ramp's foot, erasing `63,884 m³` of upper granite ramp masonry to `0 m³`. Credit should use `max(low.grade_tan_theta, mp.grade_tan_theta)`.
   - *(Note: The steeper-ramp-at-gentle-slope exploit from `v4.17` is fixed when the blocks' ramp is wide enough and not paired with a narrow dummy ramp.)*

2. **`supply.py`, `whole_build` — is anything still missing from the time left before the deadline?**
   - Inside `supply.py`, `whole_build(schedule)` is complete: it includes `max(bulk, barge_fleet(bulk)[2])`, `granite_campaign_years`, `granite_stall(ends)`, `ec.temp_finish_serial_frac.central * temp_works_and_finishing_years`, `transition_years`, and `extra_schedule_delay_years`. Verified that `barge_fleet(bulk)[2]` cannot jump above `bulk` when `level_crew` adds delay (because `V / (ceil(V / (rate * aim)) * rate) <= aim <= bulk` whenever `max_harbor_phyles` is not binding, and constant when it is), and `granite_stall(ends)` is non-increasing as `ends` shift later.
   - The only mismatch is outside `supply.py`: `simulator.py:376` still hardcodes `0.65` instead of `ec.temp_finish_serial_frac.central` (Error 3).

3. **Can you still build a plan that passes and should not?**
   - **Yes — three verified passing plans (`CONDITIONAL`, `possible = True`, `violations = {}`, `supply_mode="coupled"`, `run_micro_des=True`):**
     - Error 1A: Engineer (`8.4 m` pads) with a `22%` `C1–79` ramp + a 1-course `2.0 m`-wide `9%` ramp at `C80` carrying a `25.0 m` `9%` granite corridor for `0 m³` extra stone (`24.76 yr`, `12,756` workers).
     - Error 1B: Traditionalist with its south ramp shrunk from `39.2 m` to `10.8 m` while keeping a `25.0 m` granite corridor (`26.68 yr`, `10,292` workers, `-12.3%` headcount, `-99.9%` ramp rubble).
     - Error 2: Engineer (`8.4 m` pads) with a `0.10` south ramp ending at `z = 52.3 m` + a `0.22` granite ramp to `64.5 m` getting the `12.2 m` upper extension (`63,884 m³`) for `0 m³` (`26.60 yr`, `13,495` workers).

---

## 3. Fixes Verified Sound

- **Side-by-side turning boxes & two-team condition (`ramp_kinematics.py:123-131`, `g2_geometry.py:235-245`):** `pad_places` cleanly uses `max(1, int(pad / box_m + 1e-9))` (`8.34 m` for two teams) and logs a `G2` condition whenever `min(lanes_up, places) > 1`.
- **Granite wait & barge wait in `whole_build` (`supply.py:312-345`):** Verified on `saw = 2.85`: levelling no longer pushes a passing plan over its deadline.
- **`level_crew` lower bound (`schedule.py:128-130`):** Searching down to `max(people(i, 1e9, inf)) - 1` fixes the `peak // 3` floor cleanly.
- **Parallel tracks on ground ramps (`g2_geometry.py:124-125`):** Fixed cleanly.
