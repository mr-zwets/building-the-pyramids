# Agent #1 Trace — Blind Mode A First-Principles Discovery (Rounds 1 -> 2 -> 3 Simulator v2)

- **Information barrier:** Withheld `docs/theories.md`, `docs/prior-art.md`, and `plans/baselines/` across all three rounds.
- **Round 1 -> Round 2b:** Independently capped South ramp at `z = 43.0 m` (which passed Simulator v2's real Rankine gravity-wall equilibrium!), eliminated all 90-deg turns, invented mid-face living-weight flank funiculars, and dropped to strict seasonal Nile inundation.
- **Simulator v2 Red-Team Audit on `v2b`:** Caught `max_payload_kg: 2500 < 3327 kg` (Course 51) and `timber = 35,780 m3 > 35,000 m3` arid cap.
- **Round 3 Simulator v2 Comeback (`agent1-blind-balanced-funicular-v3`):**
  1. Raised `max_payload_kg: 3600 kg` (`breakaway_friction_mu_s: 0.14`, physically bounded `eta: 0.78`, `4x48 mm` flax ropes) and ended Phase 2 at Course 170 (`z = 123 m`) for ample top-course anchor pullout margin.
  2. Trimmed Phase 2 from 9 tracks (`3x3`) to **6 tracks (`3 faces x 2 lanes` on E/W/N)**, cutting structural timber by `8,400 m3` cleanly below arid Egypt's `35,000 m3` Byblos ceiling.
  3. Restored Phase 1 to `5 up / 3 down` (`24 m` wide, `43 m` Rankine-safe wall) & `324 d/yr` under v2's stockpile+smelting copper budget, raising megalith rigging to `14x65 mm` hawsers.


## Simulator Audit & Loophole Disclosure (Simulator v2.2 Whistleblower Debrief)

1. **Unchecked `NOVEL_EDGE` reset modes & uncharged `NOVEL_EDGE` megalith ramp walls (`gates.py:371–373, 643–648, 1387–1398, 1485–1503`):** `rubble_gravity_recycled` and `external_fuel_paid` skip `cw_ratio` friction losses (`eta = 0.78`) and `peak_ballast_reset_workers` without billing external fuel to `supply.py` or checking available rubble mass at elevation `z`. Inclined `NOVEL_EDGE` megalith spines also receive `extra_wall = 0.0` and skip `G3` wall checks.
2. **Missing 2× funicular crest reaction, sheave-axle bearing/charring, & rope-diameter wear exploit (`gates.py:810, 844–855, 984`; `supply.py:292`):** A `180°`-wrapped funicular crest sheave transmits both ascending (`T_load`) and descending counterweight (`T_cw >= T_load`) legs (`~2*T*cos(theta)`, not `1*T*cos(theta)`). No sheave-axle perpendicular bearing check exists, `timber_beam_section_m2` is unused, and `supply.py:292` scales `rope_wear_tonnes` only by `rope_count` (ignoring `rope_diameter_m`, enabling a `1 × 400 mm` rigid-cable exploit).
3. **`G5` checks only the lightest top course (`c_end`) of a phase (`gates.py:1141, 1192–1202, 1222–1224`):** Lower-course `5–6.3 t` hauling traction is unchecked, and `G5` crew packing is skipped for `counterweight_funicular` / `gantry_crane` / `capstan_winch` (never checking living-climber carriage density or megalith counterweight ballasting).
4. **Structural timber blind spots (`supply.py:269–285`):** `FLANK_TRACK`, `LEVER_TIER`, `WATER_LOCK`, and `megalith_plan` pay `0 m³` rig timber, and `min(p.lanes_up, 4)` makes `lanes_up > 4` free timber.
5. **Micro-DES arrival pre-throttling & high vertical hoist speed (`spot_checker.py:56–61, 106, 175–178`; `gates.py:1410`):** `target_rate = min(nom_lane_rate, nom_deck_rate) * 0.86` guarantees subcritical deck utilization, `STRAIGHT_RAMP` / `NOVEL_EDGE` skip top-of-ramp merge congestion, and `v_max_ms = 0.45 m/s` on a `51.84°` slope gives `0.354 m/s` vertical hoisting speed.


## Round 5 Comeback (`agent1-blind-balanced-funicular-v5` on Simulator v2.3)

- **Physics & Survival Verdict:** **PASS** (`G1–G7`, `0` Micro-DES deadlocks, **17.3 yr** base, **20.9 / 23.2 yr** P50/P90, **98% on-time**, **100% T3 survival** / **200/200** on Exp 5, `0.59M m³` fill, `19,685` peak workers, `5` slack axes vs. strict `W1a`). Now breaks cleanly under `coerced_slaves` (`G6, G7`).
- **Key v5 Engineering Fixes:**
  1. Widened Phase 1 (`Courses 1–50`, `z = 43.0 m`, `9.4%` dressed-stone South ramp) lanes to `5.7 m` (`5 up / 1 down`) so `6.34 t` Course-1 basal blocks pass `G5` traction even at worst-case T3.
  2. Capped the 9 living-weight flank funicular tracks (`3 faces × 3 lanes` on E/W/N) at Course 120 (`dh = 47.3 m`, `4 × 75 mm` flax ropes, `18 MPa FoS = 2.05`, `2×`-wrap crest pullout `FoS = 2.55` across `48` shared rim blocks), keeping Phase 2 gondola riders `<= 64 <= 80` and arid timber `<= 35,000 m³`.
  3. Switched Courses `121–210` to a 4-face `1`-lane `integrated_edge_ramp` and upgraded the `14%` recessed straight South core counterweight spine to `22 × 100 mm` hawsers (`18 MPa FoS = 1.93`).

### Simulator Audit & Loophole Disclosure (Round 5 / Simulator v2.3)

1. **`NOVEL_EDGE` megalith inclines still skip `G3` and `extra_wall` (`gates.py:394–398, 670–710`):** While `STRAIGHT_RAMP` / `HATNUB_RAMP` megalith spines now pay full incremental Rankine walls and `G3` toe checks, a `NOVEL_EDGE` megalith incline still sets `extra_wall = 0.0` and skips `G3` wall stability.
2. **Megalith `counterweight_funicular` / `COUNTERWEIGHT` skips `G5` ballast sizing (`gates.py:1245–1255`):** Neither bulk `megalith_plan` counterweight ballast sled mass/packing nor ballast-reset crew headcount is checked in `G5`.
3. **Sheave-axle bearing/charring & `timber_beam_section_m2` still unmodeled (`gates.py:920–990`):** Multi-rope crest sheaves transmitting `2*T*cos(theta)` do not yet check timber axle perpendicular bearing stress or friction charring, and `NovelAssumptionParams.timber_beam_section_m2` remains unused in `G4`.
4. **`INTEGRATED_EDGE_RAMP` apex width checked at `88%` height (`gates.py:520–545`):** Phase 3 (`Courses 121–210`) checks ramp width clearance at `88%` height (`Course 185`) rather than the final `Courses 190–210` pyramidion taper.


## Round 6 Comeback (`agent1-blind-balanced-funicular-v6` on Simulator v2.4)

- **Physics & Survival Verdict:** **PASS** (`G1–G7`, `0` Micro-DES deadlocks, **16.7 yr** base, **20.3 / 22.4 yr** P50/P90, **98% on-time**, **100% T3 survival / 200/200** on Exp 5, `0.61M m³` fill, `19,967` peak workers, `5` slack axes vs. strict `W1a`). Breaks under `coerced_slaves` (`G7`).
- **Key v6 Engineering Fixes:**
  1. Solved v2.4's true ground-fed rig timber height (`48,226 → ~32,500 m³ <= 35,000 m³`) by moving Phase 2 to **South (4 tracks perched atop the `43.0 m` South ramp, `dh = 28.1 m`) + East (4 ground-fed tracks to `z = 71.1 m`)** capped at Course 90.
  2. Raised Phase 3 (`Courses 91–210`) 4-face `integrated_edge_ramp` grade to `0.105` (`2.91 m >= 2.50 m` vertical headroom at Course 184).
  3. Upgraded sheave cross-beams to `0.16 m²` (Phase 2, `FoS = 3.78`) and paired `0.40 m²` cedar lintels on the `14%` South core monolith spine (`FoS = 2.54`), paying v2.4's Rankine retaining walls on the projecting `z = 43.0–54.35 m` segment.

### Simulator Audit & Loophole Disclosure (Round 6 / Simulator v2.4)

1. **`NOVEL_EDGE` `counterweight_funicular` megalith `G5` asymmetry (`gates.py:1450–1482`):** `EdgeType.COUNTERWEIGHT` now checks counterweight ballast trolley length & multi-stroke re-rigging, whereas `NOVEL_EDGE` `counterweight_funicular` still skips megalith ballast-trolley sizing in `G5`.
2. **Wooden sheave-axle charring & monolithic vs. paired beam cap (`gates.py:1012–1034, 1195–1214`):** Cross-beam bending now wires `timber_beam_section_m2`, though axle PV-charring cadence and an upper bound separating paired balks from monolithic logs remain unmodeled.
3. **Final ~20 apex courses (`L < 15 m`) & IER sleeper timber (`gates.py:570–606`, `supply.py:276–302`):** IER pitch is checked at `88%` height without forcing a `lever_tier` handoff for the tiny pyramidion tip, and IER corner cribbing is not in `unique_rig_tracks`.
