# Key Engineering Insights & Methodological Caveats (Simulator v3.1)

This document summarizes the sharpest, reproducible quantitative findings from **Simulator v3.1**
(**3/3 Unanimous `STEADY_STATE_CERTIFIED (0 P0s)`** on `G1–G7` + **Round 5 3-Lens Peer-Reviewed
Optional Gate `G8` Subterranean Hard-Realism** + **Targeted Wildcard Waves 1–3** two-sided
whistleblower & modeling-dissent hardening): Engine 1 `G1–G6` + 2D `SimPy`/`shapely` Micro-DES +
Engine 2 coupled upstream supply `G7` + optional `G8` (O₂/CO₂ lamp extinction, karst aquifer
flooding, Hoek-Brown sidewall + voussoir roof delamination, two-way `G8 ↔ G7` coupling) +
11-monument cross-site validation + **7 counterfactual & Monte Carlo experiments**, followed by
explicit methodological caveats and our **convergence log (`v2 → v3.1`)**.
See [docs/methodology.md](methodology.md) for the full **5-Stage Adversarial Co-Evolution Loop**.

All numbers below are deterministically reproducible in `< 5 s` via:
```bash
uv run pyramids phase4
uv run pyramids phase5
uv run pyramids phase6
uv run python scripts/run_novel_insight_experiments.py
```
Primary outputs: [reports/phase4-baseline-matrix.md](../reports/phase4-baseline-matrix.md),
[reports/phase5-agent-leaderboard.md](../reports/phase5-agent-leaderboard.md),
[reports/phase6-cross-site-matrix.md](../reports/phase6-cross-site-matrix.md), and
[reports/novel-insights-experiments.json](../reports/novel-insights-experiments.json).

---

## 1. Ten Reproducible Engineering Findings

### Finding 1 — The 60-Tonne Lane-Packing Wall & The Human-Hauling vs. Capstan Boundary (Khufu, Andes & Baalbek)
- **Khufu (`60 t` King's Chamber granite beams):** At `8.5–9.5%` grade on wetted tafla sleepers
  (`mu_k = 0.18`, Fall et al. 2014), continuous human pull (`190 N/worker`) demands **`817–847`
  simultaneous haulers** — physically impossible to pack inside a standard `8 m` ramp corridor
  (`~342` workers max), and even worse on steep (`>12%`) unstepped wet-clay ramps where barefoot
  traction degrades. Every passing Khufu plan must take one of three quantitative escape routes:
  (1) synchronized burst heave-and-chock (`380 N` peak) on a `12–19 m` straight or stepped Hatnub
  ramp up to `z = 65 m` (`02-hybrid-external-ramp`, `agent3-strict-w1a-v7`), (2) an internal
  core-anchored Grand Gallery counterweight (`04b`, `06b`, `agent2-wildcard-v6`), or (3) a recessed
  straight counterweight core spine (`agent1-blind-balanced-funicular-v6`).
- **Cross-site megalith sweep (Exp 4, decoupled from bulk podium blocks, `56` cells each across
  `grade ∈ [-1%, 0%, 0.5%, 1%, 2%, 3%, 5%, 8.5%] × width ∈ [12..50 m]`, `48 × 90 mm` plant ropes) —
  mapping the exact `120 t → 200 t → 400 t → 800 t` phase transition:**
  - **Sacsayhuamán (`120–128 t` Yucay limestone bastion monoliths, Cusco):** **`47 / 56` PASS** on
    earthen/tafla skidways once `width >= 12 m` (up to `8.5%` uphill, matching Protzen 1993 and
    Spanish chroniclers); **`0 / 56` PASS** on wood rollers (Hertzian crushing `> 11.5 MPa`).
  - **Puma Punku (`131 t` Kimsachata red sandstone slabs, Tiwanaku):** **`44 / 56` PASS** on
    wetted-tafla/earthen skidways once `width >= 16 m` (up to `8.5%` uphill, matching Protzen &
    Nair 2013); **`0 / 56` PASS** on acacia wood rollers.
  - **Giza Khafre & Menkaure Mortuary Temples — `200 t` limestone wall monoliths (Arnold 1991
    Table 3.1; Reisner 1931):** **`8 / 56` PASS — ONLY on wide (`>= 24 m`) level or downhill
    (`<= 0.0%`) quarry aprons!** Even a `+0.5%` uphill ramp pushes `200 t` past `45 m`-lead direct
    human dragging (`0 / 56` on wood rollers).
  - **Giza Khafre Mortuary Temple — `400 t` peak limestone monolith (`13.4 × 5.0 × 3.2 m`, Hölscher
    1912; Lehner 1997):** **`0 / 56` PASS** on standard `45 m`-lead direct human pulling (`G5`
    margin `-0.45` even at `0%` grade). **HOWEVER, Wave-2 Wildcard #4
    (`plans/wildcards/wildcard-khafre-400t-bronze-age-v1.yaml`) solved `giza-khafre-temple`
    strictly inside `2520 BCE` Bronze-Age wood/rope physics** (`MA = 2.5×`, `eta = 0.72`, `64 × 110 mm`
    flax hawsers, zero iron/steel, honest `2.5%` causeway grade) via **~60–80 bedrock-socketed
    wooden capstans across a `54 m` open temple forecourt** (`PASS` on ALL 7 gates in **`1.77 yr`**,
    **`100%` on-time**, `0` deadlocks, **`9/9` (`100%`) T3 survival** even under v2.7 scaled
    pessimistic friction `mu_k = 0.187`!) — remarkably matching Domenico Fontana's empirical 1586
    move of the `327 t` Vatican Obelisk (`40` wooden capstans, `907` men + `75` horses).
  - **Baalbek Temple of Jupiter (`800 t` Trilithon, `900 m` SW *Hajar al-Hibla* quarry sitting
    level/uphill per Adam 1977 & Ruprechtsberger 1999):** **`0 / 56` PASS** (`G5` margin `-0.73`),
    and `0 / 56` on wood rollers. By contrast, **Adam (1977)'s horizontal Roman compound wooden
    capstan + iron-axled/strapped wooden *polyspaston* tackle (`D_iron_capstan`, `MA = 6×`, `0%`
    grade)** passes cleanly in **`1.08 yr`** (`G5` margin `+0.088`, `4,871 m³` timber, `9.4 t` hemp
    rope wear).
  - *Boundary caveat:* Direct human hauling above `~200–250 t` on level ground would only close if
    lead ropes extended `> 75 m` (`60+` ranks), greased hardwood skids cut `mu_k <= 0.10`, or crews
    switched to short-stroke lever-inching over short distances (`< 250 m`).

### Finding 2 — The Quarry-Bench Phase Transition & 2D Micro-DES Corner Queueing
- **Resolving the 2025–2026 quarry-bound vs. lift-bound debate (Dubray & Choi 2026 vs. Rosell Roig
  2025/2026):** In coupled Engine 2 (`G7`), a **1-bench** Giza quarry on a **1-shift (`300 d/yr`)
  calendar** (`331 m³/day`) makes Khufu strictly **quarry-bound** (1-shift `agent3-strict-w1a-v7`
  breaks `G7` under `1 bench` at `29.9 yr / 2%` on-time). Opening **2+ stepped benches** (`512+ m³/day`) — or running **2
  staggered shifts** (`1.55×` daily extraction, which lets 2-shift `agent1-v6` and `agent2-v6`
  survive `1 bench` in the Tightening Ratchet) — flips the system back to **lift-bound**, where
  `workforce headcount` saturates on ramp headway while `operating hours / staggered shifts` scales
  schedule linearly (`shadow price ≈ -1.5 to -2.4 yr` per `+10%` working days).
- **2D Micro-DES corner queueing & continuous 4-face spiral topology:** Enforcing a continuous
  4-face single-helix `SPIRAL_RAMP` (no phantom 4× overlapping helices) with vertical wrap-pitch
  clearance pushes single-ramp `02-hybrid-external-ramp` to **`26.8 yr` base / `3%` on-time**,
  whereas parallel 4-channel recessed edge ramps (`06b-rosell-roig-steelman`, `21.1 yr / 71%`
  on-time) and tapering multi-lane spirals with matching `15 m` corner terraces (`agent3-strict-w1a-v7`,
  `21.1 yr / 94%` on-time) clear both `G2` wrap pitch and `G6` schedule closure.

### Finding 3 — Menkaure's Unfinished Granite Casing Emerges Under Real Dolerite/Anathyrosis Physics (Exp 1)
Archaeology records a famous puzzle on Menkaure's Pyramid (`65.5 m`, `233k m³`, reign `~18–22 yr`):
the bottom **16 courses** (`z ≈ 15.5 m`, `~10,500 m³`, `~3,500` blocks, `~7,000 m²` outer face) are
Aswan pink granite with **rough outer quarry bosses left undressed** (except around the north
entrance and mortuary-temple junction), while Courses 17–96 switch to Tura limestone and Shepseskaf
hastily finished Menkaure's **mortuary temple, causeway, and valley temple** in mudbrick (Reisner
1931; Lehner 1997).

Modeling the real `3,500` granite blocks with course-span concurrent prep (`Courses 1–22`, no serial
Course-2 stall), `95%` dolerite pounding + `5%` selective copper sawing (`Stocks 2003`; `Arnold 1991`),
and explicit `dressed_face_fraction` yields:

| Menkaure Counterfactual (`22 yr` reign cap, `450` specialists) | Blocks | Dressed Frac. | Prep (`450` / `900` spec.) | Coupled Total | Copper | Verdict (`22 yr`) |
|---|---:|---:|---:|---:|---:|---|
| **A. Observed 16 courses, rough outer bosses + anathyrosis** | 3,500 | 0.38 | **17.1 yr** (`8.5 yr`) | **21.8 yr** | 36.8 t | **PASS** |
| **B. Observed 16 courses + smoothing `7,000 m²` outer bosses** | 3,500 | 0.54 | **33.3 yr** (`16.7 yr`) | **38.1 yr** | 59.5 t | **HARD_FAIL** |
| **C. Observed 16 courses, hypothetical 6-face optical (15% saw)** | 3,500 | 1.00 | **86.3 yr** (`43.2 yr`) | **91.1 yr** | 326.7 t | **HARD_FAIL** |
| **D. Hypothetical ALL 96 courses in granite (rough bosses)** | 11,305 | 0.38 | **55.1 yr** (`27.6 yr`) | **59.6 yr** | 90.0 t | **HARD_FAIL** |
| **E. Hypothetical ALL 96 courses in granite (smoothed outer)** | 11,305 | 0.54 | **107.7 yr** (`53.8 yr`) | **112.1 yr** | 163.5 t | **HARD_FAIL** |

- **Takeaway:** With `450` granite specialists, leaving Menkaure's outer bosses rough is the exact
  margin that brings the monument inside a `~22 yr` reign (`21.8 yr`, `PASS`), whereas smoothing all
  `7,000 m²` of outer bosses requires roughly doubling the granite workforce (`~900` simultaneous
  pounders), and casing all 96 courses in granite fails even at `900` pounders (`27.6–53.8 yr` prep
  alone). By contrast, Khafre's **1 lowest course** of granite casing (`~270` blocks) takes just
  **`3.3 yr`** of granite prep and passes `A_attested_ramp` (`24.2 yr` base).

### Finding 4 — Uncapped Rankine Retaining Walls: Cubic Masonry Explosion ($V \propto H^3$) & Mudbrick Crushing Limit (Exp 2)
Rankine sliding and overturning equilibrium for a trapezoidal gravity wall is scale-invariant in
$B/H$: **an uncapped dressed-stone gravity wall stays stable (`FoS = 1.73–1.76`) at every height up
to rock-mass toe bearing (`> 160 m`)**. What kills tall straight ramps is **cubic masonry volume
explosion ($V_{\text{walls}} \propto H^3 / \text{grade}$)** combined with Giza's **`750 m` South
plateau limit** (`H = 63.75 m` at `8.5%`) and **cellular mudbrick crushing above `~28–30 m`**:

| Straight Ramp Height (`8.5%` grade) | Run Length (`750 m` S limit) | Dressed-Stone Base `B` | Stone Wall `FoS` | Stone Walls (% Khufu) | Total Ramp (% Khufu) | Cellular Mudbrick `FoS` (`0.95 MPa`) |
|---:|---:|---:|---:|---:|---:|---:|
| `20.0 m` | `235 m` (OK) | `10.9 m` | `1.73` | `0.8%` | `2.1%` | **`1.53` (PASS)** |
| `25.0 m` | `294 m` (OK) | `13.5 m` | `1.74` | `1.6%` | `3.6%` | **`1.29` (PASS)** |
| `30.0 m` | `353 m` (OK) | `16.0 m` | `1.74` | `2.7%` | `5.6%` | `1.07` (CRUSH) |
| `43.0 m` | `506 m` (OK) | `22.7 m` | `1.75` | **`7.9%`** | `13.8%` | `0.75` (CRUSH) |
| `55.0 m` | `647 m` (OK) | `28.9 m` | `1.76` | **`16.5%`** | `26.1%` | `0.59` (CRUSH) |
| `60.0 m` | `706 m` (OK) | `31.5 m` | `1.76` | **`21.4%`** | `32.9%` | `0.54` (CRUSH) |
| `70.0 m` | `824 m` (OVERFLOW) | `36.6 m` | `1.76` | **`33.9%`** | `49.5%` | `0.46` (CRUSH) |
| `80.9 m` | `952 m` (OVERFLOW) | `42.2 m` | `1.76` | **`52.2%`** | `73.0%` | `0.40` (CRUSH) |
| `100.0 m` | `1,176 m` (OVERFLOW) | `52.0 m` | `1.76` | **`98.4%`** | `130.1%` | `0.32` (CRUSH) |

- **Two distinct engineering walls:** (a) Freestanding reed-reinforced cellular mudbrick/tafla ramps
  pass cleanly at `20–25 m` (matching attested ramps at Meidum, Lisht, and Karnak's 1st Pylon)
  before mudbrick toe bearing crushes above `~28–30 m` (which broke Wildcard Agent #2's `32.2 m`
  cellular ramp in Round 5, forcing it onto dressed-stone walls!). (b) Dressed-stone retaining walls
  push straight ramps to `~35–60 m`, beyond which temporary walls alone consume **`>20–52%` of
  another Great Pyramid** in quarried stone and overflow the South plateau.
- *Supplementary Bent Pyramid geometric note (Exp 3):* Flattening Dashur's Bent Pyramid from
  `54.45° → 43.37°` at `z = 47.04 m` cut total masonry volume by **`8.7%`** (`1.585M → 1.447M m³`;
  mean base load `W/A: 0.97 → 0.89 MPa`, vs. Red Pyramid's `0.77 MPa`) and cut **remaining upper
  masonry above the bend by `32.5%`**. Archaeologically, this load/schedule relief was subordinate
  to **differential settlement of soft *tafla*/gravel beneath the outer girdle** (which cracked the
  chambers at `z ≈ 47 m`, requiring cedar shoring beams) and the structural transition from
  inward-sloping accretion courses to horizontal courses (Maragioglio & Rinaldi 1964; Mendelssohn
  1974; Dorner 1986; Lehner 1997).

### Finding 5 — Real `2.09 m` Grand Gallery Ceiling & Course-1 `6.34 t` Basal-Block Traction Pinch (Exp 5, 200-Draw T3 + Mass MC)
Sampling all **34 varying T3 physical primitives** (with correlated human pull/power) plus monolith
mass (`45–72 t`) across **200 random worlds**, Simulator v2.3–v2.4 uncovered **two real physical
pinches** hidden in earlier approximations:
1. **The Real `2.09 m` Grand Gallery Sheave-Packing Ceiling (Petrie 1883):** Khufu's Grand Gallery
   is **`2.09 m` wide** above its `0.52 m` side benches (`1.04 m` between benches and narrowing to
   `1.04 m` at the corbelled ceiling) — NOT the `5.2 m` King's Chamber width. Even across **3
   staggered longitudinal cross-beam tiers** (`1.78 m` usable width), `32 × 85 mm` ropes (`2.06 m`)
   physically do NOT fit; the absolute physical packing ceiling is **`27 × 85 mm` (`1.68 m`)** or
   **`21 × 110 mm` (`1.69 m`)** — a generous upper bound given the inward-corbelling upper walls.
2. **The Course-1 `6.34 t` Basal-Block Traction Pinch:** Checking `G5` against the heaviest course
   in each phase (`6.34 t` Course 1) instead of the lightest top course exposed `28/200` `G5`
   failures on Houdin's `3.5 m` lower lanes and `96/200` `G5` failures on Rosell Roig's `3.6 m`
   recessed channel! Every Pharaoh Agent had to widen its Courses `1–10` basal lanes to `4.6–5.7 m`.

| Khufu Plan (`200` correlated T3 + mass draws, Simulator v2.5) | As-Submitted Survival | Rope-Equalized (`27×85 mm` GG max) | T3 `P10 / P50 / P90` | Primary Failure Mode |
|---|---:|---:|---:|---|
| **`agent1-blind-balanced-funicular-v6`** (Blind Mode A) | **`100.0%` (`200/200`)** | **`100.0%` (`200/200`)** | `16.7 / 16.9 / 17.1 yr` | None (`0`) |
| **`agent2-wildcard-v6`** (W6, `54.1 m` ramp + `2.09 m` GG) | **`100.0%` (`200/200`)** | **`100.0%` (`200/200`)** | `20.5 / 20.6 / 20.8 yr` | None (`0`) |
| **`agent3-strict-w1a-v7`** (0-Slack Strict `W1a`) | **`94.0%` (`188/200`)** | *(direct `28×85 mm` Hatnub)* | `18.8 / 20.4 / 25.3 yr` | `G7` quarry/reign (`12`), **`0` G1–G6 fails** |
| **`04b-houdin-steelman-2shift`** | `61.0%` (`122/200`) | **`81.5%` (`163/200`)** | `17.1 / 17.6 / 18.1 yr` | `G5` Course-1 (`28`), `G4` GG rope (`60 → 9`) |
| **`06b-rosell-roig-steelman`** | `38.5%` (`77/200`) | **`49.5%` (`99/200`)** | `20.7 / 21.2 / 21.9 yr` | `G5` Course-1 (`96`), `G4` GG rope (`60 → 9`) |

- **3D Internal Slipway Geometry Discovery:** When `agent2-v5` tried to beat the `2.09 m` Grand
  Gallery ceiling by dropping its internal slipway to `8°` (`grade = 0.14`) from `z = 43 m`, Round 3
  peer review proved an `8°` slipway only reaches `z = 54.4 m` at pyramid center (`81.4 m`
  half-deck) — missing the upper relieving chambers! In Round 6 (`agent2-wildcard-v6`), raising the
  dressed-stone South ramp to **Course 65 (`z = 54.09 m`)** lets an **`8.25°` (`0.145`) internal
  slipway cleanly reach Campbell's chevrons (`z = 64.66 m >= 64.5 m`)** inside the pyramid, clearing
  all-6-pessimistic `18 MPa / 72 t` (`FoS = 1.52`) inside the real `2.09 m` Grand Gallery (`15.2 m
  <= 30.36 m` counterweight trolley).

### Finding 6 — Coerced Slavery Fails Physics Across Every Pharaoh Agent (Plus Physical Convergence Under Adversarial Auditing)
- **Coerced Slavery (`coerced_slaves`) Breaks All 3 Hardened Pharaoh Plans (`G6 / G7`):** Once
  Simulator v2.3 fixed the `p_ratio` cancellation bug (`labor_prof.power_multiplier = 0.68`,
  higher rework, lower availability, and guard overhead), **all three frozen Pharaoh Agents** —
  Blind Mode A (`agent1-v6`), Wildcard W6 (`agent2-v6`), and 0-slack Strict `W1a` (`agent3-v7`) —
  **break cleanly under `coerced_slaves`** in the Tightening Ratchet (`reports/phase5-agent-leaderboard.md`).
  This is a purely thermodynamic & operational result (sustained work rate + rework + camp/guard
  overhead), independent of ideology.
- **Physical Convergence Across 6 Rounds of Adversarial Hardening:** As we closed 20+ loopholes across
  3 peer reviews and mandatory agent whistleblower audits, **even the unconstrained Wildcard agent
  was forced back onto a `43–54 m` dressed-stone South lower ramp**, converging all 3 radically
  different AI architectures into a remarkably tight physical frontier:

| Agent / Architecture (Simulator v2.5) | Round 1 / v2.1 | Round 4 / v2.2 | **Round 6–7 / v2.5 (Frozen)** | On-Time (`27 yr`) | Exp 5 T3 Surv. | Coerced Slaves |
|---|---:|---:|---:|---:|---:|---|
| **Agent #1 (`Mode A` Blind Hybrid, `5` slack)** | `14.2 yr` (`0.42M m³`) | `16.7 yr` (`0.43M m³`) | **`16.8 yr` (`0.61M m³`, `20.6k` men)** | **98%** (`P90 22.6 y`) | **100%** (`200/200`) | **FAIL (`G7`)** |
| **Agent #3 (`Mode B` 0-Slack Strict `W1a`)** | `23.9 yr` *(3 slack)* | `21.1 yr` (`0.78M m³`) | **`21.1 yr` (`0.77M m³`, `10.2k` men)** | **94%** (`P90 26.1 y`) | **94%** (`188/200`) | **FAIL (`G7`)** |
| **Agent #2 (`Mode B` `W6` Wildcard)** | `13.1 yr` (`0.02M m³`) | `10.3 yr` (`0.02M m³`) | **`20.6 yr` (`0.63M m³`, `15.0k` men)** | **89%** (`P90 27.0 y`) | **100%** (`200/200`) | **FAIL (`G6,G7`)** |

### Finding 7 — Datum-Split Energy Floor & Neutral Fringe Evaluations
- **Datum-split gravity floor:** Lifting Khufu's `2.13M m³` (`4.97 Mt`) net masonry costs **`1.95 TJ`**
  above base (`z = 0`), plus **`0.70 TJ`** out of the `-15 m` Mokattam quarry and **`0.09 TJ`** up
  the `+43.5 m` harbor escarpment (`2.74 TJ` pure gravity floor; **`9.5–12.2 TJ`** real mechanical
  work across passing Bronze-Age plans once slope friction, horizontal deck drag, quarry drag, and
  temp fill are included).
- **Neutral fringe evaluations (`reports/phase4-baseline-matrix.md`):**
  - **Water-lock elevator (`08`):** `HARD_FAIL` — led by **`27.9 TJ`** manual Nile water-lift
    pumping energy (`64.4 yr`), catastrophic karstic limestone seepage in unlined shafts, and
    `>60 m³` submerged pontoon displacement per King's Chamber granite beam.
  - **High-lime cast geopolymer (`12`, `5%` CaO at `900 °C`):** Fails cleanly and exclusively on
    **`G7` biomass fuel (`206.7 kt > 140 kt` arid ceiling)**; note that low-lime natron/clay recipes
    (Davidovits) reduce kiln fuel and are primarily constrained by T1 petrographic evidence
    (horizontally bedded nummulite fossils, Klemm & Klemm 2008; Jana 2007) and Merer's solid-block logs.
  - **Pure flank counterweight (`05b-scheuring-steelman-4track`):** `HARD_FAIL` (`33.4 yr`, `0%`
    on-time) once realistic `<= 0.18 m/s` vertical Bronze-Age rope-hoist speed and living-climber
    boarding dwell are enforced.
  - **Green Sahara elephants (`09`, W2):** **Physically `PASS`es** inside a wet `80 yr`
    multi-generational build (`30.5 yr`, `100%` on-time, `TENSIONED` on T1/T2 archaeology); elephant
    absence at 4th-Dynasty Giza is an ecological/archaeological constraint rather than an absolute
    Nile Valley fodder impossibility.
  - **W3 mechanized gantry (`11`):** **Physically `PASS`es** (`10.2 yr`, `98%` on-time, `TENSIONED`
    on T1/T2 archaeology — zero alloy wear residues or mechanical foundations at Giza).

### Finding 8 — The 5 Legit Arid `2560 BCE` Bronze-Age Khufu Families (3 Classic + 2 Wildcard/AI Breakthroughs)
Across **19 distinct Khufu variants / families** evaluated under Simulator v2.7
(`exp6_viable_family_census`), physics narrows the space of **arid `2560 BCE` Bronze-Age Khufu**
construction down to **exactly 5 surviving architectural families** — 3 literature-standard
families plus 2 genuinely new / resurrected wildcard families. Extreme optimizations of these
families (Wildcards #6 & #7) and out-of-epoch/cross-site probes (Wildcards #3, #4, #5) are kept
strictly separate in **Finding 10** below so they never dilute the core Khufu taxonomy.

| Surviving Arid `2560 BCE` Khufu Family (`Simulator v2.7`) | Lineage | Best Exemplar | Base / P90 (On-Time) | Exp 5 (`200` Draws) | Historical Tie-Breaker (Positive Traces vs. Missing Traces) |
|---|---|---|---|---:|---|
| **1. Lower Straight Ramp + 4-Face Tapering Spiral (or Open-Corner Zigzags) + Stepped Hatnub Monolith Ramp + Apex Levers** | Classic / Standard (`ATTESTED`, 0-slack `W1a`) | `agent3-strict-w1a-v7` / `wildcard-zero-sheave-open-corners-v1` | `21.1 / 26.1 yr` (`94%`) / `21.9 / 27.2 yr` (`89%`, 4 open corners) | `94%` / `93%` | Uses 100% attested Old Kingdom tools & zero rotating sheaves; Wildcard #2 proved `corners_kept_exposed: 4` works at 0-slack `W1a`, AND proved a hard **`412k m³` physical minimum floor** for any `20%` zero-sheave plan (Rankine walls alone = `293k m³`). |
| **2. Lower Straight Ramp (`43 m`) + Internal Spiral Tunnel + Grand Gallery Counterweight** | Classic / Standard (`Houdin 2007`) | `04b-houdin-steelman-2shift` | `17.4 / 27.5 yr` (`83%`) | `61%` (`81.5%` eq.) | Explains Grand Gallery sockets & keeps all 4 corners open; tensioned by absence of *ScanPyramids* spiral tunnel, unattested 4th-Dynasty sheaves, & zero wall rope-grooves. |
| **3. 4-Channel Recessed Edge-Integrated Ramp (IER) + Grand Gallery Counterweight** | Classic / Standard (`Rosell Roig 2025/26`) | `06b-rosell-roig-steelman` | `21.1 / 28.8 yr` (`71%`) | `44%` (`55.5%` eq.) | Near-zero ramp spoil (`0.01M m³`) & open corners; tensioned by missing 4-channel core seams, tight Course-1 `6.34 t` traction, & Grand Gallery sheaves. *(See Finding 10A for extreme speedrun & minimalist builds of Family #3.)* |
| **4. Lower Dressed-Stone Ramp (`43–54 m`) + Perched Living-Ballast Funiculars + `54.1 m → 8.25°` Grand Gallery / Spine** | **Novel AI-Discovered Synthesis** (`NOVEL_COMPATIBLE`) | `agent1-v6` / `agent2-v7` | `16.8 / 22.6 yr` (`98%`) / `24.5 / 26.9 yr` (`89%`) | **`100%` (`200/200`)** | **Most physically robust family** — independently invented by Blind Mode A & Wildcard W6 (perching tracks atop the South ramp halves timber `<= 33k m³`; `54.1 m` handover + `8.25°` slipway is the only geometry achieving `200/200` inside Petrie's `2.09 m` Grand Gallery). Uses unattested wooden sheaves/funiculars; predicts mid-face anchor sockets under stripped casing. |
| **5. Herodotus / Isler Step-Levers + Parry Rolling Cradles + Zero-Sheave Granite Hatnub Ramp** | **Resurrected Classic Wildcard** (`W1b`, 1 shift, 0 sheaves, 4 open corners) | `wildcard-herodotus-isler-steelman-v1` | **`20.1 / 26.8 yr` (`92%`)** | **`96%` (`192/200`)** | **ZERO bulk ramps (`0.42M m³` fill is ONLY for the 60 t granite beams!), lowest energy (`7.31 TJ`), 0 rotating sheaves, 4 open corners, 1 shift (`15.7k` workers, `30.6k m³` timber)!** Resurrects Herodotus (~450 BCE) once paired with a dedicated granite lift; requires unattested large-scale wooden rolling cradles on Courses `51–162`. |

### Finding 9 — Which Disputed Assumptions Actually Matter? (Exp 7 Global Sensitivity Matrix)
Perturbing every disputed assumption one-at-a-time across our top 3 surviving Khufu architectures
(`exp7_disputed_assumptions_sensitivity` in `reports/novel-insights-experiments.json`) separates variables
into **Make-or-Break Levers**, **Strategy Gatekeepers**, and **Surprisingly Flat Parameters**:

| Disputed Assumption Perturbation (on 0-Slack `agent3-strict-w1a-v7`) | Verdict | Base | Shock `P50` | On-Time | Physical Takeaway |
|---|---|---:|---:|---:|---|
| **Baseline (`2` benches, `1` shift, `300 d/yr`, `seasonal Nile`, `arid 2560 BCE`)** | **PASS** | `21.1 yr` | `23.4 yr` | **94%** | Reference 0-slack mainstream build |
| **`quarry_active_benches = 1`** (Dubray & Choi limit) | **HARD_FAIL (`G7`)** | `29.9 yr` | `31.9 yr` | **2%** | **#1 structural bottleneck on 1-shift builds** |
| **`labor_regime = coerced_slaves`** | **HARD_FAIL (`G7`)** | `27.3 yr` | `31.4 yr` | **3%** | **Breaks ALL 3 surviving architectures** |
| **`shifts_per_day = 2`** / **`working_days = 240 d/yr`** | PASS / PASS | `15.4` / `26.2 yr` | `17.6` / `29.0 yr` | **100%** / **11%** | **Nearly linear operating-hours lever** |
| **`animals = 250 elephants` (arid 2560 BCE vs. wet 6500 BCE `120` elephants)** | **FAIL (`G7`)** / PASS | `21.1` / `21.1 yr` | `23.4` / `22.9 yr` | 94% / 96% | **Epoch/climate is a resource gatekeeper** (forage, timber `35k→120k m³`, geopolymer fuel) |
| **`epoch = 6500 BCE` + `green_sahara_wet`** (normal stone ramp) | PASS | `21.1 yr` | `22.4 yr` | 96% | Barely speeds normal stone ramps (`-1.0 yr` shock relief only) |
| **`nile_access = year_round_canal` / `green_sahara_catchment`** | PASS | `21.1 yr` | `23.2` / `22.9 yr` | 96% | **Surprisingly small (`-0.2 to -0.5 yr`)** because **>95% of Khufu's stone is quarried locally on the Giza plateau**, never touching a Nile barge! |
| **`peak_workforce = 12,000` vs. `50,000`** | PASS / PASS | `21.1` / `21.1 yr` | `23.4` / `23.4 yr` | 94% / 94% | **Completely flat (`0.0 yr` gain)** above the `~10.2k` minimum — ramps saturate on headway, not warm bodies |

### Finding 10 — Separate Wildcard Catalog: (A) Physical Extremes of Existing Families & (B) Boundary Probes / Fringe Rescues
Rather than inflating the core 5-family Khufu count, we separate the remaining Targeted Wildcards
(`plans/wildcards/`) cleanly into **extreme corners of existing families** vs. **cross-site and
relaxed-world boundary probes**:

#### 10A. Extreme Optimizations & Specialized Arid `2560 BCE` Khufu Builds (Speedrun, Minimalist, Stealth, Wind-Treadwheel, Subterranean `G1–G8`)
| Wildcard (`plans/wildcards/`) | Exact Question Probed | Simulator v2.9 Verdict & Key Numbers | Physical Boundary Discovered |
|---|---|---|---|
| **#6: `20 yr × 1 Bench` Speedrun** (`wildcard-20yr-1bench-speedrun-v1.yaml`) | Can arid `2560 BCE` beat `<= 20 yr` on Dubray's `1` quarry bench? | **`1` shift: WALL** (`35%` max OT); **`2` shifts: `PASS`** (`13.08 yr`, **`100%` OT**, `P90 17.2 y`) | **`1 shift × 1 bench × <= 20 yr` IS a hard stochastic wall**, but **`2` staggered shifts** on Family #3's tapering 4-face IER (`0 m³` bulk walls) + recessed `25%` South core spine shatters `20 yr` (`13.08 yr` base, `7/9` exact T3 ceiling; `87%` OT even at `300 d × 8.5 h`!). |
| **#7: Ultra-Lean Desert Minimalist** (`wildcard-desert-minimalist-v1.yaml`) | Minimum possible workforce, firewood & timber for arid Khufu? | **`PASS`** (`20.89 yr`, **`95%` OT**, `0` DES, **`4,428` HC**, **`49.5 kt` fuel**, **`9,910 m³` timber**) | **Minimum physically viable Old Kingdom state is `~4,400–4,500` total people** (vs. Herodotus's `100,000` legend and Lehner's `15–25k` town): 1-bench 1-shift quarry + `22.9 m` mudbrick ramp + wooden-roller Family #3 IER + `550` water-portage donkeys + right-sized `2×45/52 mm` ropes (`-75%` rope wear)! |
| **#8: Subterranean `G1–G8` Architect** (`wildcard-subterranean-g8-khufu-v1.yaml`) | Do real `T1` underground tunnels (`G8`) break Khufu or Djoser? | **`PASS` (`G1–G8`, `ATTESTED`)** (`16.40 yr`, **`99%` OT**, `0` DES, `15.5k` HC) | Khufu's `1.05 × 1.20 m` single-heading tunnel misses the Course-20 seal window across central/high-volume bands (physically explaining the unfinished Subterranean Chamber!), while Djoser's **`5.7 km`** labyrinth takes **`1.78×` longer** than its Step Pyramid unless shafts branch into `24+` drifts or run `2` shifts. |
| **#9: Wind-Sail & Treadwheel Crane** (`wildcard-wind-treadwheel-v1.yaml`) | Can Egyptian linen sails or wooden treadwheels build Khufu with `0` bulk ramps & `0` counterweights? | **`PASS` (`G1–G8`)** (`19.72 yr`, **`93%` OT**, **`200/200` Exp-5**, `13.2k` HC, `33.4k m³` timber) | **Wind-sail torque wall:** Giza's `4–6 m/s` Etesian winds carry ample energy (`<300 m³` timber for 20 sail-wheels), **but** without Bronze-Age impossible gears (`MA <= 2.5×`) max out at `5.3–6.8 kN` (`3–4×` short of `2.3 t` blocks + `30%` calm hours). Pairing wind-assisted **wooden treadwheel capstans (`Courses 1–40` + granite spine)** with rolling cradles & apex levers achieves a clean zero-bulk-ramp, zero-counterweight `PASS`! |
| **#10: Zero-Evidence Stealth Architect** (`wildcard-stealth-zero-trace-v1.yaml`) | Can Khufu be built leaving almost ZERO permanent archaeological ruins? | **`PASS` (`G1–G8`)** (`18.65 yr`, **`94%` OT**, **`200/200` Exp-5**, **`0 m³` ramp masonry**, **`33.9k m³` fill**, **`0` internal seams**, `4` open corners) | **Dissolves the "missing massive ramp" paradox:** needs ONLY a compact `21.3 m × 106.7 m` sun-dried mudbrick approach (`18.4k m³`, half recycled) into the real `z = 21 m` Grand Gallery + perishable exterior cedar flank rails! Proves the 8 irreducible traces (quarry, mortar, copper slag, harbor, Grand Gallery, cedar, leveled bedrock) match what archaeologists actually find at Giza. |

#### 10B. Boundary Probes & Fringe Rescues (Cross-Site or Out-of-Epoch — Explicitly NOT Arid `2560 BCE` Khufu Families)
| Wildcard (`plans/wildcards/`) | Exact Question Probed | Simulator v2.9 Verdict & Key Numbers | Physical Boundary Discovered |
|---|---|---|---|
| **#4: Khafre `400 t` Bronze-Age Solver** (`wildcard-khafre-400t-bronze-age-v1.yaml`, Site #11) | Can `2520 BCE` wood/rope move `400 t` Khafre monoliths without iron? | **`PASS`** (`1.77 yr`, **`100%` OT**, **`9/9` T3**, `0` DES, `4,926` HC) | Direct human pull hits a `~200–250 t` wall (`0/56` at `400 t`), but **bedrock-socketed wooden capstans (`MA = 2.5×`)** close `400 t` cleanly (matching Fontana's 1586 `327 t` obelisk move). |
| **#11: Baalbek `800 t → 1,650 t` Roman Limit Breaker** (`wildcard-baalbek-roman-limit-v1.yaml`, Site #8) | Where does 1st-century CE Roman capstan technology itself break? | **`800 t`: PASS** (`1.08 yr`, `100%` OT, `9/9` T3); **`1,050 t`: Edge** (`2.12 MPa` sag); **`1,650 t` DAI: `HARD_FAIL` (`G5`)** | Authentic Vitruvian wooden-sheave *polyspasta* saturate at `MA_eff <= 8.33×` (`η_s = 0.88`): **`800 t` Trilithon** passes easily (`15` capstans), **`1,050 t` *Hajar al-Hibla*** hits peak self-flexural bending (`2.12 MPa`, matching its real quarry fissures), and **`1,650 t` DAI 2014** hits a genuine coupled Roman wall (`G5 -0.09` level, `BeamFoS = 0.77`, exploding to `42–72` capstans on a `+2%` quarry exit)! |
| **#5A: Water-Lock Rescue** (`wildcard-water-lock-rescue-v1.yaml`, `TENSIONED`) | Minimal relaxations to rescue hydraulic lifts? | **`PASS`** (`19.40 yr`, **`98%` OT**, `0` DES, `13.0k` HC, `11.9k m³` timber) | `12–15 m` locks STILL burst `4 m` walls (`FoS = 0.74–0.92`); true hydrostatic ceiling is **`<= 6.13 m` head** (pess) AND Giza has no catchment above `z = 60 m` -> only a **Green-Sahara lower-band (`z <= 51 m`, 9 lined locks) + dry IER/Hatnub hybrid** closes physics. |
| **#5B: Cast Geopolymer Rescue** (`wildcard-geopolymer-rescue-v1.yaml`, `TENSIONED`) | Can cast geopolymer pass arid `2560 BCE`? Minimal wet rescue? | **Arid: IMPOSSIBLE** (`183.7 kt > 140 kt` kiln floor); **Wet: `PASS`** (`18.89 yr`, **`93%` OT**) | At `65%` cast core (`900 °C` CaO), kiln fuel alone breaks arid `140 kt` before feeding 1 worker; switching to `green_sahara_wet` (`350 kt`) rescues it with strictly **`old_kingdom_attested`** tools (`237.4 kt` fuel, `10.6k m³` timber, ZERO `novel_stone_manipulation`). |
| **#3: Arid `2560 BCE` Oxen Diagnostic** (`wildcard-arid-oxen-v1.yaml`, Wave 1) | Do desert oxen fail on arid forage or ramp physics? | **`HARD_FAIL` (`G5`)** (`G7` forage passes at `3.58 / 15.0 kt/yr`) | Arid Giza can feed `~2,400–2,900` oxen; oxen fail Khufu ramps on **multi-yoke harnessing (`28 > 24` & `302 > 32` linked oxen) + steep wet-clay hoof slip**, matching Old Kingdom flat-causeway reliefs. |

---

## 2. Seven Explicit Methodological & Archaeological Caveats

1. **Macro analytical + 2D Micro-DES, not 3D FEA or dynamic shock physics:** `G1–G7` use closed-form
   equilibrium, Rankine earth pressures, Hertzian line contact, and 2D `SimPy`/`shapely` queueing.
   They do not simulate 3D foundation karst settlement, dynamic rope snap-back waves, wooden axle
   thermal charring cadence, or quarry-to-base overland sledge traffic queues. Micro-DES also
   evaluates congestion at `90%` nominal lane / `96%` nominal deck arrival rate rather than an
   unthrottled `>100%` arrival stress test.
2. **Feasibility ≠ historical proof (and *attested materials/tools* ≠ *attested ramp footprint*):**
   A `PASS` or `ATTESTED` concordance tag means *no unattested tools, machines, or anachronistic
   energy sources* — NOT that a specific ramp footprint is archaeologically proven:
   - *Straight dressed-stone South ramp + clinging spiral + 20% Hatnub monolith ramp (`02`,
     `agent3-strict-w1a-v7`):* A `323–358 m` South ramp crosses Khufu's active Main Quarry
     (Lehner 1985); zero archaeological traces of `23–34 m`-thick dressed-stone retaining walls
     exist at Giza; a `19 m`-wide `20%` stepped monolith ramp is an upper-bound extrapolation of
     Hatnub's `~3 m` rock-cut ramp (omitting Hatnub's post-hole bollards via `rope_redirection: none`);
     and burying all 4 corners under a 4-face spiral raises the classic `3.9'` alignment surveying
     objection (Petrie / Dorner / Lehner / Dash).
   - *Face-hugging living-ballast wooden funiculars (`agent1-v6`, `agent2-v6`):* Physically feasible
     in arid Bronze-Age wood/rope (`<= 35,000 m³` true ground-fed timber, `NOVEL_COMPATIBLE`), yet
     zero archaeological evidence of multi-track face-hugging funiculars or rotating 4th-Dynasty
     sheaves exists at Giza.
   - *Grand Gallery counterweight (`04b`, `06b`, `agent2-v6`):* Petrie's real Grand Gallery has a
     `1.04 m` central floor trench and 7 corbelled courses narrowing back to `1.04 m` at the
     ceiling; archaeologists note both Houdin's rail-guide reading of the 27–28 bench socket pairs
     and the competing Borchardt/Arnold interpretation (timber beams storing the 3 granite Ascending
     Passage plugging blocks), plus the absence of heavy rope-chafing grooves on the gallery walls,
     and `110 mm` hawsers exceed the largest surviving Old Kingdom Tura cave ropes (`~65–80 mm`).
   - *Houdin internal spiral (`04b`) & Rosell Roig IER (`06b`):* *ScanPyramids* muography (2017–2023)
     has not detected a continuous internal spiral tunnel, and stripped Old Kingdom pyramid cores do
     not show 4-channel helical backfill seams or corner-turning notches.
3. **Khufu reign length & Old Kingdom workforce uncertainty:** Khufu's reign spans **`~23–27 yr`**
   (Turin Canon lists `23 yr`; Diary of Merer is dated to "year after the 13th cattle count", which
   equals `~26–27 yr` only under strictly biennial counts; Tallet 2017). Excavations at **Heit
   el-Ghurab** (Lehner / AERA) date primarily to Khafre and Menkaure and imply `~15,000–25,000`
   total workers with a higher support-to-builder ratio than our `0.24` baseline (`supply.py` yields
   `~10,200` direct site workers on 1-shift `agent3-v7`, representing a lower-bound workforce). Note
   also that a 4th-Dynasty *phyle* was `~200` men subdivided into four `~40–50`-man *za* crews.
4. **Remaining transparent v2.5 modeling boundaries:** Steep `51.84°` tafla wetting uses uniform
   film evaporation rather than runoff hydraulics, wooden sheave-axle frictional charring cadence
   depends on grease/tallow re-application outside static mechanics, and short-stroke lever-inching
   of `400 t` Giza temple monoliths over `< 250 m` is inferred from the `G5` direct-dragging boundary
   rather than modeled as a dedicated multi-lever step-inching edge type.
5. **Aged papyrus rope lower bound:** Our T3 lower bound (`18 MPa`) comes from a 4,500-year-old
   desiccated Tura cave papyrus specimen, whereas fresh 4th-Dynasty haulage cordage also used
   stronger halfa grass, palm fiber, and flax (`30–65 MPa`).
6. **Composite & non-Egyptian site modeling scope:** Phase 6 tests cross-site generalization without
   engine tuning: `giza-khafre-temple` is a composite Giza temple benchmark pairing Khafre/Menkaure's
   upper-plateau mortuary temple monoliths (`~68–70 m` ASL) with Khafre's lower valley temple granite
   pillars (`~20 m` ASL) at a representative `58 m` ASL datum, while non-Egyptian sites reuse
   Giza-calibrated primitives (Puma Punku's `~65%` compacted-earth mound, `~0.6–10 t` andesite
   H-blocks/gateways, `131 t` sandstone slabs, and `90 km` Lake Titicaca quarry per Protzen & Nair
   2013; Vranich 2006; Sacsayhuamán's three stepped zigzag terraces as macro abstractions).
7. **Deterministic T3 sensitivities still carry wide empirical error bars:** Experimental stone-working
   rates (`Stocks 2003`: `3–18 cm³/hr` sawing, `5–25 cm³/hr` pounding) and quarry output (`0.20–0.55
   m³/worker-day`) span `2.5–6×` ranges, which is why all headline claims should be read alongside
   our `P10 / P50 / P90` Monte Carlo intervals rather than single-point durations.

---

## 3. Four-Round Peer-Review & Whistleblower Changelog (`v2 → v2.5` Steady State)

Before certifying **Simulator v2.5** at steady state, a 3-agent adversarial peer-review panel
(**Egyptology & Archaeology**, **Physics & Methodology**, and **Skeptical HN / Technical**) plus a
mandatory **Pharaoh Agent Whistleblower Disclosure Protocol** (`AGENTS.md`) ran **five audit-and-patch
cycles**, culminating in a **unanimous 3/3 `STEADY_STATE_CERTIFIED (0 P0s)`** verdict in Round 4:

- **Round 1 Peer Review (`v2 → v2.1`):** Removed hardcoded `26 m / 14 m` retaining-wall width caps
  (uncapped Rankine $V \propto H^3$ + `0.95 MPa` mudbrick crushing); fixed Menkaure (`3,500` blocks,
  course-span deadlines, `95%` dolerite + `5%` sawing, zeroed Courses 1–22 Tura, Shepseskaf mudbrick
  temples); replaced prose substring matching with typed `NovelAssumptionParams`; looped `G1–G5` over
  all `site.megaliths`; fixed Baalbek SW topography (`-2 m`) & `deck_side_m` podium interpolation;
  added Exp 5 rope-equalized control.
- **Round 2 Peer Review (`v2.1 → v2.2`):** Enforced Newton's 3rd Law on `G4` megalith rope tension
  (capped Bronze-Age `MA <= 2.5×`, removed `capstan_winch` anchor exemption); clamped Bronze-Age
  `flat_sledge` `mu_k >= 0.14`; charged full incremental Rankine walls + `G2` South plateau run on
  megalith inclines & outward cribbing on flat `NOVEL_EDGE` tracks; evaluated crest pullout at both
  `c_start` and lighter `c_end`; fixed `75 W → 80 W` central normalization.
- **Mandatory Whistleblower Debrief (`v2.2 → v2.3`, 12 of 15 self-reported exploits closed):** Fixed
  `p_ratio` cancellation bug so `coerced_slaves` honestly breaks all 3 Pharaoh Agents; enforced
  Petrie's real **`2.09 m` Grand Gallery width** (`max 27×85 mm` or `21×110 mm` across 3 staggered
  tiers); enforced `2*T*cos(theta)` 180°-wrap funicular crest pullout + finite rim-block sharing;
  added `living_climbers` gondola packing, boarding dwell, and `<= 0.18 m/s` vertical hoist cap;
  switched `G5` to `max_blk_kg` (exposing Course-1 `6.34 t` traction pinch); capped Bronze-Age rope
  diameter `<= 110 mm` & scaled wear by `(d/55 mm)²`; bounded apex fill recycling by `0.30 *
  rem_upper_core`; removed free `lanes_up > 4` timber cap; differentiated masonry (`600 m³/d`) vs.
  loose fill (`1,200 m³/d`); added `+1,200 m³` megalith rig timber & billed `external_fuel_paid`.
- **Round 3 Peer Review (`v2.3 → v2.4` Freeze):** Fixed ground-fed rig height timber & tafla area on
  non-ramp faces (`z_top` vs `z_top - z_bot`, catching `48k m³` timber on `agent1-v5` & `agent2-v5`);
  closed the **3D internal counterweight slipway geometry impossibility** (`z_handover + 0.5 *
  deck_side * grade >= z_meg`); added Grand Gallery `G5` counterweight trolley length (`<= 65%` of
  `46.7 m`) + multi-stroke re-rigging days + cedar cross-beam bending (`timber_beam_section_m2`);
  charged projecting `NOVEL_EDGE` megalith walls & guarded `wall_lo` by matching wall type/grade;
  enforced continuous 4-face `SPIRAL_RAMP` topology, single-helix vertical wrap pitch (`G2/G6/DES`),
  `G5` rope-file splay cap & steep wet-tafla foot traction, `+0.20 yr` same-face lane-tapering
  downtime, and fixed `12-w4-cast-geopolymer-core`'s `G5` slurry-basket check.
- **Final Micro-Polish & Site #11 (`v2.4 → v2.5`):** Closed the last 3 Round 6 whistleblower notes —
  added `NOVEL_EDGE` `counterweight_funicular` megalith `G5` trolley-length/stroke symmetry +
  intermittent ballast-reset crew billing, tied multi-lane `SPIRAL_RAMP` Micro-DES `corner_cap` to
  actual `corner_turn_pad_m` slot width (forcing `agent3-strict-w1a-v7` to declare a matching `15.0 m`
  4-lane corner terrace), included active deck-setting crews in billed headcount & decoupled
  `granite_specialists` from `peak_workforce` cap inflation, extended `>12%` wet-tafla foot traction
  to `SPIRAL_RAMP`, and added **Site #11 (`giza-khafre-temple`, `200–400 t` limestone monoliths)** to
  map the exact `120 t → 200 t → 400 t → 800 t` phase transition.
- **Round 4 Steady-State Verification (`3/3 STEADY_STATE_CERTIFIED, 0 P0s`):** All three independent
  reviewers verified v2.5, Site #11, and all three frozen Pharaoh winners with **zero P0 physics or
  historical bugs remaining**; folded in the final `P2` counterweight handover-elevation guard
  (`gates.py`) plus **Exp 6 (12-Family Viability Census)** and **Exp 7 (Disputed-Assumptions Global
  Sensitivity Matrix)**.
- **Targeted Wildcard Wave 1 & Untested-Branch Hardening (`v2.5 → v2.6`):** Unleashing 3 targeted
  Wildcard agents (`plans/wildcards/`) into previously untested branches discovered **Family #5
  (Herodotus-Isler + Parry Rolling Cradles, `20.1 yr / 92%` OT, zero bulk ramps)**, proved the
  **`412k m³` zero-sheave ramp floor**, proved **oxen fail on multi-yoke coordination rather than
  arid forage**, and hardened 10 untested code paths (`LEVER_TIER` 2-shift staffing, `active_faces`,
  `t3_pace_mult`, & step-relay headcount billing; `ROLLING_CRADLE` face-slope lock; `oxen_team`
  concurrent herd, multi-yoke cap, steep hoof-slip, megalith `+0.04` churn & `animal_w` credit;
  `HATNUB_RAMP <= 0.25`; `ZIGZAG_RAMP > 12%` traction; and `megalith_plan` tier compliance).
- **Targeted Wildcard Wave 2 & Two-Sided Feedback Hardening (`v2.6 → v2.7`):** Unleashing 4 more
  Wildcards (`plans/wildcards/`) solved Khafre's `400 t` monoliths via Bronze-Age wooden capstans,
  mapped exact hydrostatic (`<= 6.13 m` head, `<= 60 m` Giza watershed) and arid geopolymer (`183.7 kt`
  kiln floor) rescue boundaries, proved the `1 shift × 1 bench × <= 20 yr` wall vs. `2-shift`
  `13.08 yr` speedrun, and discovered the **`4,428`-worker / `49.5 kt`-fuel / `9,910 m³`-timber**
  arid Khufu minimalist floor. Simultaneously, our formalized **Two-Sided Agent Feedback Protocol**
  ([docs/methodology.md](methodology.md)) closed **6 more untested-branch loopholes**
  (`NovelAssumptionParams` proportional T3 friction/efficiency scaling, `req_capstan_men` /
  `req_meg_haulers` Engine 2 headcount billing, `WATER_LOCK` arid-climate + `<= 60 m` watershed +
  real manual pumping work + G2 width + lock-gate timber, decoupling `novel_stone_manipulation` from
  `has_hardened_tech` 10× granite saws, and `INTEGRATED_EDGE_RAMP` opposite-face collision + `>12%`
  wet-tafla traction) **AND fixed 2 valid agent modeling-dissent items** (removing phantom wet-tafla
  evaporation water from dry `rolling_wood` tracks, and giving soft cast-geopolymer marl digging
  `2×` quarry speed vs. dressed ashlar).
- **Optional Toggleable Gate `G8` Subterranean Engineering & Targeted Wildcard Wave 3 (`v2.7 → v2.9`):**
  Added optional `--subterranean` / `--subterranean-scale` Gate `G8` (`src/pyramids/engine2/subterranean.py`)
  with explicit `[low, central, high]` `BoundedValue` ranges for Khufu, Djoser (`5.7 km`), Khafre
  (`45k m³` NW scarp), and Menkaure, then unleashed **Wave-3 Wildcards #8–#11** with our full
  **Two-Sided Agent Feedback Protocol**: discovered Khufu's Course-20 seal bottleneck & Djoser's
  `1.78×` underground critical path, proved the Giza Etesian wind-sail torque wall + zero-ramp/zero-CW
  wooden treadwheel `PASS` (`19.72 yr`, `200/200` Exp-5), solved the "missing massive ramp" paradox
  with a `0 m³` ramp-masonry / `0`-seam / `33.9k m³`-fill Stealth Champion (`18.65 yr`, `200/200` Exp-5),
  and mapped the exact **`800 t → 1,050 t → 1,650 t`** Baalbek Roman engineering wall. Folded in
  **5 Whistleblower fixes** (`G8` delay propagation into stochastic shocks, `bedrock_corner="pessimistic"`
  volume mapping, realistic Hoek-Brown/Kirsch crown-pillar `FoS`, bulk `NOVEL_EDGE` `MA <= 2.5×`
  cap, and `water_pumped_paid` `0.35` efficiency cap) **AND 5 valid Modeling Dissent fixes** (smooth
  face-area tunnel cutter scaling, North-face-aware Course-19 seal friction, non-counterweight
  treadwheel `capstan_winch` efficiency & ballast exemption, volume-scaled apex cribbing, and signed
  `epoch_bce >= -2000` for 1st-century CE classical monuments).
- **Round 5 3-Lens Peer Review & Gate `G8` Hard-Realism Upgrade (`v2.9 → v3.1`):** Upgraded Gate `G8`
  with full downward `O₂/CO₂` oil-lamp extinction physics, crawlspace muck-traffic + vertical
  hoisting energy, Nile karst water-table flooding (`--subterranean-depth`), voussoir bedded-roof
  delamination, plan-level `SubterraneanPlan` strategies (`blind_tunnel`, `cut_and_cover_trench`,
  `rope_hoist_water_bags`, `return_vent_shafts`, `reuse_leveling_spoil_fraction <= 0.45`), and full
  two-way `G8 ↔ G7` resource/schedule/energy coupling. Round 5 Peer Review (Egyptology, Physics, HN)
  caught and closed **9 additional P0/P1 issues**: corrected peak *Akhet* flood rise above the
  alluvial floodplain (`+1.8 m` arid / `+4.5 m` wet) & Saqqara terrace elevation (`59 m` ASL,
  keeping Djoser's bone-dry `28 m` shaft dry while still flooding `45 m` deep Giza shafts); added
  voussoir clamping + Member II `2.0 m` bed thickness so Khufu's standing `8.3 m` Subterranean
  Chamber passes pessimistic T3; gated New Kingdom `shaduf_staged_lift`, `forced_bellows_duct`,
  limestone `fire_setting_spalling` (`CaCO₃ → CaO + CO₂`), and `32`-shaft spam in strict `W1a` /
  concordance / `40 m` shaft-spacing checks; removed `has_hardened_tech` magic O₂ bypass; fixed
  `2×` shift dewatering double-count & depth-derated shaft hoisting; unified Pass-2 `G7` schedule,
  copper, timber, and embodied energy; and tagged `adverse_direction: high` on all 4 subterranean
  site dossiers.
