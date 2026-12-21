# Phase 5 Dual-Mode Pharaoh Agent Leaderboard

Generated deterministically via `uv run pyramids phase5`. Every archived agent submission is
verified identically through Engine 1 (`G1–G6`), Engine 2 (`G7`), 2D `SimPy`/`shapely` Micro-DES,
100-seed Monte Carlo shocks, 3×3 T3 primitive survival, and the Mode A Monotonic Tightening Ratchet.

## 1. Archived Pharaoh Agent Runs

| Run Slug | Mode / Worldview | Physics (WV) | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Workers | Slack # | Failing | Concordance |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `2026-12-21-mode-a-blind-funicular-hybrid` | `mode_a_sandbox` / `open` | **PASS** (N/A) | 13.2 yr | 19.9 / 23.2 yr | 98% | 33% | 0.30M m³ | 3.5 TJ | 13,670 | 4 | — | `NOVEL_COMPATIBLE` |
| `2026-12-21-mode-b-strict-w1a-hatnub` | `mode_b_worldview` / `W1a` | **PASS** (PASS) | 13.8 yr | 19.4 / 22.2 yr | 100% | 67% | 1.51M m³ | 5.8 TJ | 10,357 | 1 | — | `ATTESTED` |
| `2026-12-21-w6-wildcard-hydro-roll-tower` | `mode_b_worldview` / `W6` | **PASS** (PASS) | 13.1 yr | 21.4 / 24.7 yr | 90% | 33% | 0.01M m³ | 2.8 TJ | 5,885 | 7 | — | `TENSIONED` |

## 2. Minimal Necessary Assumptions Frontiers (Tightening Ratchet)

### `2026-12-21-mode-a-blind-funicular-hybrid` (`agent1-blind-balanced-funicular-v2b`)
- **Description:** Blind first-principles 3-phase Hard Realism v2b (copper-paced): 4-up/2-down (20 m wide) 8.5% dressed-stone South straight ramp (Courses 1-50), one continuous ground-fed 3-face (E/W/N, 8-track) Living-Weight Balanced Flank Funicular phase (Courses 51-180, eliminating transition downtime & vertical-extension timber surcharge), 2-face cedar lever tiers (Courses 181-210), and a recessed straight South core megalith spine — all under strict arid seasonal Nile inundation & 300 d/yr calendar.
- **Assumption Deviations from strict W1a (4):** shifts_per_day=2, extra_tech=unpreserved_bronze_age_wood_rope, novel:living_weight_counterweight_funicular_v2, novel:recessed_south_core_megalith_spine
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`27.0 yr` (99%), duration_cap→`20.0 yr` (51%), quarry_benches→`1 bench (Dubray)` (98%), climate_and_nile→`arid + seasonal Nile` (98%), draft_animals→`zero oxen/elephants` (98%), labor_regime→`coerced_slaves` (66%)
- **Tightening Ratchet — Breaks or Drops <50%:** shifts_per_day→`1 shift` (slow)

### `2026-12-21-mode-b-strict-w1a-hatnub` (`agent3-strict-w1a-hatnub-v2`)
- **Description:** 100% strictly attested W1a 4-band hybrid (Iteration 2 optimization): 2 staggered 8.5 h shifts x 330 d/yr of permanent professionals, 3 Mokattam quarry benches, 8-lane (5 up / 3 down, 36 m wide) 8.5% straight ramp (Courses 1-48), 7-lane (5 up / 2 down, 30 m wide) Khufu-attested 12.5% Hatnub steep ramp (Courses 49-104 + direct 30 m heave-and-chock granite haul), dual-face South+East zigzag switchbacks (Courses 105-185, 11 m turn pads), and 4-face apex lever tiers (Courses 186-210).
- **Assumption Deviations from strict W1a (1):** shifts_per_day=2
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`27.0 yr` (100%), duration_cap→`20.0 yr` (61%), shifts_per_day→`1 shift` (58%), quarry_benches→`1 bench (Dubray)` (100%), climate_and_nile→`arid + seasonal Nile` (100%), draft_animals→`zero oxen/elephants` (100%), labor_regime→`coerced_slaves` (80%)
- **Tightening Ratchet — Breaks or Drops <50%:** None (bulletproof across all probes!)

### `2026-12-21-w6-wildcard-hydro-roll-tower` (`agent2-wildcard-hydro-roll-pendulum-v2`)
- **Description:** Wildcard W6 zero-ramp 3-stage Hard Realism v2: runs natively on ONE daylight shift (10.0 h x 305 d/yr) with 100% human_reset_paid energy (works identically in arid Egypt or Green Sahara): 8-track (S/E/W) 20-deg octagonal cedar rolling-drum funiculars (Courses 1-50, mu_k=0.058), one continuous twin-bay climbing counterweight hoist-tower phase on S+W 51.84-deg captive acacia-roller face skidways (Courses 51-180 + all 43 granite beams), and cascaded shadoof-derricks (Courses 181-210).
- **Assumption Deviations from strict W1a (7):** epoch=6500 BCE (older than 4th Dyn), climate=green_sahara_wet, nile_access=year_round_canal, animals=oxen:120,elephants:0, extra_tech=unpreserved_bronze_age_wood_rope,hydraulic_internal, novel:octagonal_timber_roll_cradle_hydro_funicular, novel:modular_pendulum_counterweight_gantry_tower
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`27.0 yr` (97%), shifts_per_day→`1 shift` (90%), climate_and_nile→`arid + seasonal Nile` (77%), draft_animals→`zero oxen/elephants` (90%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`20.0 yr` (slow), quarry_benches→`1 bench (Dubray)` (slow), labor_regime→`coerced_slaves` (slow)
