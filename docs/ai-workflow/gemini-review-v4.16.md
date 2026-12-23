# Independent Review of `v4.16` (`3eae800` / `cdcff1e`)

Reviewer model: Google Gemini (High reasoning).

Checked engine commit `3eae800` and report commit `cdcff1e` against [claude-review-v4.15-response.md](claude-review-v4.15-response.md) and [v4.16-decisions.md](v4.16-decisions.md). Only errors that change a verdict, a condition, or a plan's time or headcount by more than 2% are reported, ordered most serious first.

---

## 1. Verified Material Errors

### Error 1 (Too lenient — Adversarial Red-Team) — Absurd plans still pass all gates (`G1–G7` + 2D Micro-DES) as `CONDITIONAL`

- **Location:** `src/pyramids/engine1/g2_geometry.py:57-85` (`_granite_route_gap`), `src/pyramids/engine1/g4_rigging.py` (`lever_tier` monolith condition), `src/pyramids/core/schemas.py:459-469` (`_check_haul_unit`), `src/pyramids/engine1/g5_traction.py:255`.
- **What is wrong:** Three independent loopholes survive `v4.16`, two of which produce full Khufu plans that pass `G1–G7` and 2D Micro-DES (`possible = True`, `verdict = CONDITIONAL`, `violations = {}`):
  1. **60 t granite beams lifted 65 m on `LEVER_TIER` at `grade_tan_theta = 0.0` with no granite ramp (`g2_geometry.py:62`):** `_granite_route_gap` explicitly exempts `EdgeType.LEVER_TIER`; `g1` builds no granite ramp; `g4` emits only a `soft()` condition for cedar levers crushing under 60 t monoliths; `g4`/`g5` evaluate haul tension on flat ground (`grade = 0.0`); `g6` charges `2.5` days/beam.
     - **Passing absurd plan (verified):** Take `2026-12-23-engineer-staged` with `9.0 m` pads on `edge_lower`, cut its south straight ramp from Course 80 (`z = 65.7 m`) down to Course 60 (`z = 50.4 m`, 15 m below the King's Chamber beams), and set `megalith_plan.final_lift_mechanism = "lever_tier"`, `grade_tan_theta = 0.0`, `has_90deg_turns = False`, `burst_heave_and_chock = False`. Result under `supply_mode="coupled"`, `run_micro_des=True`: **`CONDITIONAL` (`possible = True`, `26.05 yr`, `16,372` workers, `violations = {}`)**, cutting temporary ramp fill by **45%** (`882,125 → 487,299 m³`).
  2. **Granite routed up an `8.1 m` open channel (or a floating 2-course `4.4 m` spiral at C80–81) with a `20.0 m` corridor and `has_90deg_turns = False` (`g2_geometry.py:70-84`):** `_granite_route_gap` checks only that some phase of `final_lift_mechanism` reaches `top - 1.0` and that `mp.grade_tan_theta >= steepest` among phases of that same `edge_type`. It never checks that `mp.corridor_width_m` fits inside the phase's actual width, never checks that the route reaches the ground or checks steeper lower phases feeding it, never enforces `has_90deg_turns = True` on wrapping ramps, and never checks monolith swept-path turning on `corner_turn_pad_m`.
     - **Passing absurd plan A (verified):** Same Engineer (`9 m` pads) with south ramp cut to C60 (`50.4 m`) and granite set to `final_lift_mechanism = "integrated_edge_ramp"`, `grade_tan_theta = 0.115`, `corridor_width_m = 20.0 m` (2.5× wider than the `8.1 m` channel), `has_90deg_turns = False`. Result: **`CONDITIONAL` (`possible = True`, `26.05 yr`, `16,372` workers, `violations = {}`)**.
     - **Passing absurd plan B (verified):** Engineer (`9 m` pads) with south ramp cut to C62 (`52.0 m`), IER C63–79, a floating 2-course `4.4 m`-wide `SPIRAL_RAMP` at C80–81 (`z = 65–66.5 m`, `grade = 0.05`), IER C82–170, and granite set to `final_lift_mechanism = "spiral_ramp"`, `grade_tan_theta = 0.05`, `corridor_width_m = 20.0 m`, `has_90deg_turns = False`. Result: **`CONDITIONAL` (`possible = True`, `26.81 yr`, `16,324` workers, `violations = {}`)** — hauling 60 t beams up a disconnected `4.4 m` spiral in mid-air at `5%` grade.
  3. **`haul_unit = "buoyancy"` / `"counterweight"` still bypasses G5 on a directly pulled `NOVEL_EDGE` (`schemas.py:459-469`, `g5_traction.py:255`):** `_check_haul_unit` allows `buoyancy` and `counterweight` on any `NOVEL_EDGE` regardless of `drive_mode`. On a `NOVEL_EDGE` with `drive_mode = "direct_haul"` at `grade_tan_theta = 0.45` and `rope_redirection = "fixed_wood_bollard"` (`3.0×` rope friction), setting `haul_unit = "buoyancy"` skips `g5_traction.py:255` (`if phase.haul_unit == "human_gang"`), producing **zero G5 violations and zero G5 conditions** for that phase.

### Error 2 (Too strict) — Post-granite-pause 12-day sprint inflates peak headcount by `+18% to +28%` and flips Engineer (9 m pads) at quarry rate `0.35` to `BUDGET_EXCEEDED`

- **Location:** `src/pyramids/engine2/schedule.py:56-59` + `src/pyramids/engine2/supply.py:459-471`.
- **What is wrong:** During each short granite pause (`25–36 days` at Courses `59, 66, 71, 76, 80`), `schedule.py` lets the quarry keep cutting and accumulate ~30 days of stockpile. On the course carrying that pause, `t = max(t + pause + lift, stone)` lets laying sprint at full ramp capacity (`10.8–14.3 days`) instead of the steady quarry pace (`37–46 days` on adjacent courses). `supply.py:460` sizes `peak_total_headcount_required` to that single 12-day sprint — assuming the builders hire `~2,250–2,830` extra haulers (plus `~900–1,100` support/water/guards) for 12 days and dismiss them on day 13 when the next course resumes waiting on the quarry.
- **Verified calculations (comparing current `v4.16` vs. smoothing the post-pause catch-up to `1.3×–1.4×` quarry pace, which adds `< 0.05 yr` / `< 0.2%` to total build time):**
  - **Engineer (`8 m`, rate `0.19`):** `stacking` jumps from `1,423` (C70, `42.1 d`) to `4,647` (C71, `12.4 d`) and drops back to `1,470` (C72, `37.4 d`); max non-pause stacking is `1,818` (C60). At `1.4×` quarry pace (`+0.049 yr`), stacking peaks at `2,049` and peak headcount drops from **`17,810` to `~14,212` (`-20.2%`)** (`+28.2%` inflation over non-pause peak `~13,892`).
  - **Engineer (`9 m`, rate `0.19`):** `17,982` → **`~14,384` (`-20.0%`, `+0.049 yr`)**, removing the artificial 18-person margin below its `18,000` cap.
  - **Traditionalist (rate `0.19`):** `stacking` jumps from `1,249` (C79, `37.5 d`) to `3,693` (C80, `12.1 d`). At `1.4×` quarry pace (`+0.045 yr`), stacking peaks at `1,745` and peak headcount drops from **`14,899` to `~12,201` (`-18.1%`)** (`+26.5%` inflation over non-pause quarry+ramp peak `~11,779`).
  - **Verdict flip in `claude-review-v4.15-response.md:20` (Engineer `9 m`, rate `0.35`):** Reported as `BUDGET_EXCEEDED` (`19,967 > 18,000` at C76, where `stacking` jumps from `2,381` at C75 to `5,038` at C76 and `4,933` at C77). At `1.3×` quarry pace (`+0.047 yr`), stacking peaks at `3,286` and peak headcount drops to **`~17,540 <= 18,000`**, flipping the verdict from **`BUDGET_EXCEEDED` to `CONDITIONAL`**.

### Error 3 (Too lenient) — `quarry_end <= 0` erases 100% of quarry headcount, cutting `tiwanaku-puma-punku D_iron_capstan` headcount by `-92%`

- **Location:** `src/pyramids/engine2/supply.py:451, 466`; committed output in `reports/phase6-cross-site-matrix.md:44`.
- **What is wrong:** `quarry_end = quarry_years - schedule.head_start_years`, and `supply.py:466` adds `quarry_people` only when `start < quarry_end` (with `start` starting at `0.0`). Headcount during the pre-laying `head_start_years` period (`t < 0`, when quarrymen, quarry haulers, and earthworks crews all work) is never evaluated. Whenever `head_start_years >= quarry_years`, `quarry_end <= 0.0`, so `start < quarry_end` is `False` for every course and **zero quarry workers are ever counted**.
- **Verified impact:** In `reports/phase6-cross-site-matrix.md:44`, `tiwanaku-puma-punku D_iron_capstan` has `quarry_years = 0.330 yr`, `head_start_years = 0.376 yr` → `quarry_end = -0.046 yr`. Its `5,493` quarry/haul workers disappear completely, collapsing reported peak headcount from **`≥ 7,428`** (`5,493 + 50` direct + support during `head_start`) to **`590`** (**`-92.1%`**). Even when `quarry_end > 0`, peak headcount during `t < 0` (`quarry_people + earthworks_workers`) should be included in `busiest`.

### Error 4 (Too strict) — `_pad_places` imposes an unsourced `4.5 m` per sledge side-by-side cliff, flipping Engineer from `25.3 yr` (`CONDITIONAL`) to `33.6 yr` (`BUDGET_EXCEEDED`)

- **Location:** `src/pyramids/engine2/ramp_kinematics.py:122-125, 200-205`.
- **What is wrong:** `_pad_places` computes `single_pad_m = max(3.5, max(course.typical_block_length_m, sledge_length_m) + 1.5) = 4.5 m` and `places = max(1, int(phase.corner_turn_pad_m / 4.5))`.
  - A sledge is `3.0 m` long and `1.3 m` wide. Even two completely independent square turning boxes (`min_corner_turn_pad_m(3.0, 1.3, 0.45) = 3.72 m`) fit in `2 × 3.72 = 7.44 m < 8.0 m`, and parallel sledges turning side by side around a 90° bend need extra lane width (~`1.3 m + clearance`), not a second full `4.5 m` (`3.0 + 1.5 m`) box.
  - Because `int(pad / 4.5)` is a hard floor discontinuity driven by an unsourced `+1.5 m` constant, changing `corner_turn_pad_m` on Engineer's `edge_lower` from `8.99 m` to `9.00 m` cuts corner headway in half and flips Engineer from **`33.6 yr` (`BUDGET_EXCEEDED`) to `25.3 yr` (`CONDITIONAL`)** (`-24.7%` total time from `1 cm` of pad width).

### Error 5 (Too strict) — `supply.py:175-189` applies all reused ramp stone credit at `max(reusing) + 1`, silently discarding credit when two phases declare recycling

- **Location:** `src/pyramids/engine2/supply.py:175-189`, `src/pyramids/engine2/schedule.py:67-88`.
- **What is wrong:** `supply.py:187` passes a single `reuse_from_course = max(reusing, default=0) + 1` for the sum `engine1.reused_ramp_stone_m3`. If a lower ramp (e.g., C1–80, `recycle = 0.90`, `57,697 m³` reused stone) and an upper phase (e.g., C186–200, `recycle = 0.01`) both declare recycling, `stone_need_by_course` tries to apply all `57,697 m³` only to Courses `201–210` (`< 2,500 m³` total core stone) and silently drops the unapplied remainder.
- **Verified impact:** On Engineer (`9 m` pads) with `recycle = 0.90` on C1–80 and `0.01` on C186–200, `sum(sched.stone_years)` rises from `15.63 yr` to `16.00 yr` (`+0.37 yr`, **`+2.4%`** of quarry time; larger on stone-heavy ramps). Each recycling phase should credit courses starting from its own `phase.course_end + 1`.

### Error 6 (Too lenient) — Splitting a ground ramp bypasses `feeds_phase_above`, allowing recycling of a ramp's lower half while its upper half stands on top of it

- **Location:** `src/pyramids/engine1/g1_mass.py:154-184`, `src/pyramids/engine2/quarry.py:62-69`.
- **What is wrong:** `feeds_phase_above()` checks only later `FACE_RAMPS` or an immediately following `LEVER_TIER`; it does not check whether a later phase is the upper continuation (`_same_ramp_below`) of the same ground ramp.
- **Verified impact:** Splitting Engineer (`9 m` pads)'s `south_ramp` (C1–80) into `C1–40` (`recycle = 0.95`) + `C41–80` (`recycle = 0.0`) passes `G1–G7` as `CONDITIONAL`, increases `reused_ramp_stone_m3` from `57,697` to `64,988 m³` (`+12.6%`), removes `70,203 m³` of disposal, and cuts build time by `0.47 yr` (`25.31 → 24.84 yr`) by dismantling the base of the ramp while the upper ramp is still in use. Splitting at `C1–78` / `C79–80` flips Engineer (`9 m` pads) from `CONDITIONAL` (`17,982`) to `BUDGET_EXCEEDED` (`18,094 > 18,000`).

---

## 2. Direct Answers to the Seven Questions in `claude-review-v4.15-response.md`

1. **`engine2/schedule.py` (unlimited stockpiling & `head_start_years` = 65% of ramp building):**
   - **Stockpile:** Peak physical cut-but-unlaid stockpile reaches **`308,980 m³`** (`12.2%` of total quarry stone, ~`134,000` blocks) at C91 on Engineer (`9 m`), **`341,745 m³`** (`13.5%`) at C86 on Engineer (`8 m`), and **`215,522 m³`** (`9.2%`) at C103 on Traditionalist. Physically plausible across Giza staging yards if re-handling is ignored, so not a standalone verdict error, though large.
   - **`head_start_years`:** Has two flaws: (a) for quarry-bound plans, `head_start_years` cancels `0.65 × ramp_build_years` in `coupled_total_years` 1-for-1, so inflating build time on a non-quarried (mudbrick/earth) ramp costs zero net schedule years while giving the quarry a free head start (and triggers Error 3 when `head_start_years >= quarry_years`); (b) `serial_ramp_build_years` includes upper external ramps that cannot be built before Course 1 (`3.7%` of ramp stone on Traditionalist, `0%` on Engineer, much higher on plans with large upper spiral/zigzag ramps).
2. **`ramp_kinematics.py`, `_pad_places`:** Too strict and discontinuous (Error 4 above). Needs a physically grounded side-by-side turning geometry (or continuous clearance) rather than `int(pad / (sledge_length + 1.5))`.
3. **`supply.py`, peak headcount:** Broken in opposite directions by Error 2 (12-day post-granite-pause sprint adds `+18% to +28%` phantom workers on Khufu and flips Engineer `9 m` at `0.35`) and Error 3 (`quarry_end <= 0` drops `-92%` of headcount on `tiwanaku-puma-punku D_iron_capstan`). Also note that `granite_specialists`, `dressing_workers`, and `barge_workers` are added unconditionally to `busiest`, even if the peak occurs after granite prep is complete (minor on Engineer/Traditionalist where peak is at C71/C80 while granite work is active).
4. **Quarry sources (`0.19 m³/(worker·day)` and `1.5 workers/m`):**
   - The conversion from Burgos & Laroze (`0.071 × 8.5/6 × 1.25 ≈ 0.125`, range `0.10–0.13`) and Lehner's reduced NOVA figure (`0.26`) to midpoint `0.19` is arithmetically accurate, but a "median" of two numbers is just the average of two non-comparable trials (full-trench hard limestone vs. bedded Giza core limestone with natural fissures).
   - Combining `1.5 workers/m` with `supply.py:450`'s `+30%` quarry helpers (`active_quarrymen_total * 1.30`) is only consistent if `1.5/m` counts pure cutters (Bessac `~1.2/m`, Dubray & Choi `1.5/m`); using Burgos & Laroze's `2.5/m` (5 people including helpers on ~2 m of front) in that median mixes cutters with cutters+helpers. Together, `1.5 × 0.19 = 0.285 m³/(m·day)` is `-22.4%` below `v4.15`'s `1.05 × 0.35 = 0.3675 m³/(m·day)`, which explains why Khufu's output (`77k–96k m³/yr`) now sits below the Red Pyramid dated-block range (`100k–161k m³/yr`).
5. **`gate_common.py` (`corner_pad_extra_m3`) and `g2_geometry.py` (`_granite_route_gap`):**
   - `_granite_route_gap` fails to block absurd granite routes (Error 1 above).
   - `corner_pad_extra_m3` itself has sound geometry (`turns * pad * 0.5 * (pad² - w²) * tan(alpha) * n_channels`), except `g6_throughput.py:473` passes `c_top.side_length_m` (narrowest top course) instead of mean side length — doubling pad refill volume (`1,031 m³` vs `504 m³` on Engineer `9 m` `edge_lower`) — and `_notch_share` (`g6_throughput.py:61-69`) omits `corner_pad_extra_m3`, lifting pad stone twice. On Engineer (`9 m`) this changes total time by `< 0.5%`, below the 2% reporting threshold.
6. **Can you still build a plan that passes and should not?** Yes — three verified cases in Error 1 (plus split-ramp recycling in Error 6).
7. **Is anything now too strict?** Yes — Errors 2, 4, and 5 above. Also checked `g6_throughput.py:256-260` (`bends = climbed_m / grade / leg_m` using top `c.side_length_m` instead of the climb integral): it overcounts bends by `1.86×` at C170 on Engineer (`11.6` vs `6.3`) and `2.51×` at C202 on Traditionalist (`18.6` vs `7.4`), but on both plans peak headcount occurs on the lower straight/Hatnub ramp (C71/C80), so its effect on Engineer and Traditionalist is `< 2%`.

---

## 3. Fixes Verified Sound

- **Channel stone no longer lifted twice** (`g6_throughput.py:61-69, 340`).
- **One ground ramp in two phases charged once** when `recycle` is not gamed (`g1_mass.py:73-83, 154-165`; Error 6 affects only the recycling check).
- **Split lever phase crew counting** (`gate_common.py:289-312`, `spot_checker.py:101-103`).
- **Unique phase names, sorting by `course_start`, unknown `novel_assumption_ref`, and invalid `spoil_sink` checks** (`schemas.py:622-640`, `g1_mass.py:189-198`).
- **Elephant per-lane counting and worldview `labor_regime` check** (`g5_traction.py:197-203`, `cli.py`, `harness.py`).
- **Lane width vs. block width and corner pad `<= 0.5 * side_length_m` checks** (`g2_geometry.py:156-176`).
- **10,000 shock runs using `BuildSchedule.bulk_years(stack_factor, quarry_factor)`** (`stochastic.py:25, 67-72`).
