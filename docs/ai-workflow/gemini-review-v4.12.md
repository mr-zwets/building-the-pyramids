# Verification Check of Simulator `v4.12` (Commit `f92a510`)

**Reviewer model:** Google Gemini (High reasoning). No Claude models or subagents were used. No engine files were modified.

**Reporting threshold applied:** Only errors that change a verdict, a condition, or a plan's time or headcount by more than 2% are reported below.

---

## 1. Check of Commit `f92a510` Against `gemini-review-v4.11-response.md`

Nine of the ten fixes in `f92a510` match the response table and pass independent verification with no material errors (including `bidir_factor` exemption for levers/water locks, `separate_granite_ramp_top_m` for `NOVEL_EDGE` and south-only block ramps, dry granite ramp wetting, unified `none_unretained` slope, bulk `oxen_team`/`elephant_team`/`NOVEL_EDGE direct_haul` rope friction, `h_body` toe pressure under loose ramps, Hatnub bollards in fill-cored stone-walled ramps, rope diameter/concordance exemption for levers/water locks, and megalith `n_files >= 1`).

### Material Error Found (1)

#### Unreachable `direct_haul` rope-redirection check for `NOVEL_EDGE` megalith plans
- **Location:** `src/pyramids/engine1/g5_traction.py:435-585` (specifically lines `549`, `577`, and `579-585`).
- **What is wrong:** Commit `f92a510` added `hauls_directly(plan, mp.novel_assumption_ref)` to `meg_rope_turn = redirection_force_factor(...)` at lines `579-585`. However, any megalith plan with `final_lift_mechanism == EdgeType.NOVEL_EDGE` and `meg_na_params is not None` enters the `if` block at line `435`, falls through to the capstan/gantry calculation at line `549` (`req_capstan_men = ceil(steady_pull_n / (f_hum_sus * eff_ma))`, with **no** `meg_rope_turn`), and hits `continue` at line `577` — so lines `579-585` are unreachable dead code for `NOVEL_EDGE` megaliths.
- **Calculation and impact (verdict + `>2%` headcount):** Take `mode-a-engineer` with `megalith_plan.final_lift_mechanism = novel_edge`, `drive_mode = "direct_haul"`, `MA = 1.0`, `grade = 0.115`, `rope_redirection = "fixed_wood_bollard"` (`exp(0.35 * pi) = 3.00x` capstan loss):
  - For the `60 t` King's Chamber beams (`F_steady = 172.3 kN`), G5 computes `1,436` operators (identical to `rope_redirection = "none"`), instead of `4,312` (`+200%`).
  - **Verdict flip:** With `peak_workforce = 4,000`, `4,312 > 4,000` should trigger a G5 `HARD_FAIL` (`PHYSICALLY_BLOCKED`), but G5 passes with zero violations (`CONDITIONAL`).
  - **Headcount impact (`>2%`):** With `peak_workforce = 18,000`, `peak_meg_crew_workers = 4,312` exceeds the bulk stacking crew (`3,885`), raising `peak_total_stacking_workers` by `+11.0%` (`+427` workers) and total G7 headcount by `>+2%`.

*(All other nine fixes in `f92a510` verified cleanly with no material errors.)*

---

## 2. Assessment of the Staging Proposal Under "Finding 2"

- **Independent verification of the table in `gemini-review-v4.11-response.md`:** Confirmed exact using square footprints `d_sq = sqrt((m / rho) / h)` from `scripts/generate_khufu_courses.py:90`:
  - `Levers with a granite ramp` (`c1–210`): **`140 / 210`** steps under `0.5 * d_sq` (`min step_w = 0.434 m`).
  - `Dreamer` (`c187–210`): **`14 / 24`** (`min step_w = 0.434 m`).
  - `Inheritor` (`c196–210`): **`5 / 15`** (`min step_w = 0.434 m`).
  - `Engineer` (`c201–210`): **`0 / 10`** (`min step_w = 0.538 m` vs `max 0.5 * d_sq = 0.464 m`).
  - `Traditionalist` (`c203–210`): **`0 / 8`** (`min step_w = 0.642 m` vs `max 0.5 * d_sq = 0.461 m`).

- **Verdict:** **Agree**, with one necessary condition to preserve:
  1. **Agree on the symmetric rule:** Requiring plans to declare lever staging explicitly — hard-failing bare levers when `step_w < 0.5 * d_block` (a physical tipping limit), and making declared staging a condition — puts levers on the exact same epistemic footing as wrap-around ramps declaring `face_interface_cohesion_pa`.
  2. **Keep the existing `step_w < 1.05 m` condition alongside it:** Engineer (`0` under `0.5 * d_sq`) and Traditionalist (`0` under `0.5 * d_sq`) only avoid the `0.5 * d_sq` tipping limit because `scripts/generate_khufu_courses.py:66-68` divides the missing `7.845 m` apex above Course 201 across 9 thick interpolated courses (`0.87 m` average height vs. `~0.58 m` below). Even on a `0.54–0.64 m` step, a `0.92 m` square block overhangs the step by `0.28–0.38 m`, leaving zero tread in front of the block for a lever fulcrum or a 14-person crew. Keeping `step_w < 1.05 m` as a condition ensures those summit phases still disclose their unmodeled staging while `step_w < 0.5 * d_sq` enforces the hard tipping boundary unless staging is declared.
