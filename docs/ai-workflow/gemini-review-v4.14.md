# Independent Check of `v4.13` (`b397b8c`) and `v4.14` (`d5f7d71`)

Reviewer model: Google Gemini (High reasoning).

Checked commits `b397b8c` (`v4.13`) and `d5f7d71` (`v4.14`) against [gemini-review-v4.12-response.md](gemini-review-v4.12-response.md), including the two post-result decisions at the end. Only errors that change a verdict, a condition, or a plan's time or headcount by more than 2% are reported.

---

## 1. Commit `b397b8c` (`v4.13` — rope friction for directly pulled novel granite machines)

**Verdict: Right. No material error found.**

`src/pyramids/engine1/g5_traction.py:392-398` computes `meg_rope_turn = redirection_force_factor(..., hauls_directly(plan, mp.novel_assumption_ref))` before the megalith loop and multiplies `steady_pull_n` by it at line 556 (`req_capstan_men = max(8, math.ceil(steady_pull_n * meg_rope_turn / (f_hum_sus * eff_ma)))`).

Independent check on `kings_chamber_ceiling` (`m = 60,000 kg`, `grade = 0.115`, `mu_k = 0.18`, `MA = 1.0`, `g = 9.793 m/s²`, `f_hum = 120 N`, `mu_cap = 0.35`):

- `steady_pull_n = 60,000 * 9.793 * (sin(atan(0.115)) + 0.18 * cos(atan(0.115))) = 172,201 N`.
- `none`: `ceil(172,201 / 120) = 1,436` operators (engine: `1,436`).
- `rotating_sheave` (`eta = 0.82`): `ceil(172,201 / (0.82 * 120)) = 1,751` operators (engine: `1,751`).
- `fixed_wood_bollard` (`exp(0.35 * pi) = 3.0028`): `ceil(172,201 * 3.0028 / 120) = 4,310` operators (engine: `4,310`).
- `capstan_winch`, `gantry_crane`, `lever_inching`, and `counterweight_funicular` keep `meg_rope_turn = 1.0`.

No archived plan uses `NOVEL_EDGE` with `drive_mode = "direct_haul"` for granite, so no existing result changes.

---

## 2. Commit `d5f7d71` (`v4.14` — bare levers on shallow steps)

The core check on Khufu (`src/pyramids/engine1/g2_geometry.py:258-283`) matches the pre-run specification: Dreamer (`14` tipping steps, worst `45%` at Course 187), the lever-plus-granite-ramp plan (`140` tipping steps, worst `36%` at Course 66), and the hydro-roll tower (`46` tipping steps, worst `43%` at Course 157) all fail `G2` without `step_staging` and revert to their previous verdicts with `step_staging` (keeping the tipping notice as a condition). Engineer and Traditionalist have `0` tipping steps and keep their `< 1.05 m` condition.

Two verified errors change verdicts or conditions:

### Error 1 (Verified) — `with_face_seating()` silently adds `with_step_staging()`, flipping verdicts in `exp10_ramps_seated_on_the_face`

- **Location:** `src/pyramids/analysis/sensitivity.py:261-277`, `scripts/run_novel_insight_experiments.py:773-801`, regenerated in `reports/novel-insights-experiments.json:1983-2135`.
- **What is wrong:** `with_face_seating(plan, cohesion_pa)` now wraps `with_step_staging(plan)` internally. In `exp10_ramps_seated_on_the_face()` (`"""What-if: verdicts if every wrap-around ramp were keyed to the face, at several strengths."""`), line 787 runs:
  ```python
  plan = with_face_seating(plan, kpa * 1e3) if kpa else plan
  ```
  Because `kpa = 0` skips `with_face_seating()` while `kpa > 0` calls it, raising `declared_seating_kpa` from `0` to `25 kPa` silently adds `step_staging` to every `LEVER_TIER` phase and clears `G2`'s bare-lever failure on all three plans in the experiment (`strict_w1a_v7`, `zero_sheave`, `hybrid_02`), even though face seating does not support lever steps.
- **Concrete verdict changes (face seating alone vs. `v4.14` `with_face_seating`):**
  - `strict_w1a_v7` (`plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml`, `10` tipping steps on `phase-3-apex-lever-tier`, C191–210, worst `46%`):
    - At `kpa = 75` or `100` with face seating alone: **`PHYSICALLY_BLOCKED`**, `failing_gates: ["G2"]`.
    - In `reports/novel-insights-experiments.json:2018-2035`: **`CONDITIONAL`**, `failing_gates: []`.
  - `hybrid_02` (`plans/baselines/02-hybrid-external-ramp.yaml`, `10` tipping steps on `apex_lever_tier`, C191–210, worst `46%`):
    - At `kpa = 50`, `75`, or `100` with face seating alone: **`PHYSICALLY_BLOCKED`**, `failing_gates: ["G2", "G6", "G7"]`.
    - In `reports/novel-insights-experiments.json:2120-2135`: **`BUDGET_EXCEEDED`**, `failing_gates: ["G6", "G7"]`.
  - `zero_sheave` (`plans/wildcards/wildcard-zero-sheave-open-corners-v1.yaml`, `12` tipping steps on `phase-3-apex-lever-tiers`, C189–210, worst `45%`): stays `PHYSICALLY_BLOCKED` on `G2` (hairpin overlap), but its `G2` tipping violation is silently turned into a condition at `kpa >= 25`.
- **Fix direction:** Keep `with_face_seating()` scoped to face seating only. Callers that intentionally assume both (`tests/test_phase3_engine2.py:155`, `tests/test_phase4_analysis.py:70`) should compose `with_step_staging(with_face_seating(plan))` explicitly, and `exp10` should either test face seating alone or apply `with_step_staging` at `kpa = 0` as well and state that staging is held constant.

### Error 2 (Verified) — `g2_geometry.py:259` uses site-average `site.slope_deg` instead of `c.course_slope_deg`, missing 62 tipping steps on `dashur-bent`

- **Location:** `src/pyramids/engine1/g2_geometry.py:258-271`.
- **What is wrong:** The step-tread check computes one constant `tan_pyr = math.tan(math.radians(min(site.slope_deg, 80.0)))` for all courses, ignoring `c.course_slope_deg` on variable-slope monuments.
- **Failing calculation (`dashur-bent`):**
  - `dashur-bent` has mean `site.slope_deg = 48.0°`, while `evidence/sites/dashur-bent/courses.csv` sets `course_slope_deg = 54.45°` for Courses 1–62 (`h = 0.7479 m`, `typical_block_width_m = 1.20 m`) and `43.37°` for Courses 63–140.
  - Engine value on Courses 1–62: `0.7479 / tan(48.0°) / 1.20 = 0.6734 m / 1.20 m = 56.1% >= 50%` (`0` tipping steps).
  - True course-slope value on Courses 1–62: `0.7479 / tan(54.45°) / 1.20 = 0.5345 m / 1.20 m = 44.5% < 50%` (**62 tipping steps**).
- **Verdict / condition impact:** An unstaged `LEVER_TIER` plan covering Courses 1–140 on `dashur-bent` evaluates as **`CONDITIONAL`** (`G2` `MARGINAL`, `0` violations, no tipping condition) instead of **`PHYSICALLY_BLOCKED`** (`G2` `HARD_FAIL` on 62 steps without `step_staging`, or a tipping condition with `step_staging`). The four existing cross-site templates on `dashur-bent` are unaffected because their lever phases only start at Course 118 (`43.37°`, `66.0%`).

---

## 3. Check of the two post-result decisions in `gemini-review-v4.12-response.md`

### Point 1 — `loaders.py:77` leaves unset defaults out (`exclude_unset=True`) so Khufu uses square-block depth

- **Matches the pre-run rule:** Yes. The pre-run rule specified using the site's own block width where given and a square block of the course's mass and height otherwise. Khufu's `courses.csv` has no `typical_block_width_m` column; dumping defaults with `c.model_dump()` previously injected the schema default (`1.30 m`) into `model_fields_set` and violated that rule. With `exclude_unset=True`, `load_site("giza-khufu")` recovers `sqrt(mass / (rho * h))` (`1.36 m` at C1 to `0.90 m` at C210), while all 10 cross-site dossiers (whose CSVs populate `typical_block_width_m`) keep their explicit widths.
- **Fragility that can flip verdicts on a round-trip:** Using Pydantic's `model_fields_set` instead of `typical_block_width_m: float | None = None` means any standard `SiteDossier.model_validate(site.model_dump())` round-trip silently populates `typical_block_width_m = 1.30` in `model_fields_set` for all 210 courses. Verified in Python: round-tripping `khufu` turns `width_in_fields_set` from `0` to `210`, which drops Engineer (`C201`: `0.538 / 1.30 = 41.4%`) and Traditionalist (`C207–210`: `0.642 / 1.30 = 49.4%`) below `50%` and flips both from `CONDITIONAL` to `PHYSICALLY_BLOCKED`. No current caller in `src/` or `scripts/` re-validates `SiteDossier.model_dump()`, so no existing report is broken, but an explicit `None` default would remove the trap.
- **Data caveat on Engineer / Traditionalist passing with 0 tipping steps:** Even under the square-block rule, Engineer (`C201–210`, worst `58%`) and Traditionalist (`C203–210`, worst `71%`) avoid tipping only because `scripts/generate_khufu_courses.py:60-68` assigns `0.552 m` heights to Courses `186–200` (`0.434 m` tread, `45–47%` share) but jumps to `0.684 m` at Course 201 and `0.817–0.981 m` across the 9 synthetic missing summit courses (`C202–210`, `0.642–0.771 m` tread). At `0.552 m` course height, Courses `201–210` (`depth = 0.898–0.928 m`) would have `47–48%` support and fail too. That is a property of the existing `courses.csv` data, not an error in `d5f7d71`, but it explains why the `C200 → C201` cutoff separates Dreamer from Engineer and Traditionalist so sharply.

### Point 2 — `with_face_seating()` also assumes `with_step_staging()`

- **Disagree; causes Error 1 above.** Hiding `with_step_staging()` inside `with_face_seating()` conflates two unrelated assumptions and corrupts the verdict table of `exp10_ramps_seated_on_the_face` in `reports/novel-insights-experiments.json`, making face seating alone appear to unblock `strict_w1a_v7` and `hybrid_02` when both remain `PHYSICALLY_BLOCKED` on `G2` without lever staging. Keep the two helpers separate and compose them explicitly where a test or what-if wants both.
