# Human Civil / Geotechnical / Heavy-Rigging Engineer Review Sheet

> **Start with the shorter [engine review package](engine-review-package.md)**: it covers the assumptions that decide
> the current results. This sheet covers older rules in more depth.
>
> **Status: ready to send; no human has reviewed it yet.** Neutrality was checked by an AI agent
> (2026-12-21; changes listed at the end). Code references were refreshed on 2026-12-22 after
> `gates.py` was split into one file per gate. Numbers inside
> the "too strict / too lenient" cases were written by AI agents and mostly carry no source; they are
> prompts for your judgement, not facts. Items marked `[unsourced]` especially.
> **How to use this sheet:** This document is only an index to help a practicing civil,
> geotechnical, or heavy-rigging engineer focus a 30–60 minute review. Whenever possible, **please
> read the actual Python code directly** in
> [g2_geometry.py](../src/pyramids/engine1/g2_geometry.py) (clearance),
> [g4_rigging.py](../src/pyramids/engine1/g4_rigging.py) (ropes and wood),
> [g5_traction.py](../src/pyramids/engine1/g5_traction.py) (hauling) and
> [src/pyramids/engine2/supply.py](../src/pyramids/engine2/supply.py) rather than relying on our
> summaries.

**Why we are asking for a human review:** An automated rule-ablation audit
([reports/rule-ablation-audit.md](../reports/rule-ablation-audit.md)) and constant-sensitivity audit
([docs/contested-constants.md](contested-constants.md)) showed that 9 categorical rules added in
commit `e02a15b` (`v3.2`) account for `16/23` blocking rules on unconventional Khufu plans vs.
`1/14` on attested plans, and that none of the 9 cite a published engineering source. Because the
same AI workflow both wrote and audited those rules, we need a real human domain engineer to judge
whether each rule and constant is physically sound, too strict, or too lenient.

---

## Part A — The 9 `v3.2` Categorical Rules (`src/pyramids/engine1/`)

For each rule, we give the exact code condition, what it currently blocks, **both** the case that
it is too strict and the case that it is too lenient, and space for your verdict.

### 1. `R13` — Bulk Step-Lever Tread Width (`g2_geometry.py:278`)
- **Code condition:** Below `80%` monument height (`z < 117 m` on Khufu), `LEVER_TIER` fails if
  `min_step_w < max(1.05, 0.90 * max_blk_d)` where `min_step_w = course_height / tan(slope_deg)`.
- **Currently blocks:** `07-herodotus-levers-only`, `wildcard-herodotus-isler-steelman-v1`,
  `wildcard-wind-treadwheel-v1`, `2026-12-21-w6-wildcard-hydro-roll-tower` (Khufu Courses 10–50 have
  `0.51–0.70 m` treads vs. `1.1–1.4 m` blocks).
- **Case it is TOO STRICT:** Builders could omit outer backing blocks temporarily to create wider
  working ledges (`2–3` courses wide, as Isler 1985 proposed), or build removable cantilevered
  timber staging/cribbing off the stepped core rather than balancing on a single raw `0.58 m` course
  tread.
- **Case it is TOO LENIENT:** Even a `1.05 m` tread leaves almost no room behind a `1.2 m` block for
  a 14-man lever crew, timber cribbing, and safe footing at `40–100 m` elevation without heavy
  engineered scaffolding (which isn't billed in timber or time).
- **Your verdict:** `[ ] Keep   [ ] Relax to ___ m   [ ] Make conditional on scaffolding timber   [ ] Remove`

### 2. `R14` — Summit-Cap Step-Lever Tread Floor (`g2_geometry.py:284`)
- **Code condition:** Above `80%` monument height (`z >= 117 m`), `LEVER_TIER` fails if
  `min_step_w < 0.35 m`.
- **Currently decides:** Top failure driver for Strict `W1a` (`agent3-strict-w1a-v7`) under `±25%`
  constant perturbation (moving `0.80` or `0.35` flips the verdict).
- **Case it is TOO STRICT:** The `80%` height cutoff and `0.35 m` floor are arbitrary; near the apex
  (`side <= 27 m`), timber cribbing spans across the entire summit deck rather than relying on a
  single peripheral step tread.
- **Case it is TOO LENIENT:** Exempting the entire top `20%` (`~29 m` vertical rise, `~25` courses)
  from real scaffolding timber, wind-load, and rigging checks lets plans hand-wave the hardest,
  most exposed summit lift.
- **Your verdict:** `[ ] Keep   [ ] Replace with summit-deck area check   [ ] Remove`

### 3. `R21` — Grand Gallery 3D Handover Elevation (`g2_geometry.py:376`)
- **Code condition:** If `site.has_grand_gallery` and `meg.elevation_z_m > 45.0` and
  `mp.handover_elevation_m < 41.5`, `COUNTERWEIGHT` fails.
- **Currently blocks:** `wildcard-stealth-zero-trace-v1` (`21.3 m`),
  `wildcard-desert-minimalist-v1` (`22.9 m`), `12-w4-cast-geopolymer-core` (`0.0 m`).
- **Case it is TOO STRICT:** Hardcodes a Khufu-specific elevation (`41.5 m`) inside the general
  engine (violating site-independence), and does not model a multi-stage hoist or North-face
  Ascending Passage feed starting at `z = 21.3 m` to reach `42.9 m` first before a second stage to
  `64.5 m`.
- **Case it is TOO LENIENT:** Even at `handover_elevation_m = 43.0 m`, the simulator still allows
  the Grand Gallery (`z = 21.3–42.9 m`, terminating at the King's Chamber floor) to pull an upper
  slipway up to `64.5 m` without checking 3D rope routing through the Antechamber / granite
  portcullises or wall-abrasion clearance at the upper end of the gallery.
- **Your verdict:** `[ ] Keep (move 41.5 m into site.yaml)   [ ] Allow 2-stage lift   [ ] Tighten 3D routing   [ ] Remove`

### 4. `R36` — Steep-Incline `N-1` Rope Snap Redundancy (`g4_rigging.py:154`)
- **Code condition:** On non-hardened bulk phases with `grade > 0.15`, `(rope_count - 1)` surviving
  ropes must hold steady static load (`n_minus_1_fos >= 1.0`).
- **Currently decides:** Blocks `1`-rope or barely-sized `2`-rope steep ramps (`> 15%`); prevents
  running `2 × 45 mm` hawsers at zero redundancy on steep grades.
- **Case it is TOO STRICT:** Static chocking/wedging crews or staggered wooden brake-posts could
  arrest a slow-moving sledge even if one of two parallel lines parted; ancient work gangs did not
  necessarily design to modern `N-1` industrial wire-rope safety codes.
- **Case it is TOO LENIENT:** When one of `N` plant-fiber ropes snaps under load, dynamic shock
  redistribution onto the remaining `N-1` ropes is `~1.5–2.0×` static tension — so `FoS >= 1.0`
  static still permits progressive unzipping failure on a steep occupied ramp.
- **Your verdict:** `[ ] Keep (FoS >= 1.0)   [ ] Tighten to dynamic FoS >= ___   [ ] Remove`

### 5. `R37` — Bulk Wood-Roller Hertzian Crushing (`g4_rigging.py:174`)
- **Code condition:** On `lubricant == "rolling_wood"` (`max_blk_kg > 500`), line-contact Hertzian
  stress `p0 = sqrt((2.0 * m*g*cos θ / (n_roll * w)) * 1.5e9 / (pi * 0.08 * (1 - 0.35^2)))` must
  satisfy `acacia_perp_pa / p0 >= 1.15` (`11.5 MPa` Bronze Age; `15.5 MPa` Roman oak).
- **Currently blocks:** `wildcard-stealth-zero-trace-v1`, `wildcard-desert-minimalist-v1`,
  `wildcard-herodotus-isler-steelman-v1`, `wildcard-wind-treadwheel-v1` (and the same equation for megaliths
  blocks `800 t` Baalbek oak rollers at `22.9 MPa`).
- **Case it is TOO STRICT:** Real wood is elastoplastic perpendicular to grain — local fiber
  crushing widens the contact patch (`a` grows dramatically as surface fibers yield), reducing peak
  contact stress well below elastic Hertzian cylinder-on-plane theory. Using elastic `E = 1.5 GPa`,
  a small `r = 0.08 m` roller radius, and a `2.0×` uneven-sleeper multiplier may reject `2.5–6 t`
  blocks that actually roll fine on seasoned `20–25 cm` hardwood logs over timber trackways.
- **Case it is TOO LENIENT:** Ignores rolling-induced splitting/delamination across repeated cycles
  on rough-dressed quarry limestone, and assumes `n_roll = int(L / 0.45)` rollers stay evenly spaced
  without skewing or point-loading on stone irregularities.
- **Your verdict:** `[ ] Keep   [ ] Replace elastic Hertz with elastoplastic bearing (allowable = ___ MPa)   [ ] Adjust r / uneven factor   [ ] Remove`

### 6 & 9. `R64` & `R77` — Loose Wood Rollers Banned on Slopes `> 10%` (`g5_traction.py:114, 296`)
- **Code condition:** For non-hardened tech, `lubricant == "rolling_wood"` fails whenever
  `grade > 0.10` (both bulk phases `R64` and megalith plans `R77`).
- **Currently blocks:** `wildcard-stealth-zero-trace-v1` (`20%` & `127%`),
  `wildcard-desert-minimalist-v1` (`16%` & `22%`), `wildcard-herodotus-isler-steelman-v1` (`127%`),
  `wildcard-wind-treadwheel-v1` (`127%`), `09-green-sahara-elephants` (`127%`).
- **Case it is TOO STRICT:** While loose rollers clearly cannot sit on a `51.84°` (`127%`) face,
  what about moderate ramps (`10–16%`) using captive timber cradles/grooved sleepers, wedged
  chocks, or rope-held rollers? A hard `10%` cliff assumes zero chocking or roller-restraint rigging.
- **Case it is TOO LENIENT:** Even on `6–10%` grades, `sin θ` already exceeds rolling resistance on
  hard timber tracks (`μ_r ≈ 0.04–0.08`), creating serious downhill runaway and roller-skew hazards
  in narrow stone corridors unless positive continuous restraint is engineered.
- **Your verdict:** `[ ] Keep at 10%   [ ] Change cap to ___%   [ ] Distinguish captive vs loose rollers   [ ] Remove`

### 7. `R72` — No Un-Redirected Human Hauling on `> 25%` Flank Tracks (`g5_traction.py:214`)
- **Code condition:** On `FLANK_TRACK` or `ROLLING_CRADLE` with `grade > 0.25`, `human_gang` fails
  if `rope_redirection == "none"`.
- **Currently blocks:** `wildcard-herodotus-isler-steelman-v1`, `wildcard-wind-treadwheel-v1`,
  `09-green-sahara-elephants` (all ran `ROLLING_CRADLE` on the `51.84°` face with `none`).
- **Case it is TOO STRICT:** Parry's rolling-cradle hypothesis uses stepped timber tracks or
  flanking staircases (like Hatnub's ramp, `≈ 29%` per Gourdon et al. 2020, with flanking stairs) where crews stand on steps rather than the
  smooth sloped rail, or pull from the upper course without a formal rotating sheave.
- **Case it is TOO LENIENT:** Even with flanking steps, pulling `2.5–3.8 t` blocks up a `51.84°`
  slope requires `~20–30 kN` (`~105–160` haulers), which cannot stand along flanking steps without a
  massive staircase structure (unbilled in earthworks/timber).
- **Your verdict:** `[ ] Keep   [ ] Allow stepped flanks (with billed stairs)   [ ] Remove`

### 8. `R73` — Top-Deck Hauler Crowding for Crest-Redirected Flank Hoists (`g5_traction.py:244`)
- **Code condition:** When `FLANK_TRACK` / `ROLLING_CRADLE` (`grade > 0.25`) uses crest rope
  redirection, concurrent deck haulers (`req_team × lanes × faces`) at the 88th-percentile course
  must be `<= 0.35 * deck_area` AND rope-train length `<= 0.85 * deck_side`.
- **Currently blocks:** `wildcard-stealth-zero-trace-v1` (`633 > 270` deck workers at Course 184).
- **Case it is TOO STRICT:** Haulers do not have to stand on the top deck. In Franz Löhner's
  face-track model they walk *down* parallel tracks on the same face over a fixed turning block
  (`docs/theories.md` §4.3), or they could pull from ground level via a return deflection beam,
  bypassing top-deck crowding.
- **Case it is TOO LENIENT:** Checking only the 88th-percentile course (`Course 184`, `27.8 m` side)
  ignores Courses `185–210`, where deck area shrinks from `773 m²` to `< 100 m²`, and ignores
  simultaneous stone-setting crews occupying the same top deck.
- **Your verdict:** `[ ] Keep (top-deck pull only)   [ ] Allow opposite-face / ground return path   [ ] Check higher courses   [ ] Remove`

---

## Part B — The 7 Highest-Leverage Unsourced Constants (`docs/contested-constants.md`)

Please suggest realistic `[low, central, high]` engineering ranges (or better physical formulas):

| # | Parameter & Code Location | Current Value | Case Too Strict vs. Too Lenient | Your Range `[low, central, high]` |
|---|---|---|---|---|
| **1** | **Plant-fiber rope derating** (`gate_common.py::_rope_derating_factor`) | `0.70` (splice, sourced) × `0.78` (bend) × `0.84` (wear) = **`0.46×`** | Too strict if fresh braided flax/halfa with large-radius sheaves; too lenient if wet/abrasive limestone dust + unequal sharing across 20+ parallel lines. | Combined factor: `[__, __, __]` |
| **2** | **Bronze-Age max rope diameter** (`g4_rigging.py:180, 441`) | **`110 mm`** (modelling limit) | Too strict: ship hawsers can be braided thicker; too lenient: the thickest Egyptian rope we can date is `64 mm` (Lucas 1948) or about `80 mm` (Hall 2025, undocumented), some 2,000 years younger, and `110 mm` rope has a large minimum bend radius. | Max practical `d`: `[__, __, __] mm` |
| **3** *(resolved in `v4.5`: one packing rule for both)* | **Hauler lane packing** (`g5_traction.py:264` vs. `521`) | **Bulk:** `28`/m width (`1.0 m` file × `28` ranks); **Megalith:** `~51`/m (`0.85 m` × `43`, the Djehutihotep scene) | Inconsistent between bulk & monoliths! Too strict on wide open aprons; too lenient if `> 20` ranks suffer phase-lag efficiency loss on long ropes. | File pitch `m`: `[__, __, __]`; Max effective ranks: `[__, __, __]` |
| **4** | **Horizontal capstan spacing** (`g5_traction.py:434`) | **`4.5 m`** lateral pitch (`96` ops per `4.5 m` across 3 rows) | Too strict if multi-tier yards stagger capstans deeper longitudinally (Fontana 1586 arrayed 40 capstans); too lenient if sweep bars + guy ropes require `>= 6–8 m` clear diameter. | Min pitch: `[__, __, __] m`; Max staggered rows: `[__, __, __]` |
| **5** | **Ramp-building crew** (`g6_throughput.py:355`) | Per worker-day: **`1.6 m³`** loose, **`0.8 m³`** masonry; crew at most **`10%`** of the workforce and one per **`10 m²`** of ramp | Too strict if more people can work on the ramp at once; too lenient if tall stone ramps need slower, more careful laying. Replaced fixed site-wide rates in `v4.2`. | Rates (loose / masonry): `[__, __, __]`; crew share: `[__, __, __]` |
| **6** | **Quarry face density & bench factor** (`supply.py:161–162`) | **`1.05`** men/m face; **`+0.55×`** per extra bench | Controls the quarry-bound vs. lift-bound flip (`1` vs. `2` benches); currently unsourced. | Men/m face: `[__, __, __]`; Extra bench mult: `[__, __, __]` |
| **7** | **2-shift multiplier & camp support** (`g6_throughput.py:86`, `supply.py:106, 471`) | **`1.35×`** 2-shift daily output; **`0.28`** camp support / direct worker | Too strict for long summer daylight (`~14 h` in Giza June) with two `7 h` daylight shifts; too lenient for winter (`10 h` daylight) or if pre-industrial camp overhead is higher (`0.40–0.80` `[unsourced]`). | 2-shift mult: `[__, __, __]`; On-site support ratio: `[__, __, __]` |

---

## Part C — Four Open Physical-Judgment Questions

0. **Most important: does a ramp stay on the face (`g3_geotech.py`, `closed_form.py::compute_face_wedge_sliding`)?**
   Since `v4.1` a ramp footed on the `51.8°` face needs a sliding safety factor of `1.2`. Friction alone gives
   `0.47`, so this rule now blocks every wrap-around ramp unless the plan declares shear resistance at the
   joint (about `77 kPa` for a 15 m wide ramp). Too strict if casing blocks left rough or stepped act as keys, or
   if the ramp closes around the corners and holds itself; too lenient if gypsum or keyed stones cannot reach
   that value over years of traffic. What shear resistance would you accept, and for which joint?
   A second question since `v4.2`: can a solid dry-stone ramp 65 m high and 27–39 m wide, sides leaning 1:10, stand safely
   (`gate_common.py::solid_ramp_stability`)? Both plans that build such a ramp depend on it.

1. **Ramp headways (`engine2/ramp_kinematics.py`):** The time between blocks is the larger of
   `spacing / v(grade, mu_k)` and the time to turn and clear a corner. The speed cap and turning times have no source. What are realistic
   loaded sledge speeds `v` (`m/s`) at `8%`, `12%`, and `20%` grade on wet clay sleepers, and
   realistic `90°` / `180°` turning dwell times `t_turn` (`s`) for a `2.5 t` block?
2. **Short-stroke lever-inching (`g4_rigging.py:397`, `g5_traction.py:331`):** For Khafre's `200–400 t` monoliths
   (attested basal lever bosses), is `31` cedar pry-beams (`35 × 35 cm`, `MA = 8×`, `10` men/lever,
   `~35 m/day`) physically credible, or do uneven sharing and fulcrum slip on wet clay kill it?
3. **Biggest unmodeled failure mode:** What is the #1 real civil/geotechnical/rigging failure mode
   completely missing from our 1D/2D checks (e.g., differential settlement of tall fill ramps,
   multi-rope load equalization, timber skid crushing, or thermal axle charring)?

---

### Neutrality review log (Claude, 2026-12-21)

- Rule IDs checked against `reports/rule-ablation-audit.json` (`cadedb2`): the 9 `v3.2` categorical
  rules are `R10, R11, R17, R31, R32, R59, R67, R68, R72`; `R71` corrected to `R72`.
- Löhner's model corrected to match `docs/theories.md` §4.3 (same-face descending teams).
- Two AI-supplied numbers without a source tagged `[unsourced]` (Old Kingdom rope diameters, camp
  overhead range); one exclamation removed from an argument.
- Balance check: every rule has both a too-strict and a too-lenient case of similar length, and the
  sheet points the reviewer to the code first. No other changes.
- 2026-12-22: rule numbers and line references refreshed after `v4.1`; ramp-sliding question and rope row added.
  The rule numbers in the log entry above are the older ones.
- 2026-12-22: rule numbers and line references refreshed again after `v4.2`; earthworks row and solid-ramp question updated.
- 2026-12-22: line references refreshed after `v4.4`; pointer to the shorter review package added.
- 2026-12-22 (`v4.5`): most rules in Part A no longer fail a plan; they are listed as conditions. Line numbers moved again; search for the
  quoted condition instead.
