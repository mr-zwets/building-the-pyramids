# Independent Review of `v4.17` (`a17c9be` / `8c7a8bc`)

Reviewer model: Google Gemini (High reasoning).

Checked engine commit `a17c9be` and report commit `8c7a8bc` against [gemini-review-v4.16-response.md](gemini-review-v4.16-response.md) and [v4.17-decisions.md](v4.17-decisions.md). Only errors that change a verdict, a condition, or a plan's time or headcount by more than 2% are reported, ordered most serious first.

---

## 1. Verified Material Errors

### Error 1 (Too lenient — Passing absurd plan) — Ground-ramp granite can claim a flat `9%` grade on a `22%` south ramp with zero extra ramp charged

- **Location:** `src/pyramids/engine1/g2_geometry.py:91-95` (`_granite_way_up`), `src/pyramids/engine2/quarry.py:79-95` (`separate_granite_ramp_top_m`).
- **What is wrong:** When `mp.final_lift_mechanism` is in `ABUTTING_RAMPS` (`STRAIGHT_RAMP` or `HATNUB_RAMP`):
  1. `separate_granite_ramp_top_m()` checks only whether `south_block_ramps(plan)` reach `max(elevation_z_m) - 1.0`, ignoring `grade_tan_theta`. As long as the bulk south ramp reaches Course 80 (`65.7 m`), it returns `0.0` and builds no separate granite ramp regardless of how shallow `mp.grade_tan_theta` is.
  2. `_granite_way_up()` checks only `mp.grade_tan_theta <= 0.0`, never verifying that `mp.grade_tan_theta` is at least as steep as the south ramp it rides on.
- **Passing absurd plan (verified under `supply_mode="coupled"`, `run_micro_des=True`):**
  - Take `2026-12-23-engineer-staged`, steepen `south_ramp` to `HATNUB_RAMP` at `grade_tan_theta = 0.22`, and set `megalith_plan` to `final_lift_mechanism = "hatnub_ramp"`, `grade_tan_theta = 0.09` (`64.5 / 0.09 = 717 m < 750 m` plateau limit), `burst_heave_and_chock = False`, `rope_count = 8`, `rope_diameter_m = 0.06`, `rope_redirection = "none"`.
  - Result: **`CONDITIONAL` (`possible = True`, `violations = {}`)**. Compared to Engineer as drawn (`25.45 yr`, `13,703` people, `882,125 m³` fill, `247 m` quarry overhang), it cuts ramp fill by **54%** (`402,408 m³`), eliminates the `247 m` quarry overhang (`0.0 m`), cuts total time by **1.94 yr (`-7.6%`, `23.51 yr`)**, and cuts headcount by **725 (`-5.3%`, `12,978`)** — while pretending 60 t granite beams climb a `22%` ramp at `9%` grade with no gentler ramp built.
  - The same exploit works directly on `2026-12-23-traditionalist-staged` (`22%` south ramp, `mp.grade_tan_theta = 0.09`, `6 × 60 mm` ropes, `burst_heave_and_chock = False` → `CONDITIONAL`, `26.95 yr`, cutting granite steady pull by `-31%` from `229.5` to `158.0 kN` and granite campaign time by `-38%` from `0.69` to `0.43 yr`).
- **Fix direction:** Either `separate_granite_ramp_top_m()` must treat a shallower `mp.grade_tan_theta` (`< south_ramp.grade_tan_theta - 0.005`) as requiring a separate granite ramp (charged in G1, G2, G3, and quarry overhang), or `_granite_way_up()` must reject `mp.grade_tan_theta < south_ramp.grade_tan_theta - 0.005`.

### Error 2 (Too lenient / missing condition) — `_pad_places` diagonal formula ignores the outer rope-team corridor and Engineer's down-lane invasion, and emits no condition

- **Location:** `src/pyramids/engine2/ramp_kinematics.py:123-132, 207-212`; `src/pyramids/engine1/g2_geometry.py`.
- **What is wrong:**
  1. **Unattached circles vs. attached sledges and rope teams:** For two unattached circles of diameter `b = min_corner_turn_pad_m(3.0, 1.3, 0.45) = 4.170 m` inside a square pad `[0, P] × [0, P]`, placing centers at `(b/2, b/2)` and `(P - b/2, P - b/2)` gives center distance `sqrt(2) * (P - b) = b` at `P = b * (1 + 1 / sqrt(2)) = 7.118 m`. That formula is exact for **two spinning disks alone**, but ignores the outer sledge's incoming and outgoing travel strip centered on `x = P - b/2` and `y = P - b/2`:
     - At `P = 7.12 m` (`P - b/2 = 5.035 m`), the outer sledge's 3-file rope team (`2.55 m` wide → `[3.76, 6.31 m]`) overlaps Circle 1 (`[0, 4.17 m]`) by **`0.41 m`**, and even the `1.30 m` sledge (`[4.385, 5.685 m]`) clears Circle 1 by only `0.215 m < 0.45 m`.
     - For the outer `1.3 m` sledge with `0.45 m` clearance to clear Circle 1 (`x = b`), the pad needs `P >= 1.5 * b + 1.3/2 + 0.45 = 7.355 m`; for a `2.7 m` lane/rope team to clear Circle 1, it needs `P >= 1.5 * b + 2.7/2 = 7.605 m`.
  2. **Down-lane invasion on Engineer's `8.0 m` pad with no condition logged:** On Engineer's `edge_lower` (`lanes_up = 2, lanes_down = 1, lane_width_m = 2.7 m`, total channel `8.1 m`), the two up-lanes occupy `[0, 5.4 m]` and the down-lane occupies `[5.4, 8.1 m]`. Placing Circle 1 at `[0.00, 4.17 m]` and Circle 2 at `[3.83, 8.00 m]` (center `5.915 m`) forces the outer up-sledge AND its `15–22 m` crew (`31–49` people) to leave up-lane 2 (`[2.7, 5.4 m]`) and occupy the down-lane (`[5.4, 8.1 m]`) through the corner and along both approach/exit legs. Meanwhile `ramp_kinematics.py:210` charges only `+0.25 × 120 s = +30 s` on the pad for empty sledges, and **neither `G2` nor `G5` logs any condition** for simultaneous two-team turning — even though `v4.17-decisions.md:30` states it is untested and Engineer flips from **`25.4 yr` (`CONDITIONAL`)** to **`33.9 yr` (`BUDGET_EXCEEDED`)** (`+33%`) if only one team turns at a time (or if `turn_box_margin_m = 0.75 m`).

### Error 3 (Too strict & discontinuous) — Three defects in `level_crew` and `spare_years` (`supply.py:241-251`, `schedule.py:128`)

- **Location:** `src/pyramids/engine2/supply.py:241-251`, `src/pyramids/engine2/schedule.py:128`.
- **What is wrong:**
  1. **`spare_years` omits `granite_stall_years` and `tura_barge_years`, flipping a feasible plan to `BUDGET_EXCEEDED`:** `spare_years` is computed at `supply.py:241-247` before `granite_stall_years` (line 286) and `tura_barge_years` (line 267).
     - **Verified verdict flip:** On `2026-12-23-engineer-staged` with `copper_saw_granite_cm3_per_hr = 2.85`, unlevelled (`levelling_delay_share = 0.0`) total duration is **`26.95 yr` (`CONDITIONAL`)** (including `1.69 yr` granite stall). With `v4.17` levelling (`0.01`), `spare_years` ignores the stall, applies `0.20 yr` of levelling delay, and pushes the total to **`27.02 yr` (`BUDGET_EXCEEDED`)**, directly violating the post-run rule that levelling never breaks the deadline.
  2. **Discontinuous `+27.6%` headcount jump across `spare_years = 0`:** Because `supply.py:249` caps `levelling_years` only `if spare_years > 0.0:`, a plan `0.01 yr` *over* its deadline (`spare_years < 0`) receives the full `1%` levelling (`0.235 yr`), while a plan `0.001 yr` *under* its deadline gets almost zero levelling.
     - **Verified on Traditionalist (`unlevelled = 26.91 yr`):**
       - `max_duration_years = 26.90` → `total = 27.13 yr`, `peak_hc = 11,613`.
       - `max_duration_years = 26.91` → `total = 26.91 yr`, `peak_hc = 14,821` (**`+3,208` people, `+27.6%`**, from adding `3.6 days` to the deadline).
  3. **`schedule.py:128` floors the binary search at `low = peak // 3`:** On a schedule with a brief `10,000`-person sprint over a `1,000`-person steady baseline, `level_crew` terminates at `3,350` people (`peak // 3 = 3,333`), **`+235%`** above the feasible `~1,050`-person levelled crew. Initializing `low = 0` removes this artificial floor.

### Error 4 (Too strict) — `_granite_way_up` ignores `parallel_tracks_per_face` on ground ramps

- **Location:** `src/pyramids/engine1/g2_geometry.py:123`.
- **What is wrong:** `road_m = max(1, p.lanes_up + p.lanes_down) * p.lane_width_m` omits `* p.parallel_tracks_per_face`, whereas `g1_mass.py:63`, `quarry.py:68`, and `g2_geometry.py:194` define an abutting ground ramp's combined road width with `* p.parallel_tracks_per_face`.
- **Verified verdict flip:** A `STRAIGHT_RAMP` with `lanes_up = 2, lanes_down = 1, lane_width_m = 2.7 m, parallel_tracks_per_face = 2` (`16.2 m` combined road) feeding a `10.0 m` granite corridor up an IER is wrongly blocked (`PHYSICALLY_BLOCKED`: `"Granite needs 10.0 m of width on phase 'south_ramp', which is 8.1 m wide"`). For `ABUTTING_RAMPS` (not separate wrapping ribbons), `road_m` should include `* p.parallel_tracks_per_face`.

---

## 2. Direct Answers to the Five Questions in `gemini-review-v4.16-response.md`

1. **`engine2/schedule.py`, `level_crew` — is the levelled schedule fair, and can a plan misuse it?**
   - **Conceptually fair:** Smoothing short post-pause sprints within a small delay (`1%`) and passing the levelled `schedule` to `stochastic.py` (so shock runs reflect the smaller crew's reduced surge margin) is physically sensible and cannot be gamed to shave time or bypass caps.
   - **Implementation bugs to fix:** Error 3 above (`spare_years` omits `granite_stall_years`/`tura_barge_years`, the `+27.6%` headcount jump across `spare_years = 0`, and `low = peak // 3`).

2. **`ramp_kinematics.py`, `_pad_places` — is the diagonal layout right with ropes and teams attached, or should a corner hold one team at a time?**
   - **Geometry vs. operations:** Purely as unattached circles, `b * (1 + (n - 1) / sqrt(2))` is mathematically correct (`7.12 m` for two `4.17 m` boxes), and on an `8.0 m` pad two concentric L-turns at `(2.085, 2.085)` and `(5.915, 5.915)` do not geometrically cross ropes if both crews pull around concentric posts (or unhook and slew).
   - **Why one team at a time is the cleaner baseline (and why `places = 2` needs a condition if kept):**
     1. At the `7.12 m` formula threshold, the outer team's approach/exit strip collides with the inner turning circle (`7.61 m` is needed for a `2.7 m` crew to clear Circle 1).
     2. On Engineer's `8.1 m` (`2 up + 1 down`) channel, the outer sledge (`[3.83, 8.00 m]`) and its `15–22 m` crew (`31–49` haulers) cannot stay inside the `5.4 m` up-lanes; they must occupy the down-lane (`[5.4, 8.1 m]`) on both faces while turning, halting returning traffic on the ramp itself (not only for `+30 s` on the pad).
     3. Neither turning two `2 t` sledges simultaneously with `60–100` people in an `8 × 8 m` corner nor pulling two parallel `22 m` rope trains around concentric posts is attested or demonstrated.
   - **Recommendation:** Either default to **one team at a time per corner** (making Engineer `33.9 yr` as drawn, `25.4 yr` with wider dedicated turning bays), or if `places = 2` is kept on pads `>= 7.61 m`, add an explicit **`G2`/`G5` condition** whenever `places >= 2` is used on a pad narrower than `2 * b` (`8.34 m`) or overlapping the down-lane, so the report flags that Engineer's `CONDITIONAL` verdict depends on simultaneous two-team corner turns.

3. **`g2_geometry.py`, `_granite_way_up` — can granite still take an impossible route, or is a sensible route now refused?**
   - **Impossible route still accepted:** Error 1 (a `22%` south ramp carrying granite at a fake `9%` grade with zero extra ramp built). Also note a smaller gap when `own_ramp = False` (`COUNTERWEIGHT` delivered by a wrapping ramp, `g2_geometry.py:137`): `has_90deg_turns` is not enforced, though the delivery pad diagonal check (`line 143`) does fire.
   - **Sensible route wrongly refused:** Error 4 (`parallel_tracks_per_face > 1` on a ground ramp feeding an upper granite ramp).
   - **Working as claimed:** `LEVER_TIER` granite up narrow steps is now blocked, floating spirals are rejected, channel width/pad checks work, and `buoyancy`/`counterweight` on pulled novel machines are rejected on load.

4. **`v4.17-decisions.md`, last section — is it fair that levelling stops at the deadline?**
   - **Yes in principle.** A builder with headcount headroom would not deliberately miss a deadline by `0.1 yr` to save unneeded people, and feasibility asks whether *any* valid crew plan satisfies both time and workforce limits.
   - **No in its current edge-case code:** Error 3a (`granite_stall_years` still lets levelling push a `26.95 yr` plan to `27.02 yr`) and Error 3b (jumping `+27.6%` in headcount across `spare_years = 0`). Fix by including `granite_stall_years` and `tura_barge_years` in `spare_years` (or computing `spare_years` from the full pre-levelling total) and handling `spare_years <= 0` cleanly (e.g., capping `levelling_years` at `0` when `spare_years <= 0` — or only levelling when `unlevelled_hc > peak_workforce` — so headcount and time behave monotonically across the deadline).

5. **Can you still build a plan that passes and should not?**
   - **Yes:** Error 1 above (Engineer with `south_ramp` steepened to a `22%` Hatnub ramp and `megalith_plan.grade_tan_theta = 0.09` passes `G1–G7` + 2D Micro-DES as `CONDITIONAL` in `23.51 yr` with `-54%` ramp fill and `0 m` quarry overhang, despite claiming 60 t granite beams climb a `22%` ramp at `9%` grade).

---

## 3. Fixes Verified Sound

- **Pre-laying headcount (`supply.py:259-260`):** `tiwanaku-puma-punku D_iron_capstan` now counts its pre-laying quarry and earthworks crews (`7,688` vs. `590` in `v4.16`).
- **Per-ramp reuse credits (`g1_mass.py:214-219`, `schedule.py:140-161`):** Each recycling ramp now credits courses starting after its own finished top.
- **Split ground-ramp recycling (`quarry.py:62-97`, `g1_mass.py:169-184`):** Splitting a ground ramp into two phases no longer lets the lower half recycle before the upper half is finished.
- **`_granite_way_up` for `LEVER_TIER`, disconnected ramps, and channel width/turn pads (`g2_geometry.py:77-90, 110-152`)** and **`buoyancy`/`counterweight` validation on `NOVEL_EDGE` (`schemas.py:641-652`)**: All three `v4.16` exploits are now rejected.
- **Course-by-course bend count (`g6_throughput.py:264-273`) and average-side pad stone (`g6_throughput.py:69, 486-488`):** Fixed cleanly.
