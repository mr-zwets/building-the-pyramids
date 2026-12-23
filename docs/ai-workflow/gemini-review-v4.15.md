# Independent Check of `v4.15` (`74fd763`)

Reviewer model: Google Gemini (High reasoning).

Checked commit `74fd763` (`v4.15`) against [gemini-review-v4.14-response.md](gemini-review-v4.14-response.md). Only errors that change a verdict, a condition, or a plan's time or headcount by more than 2% are reported.

**Result: No material error found.** All four items in the response are implemented accurately.

---

## Point-by-point verification

1. **Separate `with_face_seating()` and `with_step_staging()`, plus `exp10` (`src/pyramids/analysis/sensitivity.py:261-277`, `scripts/run_novel_insight_experiments.py:773-801`, `reports/novel-insights-experiments.json:1983-2156`) — Right.**
   - `with_face_seating()` no longer calls `with_step_staging()`. Verified on `2026-12-21-mode-b-strict-w1a-hatnub`: `with_face_seating(plan)` alone remains `PHYSICALLY_BLOCKED` (`G2`), while `with_step_staging(with_face_seating(plan))` is `CONDITIONAL`.
   - `exp10_ramps_seated_on_the_face()` now applies `with_step_staging()` at every strength (`0` to `100 kPa`) and sets `"lever_steps_staged": true` in every row, so `kpa = 0` and `kpa > 0` differ only in face seating (`strict_w1a_v7` and `hybrid_02` no longer lose `G2` between `0` and `25 kPa`). All test callers (`tests/test_phase3_engine2.py`, `tests/test_phase4_analysis.py`, `tests/test_v2_redteam_physics.py`) compose the two helpers explicitly.

2. **Per-course slope for lever steps (`src/pyramids/engine1/g2_geometry.py:258-271`) — Right.**
   - Both `min_step_w` (for the `< 1.05 m` / `req_ledge_m` condition) and `shares` (for the `< 0.5` tipping rule) now use `c.course_slope_deg or site.slope_deg` (capped at `80°`).
   - Verified on `dashur-bent`: an all-course `LEVER_TIER` plan now hard-fails `G2` on `62` steps (`worst 45%` at Course 1, matching `0.7479 / tan(54.45°) / 1.20 = 44.5%`) when unstaged, and with `step_staging` logs both the `62`-step tipping condition and the updated `0.53 m` tread width condition (previously `0.67 m`). Checked all 11 sites; none regressed.

3. **Explicit `None` default for `typical_block_width_m` (`src/pyramids/core/schemas.py:117-129`, `src/pyramids/core/loaders.py:76`, `src/pyramids/engine1/g2_geometry.py:98`, `src/pyramids/micro_des/spot_checker.py:75`, `src/pyramids/analysis/cross_site.py:46`) — Right.**
   - `typical_block_width_m` is now `float | None = None`, `turning_width_m` defaults to `1.3`, and `block_depth_m` checks `is not None`.
   - Verified both `SiteDossier.model_validate(khufu.model_dump())` and `SiteDossier.model_validate_json(khufu.model_dump_json())`: Khufu keeps `typical_block_width_m = None`, `turning_width_m = 1.3`, and identical `block_depth_m(rho)` values across round-trips. `uv run mypy` passes cleanly across all 37 source files.

4. **Lost top courses documented (`scripts/thin_top_courses_check.py`, `README.md`, `docs/findings.md`, `docs/key-insights-and-caveats.md`) — Right.**
   - Ran `uv run python scripts/thin_top_courses_check.py`: setting Courses 201–210 to Course 200's `0.552 m` height while scaling `typical_block_mass_kg` proportionally (preserving `block_depth_m`) blocks Engineer on `10` steps (`worst 47%` at C201) and Traditionalist on `8` steps (`worst 47%` at C203) without staging, matching our independent calculation.
