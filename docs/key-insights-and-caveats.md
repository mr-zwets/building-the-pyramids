# Key Findings, Novel Insights & Methodological Caveats

This document distills the main quantitative findings of **Building the Pyramids (Simulator v2)**
alongside the exact counterfactual stress tests (`scripts/run_novel_insight_experiments.py`,
`reports/novel-insights-experiments.json`) and a transparent account of what this model **does not**
prove.

```bash
# Reproduce every number in this document in < 5 seconds:
uv run pyramids phase4
uv run pyramids phase5
uv run pyramids phase6
uv run python scripts/run_novel_insight_experiments.py
```

---

## 1. Five Quantitative Findings Worth Sharing

### Finding 1 — Menkaure's "Unfinished Granite" Emerges Directly From Copper-Sand Cutting Physics
Why did the tiny third Giza pyramid (**Menkaure**, `233k m³` — 11× smaller than Khufu) encase its
bottom 16 courses in pink Aswan granite, leave most of the outer granite bosses rough and undressed,
and abruptly switch back to soft Tura limestone at Course 16?

Plugging Menkaure into Simulator v2 with zero site-specific tuning — using Denys Stocks's (2003)
experimental granite-working rates (`9 cm³/hr` copper+quartz-sand sawing, `12 cm³/hr` dolerite
pounding, `2.2 g` copper lost per `cm³`) and a `450`-specialist Aswan/Giza granite workshop — yields
three crisp counterfactuals:

| Menkaure Granite Strategy | Granite Prep | Critical-Path Stall | Copper Lost | Total Years |
|---|---:|---:|---:|---:|
| Hypothetical **all 96 courses** in granite | `104.5 yr` | `102.2 yr` | `711.7 t` | **`117.3 yr`** |
| Observed **16 courses**, *fully* 6-face dressed | `37.3 yr` | `35.0 yr` | `262.0 t` | **`45.2 yr`** |
| Observed **16 courses**, **rough outer bosses left undressed** | `21.2 yr` | `18.9 yr` | `154.0 t` | **`29.0 yr`** |

Leaving the outer granite bosses rough cuts granite working time by **43%** and copper abrasion by
**41%**, pulling Menkaure right down to the edge of a single royal reign (and historically, Menkaure
died before finishing the outer dressing, which Shepseskaf completed in mudbrick). Khafre shows the
same early-course granite bottleneck (`15.3 yr` prep if fully dressed before Course 2), explaining
why Khafre stopped granite casing after just 1–2 courses.

> **Caveat:** If Menkaure staffed `~900` simultaneous dolerite pounders (twice our `450`-specialist
> cap) and dressed only narrow bedding/joint strips, rough-boss granite prep drops to `~10–11 yr` —
> comfortably inside his reign — while full 96-course granite casing still explodes past `50+ yr`.

---

### Finding 2 — The Geotechnical Ramp-Height Cliff (`z ≈ 55–60 m`) Explains Why Viable Designs Converge
Most textbook and YouTube ramp drawings fail basic Rankine gravity-wall equilibrium (sliding +
overturning + fractured rock-mass toe bearing). Sweeping freestanding retaining-wall height from
`20 m` to `90 m` on an `8.5%` straight ramp reveals a sharp physical cliff:

| Ramp Height $H$ | Dressed-Stone Gravity Wall `FoS` | Wall Base Each Side | Solid Wall Masonry (% of Khufu!) | Stable (`>= 1.20`)? |
|---:|---:|---:|---:|---|
| `30 m` | `1.57` | `14.4 m` | `2.4%` | Yes |
| `45 m` | `1.59` | `21.6 m` | `8.3%` | Yes |
| `55 m` | `1.58` | `26.0 m` | `14.9%` | Yes |
| `60 m` | `1.36` | `26.0 m` | `17.7%` | Marginal |
| `70 m` | `1.01` | `26.0 m` | `24.1%` | **Collapses** |
| `80.9 m` | `0.76` | `26.0 m` | `32.2%` | **Collapses** |

Every freestanding straight ramp above `~60 m` either collapses in overturning/sliding or requires
quarrying **25–40% of another Great Pyramid** purely for temporary retaining walls. That single
geotechnical cliff explains why Houdin, Lehner, our Blind AI Agent, and our 0-Slack Strict `W1a`
Agent all independently converged on a **`43–52 m` lower ramp handover**.

*(Similarly, Sneferu's mid-build slope bend on the **Bent Pyramid** from `54.45° → 43.37°` at
`z = 47.0 m` cut central base overburden stress by **`21.0%`** — `2.92 → 2.31 MPa` — and saved
`8.7%` of masonry volume on Dashur's cracking desert clay foundation.)*

---

### Finding 3 — Blind AI vs. Strict 4th Dynasty vs. Wildcard: A Genuine Engineering Pareto Frontier (Not One Winner!)
After three adversarial red-team reviewers audited our simulator and broke all three Round 2 winners
(catching 81 m wall collapse, 14.6-tonne rope self-weight, perpendicular wood roller crushing, steep
masonry anchor pullout, and missing camp baking fuel), all three Pharaoh Agents redesigned their
plans against **Simulator v2**. Running an additional **200-draw independent triangular Monte Carlo
sweep across all 25 T3 physical primitives simultaneously** (`exp5`) revealed an unexpected
trade-off:

| Khufu Plan (Simulator v2) | Concordance | Base | P50 / P90 (Shocks) | On-Time | **200-Draw T3 Survival** | Temp Fill | True Workers |
|---|---|---:|---:|---:|---:|---:|---:|
| **Strict W1a Agent #3 (`v3`, 0-slack, 1 shift)** | `ATTESTED` | `22.4 yr` | `26.5 / 29.3 yr` | `60%` | **`97.5%`** | `0.84M m³` | `8,889` |
| **Blind Mode A Agent #1 (`v3`, flank funicular)** | `NOVEL_COMPATIBLE` | `16.1 yr` | `19.4 / 21.6 yr` | `98%` | **`80.5%`** | `0.46M m³` | `20,018` |
| **Wildcard W6 Agent #2 (`v3`, core-trough)** | `TENSIONED` | `17.0 yr` | `19.1 / 21.1 yr` | `98%` | **`77.5%`** | **`0.05M m³`** | `16,204` |
| **`04b-houdin-steelman-2shift`** | `NOVEL_COMPATIBLE` | `16.8 yr` | `22.9 / 25.6 yr` | `95%` | `71.0%` | `0.53M m³` | `13,217` |
| **`06b-rosell-roig-steelman`** | `NOVEL_COMPATIBLE` | `21.0 yr` | `25.3 / 28.4 yr` | `75%` | `71.0%` | **`0.01M m³`** | **`6,869`** |

**The surprising trade-off:**
- **0-Slack Strict 4th-Dynasty `W1a`** (`1` daylight shift, `300 d/yr`, `8.5 h`, `2` quarry benches,
  rotating corvée+pros, zero pulleys, zero novel tech) **closes right on Khufu's Year 27 median
  (`P50 = 26.5 yr`)** AND achieves the **highest material-uncertainty survival (`97.5%`)** because
  direct straight-ramp hauling never suspends `60–72 t` granite beams on plant-fiber sheaves near
  the `18 MPa` aged-papyrus lower bound!
- **Counterweight / internal / funicular architectures** (`Blind v3`, `Wildcard v3`, `Houdin 04b`,
  `Rosell Roig 06b`) slash temporary ramp rubble (`0.01–0.53M m³`) and boost schedule certainty
  (`75–98%` on-time), **at the cost of higher sensitivity to plant-fiber rope strength (`71–80.5%`
  T3 survival)** and unattested mechanisms.

---

### Finding 4 — One Engine Across 10 Monuments Cleanly Separates Human Hauling From Iron Capstans
Evaluating **10 monuments** (`Djoser`, `Meidum`, `Bent`, `Red`, `Khufu`, `Khafre`, `Menkaure`,
`Baalbek 800 t`, `Puma Punku 131 t`, `Sacsayhuamán 125–200 t`) with **zero engine edits** shows
exact quantitative regime boundaries:

- **Djoser, Meidum, Bent, Red (`275k–1,694k m³`, no granite ceilings):** Close comfortably (`9.2–18.8 yr`,
  `94–100%` on-time, `3k–5.6k` workers) on pure Bronze-Age `<= 48 m` dressed-stone ramps + spirals.
- **Andean Megaliths (`Puma Punku` 131 t, `Sacsayhuamán` 125–200 t):** Fail narrow `12 m` ramps on
  `G5` hauler packing, **yet PASS with pure human hauling (zero iron/wheels/oxen)** once causeways
  widen to **`>= 16 m` (Puma Punku, `15/25` width×grade combos pass)** and **`>= 20 m` (Sacsayhuamán,
  `10/25` combos pass, `2.2 yr` at `3%` grade)** — matching Protzen's (1993) archaeological survey
  and Spanish chronicler accounts!
- **Baalbek (`800 t` Trilithon):** **`0 / 25`** pure human/Bronze-Age causeways pass (`12–30 m` wide,
  `2–8.5%` grade) — snapping plant-fiber ropes (`FoS = 0.46`) and overflowing corridor hauler limits
  — whereas Roman compound iron-pulley capstans (`D_iron_capstan`) close cleanly in `1.1 yr` (`100%`
  on-time), matching Adam (1977).
- **Khufu Parallelism Wall:** A 2-face mechanized gantry passes all 9 smaller monuments yet **fails
  Khufu (`28.2 > 27.0 yr`)** because 2 tracks cannot match multi-lane/4-face parallelism across
  `2.59M m³` of core masonry.

---

### Finding 5 — Neutral Falsification of Popular Extremes Without Orthodoxy Bias
Every fringe and mainstream hypothesis runs through the exact same `G1–G7` equations:
- **Water-lock elevator (`08`):** Hard-fails `G4` hydrostatic sliding (`0.34 MPa` bursts a 4 m
  unreinforced wall at `FoS = 0.32`), karstic seepage, and `60 m³` submerged granite pontoons.
- **Cast geopolymer core (`12`):** Hard-fails `G7` on arid biomass fuel (`900 °C` CaO lime
  calcination requires hardwood/charcoal exceeding Egypt's arid wood ceiling) alongside petrographic
  tensions.
- **Green Sahara Atlas elephants (`09`):** Physically viable in a wet early/mid-Holocene (`40 kt/yr`
  forage), **hard-fails `G7` in arid 4th-Dynasty Giza** (`10.3 kt/yr` 365-day forage > `6 kt/yr` cap).
- **Full straight external ramp (`01`):** Explodes to `22.6M m³` (`9×` Khufu), `1,725 m` plateau
  overflow, and `95.8 yr`.

---

## 2. Methodological Caveats: What This Model Does NOT Prove

Be explicit about these limits whenever citing results from this repository:

1. **Feasibility is not historical proof.** Showing that a strict 4th-Dynasty ramp hybrid (`P50 = 26.5 yr`)
   or Houdin's internal spiral (`16.8 yr`) or Rosell Roig's edge-ramp (`21.0 yr`) closes physics does
   **not** prove Khufu actually used that method. It narrows the space of *physically viable* hypotheses
   and identifies what physical traces (backfill seams, ramp spoil, corbel sockets, muography) would
   distinguish them.
2. **Macro + 2D Micro-DES, not 3D Finite-Element Analysis (FEA).** Our gravity-wall equilibrium,
   Hertzian roller contact, anchor pullout, and rope derating use textbook closed-form mechanics, not
   full 3D discrete-element masonry block-interlocking or nonlinear soil consolidation FEA.
3. **Simplified precision-craftsmanship & optical tolerances.** While we model quarry extraction,
   copper abrasion, Tura casing barges, and a top-down optical dressing tail, we do not simulate
   stone-by-stone millimeter fitting (`0.5 mm` casing joints, `2 mm` King's Chamber floor flatness)
   or surveying error propagation.
4. **Regional resource ceilings carry wide historical uncertainty.** Arid Bronze-Age ceilings for
   Sinai copper smelting (`8.5 t/yr + 35 t` stockpile), Byblos structural timber (`35,000 m³`), arid
   biomass fuel (`140 kt` wood+dung+brush), and Giza harbor berths (`28` seasonal phyle-equivalents)
   are order-of-magnitude archaeological estimates, not exact ledgers.
5. **Andean high-altitude hypoxia & multi-year political shocks.** Our Puma Punku (`3,850 m` ASL) and
   Sacsayhuamán (`3,700 m` ASL) dossiers use baseline human pull/power (acclimatized Andean populations
   partially compensate, though aerobic ceiling is lower than sea level), and national political/famine
   disruptions are modeled stochastically rather than historically scripted.
6. **AI agents reflect model priors + simulator feedback.** The Blind Mode A agent was blocked from
   reading `docs/theories.md` and `plans/baselines/`, but LLMs still carry general pretraining knowledge
   of physics and ancient engineering; its value is demonstrating rapid closed-loop engineering
   convergence under deterministic physics gates, not claiming a tabula-rasa mind.
