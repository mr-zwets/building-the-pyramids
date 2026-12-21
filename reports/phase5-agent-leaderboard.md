# Phase 5 Dual-Mode Pharaoh Agent Leaderboard

Generated deterministically via `uv run pyramids phase5`. Every archived agent submission is
verified identically through Engine 1 (`G1–G6`), Engine 2 (`G7`), 2D `SimPy`/`shapely` Micro-DES,
100-seed Monte Carlo shocks, 3×3 T3 primitive survival, and the Mode A Monotonic Tightening Ratchet.

## 1. Archived Pharaoh Agent Runs

| Run Slug | Mode / Worldview | Physics (WV) | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Workers | Slack # | Failing | Concordance |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `2026-12-21-mode-a-blind-funicular-hybrid` | `mode_a_sandbox` / `open` | **PASS** (36%) (N/A) | 18.6 yr | 22.6 / 24.9 yr | 98% | 67% | 0.61M m³ | 10.2 TJ | 22,910 | 5 | — | `NOVEL_COMPATIBLE` |
| `2026-12-21-mode-b-strict-w1a-hatnub` | `mode_b_worldview` / `W1a` | **PASS** (59%) (PASS) | 21.1 yr | 23.5 / 26.0 yr | 94% | 67% | 0.75M m³ | 10.5 TJ | 15,639 | 0 | — | `ATTESTED` |
| `2026-12-21-w6-wildcard-hydro-roll-tower` | `mode_b_worldview` / `W6` | **PHYSICALLY_BLOCKED** (PASS) | 27.4 yr | 31.7 / 35.9 yr | 3% | 0% | 0.64M m³ | 9.6 TJ | 21,228 | 6 | G2, G6, G7 | `NOVEL_COMPATIBLE` |

## 2. Minimal Necessary Assumptions Frontiers (Tightening Ratchet)

### `2026-12-21-mode-a-blind-funicular-hybrid` (`agent1-blind-balanced-funicular-v6`)
- **Description:** Simulator v2.4 hardened blind first-principles 3-phase hybrid for arid 2560 BCE Giza: a 43 m Rankine-safe dressed-stone South straight ramp (5 up / 1 down x 5.7 m, 9.4%, Courses 1-50), 8 living-weight flank funicular tracks on South+East (4 perched on the 43 m South ramp + 4 ground-fed on East, Courses 51-90, z=71.1 m, timber ~32.5k <= 35k m3, 18 MPa rope FoS=2.15, crest anchor FoS>=2.75, cross-beam FoS=3.78), a 4-face 10.5% integrated edge ramp (Courses 91-210, Course-184 vertical pitch 2.91 m >= 2.50 m), and a 75 t 14% South core counterweight spine (22x100 mm hawsers, paired 0.40 m2 cedar cross-beams, 18 MPa FoS=1.93, beam FoS=2.54) within W1a workforce (25k) and 300 d/yr.
- **Assumption Deviations from strict W1a (5):** shifts_per_day=2, quarry_benches=4 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_weight_counterweight_funicular_v6, novel:recessed_south_core_megalith_spine_v6
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (98%), calendar_and_shift→`300 d/yr x 8.5 h` (98%), quarry_benches→`1 bench (Dubray)` (97%), climate_and_nile→`arid + seasonal Nile` (98%), draft_animals→`zero oxen/elephants` (98%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (slow), shifts_per_day→`1 shift` (slow), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-21-mode-b-strict-w1a-hatnub` (`agent3-strict-w1a-v7`)
- **Description:** 100% 0-slack 13-axis Strict W1a for Simulator v2.5 (1 shift x 8.5 h x 300 d/yr, 2 quarry benches, rotating corvee+pros, zero rotating sheaves, zero novel assumptions): barefoot-safe 12.0% dressed-stone-retained south straight ramp (Courses 1-50, z=43.0 m, 358 m run, 7 up / 2 down x 4.6 m lanes handling 6.34 t basal blocks), a continuous 4-face single-helix tapering 12.0% spiral ramp (Phase 2a Courses 51-140 at 4 up / 1 down x 3.0 m = 15 m dressed-stone-retained with matching 15.0 m multi-lane corner terraces; Phase 2b Courses 141-190 at 1 up / 1 down x 3.0 m = 6 m mudbrick-cellular, 4.5 m pads, 0% recycling), 4-face apex lever tiers (Courses 191-210), and a Khufu-attested 20.0% stepped Hatnub ramp (19.0 m wide, 323 m run, burst-heave-and-chock, 28 x 85 mm ropes, rope_redirection: none) clearing all 43 granite beams and 24 Campbell chevrons up to z=65.0 m.
- **Assumption Deviations from strict W1a (0):** None (100% strict W1a)
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (94%), calendar_and_shift→`300 d/yr x 8.5 h` (94%), shifts_per_day→`1 shift` (94%), climate_and_nile→`arid + seasonal Nile` (94%), draft_animals→`zero oxen/elephants` (94%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (G7), quarry_benches→`1 bench (Dubray)` (G7), labor_regime→`coerced_slaves` (G7)

### `2026-12-21-w6-wildcard-hydro-roll-tower` (`agent2-wildcard-v7`)
- **Description:** Wildcard W6 Simulator-v2.6 arid Bronze-Age hybrid (2560 BCE, late_ahp_arid, seasonal Nile, rotating_corvee_plus_pros, NOVEL_COMPATIBLE, <=35,000 m3 true ground-fed timber, <=140 kt biomass fuel): dressed-stone-retained South lower ramp to Course 65 (z=54.09 m, 74.9% of pyramid, G3 FoS=1.50, 80% recycled into 612k m3 upper core), 6-track S+W 51.84-deg living-ballast modular funicular (Courses 66-144, 3 South atop 54.09 m ramp + 3 West ground-fed, 2x-wrap anchor FoS=1.80, 50<=72 riders), 3.5 m internal core-spine slipway (grade 0.145 reaching z=64.66 m >= 64.5 m Campbell chevrons) driven by the real 2.09 m Grand Gallery 3-tier counterweight (21x110 mm hawsers, all-6-pessimistic 18 MPa/72 t FoS=1.52, trolley 15.2 m <= 30.36 m), and 4-face perimeter shadoof-derricks (Courses 145-210).

- **Assumption Deviations from strict W1a (6):** working_days=320 (>300), shift_hours=9.0 (>8.5), shifts_per_day=2, quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_ballast_modular_funicular
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G6,G7), shifts_per_day→`1 shift` (G2,G6,G7), quarry_benches→`1 bench (Dubray)` (G2,G6,G7), climate_and_nile→`arid + seasonal Nile` (G2,G6,G7), draft_animals→`zero oxen/elephants` (G2,G6,G7), labor_regime→`coerced_slaves` (G2,G6,G7)
