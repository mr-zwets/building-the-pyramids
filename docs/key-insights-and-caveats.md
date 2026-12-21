# Key Engineering Insights & Methodological Caveats (Simulator v2.2)

This document summarizes the sharpest, reproducible quantitative findings from **Simulator v2.2**
(Engine 1 `G1–G6` + 2D `SimPy`/`shapely` Micro-DES + Engine 2 coupled upstream supply `G7` +
10-monument cross-site validation + 5 counterfactual & Monte Carlo experiments), followed by
explicit methodological caveats and the two-round adversarial peer-review changelog (`v2 → v2.1 → v2.2`).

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

## 1. Six Reproducible Engineering Findings

### Finding 1 — The 60-Tonne Lane-Packing Wall & The Human-Hauling vs. Capstan Boundary (Khufu, Andes & Baalbek)
- **Khufu (`60 t` King's Chamber granite beams):** At `8.5–9.5%` grade on wetted tafla sleepers
  (`mu_k = 0.18`, Fall et al. 2014), continuous human pull (`190 N/worker`) demands **`817–847`
  simultaneous haulers** — physically impossible to pack inside a standard `8 m` ramp corridor
  (`~342` workers max). Every passing Khufu plan must take one of three quantitative escape routes:
  (1) synchronized burst heave-and-chock (`380 N` peak) on a `12–16.5 m` straight core ramp up to
  `z = 65 m` (`02-hybrid-external-ramp`, `agent3-strict-w1a-v4`), (2) an internal core-anchored
  Grand Gallery counterweight (`04b`, `06b`, `agent2-wildcard-v4`), or (3) a recessed straight
  counterweight core spine (`agent1-blind-balanced-funicular-v4`).
- **Cross-site megalith sweep (Exp 4, decoupled from bulk podium blocks, `56` cells each across
  `grade ∈ [-1%, 0%, 0.5%, 1%, 2%, 3%, 5%, 8.5%] × width ∈ [12..50 m]`, `48 × 90 mm` plant ropes):**
  - **Puma Punku (`131 t` Kimsachata red sandstone slabs, Tiwanaku):** **`44 / 56` PASS** on
    wetted-tafla/earthen skidways once `width >= 16 m` (matching Protzen & Nair 2013's human-haul
    demonstration); **`0 / 56` PASS** on acacia wood rollers (perpendicular-to-grain Hertzian
    crushing `> 11.5 MPa`).
  - **Sacsayhuamán (`120–128 t` Yucay limestone bastion monoliths, Cusco):** **`47 / 56` PASS** on
    earthen/tafla skidways once `width >= 12 m` (matching Protzen 1993 and Spanish chroniclers);
    **`0 / 56` PASS** on wood rollers.
  - **Baalbek Temple of Jupiter (`800 t` Trilithon, SW *Hajar al-Hibla* quarry sitting level /
    slightly uphill per Adam 1977 & Ruprechtsberger 1999):** **`0 / 56` PASS** with direct human
    pulling within standard `45 m` rope leads — even on a **level `0%` or `-1%` downhill `50 m`
    wide causeway**, `800 t` on wetted tafla (`mu_k = 0.18`) needs `~3,700` burst haulers vs.
    `2,204` corridor packing capacity (and `0 / 56` on wood rollers due to Hertzian crushing across
    23 scaled acacia rollers). By contrast, **Adam (1977)'s horizontal Roman compound wooden capstan
    + iron-axled/strapped wooden *polyspaston* tackle (`D_iron_capstan`, `MA = 6×`, `0%` grade)**
    passes cleanly in **`1.1 yr`** (`G5` margin `+0.088`, `5,729 m³` timber, `3.4 t` hemp rope wear).
  - *Boundary caveat:* Direct human hauling of `800 t` on level ground would only close if lead
    ropes extended `> 75 m` (`60+` ranks) or lubricated hardwood skids cut `mu_k <= 0.11`.

### Finding 2 — The Quarry-Bench Phase Transition & 2D Micro-DES Corner Queueing
- **Resolving the 2025–2026 quarry-bound vs. lift-bound debate (Dubray & Choi 2026 vs. Rosell Roig
  2025/2026):** In coupled Engine 2 (`G7`), a **1-bench** Giza quarry on a **1-shift (`300 d/yr`)
  calendar** (`331 m³/day`) makes Khufu strictly **quarry-bound** (`14%` on-time within `27 yr` even
  with fast lifting; 1-shift `agent3-strict-w1a-v4` breaks `G7` under `1 bench`). Opening **2+
  stepped benches** (`512+ m³/day`) — or running **2 staggered shifts** (`1.55×` daily extraction,
  which is why 2-shift `agent1-v4` and `agent2-v4` survive `1 bench` in the Tightening Ratchet) —
  flips the system back to **lift-bound**, where `workforce headcount` saturates on ramp headway
  while `operating hours / staggered shifts` scales schedule linearly (`shadow price ≈ -1.5 to -2.3 yr`
  per `+10%` working days).
- **2D Micro-DES corner queueing breaks deterministic ties:** Two plans tied deterministically at
  `18.8` vs. `18.9 yr` diverge sharply once `SimPy`/`shapely` simulates 2D sledge sweeping and
  turning-pad occupancy (`37%` vs. `88%` on-time; `1.42×` vs. `1.19×` congestion multiplier).
  Parallel 4-channel edge ramps (`06b-rosell-roig-steelman`, `21.0 yr / 75%` on-time) avoid the
  serial single-spiral corner bottleneck.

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
| **A. Observed 16 courses, rough outer bosses + anathyrosis** | 3,500 | 0.38 | **17.1 yr** (`8.5 yr`) | **20.7 yr** | 36.9 t | **PASS** |
| **B. Observed 16 courses + smoothing `7,000 m²` outer bosses** | 3,500 | 0.54 | **33.3 yr** (`16.7 yr`) | **37.0 yr** | 59.7 t | **HARD_FAIL** |
| **C. Observed 16 courses, hypothetical 6-face optical (15% saw)** | 3,500 | 1.00 | **86.3 yr** (`43.2 yr`) | **90.0 yr** | 326.9 t | **HARD_FAIL** |
| **D. Hypothetical ALL 96 courses in granite (rough bosses)** | 11,300 | 0.38 | **55.1 yr** (`27.6 yr`) | **58.4 yr** | 90.1 t | **HARD_FAIL** |
| **E. Hypothetical ALL 96 courses in granite (smoothed outer)** | 11,300 | 0.54 | **107.7 yr** (`53.8 yr`) | **110.9 yr** | 163.6 t | **HARD_FAIL** |

- **Takeaway:** With `450` granite specialists, leaving Menkaure's outer bosses rough is the exact
  margin that brings the monument inside a `~22 yr` reign (`20.6 yr`, `PASS`), whereas smoothing all
  `7,000 m²` of outer bosses requires roughly doubling the granite workforce (`~900` simultaneous
  pounders), and casing all 96 courses in granite fails even at `900` pounders (`27.6–53.8 yr` prep
  alone). By contrast, Khafre's **1 lowest course** of granite casing (`~270` blocks) takes just
  **`3.3 yr`** of granite prep and passes cleanly (`19.3 yr / 86%` on-time).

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
  before mudbrick toe bearing crushes above `~28–30 m` (whereas clinging spiral wraps like
  `agent3-strict-w1a-v4` can use mudbrick above `30 m` because each wrap rests on stepped pyramid
  courses with low local fill depth). (b) Dressed-stone retaining walls push straight ramps to
  `~35–60 m`, beyond which temporary walls alone consume **`>20–52%` of another Great Pyramid** in
  quarried stone and overflow the South plateau.
- *Supplementary Bent Pyramid geometric note (Exp 3):* Flattening Dashur's Bent Pyramid from
  `54.45° → 43.37°` at `z = 47.04 m` cut total masonry volume by **`8.7%`** (`1.585M → 1.447M m³`;
  mean base load `W/A: 0.97 → 0.89 MPa`, vs. Red Pyramid's `0.77 MPa`) and cut **remaining upper
  masonry above the bend by `32.5%`**. Archaeologically, this load/schedule relief was subordinate
  to **differential settlement of soft *tafla*/gravel beneath the outer girdle** (which cracked the
  chambers at `z ≈ 47 m`, requiring cedar shoring beams) and the structural transition from
  inward-sloping accretion courses to horizontal courses (Maragioglio & Rinaldi 1964; Mendelssohn
  1974; Dorner 1986; Lehner 1997).

### Finding 5 — 200-Draw Correlated T3 + Mass Monte Carlo: Rope Robustness Is a Rigging-Sizing Requirement, Not a Counterweight Flaw (Exp 5)
Sampling all **34 varying T3 physical primitives** (with correlated human pull/power) plus monolith
mass (`45–72 t`) across **200 random worlds**, we ran BOTH as-submitted plans AND a **rope-equalized
control** (`32 × 85 mm` hawsers, which still fit inside the `5.2 m` Grand Gallery sheave-packing
width: `16 × 0.187 = 2.99 m <= 4.42 m`):

| Khufu Plan (`200` correlated T3 + mass draws) | As-Submitted Survival | Rope-Equalized (`32×85 mm`) | T3 `P10 / P50 / P90` | Primary Failure Mode |
|---|---:|---:|---:|---|
| **`agent1-blind-balanced-funicular-v4`** (Blind Mode A) | **`100.0%` (`200/200`)** | **`100.0%` (`200/200`)** | `16.5 / 16.6 / 16.8 yr` | None (`0`) |
| **`agent2-wildcard-v4`** (W6, 9-track funicular) | **`99.5%` (`199/200`)** | **`99.5%` (`199/200`)** | `10.2 / 10.3 / 10.4 yr` | `G4` rope (`1`) |
| **`04b-houdin-steelman-2shift`** | `70.0%` (`140/200`) | **`99.5%` (`199/200`)** | `16.6 / 17.0 / 17.7 yr` | `G4` rope (`60 → 1`) |
| **`06b-rosell-roig-steelman`** | `70.0%` (`140/200`) | **`99.5%` (`199/200`)** | `20.6 / 21.1 / 21.8 yr` | `G4` rope (`60 → 1`) |
| **`agent3-strict-w1a-v4`** (0-Slack Strict `W1a`) | **`93.5%` (`187/200`)** | *(already `28×85 mm` direct)* | `18.5 / 20.3 / 25.5 yr` | `G7` quarry/reign (`13`) |

- **What the control experiment proved:** An earlier un-controlled sweep made Strict `W1a` look
  intrinsically safer than counterweight hybrids (`93.5%` vs. `70.0%`). Both the rope-equalized
  control (`32 × 85 mm` hawsers inside `5.2 m` Grand Gallery sheave clearance) and the Round 4
  Pharaoh redesigns (`agent1-v4` at `100.0%`, `agent2-v4` at `99.5%`) prove that gap was purely a
  **rigging-margin design choice**, NOT an intrinsic counterweight failure mode. Meanwhile, 0-slack
  1-shift Strict `W1a` (`agent3-strict-w1a-v4`: `21.1 yr` base, `89%` shock on-time, `93.5%` T3
  survival) remains sensitive to Giza 2-bench quarry-rate variance (`P90 = 25.5 yr`).

### Finding 6 — Datum-Split Energy Floor, Tightening Ratchet & Neutral Fringe Evaluations
- **Datum-split gravity floor:** Lifting Khufu's `2.13M m³` (`4.97 Mt`) net masonry costs **`1.95 TJ`**
  above base (`z = 0`), plus **`0.70 TJ`** out of the `-15 m` Mokattam quarry and **`0.09 TJ`** up
  the `+43.5 m` harbor escarpment (`2.74 TJ` pure gravity floor; **`8.1–12.2 TJ`** real mechanical
  work across passing plans once slope friction, horizontal deck drag, quarry-to-base drag, and temp
  fill are included).
- **Monotonic Tightening Ratchet (`reports/phase5-agent-leaderboard.md`):** Running the ratchet
  across Round 3 forced Wildcard `agent2` to drop all non-load-bearing crutches (`6500 BCE`, Green
  Sahara, `120` oxen, `hydraulic_internal`): in Round 4 (`agent2-wildcard-v4`), it runs in historical
  `2560 BCE` arid Giza (`NOVEL_COMPATIBLE`, `0.02M m³` fill, `10.3 yr` base via 9 parallel
  high-cadence living-ballast funicular tracks on 2 professional shifts) and survives all 8 ratchet
  probes — while zero-slack 1-shift `agent3-strict-w1a-v4` (`21.1 yr`, `89%` on-time) cleanly shows
  which probes (`1 bench` quarry, `<=20 yr` reign, `coerced_slaves`) bind an attested 1-shift build.
- **Neutral fringe evaluations (`reports/phase4-baseline-matrix.md`):**
  - **Water-lock elevator (`08`):** `HARD_FAIL` — led by **`27.9 TJ`** manual Nile water-lift
    pumping energy (`64.3 yr`), catastrophic karstic limestone seepage in unlined shafts, and
    `>60 m³` submerged pontoon displacement per King's Chamber granite beam.
  - **High-lime cast geopolymer (`12`, `5%` CaO at `900 °C`):** Fails cleanly and exclusively on
    **`G7` biomass fuel (`206.7 kt > 140 kt` arid ceiling)**; note that low-lime natron/clay recipes
    (Davidovits) reduce kiln fuel and are primarily constrained by T1 petrographic evidence
    (horizontally bedded nummulite fossils, Klemm & Klemm 2008; Jana 2007) and Merer's solid-block logs.
  - **Green Sahara elephants (`09`, W2):** **Physically `PASS`es** inside a wet `80 yr`
    multi-generational build (`28.6 yr`, `100%` on-time, `TENSIONED` on T1/T2 archaeology); elephant
    absence at 4th-Dynasty Giza is an ecological/archaeological constraint rather than an absolute
    Nile Valley fodder impossibility.
  - **W3 mechanized gantry (`11`):** **Physically `PASS`es** (`10.2 yr`, `99%` on-time, `TENSIONED`
    on T1/T2 archaeology — zero alloy wear residues or mechanical foundations at Giza).

---

## 2. Seven Explicit Methodological & Archaeological Caveats

1. **Macro analytical + 2D Micro-DES, not 3D FEA or dynamic shock physics:** `G1–G7` use closed-form
   equilibrium, Rankine earth pressures, Hertzian line contact, and 2D `SimPy`/`shapely` queueing.
   They do not simulate 3D foundation karst settlement, dynamic rope snap-back waves, or individual
   block masonry-joint friction redistribution.
2. **Feasibility ≠ historical proof:** A `PASS` only proves physical non-falsification inside our
   equations. Notice the key archaeological tensions on our passing plans:
   - *Straight dressed-stone South ramp + clinging spiral (`02`, `agent3-strict-w1a-v4`):* A `496 m`
     straight megalith ramp perpendicular to Khufu's south face crosses Khufu's active Main Quarry
     (Lehner 1985), zero archaeological traces of `18–34 m`-thick dressed-stone ramp retaining walls
     exist at Giza, unassisted human hauling on `13.0–13.5%` grades exceeds excavated Old Kingdom
     ramp norms (`5–10%`, Arnold 1991), and burying all 4 corners under a wrap-around spiral
     (`corners_kept_exposed: 0`) raises the classic `3.9'` alignment surveying objection (Petrie /
     Dorner / Lehner / Dash).
   - *High-cadence wooden funiculars (`agent1-v4`, `agent2-v4`):* Physically feasible in Bronze-Age
     wood/rope (`NOVEL_COMPATIBLE`), with `agent2-v4` reaching `10.3 yr` by deploying **9 parallel
     face-hugging funicular tracks on 2 professional shifts**, yet zero archaeological evidence of
     multi-track face-hugging funiculars or rotating sheaves exists at Giza.
   - *Houdin internal spiral (`04b`):* Grants unattested 4th-Dynasty rotating sheaves, and
     *ScanPyramids* muography (2017–2023) has not detected a continuous internal spiral tunnel.
   - *Rosell Roig 4-channel IER (`06b`):* Stripped Old Kingdom pyramid cores do not show 4-channel
     helical backfill seams or corner-turning notches.
   - *Lehner (1985, 1997)* proposed a continuous quarry-to-wrap-around spiral ramp rather than a
     perpendicular straight ramp handover; *Houdin (2007)* chose `43 m` to match the King's Chamber
     floor, not a Rankine cliff.
3. **Khufu reign length & Old Kingdom workforce uncertainty:** Khufu's reign spans **`~23–27 yr`**
   (Turin Canon lists `23 yr`; Diary of Merer is dated to "year after the 13th cattle count", which
   equals `~26–27 yr` only under strictly biennial counts; Tallet 2017). Excavations at **Heit
   el-Ghurab** (Lehner / AERA) date primarily to Khafre and Menkaure and imply `~15,000–25,000`
   total workers with a higher support-to-builder ratio than our `0.24` baseline (`supply.py` yields
   `~7,000–9,000` on 1-shift plans, representing a lower-bound site headcount). Note also that a
   4th-Dynasty *phyle* was `~200` men subdivided into four `~40–50`-man *za* crews (like Merer's).
4. **Aged papyrus rope lower bound:** Our T3 lower bound (`18 MPa`) comes from a 4,500-year-old
   desiccated Tura cave papyrus specimen, whereas fresh 4th-Dynasty haulage cordage also used
   stronger halfa grass, palm fiber, and flax (`30–65 MPa`).
5. **Unmodeled Giza `200–400 t` temple monoliths:** Menkaure's mortuary temple (`~200–220 t`) and
   Khafre's temples (`~100–400 t`) contain limestone blocks moved by 4th-Dynasty Egyptians without
   iron capstans — a priority future validation target for the `120 t` vs. `800 t` haulage gap.
6. **Non-Egyptian site modeling scope:** Phase 6 tests cross-site generalization without engine
   tuning, but non-Egyptian sites reuse Giza-calibrated primitives: Puma Punku is modeled with its
   `~65%` compacted-earth mound, `~0.6–10 t` andesite H-blocks/gateways, `131 t` sandstone slabs,
   and `90 km` Lake Titicaca quarry (Protzen & Nair 2013; Vranich 2006), while Altiplano non-timber
   sledging and Sacsayhuamán's three stepped zigzag terrace walls remain macro abstractions.
7. **Deterministic T3 sensitivities still carry wide empirical error bars:** Experimental stone-working
   rates (`Stocks 2003`: `3–18 cm³/hr` sawing, `5–25 cm³/hr` pounding) and quarry output (`0.20–0.55
   m³/worker-day`) span `2.5–6×` ranges, which is why all headline claims should be read alongside
   our `P10 / P50 / P90` Monte Carlo intervals rather than single-point durations.

---

## 3. Two-Round Peer-Review Changelog (`v2 → v2.1 → v2.2`)

Before publishing these insights, a 3-agent adversarial peer-review panel (**Egyptology &
Archaeology**, **Physics & Methodology**, and **Skeptical HN / Engineering**) ran **two full audit
rounds** against every line of code, site dossier, Pharaoh Agent submission, and claim:

**Round 1 (`v2 → v2.1`) — 5 publish-blocking issues resolved:**
1. **Removed hardcoded `26 m / 14 m` retaining-wall width caps (`closed_form.py`):** Replaced a
   synthetic `60 m` FoS collapse with uncapped Rankine equilibrium (cubic masonry explosion
   $V \propto H^3$) and physically grounded cellular mudbrick crushing (`0.95 MPa`, passing at
   `20–25 m` and crushing above `~28–30 m`).
2. **Fixed Menkaure's Course-2 serialization, block count, copper-sawing & Shepseskaf error:**
   Replaced `480` blocks + `35%` 6-face sawing + `length_m * 0.65` hack with real `~3,500` blocks
   (`~10,500 m³`), course-span deadlines (`Courses 1–22`), `95%` dolerite pounding + `5%` selective
   sawing, zeroed Courses 1–22 Tura double-count, and corrected Shepseskaf's mudbrick temples.
3. **Closed 4 `gates.py` loopholes:** Eliminated ALL English prose substring matching (`"living"`,
   `"roller"`, `"counterweight"`) via typed `NovelAssumptionParams` fields; removed the discontinuous
   `grade >= 0.80` anchor-pullout cliff; looped `G1–G5` over **all** `site.megaliths`; added Grand
   Gallery sheave-packing width checks, megalith rope wear, and weak T3 headway coupling.
4. **Fixed Baalbek inverted topography, vertical-podium taper & Andean site data:** Corrected
   Baalbek's SW quarry to level/uphill (`-2 m`), interpolated `SiteDossier.deck_side_m` from
   `courses.csv`, scaled wood rollers with monolith length/width, gave Roman `D_iron_capstan` real
   `G5` capstan traction + timber/rope wear, fixed Puma Punku H-blocks (`~0.6 t`, no Egyptian
   copper-sawing tag), and decoupled bulk podium blocks from Exp 4's monolith sweep.
5. **Added the Exp 5 rope-equalized control:** Proved that the apparent `70%` vs. `93.5%` survival
   gap was a rope-sizing margin choice (`75 mm → 85 mm` raises all counterweight hybrids to
   `99.5–100.0%`), preventing an overclaimed architectural trade-off.

**Round 2 (`v2.1 → v2.2`) — 5 subtle Round 4 Pharaoh Agent loopholes closed:**
1. **Newton's 3rd Law & Bronze-Age `MA` cap (`gates.py`):** Removed `/ ma_div` from `G4` megalith
   rope tension (static equilibrium: total parallel rope cross-section carries `100%` of `F_load`
   regardless of capstan lever or tackle!), removed the `capstan_winch` anchor-pullout exemption,
   and capped Bronze-Age `MA <= 2.5×` (blocking anachronistic 4:1–8:1 multi-fall *polyspasta*
   without `hardened_alloy_mechanical`).
2. **Flat-sledge tribology floor (`gates.py`):** Clamped Bronze-Age `flat_sledge` `NovelAssumption`
   friction to `>= 0.14` (Fall et al. 2014 experimental wetted-tafla lower bound), blocking `0.058`
   wet-ice claims.
3. **Megalith incline Rankine walls & `G2` plateau check (`gates.py`):** Charged full incremental
   dressed-stone Rankine retaining-wall masonry (`+380k m³` on `agent3-v4`'s `35 → 65 m` straight
   megalith ramp) to `G1`/`G7` plus `G2` South plateau checks, and charged real outward-projection
   cribbing for `NOVEL_EDGE` tracks flatter than the pyramid face.
4. **`SPIRAL_RAMP` volume/throughput closure & crest anchor at `c_end` (`gates.py`):** Scaled
   `SPIRAL_RAMP` fill/masonry/surface by `n_faces` to match `n_faces` parallel spiral streams, and
   evaluated external crest anchor pullout at BOTH `c_start` and lighter `c_end` top-course blocks.
5. **Exact central power normalization (`80.0 W`) & cross-doc sync:** Fixed `75 W → 80 W` in T3
   headway coupling (`t3_pace_mult == 1.000` at central primitives) and synchronized every report
   and markdown table verbatim to live `v2.2` JSON outputs.
