# Phase 5 Dual-Mode Pharaoh Agent Leaderboard

Generated deterministically via `uv run pyramids phase5`. Every archived agent submission is
verified identically through Engine 1 (`G1–G6`), Engine 2 (`G7`), 2D `SimPy`/`shapely` Micro-DES,
100-seed Monte Carlo shocks, 3×3 T3 primitive survival, and the Mode A Monotonic Tightening Ratchet.

## 1. Archived Pharaoh Agent Runs

| Run Slug | Mode / Worldview | Physics (WV) | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Workers | Slack # | Failing | Concordance |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `2026-12-21-mode-a-blind-funicular-hybrid` | `mode_a_sandbox` / `open` | **PASS** (N/A) | 15.7 yr | 18.9 / 21.1 yr | 98% | 67% | 0.47M m³ | 9.4 TJ | 20,239 | 6 | — | `NOVEL_COMPATIBLE` |
| `2026-12-21-mode-b-strict-w1a-hatnub` | `mode_b_worldview` / `W1a` | **PASS** (PASS) | 22.4 yr | 26.4 / 29.2 yr | 58% | 67% | 0.96M m³ | 10.6 TJ | 9,027 | 0 | — | `ATTESTED` |
| `2026-12-21-w6-wildcard-hydro-roll-tower` | `mode_b_worldview` / `W6` | **PASS** (PASS) | 16.2 yr | 18.2 / 20.1 yr | 98% | 67% | 0.05M m³ | 13.6 TJ | 16,789 | 11 | — | `TENSIONED` |

## 2. Minimal Necessary Assumptions Frontiers (Tightening Ratchet)

### `2026-12-21-mode-a-blind-funicular-hybrid` (`agent1-blind-balanced-funicular-v3`)
- **Description:** Blind first-principles 3-phase Simulator-v2 hybrid: 43 m Rankine-safe dressed-stone South straight ramp (5 up / 3 down, 8.5%, Courses 1-50), 6 ground-fed 3.6 t living-weight flank funicular tracks (3 faces x 2 lanes on E/W/N, Courses 51-170, clearing both 3,327 kg Course 51 payload & 35k m3 arid timber cap), 2-face cedar lever tiers (Courses 171-210), and a 75 t recessed straight South core megalith spine (14x65 mm hawsers) under strict arid seasonal Nile inundation.
- **Assumption Deviations from strict W1a (6):** working_days=324 (>300), shifts_per_day=2, quarry_benches=5 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_weight_counterweight_funicular_v3, novel:recessed_south_core_megalith_spine_v3
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (26 yr)` (98%), duration_cap→`<=20.0 yr (20 yr)` (73%), calendar_and_shift→`300 d/yr x 8.5 h` (98%), shifts_per_day→`1 shift` (55%), quarry_benches→`1 bench (Dubray)` (98%), climate_and_nile→`arid + seasonal Nile` (98%), draft_animals→`zero oxen/elephants` (98%)
- **Tightening Ratchet — Breaks or Drops <50%:** labor_regime→`coerced_slaves` (G7)

### `2026-12-21-mode-b-strict-w1a-hatnub` (`agent3-strict-w1a-v4`)
- **Description:** 100% genuine 13-axis Strict W1a (1 shift x 8.5 h x 300 d/yr, 2 quarry benches, rotating corvee+pros for arid biomass fuel closure, zero rotating sheaves, zero novel assumptions): Rankine-safe 51.5 m tall, 34 m wide 8-lane (6 up / 2 down, 12%) dressed-stone straight ramp (Courses 1-61, 72.7% of mass) + dedicated 16 m straight core-spine extension to z=65.0 m for all 43 granite beams & Campbell chevrons (run=542 m <= 750 m), 4-face independent clinging zigzag ramps (Courses 62-135, 4.5 m pads), 2-face S+E clinging zigzag (Courses 136-182, 20.2 m straight run >> 12 m!), and 4-face apex lever tiers (Courses 183-210).
- **Assumption Deviations from strict W1a (0):** None (100% strict W1a)
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (58%), calendar_and_shift→`300 d/yr x 8.5 h` (58%), shifts_per_day→`1 shift` (58%), climate_and_nile→`arid + seasonal Nile` (58%), draft_animals→`zero oxen/elephants` (58%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (G6,G7), quarry_benches→`1 bench (Dubray)` (G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-21-w6-wildcard-hydro-roll-tower` (`agent2-wildcard-v4`)
- **Description:** Wildcard W6 Simulator-v2.1 comeback: near-zero ramp fill (<0.08M m3), 36.0-deg 7.5 t octagonal cedar rolling-drum funiculars on S/E/W (Courses 1-50), 36.5-deg recessed core-trough wetted-tafla flat-sledge counterweight chases on S+W (Courses 51-170), internal core-anchored Grand Gallery counterweight (24x85 mm hawsers, zero exterior edge anchor pullout!) for all 43 granite beams, and apex shadoof-derricks (Courses 171-210).
- **Assumption Deviations from strict W1a (11):** epoch=6500 BCE (older than 4th Dyn), climate=green_sahara_wet, working_days=310 (>300), shifts_per_day=2, labor_regime=permanent_professionals, quarry_benches=3 (>2), nile_access=year_round_canal, animals=oxen:120,elephants:0, extra_tech=unpreserved_bronze_age_wood_rope,hydraulic_internal, novel:octagonal_timber_roll_cradle_hydro_funicular, novel:recessed_trough_tafla_counterweight_funicular
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (25 yr)` (98%), duration_cap→`<=20.0 yr (20 yr)` (88%), calendar_and_shift→`300 d/yr x 8.5 h` (98%), quarry_benches→`1 bench (Dubray)` (98%), draft_animals→`zero oxen/elephants` (98%)
- **Tightening Ratchet — Breaks or Drops <50%:** shifts_per_day→`1 shift` (slow), climate_and_nile→`arid + seasonal Nile` (G7), labor_regime→`coerced_slaves` (G7)
