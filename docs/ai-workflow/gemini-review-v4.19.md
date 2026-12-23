# Independent Engine Review (`v4.19`, commits `3bb2e89` & `7476995`)

- **Reviewer model:** Google Gemini (High reasoning)
- **Date:** 2026-12-23
- **Scope:** Commits `3bb2e89` and `7476995` (`quarry.py:separate_granite_ramp`, `ground_ramp.py:shared_outline_m2`, and `v4.18` fixes), followed by a broader audit of non-granite physics, geometry, throughput, Micro-DES, and supply modules.
- **Materiality filter:** Every finding below changes a **verdict**, a **condition**, or a plan's **duration or headcount by more than 2%**, verified on `giza-khufu` under `SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=0)`.
- **Blind-test boundary:** The Rosell Roig Figshare dataset and sealed real cases were not accessed.

---

## Summary of `v4.18` Fixes and What Is Sound

- **`v4.18` regressions (1A, 1B, 2, 3):** Verified fixed (`uv run pytest tests/test_v419_gemini_review.py`: 7 passed). Unifying `separate_granite_ramp()` across `G1`, `G2`, `G3`, and `quarry.py` removes the four divergent ramp formulas, and `temp_finish_serial_frac` is now consistent across `G6`, `G7`, shocks, and reported totals.
- **`ground_ramp.py:shared_outline_m2` (`L130-L159`):** The 2D side-profile overlap area between two abutting triangular ramps is algebraically exact for all height and slope orderings (checked independently by exact polygon clipping).
- **Non-stone lower ramps (`rubble_ramp`, `none_unretained`, `tafla_mudbrick_cellular`) extended by a walled granite ramp of equal width:** Because `there_stone == 0`, `walled.fill_m3 - there` credits the fill prism accurately (`49,754 m³` delta on the `60.7 m -> 64.5 m` test below).

---

## Findings (Most Serious First)

### 1. [Non-Granite, Too Lenient — Unconditional `PASS` (`0` Conditions) for an Absurd Plan] `WATER_LOCK` skips lane-width checks (`G2`), shaft-count masonry/timber scaling (`G1`/`G7`), lockage water billing (`G7`), and stage transitions (`G6`)

- **Locations:**
  - `src/pyramids/engine1/g2_geometry.py:254` (skips `lane_width_m >= block_w + 0.2 m` for `WATER_LOCK`)
  - `src/pyramids/engine1/gate_common.py:232-235` (`wall_vol = (z_top - z_bot) * 60 * n_faces` ignores `lanes_up` and `parallel_tracks_per_face`)
  - `src/pyramids/engine1/g4_rigging.py:323-340` (`head_m` evaluated per phase, not cumulative)
  - `src/pyramids/engine1/g6_throughput.py:453-461` (`0.0 yr` transition between adjacent `WATER_LOCK` phases with identical faces/lanes)
  - `src/pyramids/engine2/supply.py:422-428, 506-521` (timber scales only by `max(z_top)` per face; **zero** lockage/evaporation water added to `daily_total_water_m3` / `water_carrier_workers`)
- **What is wrong:** By splitting `C81–210` (`z = 65.7 m` to `146.6 m`) into 12 stacked `WATER_LOCK` phases of `<= 7.0 m` vertical head each (so hydrostatic sliding `FoS >= 1.50` in `G4`), setting `lane_width_m = 0.51 m` (less than half the `1.3 m` width of a block, packing 10 parallel shafts into `5.1 m` of face width), and setting `water_shaft_lined = True` with `water_source = "nile_manual_lift"`, a plan in **arid 2560 BCE Egypt** avoids every `G2`, `G3`, `G4`, `G5`, and `G7` condition and earns an **unconditional `PASS`** — strictly outscoring both the Engineer (7 conditions) and the Traditionalist (7 conditions).
- **Reproduction:** Start from `plans/agent-runs/2026-12-23-engineer-staged/plan.yaml` with `peak_workforce = 25000` (same cap as Traditionalist; arid `late_ahp_arid`, `rotating_corvee_plus_pros`, `1` shift). Keep `south_ramp` (`C1–80`) and replace `C81–210` with consecutive `WATER_LOCK` phases each spanning `<= 7.0 m` rise on `active_faces = ["south"]`, `lanes_up = 6` (`C81–104`), `10` (`C105–199`), `1` (`C200–210`), `lanes_down = 0`, `lane_width_m = 0.51`, `grade_tan_theta = 1.0`, `water_shaft_lined = True`, `water_source = "nile_manual_lift"`.
- **Observed result:**
  - **`verdict = PASS`**, **`possible = True`**, **`26.33 yr`**, **`hc = 24,791`**, **`deadlocks = 0`**, **`conditions = 0`**, **`HARD VIOLATIONS: NONE`**.
- **Impact:** Verdict flip from impossible to unconditional **`PASS`**.

---

### 2. [Granite, Too Strict — Verdict Flip & `3.96×` Volume Overcharge] `separate_granite_ramp()` omits the lower ramp's retaining walls and solid-ramp battered cheeks from `shared`, double-charging them on every stone extension

- **Location:** `src/pyramids/engine2/quarry.py:173-192`
- **What is wrong:** `shared = min(ramp_road, road_m) * outline` measures **only** the rectangular fill prism directly beneath the roadway (`road_m × outline`).
  1. **Walled stone lower ramp (`built.solid == False`):** Its retaining walls (`built.masonry_m3`) sit **outside** `road_m`, not inside `shared`. Yet `L181` computes `there_stone = shared * built.masonry_m3 / (built.masonry_m3 + built.fill_m3)` and `L190` splits `there` into `walls` and `there - walls`. As a result, `extra_stone + extra_fill = walled.masonry_m3 + walled.fill_m3 - shared` is **identical** whether the lower ramp already has `352,717 m³` of dressed-stone walls (`dressed_stone_retained`) or **zero** stone walls (`rubble_ramp`)! The entire retaining-wall volume of the lower ramp is double-charged and simultaneously robbed from the fill credit.
  2. **Solid stone lower ramp (`built.solid == True`):** Its `1:10` battered side cheeks also sit outside `road_m`, so `there_stone = shared` omits them and overcharges solid extensions by `2.83×`.
- **Independent calculation & reproduction:**
  - **Walled case (Engineer `26.6 m`, `0.115` grade, `dressed_stone_retained`):** Extend `C74` (`z = 60.7 m`) by `3.8 m` to `z = 64.5 m` at the **same** width (`26.6 m`) and slope (`0.115`):
    - `abutting_stone_section(60.7 m)`: `masonry = 352,717 m³`, `fill = 387,916 m³` (`total = 740,634 m³`).
    - `abutting_stone_section(64.5 m)`: `masonry = 422,175 m³`, `fill = 437,670 m³` (`total = 859,844 m³`).
    - **True geometric delta (`64.5 - 60.7`):** `extra_stone = 69,457 m³`, `extra_fill = 49,754 m³` (**`total = 119,211 m³`**).
    - **Engine `separate_granite_ramp()`:** `extra_stone = 237,434 m³`, `extra_fill = 234,494 m³` (**`total = 471,928 m³` = `3.96×` true delta**, identical to the `422,175 + 49,753 = 471,928 m³` charged when extending a wall-less `rubble_ramp`!).
    - **Full-plan verdict flip (Engineer with `8.4 m` pad on `edge_lower`, `corridor_width_m = 26.6`):**
      - `south_ramp` ending at `C80` (`65.7 m`, no separate ramp): **`CONDITIONAL`, `25.43 yr`**, `mas = 433,721 m³`, `temp = 882,125 m³`.
      - `south_ramp` shortened to `C74` (`60.7 m`) + `3.8 m` granite extension to `64.5 m` (a *smaller* total ramp!): **`BUDGET_EXCEEDED`, `27.44 yr` (`+2.01 yr = +7.9%`)**, `mas = 590,152 m³`, `temp = 1,215,412 m³`.
    - **Traditionalist (`39.2 m` walled Hatnub ramp, `corridor_width_m = 39.2`):** Shortening `C80` (`65.7 m`) to `C76` (`62.3 m`) + `2.2 m` extension to `64.5 m` flips **`CONDITIONAL` (`27.00 yr`)** to **`BUDGET_EXCEEDED` (`27.86 yr`, `+3.2%`)**.
  - **Solid case (`10.0 m`, `0.115` grade, `dressed_stone_retained`, `solid = True`):**
    - `60.7 m`: `masonry = 199,536 m³`; `64.5 m`: `masonry = 228,896 m³`; **true delta = `29,361 m³`**.
    - **Engine `separate_granite_ramp()`:** **`83,063 m³` (`2.83×` true delta)**, omitting `53,702 m³` of existing battered cheeks.
- **Fix direction:** Do not carve retaining walls out of `shared`. For a walled lower ramp (`not built.solid`), `shared` is 100% fill credit, and existing wall masonry credit is a separate term `built.masonry_m3 * (outline / own_outline) * (0.5 if narrower else 1.0)` (capped by `walled.masonry_m3`). For a solid lower ramp (`built.solid`), credit `built.masonry_m3 * (outline / own_outline)` scaled by `min(1.0, road_m / ramp_road)` (including its battered cheeks when `road_m >= ramp_road`).

---

### 3. [Non-Granite, Too Lenient — Absurd Passing Plan] `INTERNAL_RAMP` has zero roof-span / corbel structural check (`G4`), zero geotech check (`G3`), zero corner-pad volume (`G1`), and zero refill (`G6`)

- **Locations:** `src/pyramids/engine1/g2_geometry.py:368-373`, `src/pyramids/engine1/g3_geotech.py:74`, `src/pyramids/engine1/g4_rigging.py`, `src/pyramids/engine1/gate_common.py:225-230`, `src/pyramids/engine1/g6_throughput.py:475`
- **What is wrong:** `G2` only requires `corridor_w <= 0.25 * c_end.side_length_m` (allowing a `14 m` wide hollow tunnel at `C160`). Neither `G3` nor `G4` checks tunnel roof-span flexure, corbeling limits, or overburden arching (Khufu's real corbeled Grand Gallery is `2.09 m` wide), `G1` ignores corner-cavern excavation, and `G6` only refills `INTEGRATED_EDGE_RAMP` — leaving giant multi-lane tunnels and `12.6 m × 12.6 m` corner caverns permanently hollow inside dry-laid limestone courses.
- **Reproduction:** Take Engineer (`8.4 m` pad) and replace `C81–150` with `INTERNAL_RAMP` (`lanes_up = 3`, `lanes_down = 1`, `lane_width_m = 2.7` -> **`10.8 m`-wide hollow tunnel**, `corner_turn_pad_m = 12.6 m`, `parallel_tracks_per_face = 2` -> **two stacked `10.8 m`-wide unreinforced tunnels**!) and `C151–190` with `INTERNAL_RAMP` (`lanes_up = 1`, `lanes_down = 1`, `lane_width_m = 2.2`, `corner_turn_pad_m = 4.6 m`), keeping `edge_summit` (`C191–200`) and `apex_levers` (`C201–210`).
- **Observed result:** **`verdict = CONDITIONAL`**, **`possible = True`**, **`25.19 yr`** (faster than Engineer's `25.43 yr`), **`hc = 13,925`**, **`deadlocks = 0`**, **zero `G3`/`G4` conditions**, and **`0.0 yr` refill**.

---

### 4. [Non-Granite, Too Lenient — Verdict Flip] Corner pads shorter than the `3.0 m` sledge (`2.90 m`) pass ALL gates and `Micro-DES` on any turning phase not hit by the 5 hard-coded sample courses

- **Locations:** `src/pyramids/engine1/g2_geometry.py:227-232`, `src/pyramids/micro_des/spot_checker.py:47-55`
- **What is wrong:**
  1. `g2_geometry.py:231` sets `hard_if = phase.corner_turn_pad_m < max(max_blk_l, max_blk_w)` (`2.20 m` on `C141–178`), **not** `max(max_blk_l, sledge_length_m)` (`3.00 m`) — even though the warning string at `L229` explicitly cites `for 3.0x1.3 m sledge`. A `2.90 m` pad cannot physically hold a `3.0 m` sledge even straight, let alone turn it 90°/180°, yet `G2` treats it as a soft condition.
  2. `spot_checker.py` samples only five fixed courses (`[1, 51, 76, 131, 195]`). Any turning phase outside those five courses (such as Engineer's `edge_upper`, `C141–178`) is never checked by `check_corner_swept_path`.
- **Reproduction:** On Engineer (`8.4 m` pad on `edge_lower`), set `edge_upper.corner_turn_pad_m = 2.90` (`< 3.0 m` sledge length).
- **Observed result:** **`verdict = CONDITIONAL`**, **`possible = True`**, **`25.43 yr`**, **`deadlocks = 0`**, **`HARD VIOLATIONS: NONE`**. (Applying the identical `2.90 m` pad to Traditionalist's sampled phases deadlocks and flips to `PHYSICALLY_BLOCKED`.)

---

### 5. [Granite, Too Lenient — Condition Erasure & Route Bypass] `COUNTERWEIGHT` with `handover_elevation_m = 64.5 m` (and `HATNUB_RAMP` on an unstepped `STRAIGHT_RAMP`) bypass `G4`/`G5` granite checks on the delivering ramp

- **Locations:** `src/pyramids/engine1/g2_geometry.py:91-108`, `src/pyramids/engine1/g4_rigging.py`, `src/pyramids/engine1/g5_traction.py:420-455, 645-651`, `src/pyramids/engine2/quarry.py:127-132`
- **What is wrong (two bypasses):**
  1. **Unchecked delivery ramp for `COUNTERWEIGHT` (also refutes the note in `v4.18` response that no Khufu counterweight plan passes):** When `mp.final_lift_mechanism == COUNTERWEIGHT` and `mp.delivery_mechanism == STRAIGHT_RAMP`, `_granite_way_up` (`g2_geometry.py:96-108`) checks only that a ground ramp reaches `handover_elevation_m` with `road_width >= 1.30 m`. Setting `handover_elevation_m = 64.5` makes the counterweight lift `dz_m = 0 m` at a fictitious `mp.grade_tan_theta = 0.05`, while `G4` and `G5` **never** check the delivering ramp's slope, rope tension, or crew capacity for `60–70 t` beams.
     - **Reproduction:** Take Traditionalist (`0.22` ramp to `65.7 m`) and set `mp.final_lift_mechanism = COUNTERWEIGHT`, `delivery_mechanism = STRAIGHT_RAMP`, `handover_elevation_m = 64.5`, `grade_tan_theta = 0.05`, `corridor_width_m = 3.0`, `rope_count = 10`, `rope_redirection = "rotating_sheave"`.
     - **Observed result:** **`verdict = CONDITIONAL`, `possible = True`, `26.99 yr`, `0` granite conditions** (7 non-granite conditions total). Checking the exact same `3.0 m`, `10`-rope, `0.22` ramp honestly as `STRAIGHT_RAMP` raises **7 granite `G4`/`G5` conditions** (`kings_chamber` rope `FoS = 1.43 < 1.50` and `1,034` haulers `> 129` capacity across all 6 granite levels, `14` conditions total).
  2. **`HATNUB_RAMP` granite riding free on an unstepped `STRAIGHT_RAMP`:** `quarry.py:127-132` treats `STRAIGHT_RAMP` and `HATNUB_RAMP` interchangeably in `GROUND_RAMPS`, so `mp.final_lift_mechanism = HATNUB_RAMP` gets `separate_granite_ramp() -> None` on an **unstepped** `STRAIGHT_RAMP` while skipping the `STRAIGHT_RAMP` barefoot wet-tafla traction penalty (`g5_traction.py:647`).
     - **Reproduction:** Engineer (`8.4 m`) with `south_ramp` (`STRAIGHT_RAMP`, `grade = 0.18`), `mp.grade_tan_theta = 0.18`, `corridor_width_m = 12.0`, `rope_count = 16`: switching `mp.final_lift_mechanism` from `STRAIGHT_RAMP` to `HATNUB_RAMP` keeps `separate_granite_ramp = None` (`0 m³` extra ramp) while dropping required granite haulers by **`-21%` (`781 -> 617`)**, erasing the `G5` hauler condition whenever corridor capacity is `618–780` (e.g. `corridor_width_m = 15.0, rope_count = 18`).

---

### 6. [Non-Granite, Too Lenient — `-8.5%` Headcount Drop, Bend-Condition Erasure, and Cliff-Walking Oxen] `oxen_team` skips all `G5` bend/crew/cliff checks, uses human speed/length in `haul_trip`, and wipes out ramp/deck crew in `G6`

- **Locations:** `src/pyramids/engine1/g5_traction.py:163-194, 256-386`, `src/pyramids/engine1/g6_throughput.py:262, 360-371`, `src/pyramids/engine2/ramp_kinematics.py:144-181`
- **What is wrong:**
  1. **`-8.5%` headcount drop on straight ramps:** When `phase.haul_unit == "oxen_team"`, `g6_throughput.py:262` skips `haul_people_s` and falls back to energy division minus `animal_w * net_daily_s` (`L360-L361`), crediting the animals' wattage against *both* slope haul and horizontal deck drag while charging zero ox-team drivers per ramp lane (only `n_ox // 4` support drovers in `supply.py:501`).
     - **Reproduction:** On Engineer (`8.4 m`), set `draft_animals.oxen = 200` and `south_ramp.haul_unit = "oxen_team"`.
     - **Observed result:** Still **`CONDITIONAL` (`25.43 yr`)**, while `peak_headcount` drops from **`13,719` to `12,554` (`-1,165` people = `-8.5%`)**.
  2. **All `G5` bend & crew-length conditions erased on hairpins/spirals:** `g5_traction.py:257` gates all bend-post, crew-length, and wrap checks on `phase.haul_unit == "human_gang"`, while `ramp_kinematics.py:164-173` computes headway using *human* pull (`220 N`) and body mass (`65 kg`).
     - **Reproduction:** On Traditionalist (`working_days_per_year = 310` so both pass `<= 27 yr`), switch `ZIGZAG_RAMP` and `SPIRAL_RAMP` from `human_gang` (`26.25 yr, CONDITIONAL, 7 conditions`) to `oxen_team` with `200` oxen (`26.50 yr, CONDITIONAL, 6 conditions`): **all 3 `G5` bend/crew-length conditions disappear** (including 196 people around a 180° hairpin post on a `4.4 m` pad and crews longer than a pyramid side).
  3. **Cliff-walking oxen:** Because `g5_traction.py:264` (`FLANK_TRACK` steep-face check) is also inside `if phase.haul_unit == "human_gang":`, an `oxen_team` on a `51.84°` (`grade = 1.27`) `FLANK_TRACK` with `rope_redirection = "none"` triggers **zero** footing/redirection violation or condition.

---

### 7. [Non-Granite, Too Lenient — `-7.6%` Duration Error] `g6_throughput.py:345` credits `animal_w` to `daily_mech_cap_j` even on `human_gang` phases

- **Location:** `src/pyramids/engine1/g6_throughput.py:340-347` (compare `L360`, which correctly checks `if phase.haul_unit in ("oxen_team", "elephant_team")`)
- **What is wrong:** `daily_mech_cap_j = (avail_per_shift * p_hum_w + animal_w) * net_daily_s` adds animal power unconditionally. On any power-limited non-kinematic phase whose `haul_unit == "human_gang"` (`WATER_LOCK`, `COUNTERWEIGHT`, `FLANK_TRACK`, `NOVEL_EDGE`), declaring idle draft animals boosts `power_blocks_day` and shortens the build.
- **Reproduction:** On the 100% `human_gang` `WATER_LOCK` plan (`peak_workforce = 18000`, `10` locks on `south` C81–199, `1` on C200–210; **zero** phases use animals), change `draft_animals.oxen` from `0` to `500`.
- **Observed result:** Coupled duration drops from **`25.71 yr` to `23.75 yr` (`-1.96 yr = -7.6%`)**; `G6` duration drops from `18.64 yr` to `16.68 yr` (`-10.5%`).

---

### 8. [Non-Granite, Too Strict — `+6.7%` Headcount Inflation] `supply.py:229` adds `engine1.ballast_people` to every course `1..210`, even courses before any counterweight exists

- **Locations:** `src/pyramids/engine1/gates.py:131`, `src/pyramids/engine2/supply.py:227-230`
- **What is wrong:** `stacking_people(i, laying_days)` unconditionally adds the scalar `engine1.ballast_people` (`int(0.60 * peak_ballast_reset_workers) + meg_ballast_reset_workers`) to every course `i`. If a counterweight phase runs only on upper courses (or only for granite), its peak ballast-reset crew is added on top of the lower ramp's peak course when no counterweight is operating.
- **Reproduction:** On Engineer (`8.4 m`, `peak_workforce = 25000`), replace `edge_lower` (`C81–150`) with `COUNTERWEIGHT` (`lanes_up = 12`, 4 faces, `grade = 0.50`, `rotating_sheave`), keeping `south_ramp` (`C1–80`) unchanged.
- **Observed result:** `peak_headcount_course = 75` (inside `south_ramp` `C1–80`, before `COUNTERWEIGHT` begins at `C81`), yet `e1.ballast_people = 610` is added to Course 75 (+ camp support), inflating `peak_headcount` from **`13,447`** (identical lower ramp with non-counterweight C81–150) to **`14,347` (`+900` people = `+6.7%`)** while passing as `CONDITIONAL` (`22.87 yr`).

---

### 9. [Non-Granite, Too Lenient — `+2.2%` to `+7.2%` Duration Underestimate] `channel_refill_years` omits `bidir_factor = 0.42` when `lanes_down == 0`

- **Location:** `src/pyramids/engine1/g6_throughput.py:489-493` (compare `L239`, `L329-L333`)
- **What is wrong:** Regular single-direction (`lanes_down == 0`) `INTEGRATED_EDGE_RAMP` phases apply `bidir_factor = 0.42`, `labor_prof.availability_multiplier`, and `/ rework_div`. During `channel_refill_years`, `L491` computes `per_day = phase.lanes_up * n_ch * phase.availability * net_daily_s / gap_s` with none of those factors — running **`2.38×` too fast** when empty sledges must share the single lane down.
- **Reproduction:**
  - **Passing case:** Engineer (`8.4 m`) with `south_ramp.recycle_into_upper_core_fraction = 0.0` and `lanes_down = 0` on the three `INTEGRATED_EDGE_RAMP` phases (`3u/0d × 2`, `2u/0d × 2`, `2u/0d × 1`, `lane_width_m = 2.2`). Engine reports **`CONDITIONAL`, `25.39 yr`** with `channel_refill_years = 0.40 yr`; applying `bidir_factor = 0.42` raises refill to `0.95 yr` (**`+0.55 yr = +2.2%`**, `25.94 yr`).
  - **Single-track case (`4u/0d`, `3u/0d`, `2u/0d`):** Engine reports `channel_refill_years = 1.76 yr` (`33.53 yr` coupled, `26.04 yr` G6); with `0.42`, refill is `4.19 yr` (**`+2.43 yr = +7.2%` coupled, `+9.3%` G6**).

---

### 10. [Non-Granite, Too Lenient — Condition Erasure] `g1_mass.py:191-214` checks spoil-sink capacity per phase instead of summing phases that dump into the same sink

- **Location:** `src/pyramids/engine1/g1_mass.py:191-214`
- **What is wrong:** Each phase's `disp` is checked alone against `sink_cap = sinks.get(sink, 0.0)`. Splitting a ramp into two phases (handled identically by `same_ramp_below`) that both dump into the same sink bypasses the per-sink limit whenever each piece is `<= sink_cap` and the site total is below `sum(sinks.values())`.
- **Reproduction:** On Traditionalist (`CONDITIONAL`, `27.00 yr`), set `south-stepped-stone-ramp.spoil_sink = "eastern_escarpment_talus"` (`cap = 350,000 m³`): `G1` emits the overflow condition (`500,016 m³ > 350,000 m³`). Now split that exact same ramp into `C1–62` + `C63–80` (both `spoil_sink = "eastern_escarpment_talus"`): total ramp volume (`521,410 m³`), duration (`27.00 yr`), and verdict (`CONDITIONAL`) are identical, and **the `G1` spoil-sink overflow condition disappears completely**.

---

## Direct Answers to the Three Questions in `gemini-review-v4.18-response.md`

1. **`quarry.py`, `separate_granite_ramp`: is the overlap, and what counts as wall or fill, fair in both directions?**
   - **`shared_outline_m2` is exact** in both directions (flatter or steeper granite ramp).
   - **Wall and fill accounting is NOT fair — it is severely too strict** on stone lower ramps (Finding 2). Because `shared = min(ramp_road, road_m) * outline` excludes both retaining walls (`solid = False`) and battered side cheeks (`solid = True`), extending a walled dressed-stone ramp by `3.8 m` at the same width and slope is overcharged **`3.96×`** (`471,928 m³` vs true delta `119,211 m³`, flipping Engineer from `25.43 yr` `CONDITIONAL` to `27.44 yr` `BUDGET_EXCEEDED`), and extending a `10 m` solid stone ramp is overcharged **`2.83×`** (`83,063 m³` vs `29,361 m³`). On wall-less lower ramps (`rubble_ramp`, `none_unretained`, `tafla_mudbrick_cellular`), fill credit is accurate.

2. **Can granite still travel on something that is not there, not charged, or too narrow or steep?**
   - **Yes — two ways (Finding 5):**
     1. Declaring `mp.final_lift_mechanism = COUNTERWEIGHT`, `delivery_mechanism = STRAIGHT_RAMP`, `handover_elevation_m = 64.5`, `grade_tan_theta = 0.05` passes on Traditionalist (`CONDITIONAL`, `26.99 yr`, **zero granite conditions**) with `dz_m = 0 m` counterweight lift, completely skipping `G4`/`G5` rope and hauler checks on the delivering `0.22` ramp (which would otherwise fail 7 granite checks on a `3.0 m`, `10`-rope corridor). Any ground ramp `>= 1.30 m` wide at any slope satisfies `_granite_way_up` for delivery.
     2. Declaring `mp.final_lift_mechanism = HATNUB_RAMP` lets granite ride free (`separate_granite_ramp() -> None`) on an **unstepped** `STRAIGHT_RAMP` while skipping the `STRAIGHT_RAMP` barefoot wet-tafla slip penalty (`-21%` granite crew at `grade = 0.18`).

3. **Can you still build a plan that passes and should not (especially outside the granite)?**
   - **Yes — four non-granite plans pass when they should not:**
     1. **`51 cm`-wide stacked `WATER_LOCK` shafts in arid 2560 BCE Egypt** (Finding 1): gets an **unconditional `PASS` (`0` conditions!)** in `26.33 yr`, `24,791` people, `0` deadlocks.
     2. **Two stacked `10.8 m`-wide hollow unreinforced `INTERNAL_RAMP` tunnels with `12.6 m × 12.6 m` corner caverns** and zero refill (Finding 3): passes as **`CONDITIONAL`** in `25.19 yr` (faster than the Engineer) with zero `G3`/`G4` conditions.
     3. **A `2.90 m` corner turn pad for a `3.0 m` sledge** on Engineer's `edge_upper` (`C141–178`) (Finding 4): passes as **`CONDITIONAL`** in `25.43 yr` with `0` deadlocks because `G2`'s `hard_if` checks `2.20 m` instead of `3.00 m` and `Micro-DES` skips `C141–178`.
     4. **`oxen_team` on Traditionalist's 180° hairpin `ZIGZAG_RAMP` and `SPIRAL_RAMP`** (`4.4 m` pads) (Finding 6): passes as **`CONDITIONAL`** while erasing all 3 `G5` bend/crew-length conditions (and on Engineer's `south_ramp`, drops headcount by `-8.5%` with zero ramp drivers).
