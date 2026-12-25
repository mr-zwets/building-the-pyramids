# Phase 5 Dual-Mode Pharaoh Agent Leaderboard

Generated deterministically via `uv run pyramids phase5`. Every archived agent submission is
verified identically through Engine 1 (`G1–G6`), Engine 2 (`G7`), 2D `SimPy`/`shapely` Micro-DES,
10,000-run Monte Carlo shocks, 3×3 T3 primitive survival, and the Mode A Monotonic Tightening Ratchet.

## 1. Archived Pharaoh Agent Runs

| Run Slug | Mode / Worldview | Physics (WV) | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Workers | Slack # | Failing | Concordance |
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|
| `2026-12-21-mode-a-blind-funicular-hybrid` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 20.6 yr | 23.7 / 26.8 yr | 91% | 0% | 0.55M m³ | 9.5 TJ | 27,090 | 5 | G2, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-21-mode-b-strict-w1a-hatnub` | `mode_b_worldview` / `W1a` | **PHYSICALLY_BLOCKED** (PASS) | 30.2 yr | 33.6 / 37.4 yr | 0% | 0% | 0.63M m³ | 9.8 TJ | 13,501 | 0 | G2, G3, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-21-w6-wildcard-hydro-roll-tower` | `mode_b_worldview` / `W6` | **PHYSICALLY_BLOCKED** (PASS) | 27.9 yr | 31.7 / 35.9 yr | 3% | 0% | 0.59M m³ | 8.6 TJ | 21,025 | 6 | G2, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-22-mode-a-engineer` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 35.5 yr | 39.8 / 44.5 yr | 0% | 0% | 0.88M m³ | 9.6 TJ | 13,755 | 3 | G2, G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-22-strict-w1a-traditionalist` | `mode_b_worldview` / `W1a` | **BUDGET_EXCEEDED** (PASS) | 28.0 yr | 31.2 / 34.6 yr | 2% | 33% | 0.52M m³ | 8.7 TJ | 11,878 | 0 | G7 | `NOVEL_COMPATIBLE` |
| `2026-12-22-w6-wildcard-resonant-swings` | `mode_b_worldview` / `W6` | **PHYSICALLY_BLOCKED** (PASS) | 25.7 yr | 27.8 / 31.0 yr | 82% | 0% | 0.06M m³ | 10.5 TJ | 12,295 | 11 | G2 | `TENSIONED` |
| `2026-12-22-wildcard-inheritor` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 29.6 yr | 33.2 / 37.1 yr | 0% | 0% | 0.98M m³ | 10.1 TJ | 15,336 | 2 | G2, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-23-dreamer-hide-cushions` | `mode_a_sandbox` / `open` | **CONDITIONAL** (92%, 16 conditions) (N/A) | 18.1 yr | 20.1 / 22.4 yr | 100% | 67% | 0.06M m³ | 29.5 TJ | 21,644 | 4 | — | `NOVEL_COMPATIBLE` |
| `2026-12-23-dreamer-ropes-over-the-edge` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 20.6 yr | 23.6 / 26.6 yr | 92% | 33% | 0.05M m³ | 10.0 TJ | 28,338 | 7 | G5 | `NOVEL_COMPATIBLE` |
| `2026-12-23-engineer-one-steep-ramp` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 21.2 yr | 25.0 / 28.9 yr | 75% | 0% | 0.58M m³ | 8.4 TJ | 17,798 | 2 | G2 | `NOVEL_COMPATIBLE` |
| `2026-12-23-engineer-one-steep-ramp-repaired` | `mode_a_sandbox` / `open` | **CONDITIONAL** (6%, 10 conditions) (N/A) | 20.9 yr | 24.7 / 28.6 yr | 78% | 44% | 0.58M m³ | 8.4 TJ | 17,787 | 2 | — | `NOVEL_COMPATIBLE` |
| `2026-12-23-engineer-staged` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 35.5 yr | 39.8 / 44.5 yr | 0% | 0% | 0.88M m³ | 9.6 TJ | 13,755 | 3 | G2, G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-23-leaning-rubble-ramp` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 26.9 yr | 30.0 / 33.3 yr | 7% | 0% | 1.55M m³ | 9.3 TJ | 15,445 | 2 | G2 | `NOVEL_COMPATIBLE` |
| `2026-12-23-leaning-rubble-ramp-repaired` | `mode_a_sandbox` / `open` | **CONDITIONAL** (4%, 18 conditions) (N/A) | 26.2 yr | 29.5 / 32.8 yr | 12% | 56% | 1.55M m³ | 9.3 TJ | 15,478 | 2 | — | `NOVEL_COMPATIBLE` |
| `2026-12-23-levers-granite-ramp` | `mode_b_worldview` / `W1b` | **PHYSICALLY_BLOCKED** (PASS) | 43.1 yr | 49.1 / 56.4 yr | 0% | 0% | 0.36M m³ | 9.3 TJ | 33,628 | 1 | G2, G6, G7 | `ATTESTED` |
| `2026-12-23-mason-two-stone-ramps` | `mode_b_worldview` / `W1a` | **BUDGET_EXCEEDED** (PASS) | 33.3 yr | 37.1 / 41.2 yr | 0% | 33% | 0.64M m³ | 8.3 TJ | 12,244 | 0 | G6, G7 | `ATTESTED` |
| `2026-12-23-minimalist-one-rubble-ramp` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 21.5 yr | 24.6 / 27.8 yr | 84% | 0% | 0.85M m³ | 8.7 TJ | 19,677 | 2 | G2 | `NOVEL_COMPATIBLE` |
| `2026-12-23-minimalist-one-rubble-ramp-repaired` | `mode_a_sandbox` / `open` | **CONDITIONAL** (12%, 11 conditions) (N/A) | 23.5 yr | 27.0 / 30.8 yr | 50% | 56% | 0.85M m³ | 8.7 TJ | 19,152 | 2 | — | `NOVEL_COMPATIBLE` |
| `2026-12-23-sequencer-road-of-missing-stone` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 27.0 yr | 30.5 / 34.2 yr | 7% | 0% | 0.01M m³ | 11.6 TJ | 15,765 | 2 | G2 | `NOVEL_COMPATIBLE` |
| `2026-12-23-sequencer-road-of-missing-stone-repaired` | `mode_a_sandbox` / `open` | **BUDGET_EXCEEDED** (N/A) | 33.8 yr | 39.2 / 45.4 yr | 0% | 0% | 0.01M m³ | 11.7 TJ | 15,206 | 2 | G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-23-traditionalist-staged` | `mode_b_worldview` / `W1a` | **BUDGET_EXCEEDED** (PASS) | 28.0 yr | 31.2 / 34.6 yr | 2% | 33% | 0.52M m³ | 8.7 TJ | 11,878 | 0 | G7 | `NOVEL_COMPATIBLE` |
| `2026-12-25-edge-ramp-granite-from-20m` | `mode_b_worldview` / `W1b` | **BUDGET_EXCEEDED** (WORLDVIEW_FAIL) | 35.6 yr | 40.8 / 46.5 yr | 0% | 0% | 0.06M m³ | 9.0 TJ | 11,113 | 2 | G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-25-edge-ramp-low-ramp-four-lanes` | `mode_b_worldview` / `W1b` | **CONDITIONAL** (9%, 25 conditions) (WORLDVIEW_FAIL) | 26.6 yr | 30.0 / 33.6 yr | 9% | 56% | 0.06M m³ | 9.0 TJ | 11,389 | 2 | — | `NOVEL_COMPATIBLE` |
| `2026-12-25-edge-ramp-rising-granite` | `mode_b_worldview` / `W1b` | **BUDGET_EXCEEDED** (WORLDVIEW_FAIL) | 40.7 yr | 46.5 / 52.4 yr | 0% | 0% | 0.01M m³ | 11.4 TJ | 11,268 | 2 | G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-25-engineer-long-channel-repaired` | `mode_a_sandbox` / `open` | **PHYSICALLY_BLOCKED** (N/A) | 36.0 yr | 40.8 / 45.7 yr | 0% | 0% | 0.88M m³ | 9.6 TJ | 13,748 | 3 | G2, G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-25-human-counterweights-repaired` | `mode_a_sandbox` / `open` | **BUDGET_EXCEEDED** (N/A) | 29.7 yr | 34.9 / 40.3 yr | 0% | 0% | 0.55M m³ | 9.5 TJ | 25,935 | 5 | G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-25-rosell-roig-edge-ramp-repaired` | `mode_b_worldview` / `W1b` | **PHYSICALLY_BLOCKED** (PASS) | 35.8 yr | 41.0 / 46.7 yr | 0% | 0% | 0.01M m³ | 11.4 TJ | 10,608 | 1 | G2, G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-25-steep-ramp-rolling-blocks` | `mode_a_sandbox` / `open` | **BUDGET_EXCEEDED** (N/A) | 64.2 yr | 74.3 / 86.6 yr | 0% | 0% | 0.58M m³ | 8.6 TJ | 13,682 | 2 | G6, G7 | `NOVEL_COMPATIBLE` |
| `2026-12-25-steep-ramp-two-roads` | `mode_a_sandbox` / `open` | **CONDITIONAL** (7%, 14 conditions) (N/A) | 19.9 yr | 23.4 / 27.0 yr | 90% | 44% | 0.58M m³ | 8.4 TJ | 17,939 | 2 | — | `NOVEL_COMPATIBLE` |

## 2. Minimal Necessary Assumptions Frontiers (Tightening Ratchet)

### `2026-12-21-mode-a-blind-funicular-hybrid` (`agent1-blind-balanced-funicular-v6`)
- **Description:** Simulator v2.4 hardened blind first-principles 3-phase hybrid for arid 2560 BCE Giza: a 43 m Rankine-safe dressed-stone South straight ramp (5 up / 1 down x 5.7 m, 9.4%, Courses 1-50), 8 living-weight flank funicular tracks on South+East (4 perched on the 43 m South ramp + 4 ground-fed on East, Courses 51-90, z=71.1 m, timber ~32.5k <= 35k m3, 18 MPa rope FoS=2.15, crest anchor FoS>=2.75, cross-beam FoS=3.78), a 4-face 10.5% integrated edge ramp (Courses 91-210, Course-184 vertical pitch 2.91 m >= 2.50 m), and a 75 t 14% South core counterweight spine (22x100 mm hawsers, paired 0.40 m2 cedar cross-beams, 18 MPa FoS=1.93, beam FoS=2.54) within W1a workforce (25k) and 300 d/yr.
- **Assumption Deviations from strict W1a (5):** shifts_per_day=2, quarry_benches=4 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_weight_counterweight_funicular_v6, novel:recessed_south_core_megalith_spine_v6
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G7), shifts_per_day→`1 shift` (G2), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2,G7), draft_animals→`zero oxen/elephants` (G2,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-21-mode-b-strict-w1a-hatnub` (`agent3-strict-w1a-v7`)
- **Description:** 100% 0-slack 13-axis Strict W1a for Simulator v2.5 (1 shift x 8.5 h x 300 d/yr, 2 quarry benches, rotating corvee+pros, zero rotating sheaves, zero novel assumptions): barefoot-safe 12.0% dressed-stone-retained south straight ramp (Courses 1-50, z=43.0 m, 358 m run, 7 up / 2 down x 4.6 m lanes handling 6.34 t basal blocks), a continuous 4-face single-helix tapering 12.0% spiral ramp (Phase 2a Courses 51-140 at 4 up / 1 down x 3.0 m = 15 m dressed-stone-retained with matching 15.0 m multi-lane corner terraces; Phase 2b Courses 141-190 at 1 up / 1 down x 3.0 m = 6 m mudbrick-cellular, 4.5 m pads, 0% recycling), 4-face apex lever tiers (Courses 191-210), and a Khufu-attested 20.0% stepped Hatnub ramp (19.0 m wide, 323 m run, burst-heave-and-chock, 28 x 85 mm ropes, rope_redirection: none) clearing all 43 granite beams and 24 Campbell chevrons up to z=65.0 m.
- **Assumption Deviations from strict W1a (0):** None (100% strict W1a)
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G3,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G3,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G3,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G3,G7), shifts_per_day→`1 shift` (G2,G3,G7), quarry_benches→`1 bench (Dubray)` (G2,G3,G7), climate_and_nile→`arid + seasonal Nile` (G2,G3,G7), draft_animals→`zero oxen/elephants` (G2,G3,G7), labor_regime→`coerced_slaves` (G2,G3,G6,G7)

### `2026-12-21-w6-wildcard-hydro-roll-tower` (`agent2-wildcard-v7`)
- **Description:** Wildcard W6 Simulator-v2.6 arid Bronze-Age hybrid (2560 BCE, late_ahp_arid, seasonal Nile, rotating_corvee_plus_pros, NOVEL_COMPATIBLE, <=35,000 m3 true ground-fed timber, <=140 kt biomass fuel): dressed-stone-retained South lower ramp to Course 65 (z=54.09 m, 74.9% of pyramid, G3 FoS=1.50, 80% recycled into 612k m3 upper core), 6-track S+W 51.84-deg living-ballast modular funicular (Courses 66-144, 3 South atop 54.09 m ramp + 3 West ground-fed, 2x-wrap anchor FoS=1.80, 50<=72 riders), 3.5 m internal core-spine slipway (grade 0.145 reaching z=64.66 m >= 64.5 m Campbell chevrons) driven by the real 2.09 m Grand Gallery 3-tier counterweight (21x110 mm hawsers, all-6-pessimistic 18 MPa/72 t FoS=1.52, trolley 15.2 m <= 30.36 m), and 4-face perimeter shadoof-derricks (Courses 145-210).

- **Assumption Deviations from strict W1a (6):** working_days=320 (>300), shift_hours=9.0 (>8.5), shifts_per_day=2, quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_ballast_modular_funicular
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G6,G7), shifts_per_day→`1 shift` (G2,G6,G7), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2,G7), draft_animals→`zero oxen/elephants` (G2,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-22-mode-a-engineer` (`p2-engineer-ramp-into-summit`)
- **Description:** Friction-held south ramp (tan 0.115) to 65 m for four fifths of the volume and all chamber beams; one open helical channel left in the masonry, entered at ground level on the west face, serves everything above 65 m; the ramp is then taken down and its wall stone becomes upper core. Last ten courses by levers from timber staging.
- **Assumption Deviations from strict W1a (3):** quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:ramp_stone_becomes_upper_core
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G6,G7), shifts_per_day→`1 shift` (G2,G6,G7), quarry_benches→`1 bench (Dubray)` (G2,G6,G7), climate_and_nile→`arid + seasonal Nile` (G2,G6,G7), draft_animals→`zero oxen/elephants` (G2,G6,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-22-strict-w1a-traditionalist` (`p1-traditionalist-ledge-ramps`)
- **Description:** Strict W1a, no novel assumptions, no sheaves. One south ramp of dressed stone with a stepped, bollard-assisted 22% roadway (Hatnub type) to z=65.1 m carries about 83% of the stone by volume and all granite. Above it, narrow 4.4 m ramps climb on ledges left in the undressed casing: one hairpin ramp per face to z=109 m, then one wrap-around ramp to z=139.7 m. Levers set the last 8 courses. Bulk ropes 60 mm, granite ropes 63 mm.
- **Assumption Deviations from strict W1a (0):** None (100% strict W1a)
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G7), duration_cap→`<=27.0 yr (27 yr)` (G7), duration_cap→`<=20.0 yr (20 yr)` (G7), calendar_and_shift→`300 d/yr x 8.5 h` (G7), shifts_per_day→`1 shift` (G7), quarry_benches→`1 bench (Dubray)` (G7), climate_and_nile→`arid + seasonal Nile` (G7), draft_animals→`zero oxen/elephants` (G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-22-w6-wildcard-resonant-swings` (`p4-dreamer-resonant-swing-stair`)
- **Description:** Blocks climb the pyramid on a chain of large timber swings. Two small teams pull in rhythm until the loaded platform swings high enough to rest on the next landing, 1.32 m up, where it is momentarily still and a toothed catch holds it. Larger, gentler swings standing on the working deck lift the granite beams onto each new course. Short levers place the last 16 m. No ramp, no turning wheel for a rope, no counterweight.
- **Assumption Deviations from strict W1a (11):** epoch=4500 BCE (older than 4th Dyn), climate=green_sahara_wet, duration_cap=30 yr (>27 yr), working_days=320 (>300), shift_hours=9.0 (>8.5), quarry_benches=3 (>2), nile_access=year_round_canal, extra_tech=unpreserved_bronze_age_wood_rope, novel:resonant_swing_stair, novel:resonant_swing_stair_small, novel:resonant_beam_swing
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2), duration_cap→`<=27.0 yr (27 yr)` (G2), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2), shifts_per_day→`1 shift` (G2), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2), draft_animals→`zero oxen/elephants` (G2), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-22-wildcard-inheritor` (`p3-inheritor-v3`)
- **Description:** The Inheritor. Khufu's crews complete, enlarge and case an older stepped stone platform. The same plan is judged on the unmodified site and, through inheritor.py, on in-memory copies whose core volume is reduced by the older body. One south straight ramp to Course 81 (z=65.7 m) carries bulk stone and all chamber beams. Above it, blocks climb in open channels left in the new outer masonry: two channels to Course 140, one to Course 195 (one-way from Course 187), then levers for the last 11.3 m. No ramp rests on the sloping face, no pulleys, no animals on ramps, ropes 0.08 m or thinner, no novel assumption.
- **Assumption Deviations from strict W1a (2):** quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G7), shifts_per_day→`1 shift` (G2,G7), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2,G7), draft_animals→`zero oxen/elephants` (G2,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-23-dreamer-hide-cushions` (`p4-dreamer-skin-bag-stairs`)
- **Description:** Air-filled ox-hide cushions lift blocks up stairs on all four faces; levers finish the tip.
- **Assumption Deviations from strict W1a (4):** quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:skin_bag_stair, novel:skin_bag_beam_lift
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (100%), calendar_and_shift→`300 d/yr x 8.5 h` (100%), shifts_per_day→`1 shift` (100%), climate_and_nile→`arid + seasonal Nile` (100%), draft_animals→`zero oxen/elephants` (100%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (slow), quarry_benches→`1 bench (Dubray)` (G7), labor_regime→`coerced_slaves` (slow)

### `2026-12-23-dreamer-ropes-over-the-edge` (`k4-dreamer-arris-oxen-swelling-jacks`)
- **Description:** No ramp. Oxen walk away over the level ground west and east of the pyramid; their ropes cross the arrises over log rollers and pull sledges up tracks laid along the arrises of the south and north faces. The granite beams ride up on the rising deck on stacks of dry wood that swell when wetted. Levers set the tip.
- **Assumption Deviations from strict W1a (7):** workforce_cap=36,000 (>35k), shifts_per_day=2, quarry_benches=5 (>2), animals=oxen:3000,elephants:0, extra_tech=unpreserved_bronze_age_wood_rope, novel:arris_ox_line, novel:swelling_wood_jack
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G5), duration_cap→`<=27.0 yr (27 yr)` (G5), duration_cap→`<=20.0 yr (20 yr)` (G5,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G5), shifts_per_day→`1 shift` (slow), quarry_benches→`1 bench (Dubray)` (G5,G7), climate_and_nile→`arid + seasonal Nile` (G5), draft_animals→`zero oxen/elephants` (G5), labor_regime→`coerced_slaves` (G5,G6,G7)

### `2026-12-23-engineer-one-steep-ramp` (`p2-engineer-steep-ramp-and-edge-channel`)
- **Description:** One steep, straight, stepped stone ramp on the south side for blocks and granite; levers for the tip.
- **Assumption Deviations from strict W1a (2):** quarry_benches=5 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2), duration_cap→`<=27.0 yr (27 yr)` (G2), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2), shifts_per_day→`1 shift` (G2), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2), draft_animals→`zero oxen/elephants` (G2), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-23-engineer-one-steep-ramp-repaired` (`p2-engineer-steep-ramp-and-edge-channel-repaired`)
- **Description:** One steep, straight, stepped stone ramp on the south side for blocks and granite; levers for the tip.
- **Assumption Deviations from strict W1a (2):** quarry_benches=5 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (78%), calendar_and_shift→`300 d/yr x 8.5 h` (78%), shifts_per_day→`1 shift` (78%), climate_and_nile→`arid + seasonal Nile` (78%), draft_animals→`zero oxen/elephants` (78%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (G6,G7), quarry_benches→`1 bench (Dubray)` (G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-23-engineer-staged` (`p2-engineer-staged-levers`)
- **Description:** Friction-held south ramp (tan 0.115) to 65 m for four fifths of the volume and all chamber beams; one open helical channel left in the masonry, entered at ground level on the west face, serves everything above 65 m; the ramp is then taken down and its wall stone becomes upper core. Last ten courses by levers from timber staging.
- **Assumption Deviations from strict W1a (3):** quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:ramp_stone_becomes_upper_core
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G6,G7), shifts_per_day→`1 shift` (G2,G6,G7), quarry_benches→`1 bench (Dubray)` (G2,G6,G7), climate_and_nile→`arid + seasonal Nile` (G2,G6,G7), draft_animals→`zero oxen/elephants` (G2,G6,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-23-leaning-rubble-ramp` (`p3-leaning-rubble-ramp`)
- **Description:** Stone ramp on the south side to 65 m for blocks and all granite; then a rubble ramp that leans on the south and east faces but stands on the ground, to 86 m; then one open channel in the edge; levers for the tip. No joint with the face is needed.
- **Assumption Deviations from strict W1a (2):** quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2), duration_cap→`<=27.0 yr (27 yr)` (G2), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2), shifts_per_day→`1 shift` (G2), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2), draft_animals→`zero oxen/elephants` (G2), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-23-leaning-rubble-ramp-repaired` (`p3-leaning-rubble-ramp-repaired`)
- **Description:** Stone ramp on the south side to 65 m for blocks and all granite; then a rubble ramp that leans on the south and east faces but stands on the ground, to 86 m; then one open channel in the edge; levers for the tip. No joint with the face is needed.
- **Assumption Deviations from strict W1a (2):** quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (slow), duration_cap→`<=27.0 yr (27 yr)` (slow), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (slow), shifts_per_day→`1 shift` (slow), quarry_benches→`1 bench (Dubray)` (G7), climate_and_nile→`arid + seasonal Nile` (slow), draft_animals→`zero oxen/elephants` (slow), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-23-levers-granite-ramp` (`levers-granite-ramp`)
- **Description:** Every ordinary block goes up step by step with levers on three faces; a straight south ramp to 65 m carries only the granite. Baseline 07 with two changes: the granite route, and no levers on the face the ramp covers.
- **Assumption Deviations from strict W1a (1):** extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G6,G7), shifts_per_day→`1 shift` (G2,G6,G7), quarry_benches→`1 bench (Dubray)` (G2,G6,G7), climate_and_nile→`arid + seasonal Nile` (G2,G6,G7), draft_animals→`zero oxen/elephants` (G2,G6,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-23-mason-two-stone-ramps` (`p1-mason-two-stepped-ground-ramps`)
- **Description:** Two solid stone ramps, both standing on the ground south of the pyramid and leaning only against its foot; nothing rests on the sloping face. Ramp A (17 m road, slope 0.24) carries all stone and the granite to 68 m and is then taken down and laid again in the core. Ramp B (17 m road, slope 0.285, steps and posts beside the track) is raised with the pyramid to 122 m. The last 38 courses go up by levers.
- **Assumption Deviations from strict W1a (0):** None (100% strict W1a)
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G6,G7), shifts_per_day→`1 shift` (G6,G7), quarry_benches→`1 bench (Dubray)` (G6,G7), climate_and_nile→`arid + seasonal Nile` (G6,G7), draft_animals→`zero oxen/elephants` (G6,G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-23-minimalist-one-rubble-ramp` (`k3-minimalist`)
- **Description:** One rubble-and-clay ramp on the south side for blocks and granite, then one open channel left in the outer courses where at most two sledges turn side by side, then levers only on the ten deep steps of the tip.
- **Assumption Deviations from strict W1a (2):** labor_regime=permanent_professionals, quarry_benches=5 (>2)
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2), duration_cap→`<=27.0 yr (27 yr)` (G2), duration_cap→`<=20.0 yr (20 yr)` (G2,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2), shifts_per_day→`1 shift` (G2), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2), draft_animals→`zero oxen/elephants` (G2), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-23-minimalist-one-rubble-ramp-repaired` (`k3-minimalist-repaired`)
- **Description:** One rubble-and-clay ramp on the south side for blocks and granite, then one open channel left in the outer courses where at most two sledges turn side by side, then levers only on the ten deep steps of the tip.
- **Assumption Deviations from strict W1a (2):** labor_regime=permanent_professionals, quarry_benches=5 (>2)
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (50%), calendar_and_shift→`300 d/yr x 8.5 h` (50%), shifts_per_day→`1 shift` (50%), climate_and_nile→`arid + seasonal Nile` (50%), draft_animals→`zero oxen/elephants` (50%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (G6,G7), quarry_benches→`1 bench (Dubray)` (G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-23-sequencer-road-of-missing-stone` (`p3-sequencer-road-of-missing-stone`)
- **Description:** The road is the stone that is not laid yet. Two open roads wind up inside the finished outline and are closed last, from the inside outward. The granite boards the deck early and rides up with it. The schema cannot say either: this file fills the roads at the engine's own rate after the last course and sends the beams round every bend up to 64.5 m. trace.md gives the hand calculation of the difference.
- **Assumption Deviations from strict W1a (2):** quarry_benches=4 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2), duration_cap→`<=27.0 yr (27 yr)` (G2), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2), shifts_per_day→`1 shift` (G2), quarry_benches→`1 bench (Dubray)` (G2,G7), climate_and_nile→`arid + seasonal Nile` (G2), draft_animals→`zero oxen/elephants` (G2), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-23-sequencer-road-of-missing-stone-repaired` (`p3-sequencer-road-of-missing-stone-repaired`)
- **Description:** The road is the stone that is not laid yet. Two open roads wind up inside the finished outline and are closed last, from the inside outward. The granite boards the deck early and rides up with it. The schema cannot say either: this file fills the roads at the engine's own rate after the last course and sends the beams round every bend up to 64.5 m. trace.md gives the hand calculation of the difference.
- **Assumption Deviations from strict W1a (2):** quarry_benches=4 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G6,G7), shifts_per_day→`1 shift` (G6,G7), quarry_benches→`1 bench (Dubray)` (G6,G7), climate_and_nile→`arid + seasonal Nile` (G6,G7), draft_animals→`zero oxen/elephants` (G6,G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-23-traditionalist-staged` (`p1-traditionalist-staged-levers`)
- **Description:** Strict W1a, no novel assumptions, no sheaves. One south ramp of dressed stone with a stepped, bollard-assisted 22% roadway (Hatnub type) to z=65.1 m carries about 83% of the stone by volume and all granite. Above it, narrow 4.4 m ramps climb on ledges left in the undressed casing: one hairpin ramp per face to z=109 m, then one wrap-around ramp to z=139.7 m. Levers set the last 8 courses. Bulk ropes 60 mm, granite ropes 63 mm.
- **Assumption Deviations from strict W1a (0):** None (100% strict W1a)
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G7), duration_cap→`<=27.0 yr (27 yr)` (G7), duration_cap→`<=20.0 yr (20 yr)` (G7), calendar_and_shift→`300 d/yr x 8.5 h` (G7), shifts_per_day→`1 shift` (G7), quarry_benches→`1 bench (Dubray)` (G7), climate_and_nile→`arid + seasonal Nile` (G7), draft_animals→`zero oxen/elephants` (G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-25-edge-ramp-granite-from-20m` (`06b-rosell-roig-granite-from-20m`)
- **Description:** A straight ramp to 20 m for blocks and granite, then edge ramps; the beams are levered up with the building.
- **Assumption Deviations from strict W1a (2):** extra_tech=unpreserved_bronze_age_wood_rope, novel:rising_beams
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G6,G7), shifts_per_day→`1 shift` (G6,G7), quarry_benches→`1 bench (Dubray)` (G6,G7), climate_and_nile→`arid + seasonal Nile` (G6,G7), draft_animals→`zero oxen/elephants` (G6,G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-25-edge-ramp-low-ramp-four-lanes` (`06b-rosell-roig-low-ramp-four-lanes`)
- **Description:** A straight ramp to 20 m, four edge ramps that narrow and later become one, granite that rises with the building.
- **Assumption Deviations from strict W1a (2):** extra_tech=unpreserved_bronze_age_wood_rope, novel:rising_beams
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (slow), duration_cap→`<=27.0 yr (27 yr)` (slow), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (slow), shifts_per_day→`1 shift` (slow), quarry_benches→`1 bench (Dubray)` (G7), climate_and_nile→`arid + seasonal Nile` (slow), draft_animals→`zero oxen/elephants` (slow), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-25-edge-ramp-rising-granite` (`06b-rosell-roig-rising-granite`)
- **Description:** Edge ramps for the blocks; the granite beams wait on the ground and are levered up with the building.
- **Assumption Deviations from strict W1a (2):** extra_tech=unpreserved_bronze_age_wood_rope, novel:rising_beams
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G6,G7), shifts_per_day→`1 shift` (G6,G7), quarry_benches→`1 bench (Dubray)` (G6,G7), climate_and_nile→`arid + seasonal Nile` (G6,G7), draft_animals→`zero oxen/elephants` (G6,G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-25-engineer-long-channel-repaired` (`p2-engineer-ramp-into-summit-repaired`)
- **Description:** Friction-held south ramp (tan 0.115) to 65 m for four fifths of the volume and all chamber beams; one open helical channel left in the masonry, entered at ground level on the west face, serves everything above 65 m; the ramp is then taken down and its wall stone becomes upper core. Last ten courses by levers from timber staging.
- **Assumption Deviations from strict W1a (3):** quarry_benches=3 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:ramp_stone_becomes_upper_core
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G6,G7), shifts_per_day→`1 shift` (G2,G6,G7), quarry_benches→`1 bench (Dubray)` (G2,G6,G7), climate_and_nile→`arid + seasonal Nile` (G2,G6,G7), draft_animals→`zero oxen/elephants` (G2,G6,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-25-human-counterweights-repaired` (`agent1-blind-balanced-funicular-v6-repaired`)
- **Description:** Simulator v2.4 hardened blind first-principles 3-phase hybrid for arid 2560 BCE Giza: a 43 m Rankine-safe dressed-stone South straight ramp (5 up / 1 down x 5.7 m, 9.4%, Courses 1-50), 8 living-weight flank funicular tracks on South+East (4 perched on the 43 m South ramp + 4 ground-fed on East, Courses 51-90, z=71.1 m, timber ~32.5k <= 35k m3, 18 MPa rope FoS=2.15, crest anchor FoS>=2.75, cross-beam FoS=3.78), a 4-face 10.5% integrated edge ramp (Courses 91-210, Course-184 vertical pitch 2.91 m >= 2.50 m), and a 75 t 14% South core counterweight spine (22x100 mm hawsers, paired 0.40 m2 cedar cross-beams, 18 MPa FoS=1.93, beam FoS=2.54) within W1a workforce (25k) and 300 d/yr.
- **Assumption Deviations from strict W1a (5):** shifts_per_day=2, quarry_benches=4 (>2), extra_tech=unpreserved_bronze_age_wood_rope, novel:living_weight_counterweight_funicular_v6, novel:recessed_south_core_megalith_spine_v6
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G6,G7), shifts_per_day→`1 shift` (G6,G7), quarry_benches→`1 bench (Dubray)` (G6,G7), climate_and_nile→`arid + seasonal Nile` (G6,G7), draft_animals→`zero oxen/elephants` (G6,G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-25-rosell-roig-edge-ramp-repaired` (`06b-rosell-roig-steelman-repaired`)
- **Description:** Steelmanned Rosell Roig (2025/2026) IER: 4-channel helical edge-integrated ramp for bulk masonry + Grand Gallery counterweight handover for 60 t granite beams.
- **Assumption Deviations from strict W1a (1):** extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G2,G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G2,G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G2,G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G2,G6,G7), shifts_per_day→`1 shift` (G2,G6,G7), quarry_benches→`1 bench (Dubray)` (G2,G6,G7), climate_and_nile→`arid + seasonal Nile` (G2,G6,G7), draft_animals→`zero oxen/elephants` (G2,G6,G7), labor_regime→`coerced_slaves` (G2,G6,G7)

### `2026-12-25-steep-ramp-rolling-blocks` (`p2-engineer-steep-ramp-and-edge-channel-rolling`)
- **Description:** Blocks are made round with wood and rolled up one steep, straight stone ramp on the south side; granite goes up on sledges; levers for the tip.
- **Assumption Deviations from strict W1a (2):** quarry_benches=5 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** None
- **Tightening Ratchet — Breaks or Drops <50%:** baseline→`as_submitted` (G6,G7), duration_cap→`<=27.0 yr (27 yr)` (G6,G7), duration_cap→`<=20.0 yr (20 yr)` (G6,G7), calendar_and_shift→`300 d/yr x 8.5 h` (G6,G7), shifts_per_day→`1 shift` (G6,G7), quarry_benches→`1 bench (Dubray)` (G6,G7), climate_and_nile→`arid + seasonal Nile` (G6,G7), draft_animals→`zero oxen/elephants` (G6,G7), labor_regime→`coerced_slaves` (G6,G7)

### `2026-12-25-steep-ramp-two-roads` (`p2-engineer-steep-ramp-two-roads`)
- **Description:** One steep stone ramp; at its head two open roads for as long as both fit, then one, then levers for the tip.
- **Assumption Deviations from strict W1a (2):** quarry_benches=5 (>2), extra_tech=unpreserved_bronze_age_wood_rope
- **Tightening Ratchet — Survives (≥50% on-time):** duration_cap→`<=27.0 yr (27 yr)` (90%), calendar_and_shift→`300 d/yr x 8.5 h` (90%), shifts_per_day→`1 shift` (90%), climate_and_nile→`arid + seasonal Nile` (90%), draft_animals→`zero oxen/elephants` (90%)
- **Tightening Ratchet — Breaks or Drops <50%:** duration_cap→`<=20.0 yr (20 yr)` (slow), quarry_benches→`1 bench (Dubray)` (G7), labor_regime→`coerced_slaves` (G6,G7)
