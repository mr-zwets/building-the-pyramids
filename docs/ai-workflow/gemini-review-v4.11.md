# Verification Review of Simulator `v4.11` (Commit `a1716e6`)

**Reviewer model:** Google Gemini (High reasoning). No Claude models or subagents were used. No engine files were modified.

---

## 1. Check of Post-Result Decisions (`gemini-review-v4.10-response.md`, Last Section)

### Decision 1: Keeping the tip-width hard fail on five baselines (`04b`, `05b`, `09`, `11`, `12`)
- **Verdict:** **Right.**
- **Reasoning:** Not softening a rule after seeing who fails is the right discipline. For `04b` (4.4 m internal tunnel in a `0.64 m` wide tip at Course 210), hard failure is geometrically unavoidable. For `05b`, `09`, `11`, and `12` (tracks/machines 4.4–13.5 m wide run to Course 210), the baselines simply omit a summit phase, and `scripts/tip_finish_check.py` cleanly separates the tip defect from the underlying method.

### Decision 2: Finishing cross-site templates B, C, and D with levers (`with_lever_top`)
- **Verdict:** **Right in principle, buggy in implementation (`Wrong` parameter in `sensitivity.py:240`).**
- **What is wrong:** `with_lever_top()` (`src/pyramids/analysis/sensitivity.py:239-240`) builds `lever_top` with `lanes_up=1, lanes_down=0`. Unlike `micro_des/spot_checker.py:148` (which exempts `LEVER_TIER` and `WATER_LOCK` from the `lanes_down == 0` penalty), `src/pyramids/engine1/g6_throughput.py:195` applies `bidir_factor = 0.42 if phase.lanes_down == 0 else 1.0` to **all** edge types, including `LEVER_TIER`. That cuts `lever_top` throughput by 58% (`2.38x` slower) for empty-sledge return traffic that levers do not have.
- **Calculation (impact across cross-site templates and `tip_finish_check.py`):** Changing only `lanes_down=0 -> 1` on `lever_top`:
  - `giza-khafre` `B_houdin_2shift`: `28.46 yr` -> `27.33 yr` (`-1.13 yr`; still slightly over `27.0 yr` due to the `+0.35 yr` phase transition and 45 min/step levering from 84% height, not `lanes_down=0` alone).
  - `giza-khufu` `C_rosell_roig_ier`: `19.36 yr` -> `17.67 yr` (`-1.69 yr`).
  - `dashur-bent` `B_houdin_2shift` / `C_rosell_roig_ier` / `D_iron_capstan`: `-1.02` / `-1.44` / `-1.36 yr`.
  - `saqqara-djoser` `B_houdin_2shift` / `C_rosell_roig_ier` / `D_iron_capstan`: `-1.58` / `-2.25` / `-2.12 yr`.
  - Every `"levers above ..."` duration printed by `scripts/tip_finish_check.py` is similarly inflated by `2.38x` on its lever top.
- **Fix needed:** Either exempt `LEVER_TIER` (and `WATER_LOCK`) from `bidir_factor` in `g6_throughput.py:195` (matching `spot_checker.py:148`), or set `lanes_down=1` in `with_lever_top()` (preferably the first, so any plan with `lanes_down=0` on levers is consistent).

### Bonus check: `scripts/swing_two_joints.py` (Step 2 Question 7)
- **Verdict:** **Right.** Midpoint ODE integration confirms `190 N` with 2 joint sets stalls at `42.1°` and `120 N` stalls at `20.0°` (matching independent verification in v4.10).

---

## 2. Finding-by-Finding Audit of Commit `a1716e6`

| # | Finding | Fix Verdict | Short Summary |
|---:|---|---|---|
| 1 | Summit courses skipped above Course 184 | **Right** (but see Decision 2 `with_lever_top` bug) | `g2_geometry.py:183` and `g5_traction.py:223` now check `c_end`; `upper_check_height_frac` removed. |
| 2 | Conditions vs. hard fails | **Not changed** (still disagree on levers; concede the other 4) | See Section 3 below. |
| 3 | Separate granite ramp omitted & auto-recycled | **Incomplete** | Main case fixed (`288,312 m³` blocked, `0` reuse, G3 solid-ramp condition); 3 edge cases missed. |
| 4 | Quarry side widths, over-quarry height, G2 `none_unretained` | **Right** | Exact match to independent calculations (`680,189 m³`, `1,306,056 m³`); minor `5.4%` G1/G2 cot mismatch. |
| 5 | Rope redirection friction omitted from G5 & G6 | **Incomplete** | Fixed for `human_gang` non-novel; missed for `oxen_team`, `elephant_team`, and `direct_haul` `NOVEL_EDGE`. |
| 6 | Straight-ramp abutment peak height `h_peak = H(1 - r)` | **Incomplete** | Volume/wall/batter math exact; missed `g3_geotech.py:83,86` `toe_mpa`, plus a Hatnub bollard side effect on `traditionalist`. |
| 7 | Clinging ramp wall clamped at `>= 12 m` | **Right** | `h_wall = min(z_top, w * face_tan)` and `min(cross_sec, wall_sec)` eliminate phantom stone. |
| 8 | Levers: short-crew pace, feeder-ramp reuse, dummy ropes | **Incomplete** | Pace scaling & `feeds_phase_above` right; G4 `rope_diameter_cap_m` (`189`), concordance (`141`), and G6 `bidir_factor` (`195`) still fire on `LEVER_TIER`. |
| 9 | Heave-and-chock static breakaway & wet-tafla foot slip | **Right** | Exact match (`454 -> 523`; `684` at `grade = 0.16` with `foot_mult = 0.86`). |
| 10 | G1 vs. G2/G3 `stone_ramp_section` disagreement | **Right** | All four callers share `bounds/ground_ramp.py:abutting_stone_section`. |
| Known | `files_in_lane == 0`; `_cannot_stand` straight-ramp length | **Right** | Bulk `files_in_lane` and `_crew_room_m` fixed; minor `n_files` (`g5_traction.py:640`) lacks `max(1, ...)`. |

### Detailed Calculations per Finding

#### Finding 1 — **Right** (core fix)
- `g2_geometry.py:183` sets `check_c = c_end` and `g5_traction.py:223` sets `chk_c = c_end`.
- **Calculation:** Extending `mode-a-engineer`'s `4.0 m` `edge_summit` to Course 210 (`side = 0.64 m`) now triggers `G2 HARD_FAIL` (`4.0 m > 0.64 m` and pitch `0.29 m < 5.09 m`). See Section 1 Decision 2 for the `with_lever_top` `lanes_down=0` bug added alongside this fix.

#### Finding 3 — **Incomplete**
- **What is right (verified on `2026-12-23-levers-granite-ramp`):**
  - `g1_mass.py:247`: `recycled_temp_fill_m3 = 0.0` (no unrequested reuse), `ramp_masonry_volume_m3 = 344,072.5 m³`.
  - `g3_geotech.py:210-227`: emits the `Granite ramp` rigid-block condition.
  - `quarry.py:113-118`: reports `foot = 510 m`, `overlap = 242 m`, `blocked = 288,312 m³`, `need_total = 2,791,976 m³`, `quarry_stone_margin_central = -0.115` (matches independent calculation `288,312 m³` exactly).
- **What is incomplete (3 verified gaps):**
  1. `quarry.py:82` (`separate_granite_ramp_top_m`) filters `mp.final_lift_mechanism not in GROUND_RAMPS`. A projecting inclined `NOVEL_EDGE` megalith ramp (`grade = 0.115`, built by `g1_mass.py:167-169` as `256,371 m³` of dressed stone!) still reports `quarry_rock_under_ramp_m3 = 0.0` and skips G2's outer-width check.
  2. `g1_mass.py:237` still adds `rv_hi.run_length_m * mp.corridor_width_m` unconditionally to wetted `ramp_surface_area_m2` even if `mp.lubricant == "dry_sand"` or `"rolling_wood"` (verified: `daily_total_water_m3` is `305.9 m³/d` for both `dry_sand` and `wetted_tafla_sleepers`).
  3. `quarry.py:86` computes `have` over all `GROUND_RAMPS` without checking `"south" in p.active_faces`. If a plan puts its bulk ramp on the East face (`active_faces: ["east"]`), `separate_granite_ramp_top_m` returns `0.0` and `quarry.py` reports `blocked = 0.0`, while `g2_geometry.py:374` still checks megalith run against `south_cap = 750 m` instead of `east_cap = 350 m`.

#### Finding 4 — **Right** (minor internal cotangent mismatch)
- **Calculation 1 (`none_unretained` on `mode-a-engineer`, `z_top = 65.09 m, grade = 0.115`):**
  - `foot = 65.09 / 0.115 - 65.09 / 1.273 = 514.8 m`, `inside = 246.8 m`, 6-point midpoint heights over `[268, 514.8] m` with `side = h / tan(0.8 * 35°)` give independent `blocked = 680,189 m³`. Code reports `680,189 m³` (exact) and G2 flags base width `249.3 m > 206.3 m`.
- **Calculation 2 (over-quarry `none_unretained`, `grade = 0.088`, `foot = 688.5 m > 668 m`):**
  - Independent 6-point midpoint integration over `[268, 668] m` (`h` from `37.0 m` to `1.8 m`) gives `blocked = 1,306,056 m³`. Code reports `1,306,056 m³` (exact).
- **Minor mismatch:** `gate_common.py:163` (`none_unretained` G1 volume) uses `1.25 / tan(35°) = 1.7852`, whereas `ground_ramp.py:116` (G2/quarry width) uses `1 / tan(0.80 * 35°) = 1.8807` (`+5.4%`).

#### Finding 5 — **Incomplete**
- **What is right:** `human_gang` on non-novel phases now multiplies G5 crew counts (`g5_traction.py:247, 261, 304, 337, 634`), G6 `slope_work_j` (`g6_throughput.py:141`), and `ramp_kinematics.py:141` `drag_n` by `redirection_force_factor`. Verified on `flank_track` fixed bollard (`3.00x`) vs. rotating sheave (`1.22x`): G5 margin shifts `-0.6152 -> -0.8436` and energy shifts `9.22 -> 11.57 TJ`.
- **What is incomplete (2 verified gaps):**
  1. **`oxen_team` and `elephant_team` skipped in G5** (`g5_traction.py:161, 184, 567, 588`): `redirection_force_factor` was only added inside the `human_gang` blocks. **Calculation:** `mode-a-engineer` with 1 lane of `oxen_team`, `oxen = 25`, `rope_redirection = "fixed_wood_bollard"` (`exp(0.35 * pi/2) = 1.733x`): Course 2 block (`5,000 kg`, `grade = 0.115`, `mu = 0.22`) needs `16.3 kN -> 22` oxen straight, or `ceil(16.3 * 1.733 / 0.75) = 38` oxen over the bollard (`> 25` allocated). G5 returns **zero violations**, while G6 energy jumps `11.07 -> 13.53 TJ` (G5 and G6 now contradict each other).
  2. **`NOVEL_EDGE` with `drive_mode == "direct_haul"` skipped** (`ramp_kinematics.py:92`): `redirection_force_factor` unconditionally returns `1.0` for all `EdgeType.NOVEL_EDGE`, even when `drive_mode == "direct_haul"` (which uses the generic G5 human-gang check and is charged `3.00x` on its rope in `g4_rigging.py:129-134`). **Calculation:** `NOVEL_EDGE` (`direct_haul`) with `fixed_wood_bollard` vs. `none` gives identical G5 margin (`0.4333`) and identical G6 energy (`14.04 TJ`).

#### Finding 6 — **Incomplete** (core geometry right; one missed line and one notable side effect)
- **What is right:** `closed_form.py:178`, `ground_ramp.py:29-84`, `gate_common.py:150-185`, `g2_geometry.py:198`, and `g3_geotech.py:94, 113, 204` now match exact 3D numerical integration (`peak = H(1 - r)`, `int(h^2) = H^3(1 - r)^2 / (3s)`). Verified on `mode-a-engineer` rubble at `25 kPa`: `need + blocked = 3,254,034 m³ < 3,310,000 m³` (clears G7, matching our v4.10 independent calculation `3,254,035 m³`).
- **Missed line (`g3_geotech.py:83, 86`):** `none_unretained` and `RUBBLE_RAMP` still compute `toe_mpa = (rho_fill * g * h_ramp) / 1e6` using full `h_ramp = z_top` instead of `ramp_peak_height_m`. **Calculation:** On `traditionalist` rubble (`z_top = 65.09 m, s = 0.22, peak = 53.84 m`) over weak bedrock (`limestone_bearing_mpa = 7.5 MPa -> allow = 1.125 MPa`), true peak pressure is `1850 * 9.793 * 53.84 / 1e6 = 0.975 MPa` (`FoS = 1.15`, condition only), whereas code computes `1.179 MPa` (`FoS = 0.95`, spurious G3 `HARD_FAIL`).
- **Downstream side effect on `traditionalist` (`g3_geotech.py:157-166`):** Reducing `peak` from `65.09 m` to `53.84 m` flipped `traditionalist`'s `39.2 m` wide Hatnub south ramp from `solid = True` (`354k m³` stone) to `solid = False` (`187,837 m³` masonry in two `28.3 m` side walls + `312,179 m³` loose rubble fill, which draws `173,259 m³` free from quarry waste — driving most of the `2.90M -> 2.63M m³` quarry drop!). That math follows `stone_ramp_section`, **but** the `39.2 m` Hatnub roadway where bollards are anchored now sits on `312k m³` of loose fill, and `g3_geotech.py:159` (`retaining_wall_type != "dressed_stone_retained"`) does not flag bollard pullout when a `dressed_stone_retained` Hatnub ramp switches to `solid = False` (fill-cored).

#### Finding 7 — **Right**
- `gate_common.py:199-207, 260-262` and `g3_geotech.py:92` set `h_wall = min(z_top_m, ramp_width_m * face_tan)` and `wall_sec = min(cross_sec, 0.625 * B * h_wall)`.
- **Calculation (`traditionalist`, `w = 4.4 m, face_tan = 1.273`):** `h_wall = 5.60 m`, triangular wedge `cross_sec = 0.5 * 4.4^2 * 1.273 = 12.32 m²`, gravity-wall base `3.46 m -> 0.625 * 3.46 * 5.60 = 12.11 m² <= 12.32 m²`. Clinging-ramp stone drops from `80,001 m³` to `19,055 m³` (eliminating `60.9k m³` of phantom masonry).

#### Finding 8 — **Incomplete**
- **What is right:**
  - `lever_stations()` returns `pace = min(1.0, crew_pool / people_per_lane)` and both `g6_throughput.py:238-240` and `spot_checker.py:101, 145` scale `headway_s / pace` with `lever_relay_staff = min(avail_stack_tmp, lanes * people_per_lane)`. **Calculation:** At Course 100 (`people_per_lane = 1,400`, `crew_pool = 700`), `pace = 0.5`, doubling headway (`50` crews of `14` stepping `100` tiers deliver `0.5` block/cycle — exact by Little's Law).
  - `quarry.py:62-69` (`feeds_phase_above`) blocks reusing a ramp when `LEVER_TIER` starts at `ramp.course_end + 1` (verified).
  - `g4_rigging.py:137-152` and `g6_throughput.py:138` skip haul-rope FoS, N-1, and rope wear on `LEVER_TIER` / `WATER_LOCK` (`levers-granite-ramp` rope wear drops from `1,116.1 t` to `1.3 t`, granite ramp only).
- **What is incomplete (2 verified gaps):**
  1. `g4_rigging.py:189` (`rope_diameter_m > rope_diameter_cap_m`) and `simulator.py:141` (concordance unattested rope label) are **not** guarded by `hauls_by_rope`. **Calculation:** Setting unused dummy `rope_diameter_m = 0.12` on `levers-granite-ramp`'s `all_course_levers` still adds a G4 rope-diameter condition (`120 mm > 110 mm`) and an unattested-rope concordance entry.
  2. `g6_throughput.py:195` (`bidir_factor = 0.42 if phase.lanes_down == 0 else 1.0`) is not guarded against `LEVER_TIER` (see Section 1 Decision 2).

#### Finding 9 — **Right**
- `g4_rigging.py:415` passes `breakaway_pull_n` to G5; `g5_traction.py:625-637` uses `breakaway_pull_n` for `burst_heave_and_chock` and removes the wet-tafla foot-slip exemption on `STRAIGHT_RAMP > 12%`.
- **Calculation:**
  - `levers-granite-ramp` (`60 t`, `grade = 0.115`, `mu_s = 0.225`, `f_peak = 380 N`): `ceil(198.6 kN / 380) = 523` haulers (exact match; was `454`).
  - `mode-a-engineer` with `megalith_plan.grade_tan_theta = 0.16`, `burst_heave_and_chock = True`: `foot_mult = 1 - 3.5 * (0.16 - 0.12) = 0.86`, `F_break = 60000 * 9.793 * (sin(atan 0.16) + 0.225 * cos(atan 0.16)) = 223.4 kN`, `ceil(223,413 / (380 * 0.86)) = 684` haulers. Code reports `684` (exact).

#### Finding 10 — **Right**
- `bounds/ground_ramp.py:abutting_stone_section` is now the single source of truth called by `gate_common.py:171`, `g1_mass.py:210, 224`, `g2_geometry.py:196`, `g3_geotech.py:103, 211`, and `quarry.py:151`.
- **Calculation:** On our v4.10 failing input (`grade = 0.22`, `road_w = 20 m`, Course 41 `z = 35.83 m`), G1, G2, and G3 now all agree (`solid = False`, `masonry = 31,899 m³`, `total = 83,680 m³`, `G3 conds = []`).

#### Already-Known Fixes (`files_in_lane` and `_crew_room_m`) — **Right** (one minor omission)
- `g5_traction.py:304` (`max(1, int(phase.lane_width_m / hauler_file_pitch_m))`) fixes the `ZeroDivisionError` at `lane_width_m = 0.5`. Minor omission: megalith `n_files` at `g5_traction.py:640` lacks `max(1, ...)` (can evaluate to `0` if `corridor_width_m = 1.05` and `hauler_file_pitch_m` is sampled at `high = 1.0625`, though `max(10, ...)` prevents a crash).
- `g5_traction.py:35-38` (`_crew_room_m`) uses `top_m / grade` for straight/Hatnub ramps (`565 m` vs `128 m` side length on a 65 m ramp at 11.5% grade; horizontal run vs. slope length differs by only `0.7–2.4%`).

---

## 3. Do I Still Disagree on Finding 2?

**Yes on one of the five items (levers on narrow steps); no (I concede) on the other four.**

### Where I still disagree: bare `LEVER_TIER` on narrow steps (`g2_geometry.py:289-316`)
- **Independent check of Claude's numbers:** Confirmed exact. On Khufu (`210` courses, `tan_pyr = 1.273`):
  - Cube blocks `(m/rho)^(1/3)`: **`15 / 210`** courses have `step_w < 0.5 * d_cube`.
  - Square-footprint blocks at course height `sqrt(m / (rho * h))`: **`140 / 210`** courses have `step_w < 0.5 * d`.
  - Site file `typical_block_width_m = 1.30 m`: **`175 / 210`** courses have `step_w < 0.5 * 1.30 m`.
  - **Confirmed data bug in `courses.csv`:** On **`210 / 210`** courses, `typical_block_length_m * typical_block_width_m * height_m * rho` disagrees with `typical_block_mass_kg` by `>25%` (e.g., Course 1: `9,801 kg` vs `6,340 kg`; Course 106: `3,882 kg` vs `1,719 kg`; Course 210: `5,376 kg` vs `1,515 kg`).
- **Why I still disagree with keeping this a condition:** Claude's `v4.5` principle — *"a plan fails only if it is impossible whatever is added to it"* — is **not** applied uniformly in the engine:
  1. Running a 4 m wide machine to the `0.64 m` tip is a **hard fail** (`g2_geometry.py:194`), not a condition saying "possible if cantilevered staging holds it outside the tip."
  2. A wrap-around ramp with zero declared `face_interface_cohesion_pa` is a **hard fail** (`g3_geotech.py:144`, `FoS = 0.47 < 1.0`), not a condition saying "possible if stepped seating is added."
  3. A monolith corridor narrower than the stone is a **hard fail** (`g2_geometry.py:361`), not a condition saying "possible if widened."
  4. Yet a lever plan that puts a block onto a `0.43 m` step — where even the cube model fails tipping on 15 courses and square-footprint blocks fail on 140 courses, with **zero** declared timber, anchoring, or erection labor for a 146 m scaffold — passes as `CONDITIONAL`.
- **Recommendation for the project owner:** Fix the `courses.csv` block-dimension vs. block-mass mismatch first. Then decide the rule symmetrically: either hard-fail bare unshored `LEVER_TIER` where `step_w < 0.5 * block_depth` unless the plan explicitly declares and pays for staging/cribbing (matching how spiral ramps must explicitly declare seating), or document explicitly that `CONDITIONAL` includes plans missing major structural subsystems.

### Where I now agree with keeping them as conditions (4 of 5 items)
1. **Crews on the 51.8° face (`g5_traction.py:244-252`):** Conceded. An unfinished pyramid face is a masonry staircase (`0.43–1.17 m` treads), not a smooth 51.8° plane, so standing is physically possible even though continuous hauling up hip-high steps is unverified.
2. **Loose `rolling_wood` rollers on a steep face (`g5_traction.py:126-135`):** Conceded on pure statics. While continuous rope tension holds the block (`T >= W sin 51.8°`), the normal clamping force `N = W cos 51.8° = 0.62 W` provides friction `mu * N >> m_roller * g * sin 51.8°`, so a clamped roller does not spontaneously shoot out by itself (though feeding loose rollers under the front edge on a 51.8° face remains unmodeled).
3. **Crushed wood rollers (`g4_rigging.py:185-192, 604-611`):** Conceded. Perpendicular-to-grain overstress above `11.5 MPa` causes plastic flattening (widening the contact patch and raising rolling friction) rather than instant brittle collapse; keeping it as a condition under open trial T05 is reasonable.
4. **Gravity-fed water above 60 m (`g4_rigging.py:360-367`):** Conceded. `60 m` (`121 m` ASL) has no cited topographic source (Abu Roash ~8 km north reaches ~150 m ASL, `z ≈ 90 m`), so keeping it a condition until a sourced catchment ceiling is added matches `v4.5`.
