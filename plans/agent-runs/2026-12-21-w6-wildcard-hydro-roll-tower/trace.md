# Agent #2 Trace — Wildcard W6 Out-of-the-Box Invention (Rounds 1 -> 2 -> 3 Simulator v2)

- **Mission:** Anti-overconformity pure invention avoiding traditional ramps, Houdin spirals, Scheuring Grand Gallery hoists, and Rosell Roig edge ramps.
- **Simulator v2 Red-Team Audit on `v2`:** Caught `max_payload_kg: 4000 < 6340 kg`, acacia wood-roller perpendicular crushing (`23.4 > 11.5 MPa`), steep `51.84-deg` masonry anchor pullout (`500 > 367 kN`), and kinematic flank cycle time (`25.2 yr`).
- **Round 3 Simulator v2 Comeback (`agent2-wildcard-v3`):**
  1. Upgraded Phase 1 cedar rolling-drum cradles to `max_payload_kg: 7500 kg` (`6x60 mm` hawsers) at `36.0 deg` (`grade = 0.727 < 0.80`), cutting track projection to `59.2 m`.
  2. Completely removed cylindrical wood rollers from Phase 2 & `megalith_plan`, switching all 43 granite beams to **wide flat twin-runner cedar sledges (`0.11 MPa << 11.5 MPa`)** over `wetted_tafla_sleepers`.
  3. Replaced the cantilevered `51.84-deg` hoist tower with **`36.5-deg` (`grade = 0.740 < 0.80`) recessed core-trough counterweight chases** anchored compressively into core masonry and bedrock drop-pits (zero outer-edge anchor pullout), running `2` shifts (`8.5 h x 310 d/yr`) to crush the kinematic round-trip floor.


## Simulator Audit & Loophole Disclosure (Simulator v2.2 Whistleblower Debrief)

1. **Why `coerced_slaves` (`power_multiplier = 0.68`) passed at `100%` (`gates.py:1438–1446`, `supply.py:136`):** `p_ratio = (central * labor_prof.power_multiplier) / (pick * labor_prof.power_multiplier)` cancels `labor_prof.power_multiplier` identically (`0.68 / 0.68 = 1.0`), giving zero pace slowdown on `t3_pace_mult` or kinematic hoist speed, while `supply.py:136` weights `power_multiplier` at only `15%` (`0.952×` quarry rate).
2. **Unmodeled `living_climbers` gondola size, stairway flux, & headcount sum (`gates.py:1389–1394, 1485–1503, 1570`):** Lifting `6.34 t` Course-1 blocks at `51.84°` (`mu_k = 0.14`) needs `~115–130` living humans on a single `3.4 m`-wide sled (`40–60` on `2.5 t` blocks) with far more than `90 s` boarding dwell and massive stairway flux on upper faces; `gates.py:1570` also takes `max(peak_stack_workers, peak_ballast_reset_workers)` instead of summing deck-setting + rigging + climbing crews.
3. **Micro-DES self-throttling & non-corner blindness (`spot_checker.py:56–75, 128–136, 177`):** `target_rate` throttles arrivals to `0.86 * min(lane, deck)`, preventing deadlocks on non-corner `NOVEL_EDGE` phases dumping `300+ blocks/day` onto `771 m²` upper decks, and quarry-to-base overland corridor congestion (`~400+` sledges/day) is unmodeled.
4. **`NOVEL_EDGE` free lanes, flat timber, free tafla water, & dead schema fields (`supply.py:271–284, 345`; `gates.py:210–215, 886`):** `min(p.lanes_up, 4)` caps timber at 4 lanes, ignores `lanes_down`, and bills a flat `2,800 m³` regardless of `43 m` vs `130 m` height. At `grade >= 0.80`, `NOVEL_EDGE` sets `ramp_surface_area_m2 = 0.0` (`0 m³/day` tafla-wetting water), and `timber_beam_section_m2` / `safety_factor_min` are unchecked in `G4`.
5. **Grand Gallery width (`2.09 m` vs `5.2 m`) & multi-track crest pullout (`gates.py:844–857, 1220–1221`):** `COUNTERWEIGHT` skips `G5` megalith ballasting/reset, and plans declare `corridor_width_m = 5.2 m` (King's Chamber width) whereas Khufu's actual Grand Gallery is `2.09 m` wide (`1.04 m` between benches — too narrow for `32 × 85 mm` parallel sheaves!). Bulk crest pullout also checks 1 track against `16` blocks without summing adjacent tracks sharing the same upper rim.


## Round 5 Comeback (`agent2-wildcard-v5` on Simulator v2.3)

- **Physics & Survival Verdict:** **PASS** (`G1–G7`, `W6` PASS, `0` Micro-DES deadlocks, **19.9 yr** base, **24.2 / 26.8 yr** P50/P90, **91% on-time**, **100% T3 survival** / **200/200** on Exp 5, `0.46M m³` fill, `15,018` peak workers, `7` slack axes vs. strict `W1a`). Breaks cleanly under `coerced_slaves` (`G6, G7`).
- **Key v5 Engineering Fixes:**
  1. Replaced the `32.2 m` cellular mudbrick lower ramp (which crushed at `FoS = 1.00 < 1.20` in v2.3) with a `dressed_stone_retained` South ramp to Course 50 (`z = 43.0 m`, `9.5%`, `4 up / 1 down × 5.2 m`, `G3 FoS >= 1.50`), handling `6.34 t` Course-1 blocks and King's Chamber granite handover cleanly.
  2. Tapered the 4-face `51.84°` living-ballast modular funiculars (`8` tracks Courses `51–120` → `4` tracks Courses `121–180`, `<= 60` riders on `4.0 m` sleds, `4 × 70 mm` → `4 × 60 mm` ropes), passing v2.3's `2×`-wrap crest pullout, rider-sled packing, realistic `0.18 m/s` vertical hoist cap, and `<= 35,000 m³` arid timber cap.
  3. Solved the real **`2.09 m` Grand Gallery** sheave-packing wall by pairing a **`3.5 m` internal core-spine monolith slipway** (`grade = 0.14`, `8°`) with **`21 × 110 mm` hawsers** packed across 3 staggered tiers inside the `2.09 m` Grand Gallery (`1.694 m <= 1.777 m`, worst-case `18 MPa / 72 t FoS = 1.54`).

### Simulator Audit & Loophole Disclosure (Round 5 / Simulator v2.3)

1. **`megalith_plan` `COUNTERWEIGHT` still skips `G5` ballast/reset sizing (`gates.py:1245–1255`):** The Grand Gallery counterweight ballast mass, sled packing inside the `2.09 m` gallery (`1.04 m` between benches), and ballast-reset time/crews are not checked in `G5`.
2. **Zero transition downtime on same-face lane tapering (`gates.py:1555–1570`):** Stepping `phase-2` (`8` tracks) → `phase-3` (`4` tracks) on identical `active_faces` and `edge_type` incurs `0.00 yr` rigging-reconfiguration downtime.
3. **`NOVEL_EDGE` tafla wetting area heuristic (`gates.py:210–225`):** While v2.3 now charges `NOVEL_EDGE` track wetting area (`n_tracks * lane_width * dh/sin(theta)`), it uses a uniform film assumption without checking steep-slope (`51.84°`) water runoff loss.


## Round 6 Comeback (`agent2-wildcard-v6` on Simulator v2.4)

- **Physics & Survival Verdict:** **PASS** (`G1–G7`, `W6` PASS, `0` Micro-DES deadlocks, **20.6 yr** base, **24.3 / 27.0 yr** P50/P90, **89% on-time**, **100% T3 survival / 200/200** on Exp 5, `0.63M m³` fill, `14,491` peak workers, `7` slack axes vs. strict `W1a`). Breaks under `coerced_slaves` (`G6, G7`).
- **Key v6 Engineering Fixes:**
  1. Solved v2.4's 3D internal slipway geometry check by raising the dressed-stone South ramp to **Course 65 (`handover_elevation_m = 54.09 m`, `11.5%`, `470 m` run, `G3 FoS = 1.50`)** so the `8.25°` (`grade = 0.145`) internal core-spine slipway genuinely reaches **`z = 64.66 m >= 64.5 m`** inside the `72.9 m` pyramid half-deck — clearing `21 × 110 mm` 3-tier Grand Gallery sheaves at `18 MPa / 72 t` (`FoS = 1.52`), cross-beam cedar bending (`FoS = 3.11`), and counterweight trolley length (`15.2 m <= 30.36 m`).
  2. Cut true ground-fed arid timber to **`~30,070 m³ <= 35,000 m³`** using 6 Phase-2 funicular tracks (`3` perched atop the `54.09 m` South ramp + `3` ground-fed West, Courses `66–118`) plus `0 m³`-timber perimeter `lever_tier` shadoof-derricks (`Courses 119–210`).

### Simulator Audit & Loophole Disclosure (Round 6 / Simulator v2.4)

1. **Grand Gallery intermittent ballast-loading crew (`gates.py:1450–1479`):** Trolley length and multi-stroke re-rigging days are now checked, while intermittent ballast-loading headcount for the 1 beam per 2.5–4 days lift is not added to `peak_ballast_reset_workers`.
2. **Upper-core recycling fraction vs. local remaining core:** Phase 1's `0.80` recycling flag is automatically capped in v2.3+ by `0.30 * rem_upper_core` in `gates.py:314`, keeping disposed spoil honest (`~0.114M m³` local vs `~0.44M m³` capped).
3. **Steep-slope (`51.84°`) tafla runoff vs. film evaporation (`gates.py:224–226`):** `NOVEL_EDGE` now pays full ground-fed tafla wetting area per face, though steep-rail water runoff loss is not separated from flat evaporation.

- **Simulator v2.6 `LEVER_TIER` Fix (`agent2-wildcard-v7`):** After v2.6 fixed `LEVER_TIER` `perim_slots` (`len(active_faces)`), 2-shift staffing division, and simultaneous step-relay headcount billing, updated `phase-3-upper-shadoof-derricks` to all 4 faces (`Courses 145–210`), extended Phase 2 funicular to Course 144 (`~32.8k <= 35k m³` timber, `anchor_fos = 1.80`), and switched to `rotating_corvee_plus_pros` (`~94 kt << 140 kt` arid fuel, dropping `permanent_professionals` slack to `6` W1a deviations while preserving `200/200` Exp-5 survival).
