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
