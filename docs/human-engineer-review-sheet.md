# Human Civil / Geotechnical / Heavy-Rigging Engineer Review Sheet

**Purpose:** This 2-page checklist is for a **real practicing civil, geotechnical, or heavy-rigging
engineer** (30–60 min cold review). An automated rule-ablation audit
([reports/rule-ablation-audit.md](../reports/rule-ablation-audit.md)) and constant-sensitivity audit
([docs/contested-constants.md](contested-constants.md)) showed that our AI-built pyramid simulator
(`v3.3.1`) added **9 categorical rejection rules in `v3.2`** (accounting for `16/23` blockers on
unconventional plans vs. `1/14` on attested plans) plus **7 high-leverage unsourced numeric
constants**. No further AI review can validate whether these rules and numbers are physically sound
or over-strict — we need a human domain verdict.

For each item below, please mark **`Keep`**, **`Relax`**, **`Remove`**, or **`Needs condition`**
and jot a brief engineering note or realistic `[low, central, high]` range.

---

## Part A — The 9 `v3.2` Categorical Rejection Rules (`src/pyramids/engine1/gates.py`)

| # | Rule ID & Line | Exact Code Rule & Physical Claim | Plans Killed | Your Verdict |
|---|---|---|---|---|
| **1** | **R10** (`gates.py:643`) | **Bulk step-lever tread width:** Below `80%` monument height (`z < 117 m` on Khufu), unshored `LEVER_TIER` fails if step tread `h / tan(slope) < max(1.05 m, 0.90 × block_depth)`. On Khufu (`51.84°`), Courses 10–50 have `0.51–0.70 m` treads vs. `1.1–1.4 m` deep `2.5–6.3 t` blocks. | Herodotus levers, Wind-Treadwheel, `w6` hydro-roll | `[ ] Keep  [ ] Relax to ___ m  [ ] Remove` *(Note: what if temporary cantilevered timber staging is built?)* |
| **2** | **R11** (`gates.py:649`) | **Summit step-lever tread floor:** Above `80%` height (`z >= 117 m`), `LEVER_TIER` fails if `min_step_w < 0.35 m`. *(Note: top failure driver for Strict `W1a` under `±25%` perturbation!)* | Triggers under constant perturbation | `[ ] Keep  [ ] Relax to ___ m  [ ] Remove` |
| **3** | **R17** (`gates.py:720`) | **Grand Gallery 3D handover height:** On Khufu (`has_grand_gallery`), a `COUNTERWEIGHT` lifting beams to `z > 45 m` fails if `handover_elevation_m < 41.5 m` (because the real Grand Gallery starts north of center at `z=21.3 m`, rises southward at `26.2°`, and ends at `z=42.9 m`, `21.6 m` below Campbell's chevrons). | Stealth #10, Desert Minimalist #7, Geopolymer #12 | `[ ] Keep  [ ] Modify  [ ] Remove` |
| **4** | **R31** (`gates.py:1039`) | **Steep-incline `N-1` rope snap redundancy:** On inclines `grade > 15%` (non-hardened tech), `(rope_count - 1)` surviving ropes must hold static load (`FoS >= 1.0`) so a single snapped plant-fiber hawser does not trigger immediate runaway. | Blocks `1`-rope steep ramps | `[ ] Keep  [ ] Require N-1 FoS >= ___  [ ] Remove` |
| **5** | **R32** (`gates.py:1060`) | **Bulk wood-roller Hertzian crushing:** For `rolling_wood` on blocks `> 500 kg`, cylindrical line-contact Hertzian stress (with `2.0×` uneven-sleeper factor, `r = 0.08 m`, `E = 1.5 GPa`) must satisfy `acacia_perp_pa / p0 >= 1.15` (`11.5 MPa` Bronze Age; `15.5 MPa` Roman oak). Kills `3–6.3 t` blocks on plain rollers (`12–17 MPa`) and `800 t` Baalbek on oak rollers (`22.9 MPa`). | Stealth #10, Minimalist #7, Herodotus #5, Wind #9, Baalbek rollers | `[ ] Keep  [ ] Adjust r/E/uneven factor  [ ] Remove` *(Is `E = 1.5 GPa` & `2.0×` uneven load realistic for green/seasoned hardwood logs?)* |
| **6** | **R59** (`gates.py:1563`) | **Loose wood rollers banned on bulk slopes `> 10%`:** Without captive braked axles (`hardened_alloy_mechanical`), loose cylindrical wooden rollers fail whenever `grade > 0.10` (`sin θ > μ_r cos θ` downhill runaway + rollers skewing/spilling out on `16–52°` slopes). | Stealth #10, Minimalist #7, Herodotus #5, Wind #9, Elephants #09 | `[ ] Keep (cap = ___%)  [ ] Allow with chocks/guides  [ ] Remove` |
| **7** | **R67** (`gates.py:1665`) | **No un-redirected human hauling on `> 25%` flank tracks:** On `FLANK_TRACK` / `ROLLING_CRADLE` (`51.84°`), human gangs fail if `rope_redirection == "none"` (cannot stand/walk on a `52°` masonry slope to pull directly). | Herodotus #5, Wind #9, Elephants #09 | `[ ] Keep  [ ] Allow stepped flanks  [ ] Remove` |
| **8** | **R68** (`gates.py:1693`) | **Top-deck hauler crowding for crest-redirected flank hoists:** When pulling over crest sheaves on `51.84°` flanks, all concurrent active-face haulers (`req_team × lanes × faces`) must fit on the 88th-percentile working deck (`<= 0.35 workers/m²`, rope-train length `<= 0.85 × deck_side`). Killed Stealth #10 (`633 > 270` haulers on Course 184's `27.8 m` deck). | Stealth #10 | `[ ] Keep  [ ] Adjust density/check height  [ ] Remove` |
| **9** | **R71** (`gates.py:1744`) | **Loose wood rollers banned on megalith slopes `> 10%`:** Same static runaway rule as R59 applied to `megalith_plan`. | Megalith steep-roller plans | `[ ] Keep (cap = ___%)  [ ] Remove` |

---

## Part B — The 7 Highest-Leverage Unsourced Constants (`docs/contested-constants.md`)

These 7 hardcoded numbers currently decide most `PASS` vs. `HARD_FAIL` flips across Khufu plans:

| # | Parameter & Location | Current Value | Why It Matters | Suggested Range `[low, central, high]` |
|---|---|---|---|---|
| **1** | **Plant-fiber rope derating** (`gates.py:130–132`) | `0.80` (splice) × `0.78` (bend) × `0.84` (wear) = **`0.52×`** (multiplied by `18–38 MPa` papyrus/halfa tensile) | Cuts effective rope capacity nearly in half; top driver of `G4` flips on Grand Gallery & megalith hoists. | Splice: `[__, __, __]` / Bend: `[__, __, __]` / Wear: `[__, __, __]` |
| **2** | **Bronze-Age rope diameter ceiling** (`gates.py:988, 1266`) | **`110 mm`** max handling/bend-radius diameter (surviving Old Kingdom Tura cave max `~65–80 mm`) | Sets maximum force fitting inside the `2.09 m` Grand Gallery (`21 × 110 mm` across 3 tiers). | Max practical hand-hauled plant rope `d`: `[__, __, __] mm` |
| **3** | **Hauler lane-packing density** (`gates.py:1710` vs. `1960`) | **Bulk:** `28` haulers / m of lane width (`1.0 m` file × `28` ranks) vs. **Megaliths:** `~45` / m (`0.85 m` file × `38` ranks) | Top `G5` driver for Rosell Roig IER (`14%` pass rate) & Houdin (`27%`); currently inconsistent between bulk and monoliths! | File pitch `m`: `[__, __, __]` / Max effective ranks: `[__, __, __]` |
| **4** | **Horizontal capstan workyard spacing** (`gates.py:1875`) | **`4.5 m`** lateral circle pitch (`96` operators per `4.5 m` slice across 3 staggered rows) | Changing `1.5 m → 4.5 m` broke Khafre `400 t` wooden capstans (`1,890 > 1,152` ops). | Min spacing per capstan drum (`MA = 2.5×` sweep bars): `[__, __, __] m` |
| **5** | **Temporary ramp earthworks rate** (`gates.py:2166`) | Flat **`1,200 m³/day`** loose fill & **`600 m³/day`** dressed retaining masonry (independent of crew size!) | **Single largest duration lever** (`±27 yr` at `-25%` on large ramps). Should this scale with `earthworks_workers × m³/worker-day` instead? | `[ ] Replace with crew-scaled m³/worker-day: [__, __, __]` |
| **6** | **Quarry face density & extra bench factor** (`supply.py:147–148`) | **`1.05`** quarrymen / m of face; **`+0.55×`** per additional stepped bench | Directly controls where Khufu flips from *quarry-bound* (`1` bench) to *lift-bound* (`2+` benches). | Quarrymen/m face: `[__, __, __]` / Multi-bench factor: `[__, __, __]` |
| **7** | **2-shift twilight/night multiplier & on-site camp support** (`gates.py:1973`, `supply.py:442`) | **`1.35×`** 2-shift daily output (down from `1.55×`); **`0.28`** camp support / direct worker | Drives Houdin 2-shift pass rate (`27%`) and total site headcount (`~15.6k`). | 2-shift mult: `[__, __, __]` / On-site support ratio: `[__, __, __]` |

---

## Part C — Three Open Physical-Judgment Questions

1. **Ramp headways (`gates.py:2028–2036`):** We plan to replace our 5 hardcoded ramp headways
   (`straight 180 s`, `spiral 210 s`, `IER 280 s`, `zigzag 360 s`, `internal 420 s`) with a physics
   formula `headway = spacing / v(grade, mu_k) + t_corner_turn`. For a `2.5 t` limestone block on
   wetted-tafla sledges, what are realistic loaded hauling speeds `v` at `8%` vs. `12%` vs. `20%`
   grade, and realistic `90°` / `180°` sledge turning dwell times `t_turn`?
2. **Short-stroke lever-inching (`gates.py:1271, 1754`):** For Khafre's `200–400 t` limestone
   monoliths (which show real basal lever bosses), our `v3.3` model assumes `31` cedar pry-beams
   (`35 × 35 cm`, `MA = 8×`, `10` men/lever, `~5 cm` per `42 s` stroke ≈ `35 m/day`) on wetted-tafla
   skids up to `4%` grade. Is `MA = 8×` + `31` synchronized levers realistic, or does uneven
   load-sharing / fulcrum slip on wet clay break it earlier?
3. **Biggest blind spot we haven't modeled yet:** Looking at a 1D macro + 2D queueing simulator for
   `2.3M` blocks + `60–400 t` monoliths, what is the **#1 real-world civil/rigging failure mode**
   missing from `G1–G8`? *(e.g., differential settlement on tall earth ramps, multi-rope load
   equalization across 20–60 parallel lines, timber skid/sleeper crushing, or something else?)*
