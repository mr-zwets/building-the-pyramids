# Phase 5 Dual-Mode Pharaoh Agent Leaderboard

Generated deterministically via `uv run pyramids phase5`. Every archived agent submission is
verified identically through Engine 1 (`G1–G6`), Engine 2 (`G7`), 2D `SimPy`/`shapely` Micro-DES,
100-seed Monte Carlo shocks, 3×3 T3 primitive survival, and the Mode A Monotonic Tightening Ratchet.

## 1. Archived Pharaoh Agent Runs

| Run Slug | Mode / Worldview | Physics (WV) | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Workers | Slack # | Failing | Concordance |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `2026-12-21-mode-a-blind-funicular-hybrid` | `mode_a_sandbox` / `open` | **PASS** (N/A) | 16.6 yr | 19.9 / 22.2 yr | 98% | 67% | 0.54M m³ | 9.5 TJ | 18,395 | 5 | — | `NOVEL_COMPATIBLE` |
| `2026-12-21-mode-b-strict-w1a-hatnub` | `mode_b_worldview` / `W1a` | **PASS** (PASS) | 21.1 yr | 24.7 / 27.1 yr | 89% | 67% | 0.82M m³ | 10.2 TJ | 9,895 | 0 | — | `ATTESTED` |
| `2026-12-21-w6-wildcard-hydro-roll-tower` | `mode_b_worldview` / `W6` | **PASS** (PASS) | 10.3 yr | 12.8 / 14.9 yr | 100% | 67% | 0.02M m³ | 8.1 TJ | 13,338 | 6 | — | `NOVEL_COMPATIBLE` |

## 2. Minimal Necessary Assumptions Frontiers (Tightening Ratchet)

### `2026-12-21-mode-a-blind-funicular-hybrid` (`agent1-blind-balanced-funicular-v4`)
- **Description:** Post-peer-review Simulator v2.1 hardened blind first-principles hybrid: 43 m Rankine-safe dressed-stone South straight ramp (5 up / 3 down, 8.5%, Courses 1-50), 6 ground-fed 3.6 t living-weight flank funicular tracks (3 faces x 2 lanes on E/W/N, Courses 51-180, 4x75 mm flax ropes with 18 MPa FoS = 1.92 and crest anchor FoS = 5.33), 2-face cedar lever tiers (Courses 181-210), and a 75 t gentle 15% recessed straight South core counterweight spine (20x80 mm hawsers, mu_k=0.14 wetted tafla, 1.80 m sheave bank <= 7.65 m) under strict W1a workforce (25k), calendar (300 d/yr), arid climate, and seasonal Nile inundation.
- **Assumption Deviations from strict W1a (5):** shifts_per_day=2, quarry_benches=4 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_weight_counterweight_funicular_v4, novel:recessed_south_core_megalith_spine_v4
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (98%), duration_cap→`<=20.0 yr (20 yr)` (52%), calendar_and_shift→`300 d/yr x 8.5 h` (98%), shifts_per_day→`1 shift` (51%), quarry_benches→`1 bench (Dubray)` (98%), climate_and_nile→`arid + seasonal Nile` (98%), draft_animals→`zero oxen/elephants` (98%)
- **Tightening Ratchet — Breaks or Drops <50%:** labor_regime→`coerced_slaves` (G7)

### `2026-12-21-mode-b-strict-w1a-hatnub` (`agent3-strict-w1a-v4`)
- **Description:** 100% 0-slack 13-axis Strict W1a (1 shift x 8.5 h x 300 d/yr, 2 quarry benches, rotating corvee+pros for arid biomass closure, zero rotating sheaves, zero novel assumptions): lean 34.97 m tall, 30.0 m wide 10-lane (8 up / 2 down, 13.5% grade, 259 m run) dressed-stone-retained south straight ramp (Courses 1-40, 70.2k m3 Rankine retaining walls, FoS=1.75) + dedicated 16.5 m straight core-spine extension (13.0% grade, 496 m run) to z=65.0 m clearing all 43 granite beams and 24 Campbell chevrons up to z=64.5 m, transitioning to a 4-face clinging mudbrick-cellular spiral wrap-around ramp (Courses 41-210, 12.5% grade, 4.5 m corner turn pads, 0 m3 quarry retaining masonry, FoS=1.51).
- **Assumption Deviations from strict W1a (0):** None (100% strict W1a)
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (89%), calendar_and_shift→`300 d/yr x 8.5 h` (89%), shifts_per_day→`1 shift` (89%), climate_and_nile→`arid + seasonal Nile` (89%), draft_animals→`zero oxen/elephants` (89%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (G7), quarry_benches→`1 bench (Dubray)` (G7), labor_regime→`coerced_slaves` (slow)

### `2026-12-21-w6-wildcard-hydro-roll-tower` (`agent2-wildcard-v4`)
- **Description:** Wildcard W6 Simulator-v2.2 lean Bronze-Age architecture (2560 BCE, arid Egypt, seasonal Nile, zero unused assumption slack, NOVEL_COMPATIBLE): 0.020M m3 temporary fill via 9 face-hugging 51.84-deg (grade 1.273, zero midair cantilever, mu_k=0.14 wetted tafla) living-ballast modular funicular tracks across S/E/W (Courses 1-185), an internal core-anchored Grand Gallery counterweight (32x85 mm hawsers, zero wood rollers, zero exterior crest pullout) for all 43 Aswan granite beams (45-72 t), and apex shadoof-derricks (Courses 186-210).

- **Assumption Deviations from strict W1a (6):** working_days=310 (>300), shifts_per_day=2, labor_regime=permanent_professionals, quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_ballast_modular_funicular
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (25 yr)` (100%), duration_cap→`<=20.0 yr (20 yr)` (99%), calendar_and_shift→`300 d/yr x 8.5 h` (100%), shifts_per_day→`1 shift` (98%), quarry_benches→`1 bench (Dubray)` (100%), climate_and_nile→`arid + seasonal Nile` (100%), draft_animals→`zero oxen/elephants` (100%), labor_regime→`coerced_slaves` (100%)
- **Tightening Ratchet — Breaks or Drops <50%:** None (bulletproof across all probes!)
