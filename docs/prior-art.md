# Prior Art and Reusable Open Datasets

Inventory of prior quantitative, engineering, computational, and AI-agent reconstructions of Great
Pyramid construction, where each stops, what open datasets can be reused in Evidence Track E1–E3,
and the specific gaps this repository is designed to close.

## Executive Summary

The open-source computational ecosystem for Great Pyramid construction is remarkably sparse. Almost
all existing quantitative work falls into one of three buckets:

1. **Closed or proprietary single-theory simulations** (Dassault Systèmes CATIA/DELMIA for Houdin;
   Cognitive Fab's *Polytrion* for Dubray & Choi).
2. **Single-hypothesis academic pipelines** built to validate one preferred geometry (Rosell Roig's
   Integrated Edge-Ramp framework).
3. **Static spreadsheets, CPM schedules, or prose/arithmetic reports** (including the only prior
   autonomous AI-agent study, K-Dense 2025).

No open-source, hypothesis-agnostic physics + logistics + 2D spatial DES comparator exists, no
clean canonical CSV/JSON of Petrie/Goyon's ~201–203 course heights is widely standardized, and no
physics-verified AI-agent engineering benchmark exists.

---

## 1. Computational Simulations & AI-Agent Prior Art (Directly Overlapping)

| Work | Method & Tooling | Key Quantitative Findings | What It Leaves Out / How We Go Further |
|---|---|---|---|
| **Vicente Luis Rosell Roig (2025/2026)** — *A computational framework for evaluating an edge-integrated, multi-ramp construction model of the Great Pyramid of Giza* (`arXiv:2511.06112`, *npj Heritage Science*; open data/code: Figshare `10.6084/m9.figshare.c.8341519.v1`) | Parametric 3D geometry + discrete-event block dispatch (DES) + staged FEA + Unity visualization | Models a 4-channel helical **Integrated Edge-Ramp (IER)** at $7^\circ\text{--}7.4^\circ$ (~12–13% grade), ~24–25 haulers per 3 t sledge, 4–6 min dispatch headways, completing ~2.3M blocks in 14–21 yr on-site (20–27 yr incl. seasonal pauses); staged FEA verifies self-weight stability of omitted edge channels | Built to validate **one bespoke theory (IER)** rather than compare competing paradigms on shared physics; omits quarry-face contention, Nile seasonality, mortar/copper/food/water logistics, and AI-agent design/discovery. (Open Figshare collection is directly reusable for cross-validation.) |
| **Jean-Jacques Dubray & Jong-Hun (Huni) Choi (2026)** — *A Critical Review of the Logistics and Construction Methods for the Great Pyramid Using a Discrete-Event Digital Twin* (Preprints.org `10.20944/preprints202609.1287.v2`; closed *Polytrion* platform) | Minute-by-minute supply-chain DES from Giza quarry face to setting crew across several ramp archetypes | **Major contrarian finding to test:** claims the **quarry face (~283 m³/day)** — not vertical lifting — is the binding bottleneck, leaving lifting crews idle ~9/10 days, making ramp architectures finish within months of each other, and requiring only ~5,800–6,900 average workers | Closed-source preprint; no 2D/3D swept-path corner collisions, no structural/geotechnical/hydrostatic physics gates, no 60 t granite megalith gauntlet or seasonal Nile/consumables closure, no autonomous agent optimization. |
| **K-Dense (Dec 2025)** — *Great Pyramid Construction Analysis* (`k-dense.ai`) | Hierarchical multi-agent LLM research report + static arithmetic | Rejects full straight ramp arithmetically; proposes 3-phase hybrid (external ramp to 43 m → internal ramp 43–100 m → levers 100–146 m); checks Grand Gallery counterweight only up to ~10 t | Purely static back-of-the-envelope arithmetic — **zero executable simulator, DES, or 3D geometry**; ducks the 50–70 t granite beams by stopping at 10 t; omits quarry faces, corner congestion, and irregular courses. |
| **Jean-Pierre Houdin & Dassault Systèmes (2005–2008)** — *Khufu Reborn* | Closed proprietary CATIA / DELMIA / Virtools 3D CAD & kinematics | Quantitatively checked 3D mass/CG, 43 m (~65% volume) inflection point, ~7% internal spiral geometry, open corner turning notches, and Grand Gallery counterweight kinematics | Single-theory advocacy on closed CAD software; no public stochastic DES, upstream supply chain, or multi-worldview testing. |
| **`danieliser/giza-pyramid-kit`** (GitHub) | Open Python stdlib + Three.js WebGL build visualizer & STL generator | Parametric layer-by-layer visual slicer coupling interior chamber voids to stepped core courses (illustrating Huni Choi's top-down deramping / switchback ramp) | Purely visual geometry; zero mechanics, friction, workforce, or throughput simulation. |

### The Rosell Roig vs. Dubray & Choi Tension (Priority Test for Our Engine)

The two strongest 2025–2026 computational papers reach sharply different bottleneck conclusions:
- **Rosell Roig (2025/2026)** treats lifting-ramp headway and structural geometry as the critical
  design problem (assuming stone is available at the base).
- **Dubray & Choi (2026)** argue quarry extraction (~283 m³/day) starves the lifting ramp ~90% of
  the time, rendering lifting topology nearly schedule-invariant (trading off earthwork volume
  rather than calendar years).

Because our architecture decouples **Engine 1 (`M_Stacking_Only`)** from **Engine 2 (`M_Coupled_Supply`)**
while keeping 2D Micro-DES corner/summit congestion and the 60 t granite gauntlet active, we can
directly test *which regime* (quarry-bound vs. ramp-bound vs. corner/summit-bound vs.
granite-milestone-bound vs. fuel/food-bound) actually governs each elevation band.

---

## 2. Classic Engineering, Project-Management & Empirical Anchors

| Work | Method | Key Takeaways to Incorporate |
|---|---|---|
| **Obayashi Corporation (1978)** (*Kikan Obayashi* No. 1) | Modern mechanized contractor cost/schedule counterfactual | ~5 yr, ~6,000 blocks/day using industrial saws, trucks, ~100 cranes, helicopter capstone — useful modern upper-bound sanity reference for W3 mechanized scenarios. |
| **Stuart Kirkland Wier (1996)** (*Cambridge Archaeological Journal* 6:150–163) | Closed-form energy, geometry & human power physics | Showed pure gravitational lift energy is modest (~10,000 workers over ~23 yr energetically feasible), proving that **friction, logistics, geometry, and peak loads** — not raw $mgh$ — decide feasibility. |
| **Craig B. Smith (2004)** (*How the Great Pyramid Was Built*) | Primavera P3 CPM schedule (80 WBS activities across 15 categories) | ~13,200–14,600 average / ~40,000 peak workforce; highlighted that **dismantling temporary ramps effectively doubles earthwork** and must stay inside the schedule. |
| **Frank Müller-Römer (2008/2011)** (LMU Munich Ph.D.) | Analytical throughput model of 4-sided ~26° tangential ramps + wooden winches | Showed multi-side parallel hoisting dramatically relaxes lower-third throughput constraints. |
| **Franz Löhner** (`cheops-pyramide.ch`) | Indie statics/friction calculators for 52° flank wooden tracks + fixed turning blocks + downward-walking crews | Worth encoding as a distinct flank-track mechanism to test capstan friction, rope wear, and runaway safety explicitly. |
| **Mark Lehner, Richard Redding & AERA (1990s–2020s)** | Excavated galleries, *bedja* bakeries, faunal butcher assemblages, NOVA quarrying trials | Anchors ~10,000–20,000 workforce provisioning (~high-protein cattle/sheep/goat diet + bread/beer) and baseline limestone quarry rates. |
| **Hemeda et al. / Salama et al. / GeoHazards (2026)** | PLAXIS 3D / FEA geotechnical & ambient-vibration studies | Confirms Giza bedrock stiffness, Khufu fundamental frequency (~2.3 Hz vs. ~0.6 Hz soil), and Meidum/Bent foundation-instability mechanisms; post-construction conservation focus only (no construction-phase temporary earthwork modeling). |

*Note on false positives:* `harifi/Giza-Pyramids-Construction-GPC` on GitHub is a metaheuristic math
optimization algorithm inspired metaphorically by pyramid ramps, not a physical simulator of Giza.

---

## 3. Reusable Open Datasets for Evidence Track E1–E3

| Track | Source | Contents | Format / Access |
|---|---|---|---|
| **E1 Course Heights** | **Flinders Petrie (1883)** (*Pyramids and Temples of Gizeh*, Ch. 5, Plates VIII–IX) + **Graham Oaten** Plate VIII errata | ~201–217 course heights, cumulative elevations, interior dimensions | Public-domain HTML/scans at `ronaldbirdsall.com/gizeh` & `thegreatpyramidofgiza.ca`; needs verified transcription into canonical CSV/JSON in E1. |
| **E1 NE-Ridge Courses** | **Georges Goyon (1978)** (*BIFAO* 78, pp. 405–413) | Systematic bottom-to-top measurement of 201 NE-ridge courses (138.745 m ± 0.5 cm; e.g., Course 1 = 150 cm, Course 35 = 127 cm jump, Course 173 = 49.5 cm) | BIFAO online archive & Digital Giza (`giza.fas.harvard.edu`); cross-verify against Petrie in E1. |
| **E1 Base & Orientation** | **Glen Dash & Joel Paulson (2015/2016)** (*AERAgram* 16.2; *JEA* 102) | 84-point GPS base survey: N 230.329 m, E 230.334 m, S 230.384 m, W 230.407 m; <1 arcmin corner orthogonality | Published tables via `aeraweb.org` & `glendash.com`. |
| **E1 Internal Voids** | **ScanPyramids** — Morishima et al. (2017, *Nature*) & Procureur et al. (2023, *Nature Comms.*) | Muography geometry of Big Void & endoscope-verified North Face Corridor (~9 × 2 × 2 m) | Open-access *Nature Communications* (2023) supplementary tables. |
| **E1 Plateau DEM** | **Copernicus DEM (GLO-30)** / ALOS AW3D30 via **OpenTopography** | 30 m global radar DEM covering Giza Plateau, escarpments, quarries, and Nile floodplain | Open GeoTIFF download via `opentopography.org`. |
| **E1/E2 Cross-Validation** | **Rosell Roig (2025/2026)** Figshare Collection | Parametric IER geometry, DES parameters, FEA inputs/outputs | Open DOI: `10.6084/m9.figshare.c.8341519.v1`. |
| **E2 Radiocarbon** | **Bonani et al. (2001)** (*Radiocarbon* 43:1297–1320) & **Bronk Ramsey et al. (2010)** (*Science* 328:1554–1557) | Bonani: 269 Old/Middle Kingdom mortar charcoal 14C dates; Bronk Ramsey: 211 short-lived plant 14C dates | Published open tables in *Radiocarbon* & *Science* SI. |
| **E2/E3 Primary Logistics** | **Diary of Merer** (Tallet 2017) & **AERA Faunal/Bakery Totals** (Lehner/Redding) | Exact Tura barge numbers: ~40-man phyle, ~70–80 t load (~30 blocks), 2–3 round trips per 10-day week (~6–7/mo, ~200 blocks/mo/crew) | Published tables in Tallet (2017) & AERA reports. |
| **E3 Experimental Physics** | **Stocks (2003)** & **Fall et al. (2014, *PRL* 112:175502)** | Measured copper-plus-sand granite/limestone cutting rates & copper loss; wet-sand capillary friction halving | Published experimental tables. |
