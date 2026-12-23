# Independent Engine Review (`v4.21`, commit `37dfaea`)

- **Reviewer model:** Google Gemini (High reasoning)
- **Date:** 2026-12-23
- **Scope:** Engine `v4.20` (commit `95581ab`, 10 fixes from the `v4.19` review) and `v4.21` (commit `4121f9d`, 22 fixes from the second pharaoh round), plus an audit of the four new pharaoh plans (`mason-two-stone-ramps`, `engineer-one-steep-ramp`, `sequencer-road-of-missing-stone`, `dreamer-hide-cushions`).
- **Evaluation settings:** `giza-khufu`, `SimulatorConfig(supply_mode="coupled", run_micro_des=True, stochastic_runs=0)` unless `stochastic_runs=100` is noted.
- **Blind-test boundary:** The Rosell Roig Figshare dataset and sealed real cases were not accessed.

---

## 1. Status of the `v4.20` Fixes (`95581ab`)

Eight of the ten `v4.19` fixes are **verified correct and complete**:
- **#1 (`WATER_LOCK`):** `lane_width_m` now checked in `G2` (`51 cm` shafts are `PHYSICALLY_BLOCKED`), masonry and timber scale with shaft count, and water locks carry a condition.
- **#2 (`separate_granite_ramp`):** Walled (`119,211 m³`) and solid (`29,361 m³`) extensions match exact geometric deltas; checked narrow-solid-to-wide-walled (`10 m` solid -> `45 m` walled) and confirmed implied credit (`187,409 m³`) does not exceed the lower ramp (`199,536 m³`).
- **#3 (`INTERNAL_RAMP`), #5b (`HATNUB_RAMP` on unstepped ramp), #6 (`oxen_team` bends, deck drag, cliff hard-fail), #7 (idle oxen in `G6:345`), #8 (per-course `ballast_people`), #9 (`channel_refill` factors), #10 (per-sink spoil sums):** All verified.

Two `v4.20` fixes are **incomplete** (Findings 7 and 8 below):
- **#4 (`corner_turn_pad_m` vs. `3.0 m` sledge):** `g2_geometry.py:271` and `spot_checker.py` still compute swept-path / diagonal clearance using `typical_block_length_m` (`2.2 m`) instead of `sledge_length_m` (`3.0 m`).
- **#5a (`granite_delivery` for `NOVEL_EDGE`):** `g2_geometry.py:93-97` has a backwards slope inequality that skips the delivery check whenever a `NOVEL_EDGE` declares a gentler grade than its delivering ramp.

---

## 2. Findings in `v4.20` and `v4.21` (Most Serious First)

### 1. [v4.21 #11, Too Lenient — `-5.00 yr` (`-16.0%`) Verdict Flip] `sides_reached()` grants all four lever faces after any 1-course `WINDING_RAMPS` phase, even a `4.6 m`-long tunnel

- **Locations:** `src/pyramids/engine1/gate_common.py:688-706`, `src/pyramids/engine1/g2_geometry.py:206-214`
- **What is wrong:** `sides_reached()` returns all four faces whenever `below[-1].edge_type in (SPIRAL_RAMP, INTERNAL_RAMP, INTEGRATED_EDGE_RAMP)`, without checking whether that phase actually wraps all four sides (or even reaches one corner). In addition:
  - `g2_geometry.py:206` omits `INTERNAL_RAMP` from its `sides_reached` check, and `INTERNAL_RAMP` has zero `ground_fed_channel_rise_m` and zero `channel_refill_years`.
  - `lever_faces()` (`gate_common.py:706`) returns `max(1, len(set(phase.active_faces) & sides_reached(...)))`, so levers declared on `["north"]` after a `["south"]`-only ramp silently get `1` face with zero warning.
- **Reproduction:** Take `plans/agent-runs/2026-12-23-mason-two-stone-ramps/plan.yaml`, end `south_b_high` at course `171`, and insert a **1-course `INTERNAL_RAMP` at course `172`** (`active_faces: [south]`, `grade_tan_theta: 0.12`, `lanes_up: 1`, `lanes_down: 1`, `lane_width_m: 2.2`, `corner_turn_pad_m: 4.5` — total path length `4.6 m` on a `39 m` side!).
- **Change in result:** Mason flips from **`BUDGET_EXCEEDED` (`31.16 yr`)** to **`CONDITIONAL` (`26.16 yr`, `-5.00 yr = -16.0%`, `hc = 10,936`, zero hard violations)**.

---

### 2. [v4.21 #1, Too Lenient — `21%` of Mason's Ramp Mass Dropped; Mudbrick Face Ramps Bypass Lane Time & Flip Traditionalist Back to `CONDITIONAL`] Three accounting gaps in `ramp_stone_on_lanes_kg` and `in_series`

- **Locations:** `src/pyramids/engine1/g1_mass.py:69-70, 131-136`, `src/pyramids/engine1/g6_throughput.py:460-463, 524-541`
- **What is wrong:**
  1. **Ground ramps starting above Course 1 lose all stone below `course_start` (`g1_mass.py:134-136`):** `_add_growth(own_kg, site, phase, z_from=0.0, ...)` spreads a new ground ramp's mass from `z = 0` to `z_top` across courses `1..course_end`, then `L135` copies only `range(phase.course_start - 1, phase.course_end)`. On Mason's `south_b_low` (`C86–99`, `171,680 m³`), courses `1..85` are discarded: **`304.9 kt` (`77%` of `south_b_low`, `21.0%` of Mason's entire `1,453.3 kt` ramp mass)** never enters `ramp_stone_on_lanes_kg`. At `south_b_low`'s `411.9 blk/day` lane rate, that drops **`1.00 yr`** of lane time, and dividing `serial_ramp_build_days` by the shrunken `ramp_stone_kg` (`1,148.5 kt`) inflates `in_series` credit on the remaining courses by `+26%`.
  2. **Clinging mudbrick ramps (`tafla_mudbrick_cellular`) put `0 kg` on their lanes (`g1_mass.py:69-70, 132`):** Because `_rubble_fill_m3` returns `0.0` for clinging mudbrick ramps and `mas_v == 0.0`, `mas_v + rubble_v == 0.0` skips `ramp_stone_on_lanes_kg` completely (and ground mudbrick ramps omit `mb_wall_vol`).
     - **Reproduction:** On `plans/agent-runs/2026-12-23-traditionalist-staged/plan.yaml`, change `retaining_wall_type` on `ledge-seated-hairpin-ramps` and `ledge-seated-wrap-ramp` from `dressed_stone_retained` to `tafla_mudbrick_cellular` (identical `521,410 m³` total ramp volume).
     - **Change in result:** `ramp_stone_on_lanes_years` drops from `1.38` to `0.98 yr`, flipping Traditionalist from **`BUDGET_EXCEEDED` (`27.59 yr`)** back to **`CONDITIONAL` (`26.99 yr`, `-0.60 yr = -2.2%`)**.
  3. **Separate granite ramp build time leaks into block ramps' `in_series` credit (`g6_throughput.py:460, 536`):** `serial_ramp_build_days` includes `granite_ramp`, while `ramp_stone_kg` excludes it. On `eng_steep` modified to `grade_tan_theta = 0.28` with a `0.115` separate granite ramp beside it (`488,866 m³`), the granite ramp's build days (`611k` worker-days) inflate the block ramp's `in_series` lane credit by **`+110.3%` (`+0.53 yr` free lane credit, `-2.2%` of `23.72 yr`)**.

---

### 3. [v4.21 #3, Too Strict on Empty Returns & Too Lenient on Non-Kinematic Rigs] Down-lane limit charges a `25 m` loaded-sledge runaway gap on empty downhill teams, and skips non-kinematic rigs

- **Locations:** `src/pyramids/engine2/ramp_kinematics.py:227-231`, `src/pyramids/engine1/g6_throughput.py:239`
- **What is wrong:**
  1. **Too strict (`ramp_kinematics.py:229-230`):** `back_s = (trip.team_length_m + ec.ramp_safety_buffer_m.central) / ec.walk_back_speed_m_s.central` requires empty wooden sledges walking downhill to maintain the full stretched-out uphill rope train (`22.8 m` at `C50`) **plus** the full `25.0 m` loaded-block runaway safety buffer (`47.8 m` per empty team). On `eng_steep` (`5u/1d`), `back_s * 5 = 239 s` vs. uphill `162 s`, cutting lane throughput by `32%` and pushing `eng_steep` from `21.54 yr` (`4u/2d` on the same `25.8 m` road) to **`24.14 yr` (`+2.60 yr = +12.1%`, P90 `30.85 -> 34.95 yr`)**. With a `5 m` walking gap (`back_s * 5 = 139 s < 162 s`), `5u/1d` is not down-lane-limited at all.
  2. **Too lenient (`g6_throughput.py:239`):** Non-kinematic methods (`COUNTERWEIGHT`, `FLANK_TRACK`, `ROLLING_CRADLE`, `NOVEL_EDGE`, including Dreamer's `8u/1d`) bypass `_ramp_headway_parts_s`, so `lanes_down = 1` still serves any number of `lanes_up` with zero down-lane capacity limit.

---

### 4. [v4.21 #4, Too Lenient — `-16.3%` Headway & `-12.6%` Crew-Time Error] `footing_factor` on slippery wet clay makes haulers walk `+19.5%` faster

- **Location:** `src/pyramids/engine2/ramp_kinematics.py:189-193`
- **What is wrong:** When `footing_factor < 1.0` (`0.62` on smooth wet clay at `0.2275` slope), `n_crew` scales up by `1 / 0.62` (`86 -> 137` at `C50`). That divides `drag_n / n_crew` by `1.61`, so `v_ms = power_w / (drag_n / n_crew + m_body * g * sin(theta))` **increases by `+19.5%`** (`0.295 -> 0.353 m/s`) — making barefoot haulers on slippery mud walk faster uphill than crews on Hatnub stairs!
- **Reproduction:** Compare `eng_steep` (`4u/2d` so the up lanes bind) with `HATNUB_RAMP` vs. smooth `STRAIGHT_RAMP` at `grade = 0.2275`.
- **Change in result:** At `C50`, uphill headway is `166.7 s` instead of `199.3 s` (**`-16.3%` too fast**), and `haul_people_s` is **`-12.6%` undercharged** (`101.9k` vs. `116.6k` person-s/block). Total duration on smooth `0.2275` wet clay (`21.97 yr`) ends up only `+0.43 yr` (`+2.0%`) slower than stepped Hatnub (`21.54 yr`) despite a `38%` loss of traction.

---

### 5. [v4.21 #12, Too Strict — False Condition] Any single-helix `SPIRAL_RAMP` above a 1-face ground ramp falsely triggers a `"level road round the pyramid"` condition

- **Location:** `src/pyramids/engine1/g2_geometry.py:206-214` (conflicts with `g2_geometry.py:378`)
- **What is wrong:** `g2_geometry.py:378` requires every `SPIRAL_RAMP` to declare all four faces in `active_faces`, even when `parallel_tracks_per_face = 1` (one continuous helix starting at the top of the south ramp and climbing around the other faces). `L206-L214` then checks `set(phase.active_faces) - sides_reached(...)` and flags `east, north, west` as starting faces that need an uncharged level perimeter road.
- **Reproduction:** Replace `eng_steep`'s `edge_channel` (`C138–200`) with a single-helix `SPIRAL_RAMP` (`parallel_tracks_per_face = 1`, `active_faces = [north, east, south, west]`, `grade = 0.155`, `lanes_up = 1`, `lanes_down = 1`, `lane_width_m = 2.2`, `corner_turn_pad_m = 4.5`, `face_interface_cohesion_pa = 31000`, `face_interface_mechanism = "stepped_core_ledge"`).
- **Change in result:** Adds a spurious `G2` condition (`ramps start on sides where no blocks arrive (east, north, west)`) on a `24.19 yr` `CONDITIONAL` plan. (Only multi-start ramps — `ZIGZAG_RAMP`, or `INTEGRATED_EDGE_RAMP` with channels starting on unreached faces — need extra starting access.)

---

### 6. [v4.21 #2, Too Lenient — `-0.39 yr` Refill Undercount] Strip-by-strip channel refill keeps the full pre-fill `corner_turn_pad_m` as the channel narrows

- **Location:** `src/pyramids/engine1/g6_throughput.py:628`
- **What is wrong:** The strip-by-strip geometry (`7/16`, `5/16`, `3/16`, `1/16`) and shrinking open lane counts (`up = max(1, lanes - 2)`, `down = 1 if lanes >= 3 else 0`) are sound, but `still_open = phase.model_copy(update={"lanes_up": up, "lanes_down": down})` leaves `corner_turn_pad_m` unchanged. On Sequencer (`14.0 m` pad, `4` lanes), once Strip 4 is filled only `10.5 m` remains open (`2` turning places, not `3`), and once Strip 3 is filled only `7.0 m` remains (`1` place, not `3`). Because `pad_places` stays `3 > up`, `ramp_kinematics.py:235` skips `empty_turn_share` (`+60%` turn time) on both Strip 4 and Strip 3.
- **Reproduction:** Audit `plans/agent-runs/2026-12-23-sequencer-road-of-missing-stone/plan.yaml` with `corner_turn_pad_m` capped to `max(1, lanes - 1) * lane_width_m` per strip.
- **Change in result:** Sequencer's `channel_refill_years` increases from **`4.47 yr` to `4.87 yr` (`+0.39 yr`, `+1.8%` base; pushes `P90` from `25.99` to `~26.46 yr`)**.

---

### 7. [v4.20 #4 Incomplete, Too Lenient — Verdict Flip] A `3.25 m` corner pad (`< 3.27 m` diagonal of a `3.0 × 1.3 m` sledge) passes `G2` and `Micro-DES` with `0` deadlocks

- **Locations:** `src/pyramids/engine1/g2_geometry.py:271`, `src/pyramids/micro_des/spot_checker.py:72, 288`
- **What is wrong:** `g2_geometry.py:271` uses `hard_if = corner_turn_pad_m < max(sledge_l, min_corner_turn_pad_m(blk_l, blk_w, 0.0))` — computing the diagonal with `blk_l` (`2.2 m`) instead of `sledge_l` (`3.0 m`). `spot_checker.py` likewise passes `typical_block_length_m` (`2.2 m`) instead of `max(typical_block_length_m, sledge_length_m)` (`3.0 m`). A rigid `3.0 × 1.3 m` sledge has diagonal `3.27 m` and cannot rotate 90° inside a `3.25 m` square even at zero clearance.
- **Reproduction:** Set `edge_channel.corner_turn_pad_m = 3.25` in `plans/agent-runs/2026-12-23-engineer-one-steep-ramp/plan.yaml`.
- **Change in result:** Verdict is **`CONDITIONAL` (`possible = True`, `deadlocks = 0`, `min_corner_clearance_m = +0.003 m`)** instead of `PHYSICALLY_BLOCKED`.

---

### 8. [v4.20 #5a Incomplete, Too Lenient — Condition Erasure] `granite_delivery()` has a backwards slope inequality for `NOVEL_EDGE`, skipping delivery checks on steeper ramps

- **Location:** `src/pyramids/engine1/g2_geometry.py:93-97`
- **What is wrong:** `if mp.final_lift_mechanism == EdgeType.NOVEL_EDGE and 0.0 < mp.grade_tan_theta <= steepest.grade_tan_theta: return None`. When a `NOVEL_EDGE` declares a **gentler** grade than the delivering ramp (e.g., `0.15` after a `0.28` ramp delivering to `handover_elevation_m = 64.5`), `granite_delivery()` returns `None` even though `G1` charges no separate ramp for `NOVEL_EDGE` and `G4`/`G5` never check the `0.28` delivery trip.
- **Reproduction:** On `eng_steep`, set `steep_south_ramp.grade_tan_theta = 0.28`, `megalith_plan.final_lift_mechanism = NOVEL_EDGE` (`capstan_winch`, `grade_tan_theta = 0.15`, `handover_elevation_m = 64.5`, `delivery_mechanism = STRAIGHT_RAMP`, `corridor_width_m = 25.8`, `rope_count = 10`, `rope_diameter_m = 0.08`).
- **Change in result:** `granite_delivery()` returns `None`, erasing all **5** delivery `G5` hauler conditions (`752` haulers `> 430` room) that `COUNTERWEIGHT` triggers on the exact same `0.28` ramp and `10` ropes.

---

### 9. [v4.21 #13 & #16, Too Lenient — Condition Erasure] A 2-course narrow cap hides a wide ramp's ground footprint from `side_by_side` overlap checks

- **Location:** `src/pyramids/engine1/g2_geometry.py:222-224`
- **What is wrong:** `if ramp_top_phase(plan, phase) == phase:` records only the **topmost** phase of a narrowing ground ramp in `side_by_side`. Its `base_w` is computed from the narrow top road width rather than the wide lower phase that actually sits at ground level.
- **Reproduction:** Place two `40 m`-wide ramps on the south face (`ramp_a` `C1–75` at `0.24`, `ramp_b_wide` `C76–137` at `0.2275`) — `G2` flags `Ramps 'ramp_a' and 'ramp_b_wide' on the south side overlap by 64 m at the ground`. Now split `C136–137` of `ramp_b` into a `5 m`-wide `ramp_b_narrow` (`same_ramp_below` links them).
- **Change in result:** The **`64 m` ground overlap condition disappears completely**.

---

### 10. [v4.21 #14 & Quarry, Too Lenient — `240k m³` Quarry Overlap Missed] `check_quarry_stone()` takes `max` instead of `sum` for side-by-side south ramps

- **Location:** `src/pyramids/engine2/quarry.py:348-364`
- **What is wrong:** `v4.21` #14 explicitly allows a separate granite ramp to stand **beside** a steeper south block ramp (`stands_beside_granite_ramp = True`). Yet `quarry.py:359` keeps only the single ramp with the largest `blocked` volume rather than summing non-overlapping ramps that stand on the quarry simultaneously.
- **Reproduction:** On `eng_steep`, set `steep_south_ramp` to `C1–120, grade = 0.18` (blocks `239,562 m³`) and `megalith_plan` to `grade = 0.12, corridor_width_m = 20.0` (separate ramp beside it, blocks `276,654 m³`).
- **Change in result:** Engine bills only `276,654 m³` instead of `516,216 m³`, missing **`239,562 m³`** (`8.7%` of Khufu's central quarry volume).

---

### 11. [v4.21 #7, Incomplete for Stepwise Machines] `cycle_time_s` floor for `NOVEL_EDGE` granite assumes `cycle_time_s` is a full-height lift, leaving Dreamer's granite untouched

- **Location:** `src/pyramids/engine1/g6_throughput.py:570-571`
- **What is wrong:** `days_per_beam = max(days_per_beam, meg_na_params.cycle_time_s / net_daily_s)` compares `3600 s / 26010 s = 0.14 days` against `~2.5 days`, so `v4.21` #7 has **zero effect** on Dreamer (`granite_campaign_years` stays `0.43 yr`), even though `3600 s` is the cycle for one `1.4 m` step (35–46 steps = `~0.9–1.3 yr` for 68 monoliths, as Dreamer's own hand calculation notes: `+0.5 yr`).

---

## 3. Do the Three Plans That Fit 27 Years Pass for the Right Reasons?

| Plan | Base (`v4.21`) | P50 / P90 (100 shocks) | Peak HC | Conditions | Verdict Assessment |
|---|---:|---:|---:|---:|---|
| `engineer-one-steep-ramp` | **24.14 yr** | **29.77 / 34.95 yr** | 15,712 | 5 | **Genuine mechanics** (actually over-penalized by Finding 3); misses 27 yr under shocks |
| `sequencer-road-of-missing-stone` | **21.15 yr** | **23.59 / 25.99 yr** | 15,680 | 14 | **Real margin**, but aided by `0.39 yr` refill pad bug (Finding 6), 4-face levers after 1-exit road, and north-face haul omitted |
| `dreamer-hide-cushions` | **17.35 yr** | **19.48 / 22.08 yr** | 21,334 | 15 | **Passes via weak `NOVEL_EDGE` constraints**, not verified cushion physics |

1. **`engineer-one-steep-ramp` (`24.14 yr`, `CONDITIONAL`):**
   - **Passes for the right engineering reasons — and is arguably penalized too hard by Finding 3.** Switching its `25.8 m` road from `5u/1d` to `4u/2d` cuts base time to `21.54 yr` (`P50 = 26.36 yr`).
   - Its real physical bets are openly flagged by the 5 conditions: `5` quarry benches, `14%` above central quarry volume (fits only near the high uncertainty end), a `101 m`-tall dry-laid solid stone ramp (`1:10` sides checked only as a rigid block), and an unchecked `8.1 m` open-channel back wall. One mild leniency: `quarry_haul_distance_m` (`250 m`) models only north-south distance and ignores lateral haul across the `900 m`-wide quarry face (undercounting quarry haulers by roughly `300–500` workers, `< 3%` of headcount).

2. **`sequencer-road-of-missing-stone` (`21.15 yr`, `P90 = 25.99 yr`, `CONDITIONAL`):**
   - **Mostly genuine, with three engine leniencies and major unverified structural/operational assumptions (14 conditions):**
     - **Engine leniencies:** (a) Finding 6 undercounts refill by `0.39 yr` (`4.47 -> 4.87 yr`, pushing `P90` to `~26.5 yr`); (b) `sides_reached()` grants all 4 lever faces at `C176` even though `narrow_road` ends at one exit point on `C175` (a softer rule than the 1-face limit that fails Mason); (c) `quarry_haul_distance_m` uses `450 m` for both roads even though Road 2 starts on the north face (`+350 m` extra haul).
     - **Design assumptions (all surfaced in conditions):** 3 sledges turning side-by-side on a `14.0 m` pad, unchecked `17.8 m` dry-stone channel back walls, `919` haulers needed around 90° bends for `60 t` beams (`688` room), and zero archaeological evidence of backfilled channels.

3. **`dreamer-hide-cushions` (`17.35 yr`, `P90 = 22.08 yr`, `CONDITIONAL`):**
   - **Passes because `NOVEL_EDGE` (`drive_mode = gantry_crane`, `ballast_mode = none`, `rope_redirection = none`) bypasses multiple mechanical gates**, not because pneumatic ox-hide lifting is physically validated:
     - `v4.21` #7 leaves `granite_campaign_years` at `0.43 yr` (`~0.5–0.8 yr` too fast, Finding 11); `lanes_up = 8, lanes_down = 1` bypasses the `v4.21` `lanes_down` limit (Finding 3); `rope_redirection = "none"` bypasses `G4` crest anchor pullout on 32 parallel `51.8°` face tracks; `timber_m3_per_line = 250 m³` is self-declared; `145,000` ox-hide cushions (`1,800` strokes each, `116 kPa` under `72 t` beams) and `7,000 m³` of step-notch backfill are uncharged.
     - To the agent's credit, it voluntarily lowered `mechanical_efficiency = 0.085` to bill realistic step crews (`21,334` people), and the engine correctly attaches 15 conditions flagging unsimulated motion, unsupported steps (`36–43%`), and granite operator overcrowding (`3,907 > 640`).
