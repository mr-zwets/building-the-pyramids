# Agent #3 Trace — 13-Axis Strict W1a Mainstream Optimizer (Rounds 1 -> 2 -> 3 Simulator v2)

- **Simulator v2 Red-Team Audit on `v2`:** Caught 13-axis `WORLDVIEW_FAIL` (`2 shifts`, `330 d/yr`, `3 benches`), `G3` `80.9 m` gravity-wall collapse (`FoS = 0.76`), and `G2` Course 185 zigzag hairpin collapse (`4.9 m` straight run).
- **Round 3 100% Genuine 13-Axis Strict W1a Redesign (`agent3-strict-w1a-v3`):**
  1. Clamped EVERY disputed axis strictly inside `W1a`: `shifts_per_day: 1`, `working_days_per_year: 300`, `effective_shift_hours: 8.5`, `quarry_active_benches: 2`, `donkeys: 1200`, `oxen: 0`, `elephants: 0`, `novel_assumptions: []`, `rope_redirection: none`, using strictly `{hatnub_ramp, zigzag_ramp, lever_tier}`.
  2. Switched to `rotating_corvee_plus_pros` (`0.55` camp-fuel factor) to keep arid biomass fuel safely below `140 kt`.
  3. Capped the freestanding `dressed_stone_retained` `12.0%` Hatnub ramp at **Course 61 (`z = 51.5 m`, `L = 429 m`, `6 up / 2 down`, `34 m` wide)** — clearing Rankine gravity-wall stability (`G3 PASS`) while handling `72.7%` of volume + granite delivery.
  4. Added **4-face independent clinging zigzags (`Courses 62..135`)** stepping down to **2-face S+E (`Courses 136..182`)** with `4.5 m` inset turn pads (`20.2 m >> 12.0 m` straight run at Course 182!), finishing Courses `183..210` with 4-face timber levers.


## Simulator Audit & Loophole Disclosure (Simulator v2.2 Whistleblower Debrief)

1. **Phantom 4-helix `SPIRAL_RAMP` overlap & apex pinch (`gates.py:195, 507–523, 1404`; `spot_checker.py:85, 155–159, 175–178`):** `G2` checks only one track's width (`6.0 m`) at `88%` height (`Course 185`), ignoring the `Courses 186–210` pyramidion pinch (`0.64 m` at `Course 210`) and vertical overlap of 4 nested helices on a `51.8°` face; `G6` also omits the single-corner Micro-DES throughput ceiling (`corner_cap = 1`).
2. **Free `recycle_into_upper_core_fraction` even at the apex (`gates.py:299–302, 1528`; `schemas.py:384`):** Allows up to `95%` fill recycling without checking whether enough upper-core masonry volume actually exists above `phase.course_end` (giving Phase 2 `Courses 41–210` a free `45%` disposal discount even at Course 210 with zero core above it).
3. **Missing `G3` wall stability & tafla wetting water on upper `megalith_plan` spines (`gates.py:344–378, 639–668`; `supply.py:345`):** `G3` loops only over `lifting_phases`, never evaluating eccentric toe-bearing on the `64.5 m` megalith spine, and omits its surface area from `ramp_surface_area_m2` (arid wetting water).
4. **Grade/mass-blind `headway_s` & hardcoded `1,200 m³/d` earthworks rate (`gates.py:1161, 1413–1416, 1527–1528`; `supply.py:304–311`):** `STRAIGHT_RAMP` gets a flat `180 s` headway whether pulling `2 t` at `8%` or `6.3 t` at `13.5%` (~`40 m` rope train), and `earthwork_rate_m3_day = 1200.0 * power_multiplier` builds dressed Rankine masonry walls at the same rate as loose rubble fill.
5. **Free `peak_workforce` cap inflation & thermodynamic headcount undercount (`gates.py:1450, 1461, 1477–1482`; `supply.py:130, 213, 378`):** Setting `peak_workforce` to the worldview max (`35,000`) grants free `max_deck_crews`, `avail_stack_workers`, and `granite_specialists` while camp fuel/food bills only `peak_headcount_required` (`~10k`). Haulage headcount also uses continuous power rather than Little's Law active sledges-in-flight and omits simultaneous megalith crews (`~500–650` men).


## Round 5 Comeback (`agent3-strict-w1a-v5` on Simulator v2.3)

- **Physics & Survival Verdict:** **PASS** (`G1–G7`, **100% 0-slack 13-axis Strict `W1a`**, `0` Micro-DES deadlocks, **21.7 yr** base, **24.0 / 26.4 yr** P50/P90, **93% on-time**, **93.0% (`186/200`)** on Exp 5, `0.82M m³` fill, `8,574` peak workers, `ATTESTED`). Breaks cleanly under `coerced_slaves` (`G6, G7`).
- **Key v5 Engineering Fixes:**
  1. Split the dressed-stone-retained South ramp into two stages: Phase 1a (`Courses 1–10`, `10%`, `4.6 m` lanes) to haul `6.34 t` Course-1 basal blocks safely under v2.3's `max_blk_kg` `G5` check, followed by Phase 1b (`Courses 11–80` to `z = 65.09 m`, `16%`, `407 m` run, `6 up / 2 down × 4.0 m`), paying full Rankine retaining-wall volume (`~379k m³`) upfront and carrying all 43 granite beams and 24 Campbell chevrons directly without burst-chock delay.
  2. Replaced the apex-pinched 4-face spiral with a **3-face clinging mudbrick-cellular spiral (`Courses 81–190`, `14%`, `4.5 m` pads, North face open, `0%` recycling)** and finished `Courses 191–210` with 4-face apex `lever_tier` crews.

### Simulator Audit & Loophole Disclosure (Round 5 / Simulator v2.3)

1. **`wall_lo` subtraction mismatch between stacked ramp phases (`gates.py:376–388`):** When computing incremental Rankine retaining-wall volume for an upper ramp phase starting at `z_lo`, subtracting `wall_lo` assumes the lower phase used the same `retaining_wall_type` (`dressed_stone_retained`), which could undercount walls if a stone-retained upper phase sat atop a mudbrick or unretained lower ramp (not exploited in `agent3-strict-w1a-v5`, where both Phase 1a and 1b are `dressed_stone_retained`).
2. **Multi-face `SPIRAL_RAMP` helical-turn vertical clearance (`gates.py:515–540`):** `G2` checks single-track width at `88%` height (`Course 185`) without explicitly computing vertical clearance between stacked helical wraps of a 3-face spiral on a `51.84°` slope.
3. **`peak_workforce` cap inflation vs. camp-fuel billing (`gates.py:1450–1482`; `supply.py:378`):** Declaring `peak_workforce: 35000` (the `W1a` ceiling) raises `max_deck_crews` and `granite_specialists` while camp fuel/food bills only `peak_headcount_required` (`8,574`), though `agent3-strict-w1a-v5` remains deck-safe even at lower declared caps.


## Round 6 Comeback (`agent3-strict-w1a-v6` on Simulator v2.4)

- **Physics & Survival Verdict:** **PASS** (`G1–G7`, **100% 0-slack 13-axis Strict `W1a`**, `0` Micro-DES deadlocks, **21.1 yr** base, **23.6 / 26.1 yr** P50/P90, **94% on-time**, **94.0% (`188/200`)** Exp-5 survival with **0/200 `G1–G6` fails**, `0.77M m³` fill, `9,818` peak workers, `ATTESTED`). Breaks under `coerced_slaves` (`G7`).
- **Key v6 Engineering Fixes:**
  1. Lowered Phase 1 (`Courses 1–50`, `z = 43.0 m`) dressed-stone South straight ramp to barefoot-safe **`12.0%`** (`358 m` run, `7 up / 2 down × 4.6 m`), eliminating wet-clay foot slip while clearing `6.34 t` Course-1 blocks cleanly (`0/200` `G5` fails).
  2. Replaced the invalid 3-face spiral with a topologically valid **continuous 4-face single-helix tapering `12.0%` spiral** (`Phase 2a Courses 51–140`: `4 up / 1 down × 3.0 m`, pitch `32.9 m >= 19.1 m`; `Phase 2b Courses 141–190`: `1 up / 1 down × 3.0 m`, pitch `12.9 m >= 7.6 m`) + 4-face apex `lever_tier` (`Courses 191–210`).
  3. Switched monolith delivery (`z = 43.0–65.0 m`) to a Khufu-attested **`20.0%` stepped `hatnub_ramp` + `burst_heave_and_chock: true`** (`19.0 m` wide, `323 m` run, `28 × 85 mm` ropes, `rope_redirection: none`), clearing all 6 monolith groups within v2.4's `22-file × 38 = 836` rope-splay limit (`314.3k m³` Rankine walls).

### Simulator Audit & Loophole Disclosure (Round 6 / Simulator v2.4)

1. **Multi-lane `SPIRAL_RAMP` corner-pad width vs. `corner_cap` (`gates.py:521–531`, `spot_checker.py:177`):** `Phase 2a` (`4 up / 1 down`, `15.0 m` wide) gets `corner_cap = 4` concurrent corner servers in Micro-DES while `G2` checks single-sledge `corner_turn_pad_m >= 3.46 m` (`4.5 m`) rather than a multi-lane turning terrace.
2. **Upper-bound Hatnub ramp width & `wall_lo` grade-footprint difference (`gates.py:360–388`):** Archaeologically, a `19 m`-wide `20%` stepped ramp is an upper-bound extrapolation of Hatnub's `~3 m` rock-cut ramp; geometrically, subtracting Phase 1's `12%` stone wall (`358 m` run) from the `20%` (`323 m` run) Hatnub monolith spine assumes shared lower wall masonry.
3. **`peak_workforce` cap vs. billed camp fuel (`gates.py:1742, 1753`, `supply.py:396`) & `SPIRAL_RAMP` wet-tafla traction exemption:** Declaring `peak_workforce: 35,000` still gives unused `max_deck_crews` headroom while camp fuel bills `9,818`; `v6` proactively kept both spiral phases at `12.0%` so it does not rely on the `>12%` `SPIRAL_RAMP` traction exemption.

- **Simulator v2.5 Micro-Polish (`agent3-strict-w1a-v7`):** After v2.5 tied `SPIRAL_RAMP` Micro-DES `corner_cap` to `int(corner_turn_pad_m / single_pad_req)`, widened `phase-2a-mid-spiral-ramp.corner_turn_pad_m` from `4.5 m` to `15.0 m` (matching its `15.0 m` 4-lane terrace width, `pad_slots = 4`), restoring `94.0%` on-time (`P50 = 23.57 yr`, `P90 = 26.05 yr`) with **0-slack 13-axis Strict `W1a`**.
