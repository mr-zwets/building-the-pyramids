# Key Quantitative Findings, Cold-Read Audit & Methodological Caveats (Simulator v3.2)

This document summarizes the reproducible constraint and sensitivity findings from **Simulator
v3.2** — Engine 1 (`G1–G6`) + 2D `SimPy`/`shapely` Micro-DES + Engine 2 coupled upstream supply
(`G7`) + optional Gate `G8` subterranean checks + 11-monument cross-site validation + **7
counterfactual & Monte Carlo experiments** — together with our **Cold-Read Audit Casualty Log
(`v3.1 → v3.2`)** and **8 explicit methodological caveats**.

> **Scope & Epistemic Framing:** These results are **macro-level physical and logistical bounds**,
> not historical proofs or 3D finite-element / dynamic rigging certifications. Analytical models do
> not *prove* how ancient monuments were built; they identify which parameters actually move
> physical bottlenecks, which widely debated variables barely change the outcome, and which
> speculative ideas fail conservation laws or survive only by invoking unattested machinery. All
> internal audit rounds were **Automated 3-Perspective AI Red-Teaming** (not human academic peer
> review), followed by a zero-history **Cold-Read Audit** whose bug catches are documented in
> Section 2 below.

All numbers below reproduce deterministically in `< 5 s` via:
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

> **Robustness notice (constant-sensitivity audit, 2026-12-21):** PASS verdicts in this document
> are deterministic results at one set of engine constants, most of which carry no source. Under a
> joint `±25%` perturbation of the 31 unsourced constants that decide Khufu verdicts, the passing
> plans pass in only 14–66% of draws (Strict W1a 61%, Houdin 2-shift 27%, Rosell Roig IER 14%),
> while the `v3.2` casualty wildcards fail in 100% (but rest on 9 uncited `v3.2` rules; see
> [rule-ablation-audit.md](../reports/rule-ablation-audit.md)). The `~15.6k` headcount match with Heit el-Ghurab
> follows a `v3.2` parameter change (`support_ratio 0.16 → 0.28`) and is not independent
> validation. See [contested-constants.md](contested-constants.md).

## 1. Core Quantitative Constraint & Sensitivity Findings (Strongest Results First)

### Finding 1 — Menkaure's Unfinished Granite Bosses Emerge Directly from Dolerite-Pounding Rates (Exp 1)
Archaeology records a well-known puzzle on Menkaure's Pyramid (`65.5 m`, `233k m³`, reign
`~18–22 yr`): the bottom **16 courses** (`z ≈ 15.5 m`, `~10,500 m³`, `~3,500` blocks, `~7,000 m²`
outer face) are Aswan pink granite with **rough outer quarry bosses left undressed** (except around
the north entrance and mortuary-temple junction), while Courses 17–96 switch to Tura limestone and
Shepseskaf hastily finished the temples in mudbrick (Reisner 1931; Lehner 1997).

Modeling the `~3,500` granite blocks with concurrent course-span prep (`Courses 1–22`), `95%`
dolerite pounding + `5%` selective copper sawing (`Stocks 2003`; `Arnold 1991`), and explicit
`dressed_face_fraction` bounds the schedule impact cleanly:

| Menkaure Counterfactual (`22 yr` reign cap, `450` specialists) | Blocks | Dressed Frac. | Prep (`450` / `900` spec.) | Coupled Total | Copper | Verdict (`22 yr`) |
|---|---:|---:|---:|---:|---:|---|
| **A. Observed 16 courses, rough outer bosses + anathyrosis** | 3,500 | 0.38 | **~17 yr** (`~8.5 yr`) | **~21.8 yr** | ~37 t | **PASS** |
| **B. Observed 16 courses + smoothing `7,000 m²` outer bosses** | 3,500 | 0.54 | **~33 yr** (`~16.7 yr`) | **~38.0 yr** | ~60 t | **HARD_FAIL** |
| **C. Observed 16 courses, hypothetical 6-face optical (15% saw)** | 3,500 | 1.00 | **~86 yr** (`~43.2 yr`) | **~91.0 yr** | ~327 t | **HARD_FAIL** |
| **D. Hypothetical ALL 96 courses in granite (rough bosses)** | 11,305 | 0.38 | **~55 yr** (`~27.6 yr`) | **~59.5 yr** | ~90 t | **HARD_FAIL** |
| **E. Hypothetical ALL 96 courses in granite (smoothed outer)** | 11,305 | 0.54 | **~108 yr** (`~53.8 yr`) | **~112.0 yr** | ~164 t | **HARD_FAIL** |

- **Takeaway & Caveat:** At `450` granite pounders, leaving Menkaure's outer bosses rough is the
  exact margin that brings the build inside a `~22 yr` reign, whereas smoothing all `7,000 m²` of
  outer bosses requires roughly doubling the granite crew (`~900` simultaneous pounders), and casing
  all 96 courses in granite misses `22 yr` even at `900` pounders (`~28–54 yr` prep alone). By
  contrast, Khafre's single bottom granite course (`~270` blocks) takes only `~3.3 yr` of prep.
  *(Caveat: `Stocks 2003` dolerite-pounding rates span `5–25 cm³/hr` [~5× uncertainty], so absolute
  years scale inversely with assumed crew size and pounding rate; the relative `~2×` jump from rough
  bosses to smoothed outer faces is rate-independent.)*

### Finding 2 — Quarry-Bench Phase Flip & Why Nile Canals / Huge Headcounts Barely Move Khufu's Schedule (Exp 7)
Perturbing every disputed assumption one-at-a-time on our 0-slack strict `W1a` Khufu reference build
(`agent3-strict-w1a-v7`, `v3.2` workforce `~15.6k`, inside Lehner's `15,000–25,000` Heit el-Ghurab
estimate only after the `v3.2` `support_ratio 0.16 → 0.28` change, so not independent validation;
see [contested-constants.md](contested-constants.md) §5) separates parameters into **true bottlenecks**
vs. **surprisingly flat variables**:

| Disputed Assumption Perturbation (`agent3-strict-w1a-v7`, `v3.2`) | Verdict | Base | Shock `P50` | On-Time (`27 yr`) | Quantitative Takeaway |
|---|---|---:|---:|---:|---|
| **Baseline (`2` benches, `1` shift, `300 d/yr`, seasonal Nile, arid)** | **PASS** | `~21 yr` | `~23.3 yr` | **94%** | Reference 0-slack Old Kingdom build (`~15.6k` site HC) |
| **`quarry_active_benches = 1`** (Dubray & Choi single-bench limit) | **HARD_FAIL (`G7`)** | `~30 yr` | `~31.8 yr` | **2%** | **#1 structural bottleneck on 1-shift builds** — flips system from lift-bound to quarry-bound |
| **`shifts_per_day = 2`** (with `v3.2` `1.35×` twilight/night penalty) | PASS | `~15.6 yr` | `~18.8 yr` | **99%** | Operating hours scale duration nearly linearly (subject to night-lighting/fuel costs) |
| **`working_days = 240` vs. `340 d/yr`** | PASS / PASS | `~26` / `~18.7 yr` | `~28.9` / `~20.8 yr` | **12%** / **98%** | Calendar utilization is a first-order lever (`~-1.5 to -2.4 yr` per `+10%` days) |
| **`labor_regime = coerced_slaves`** (`0.68×` output, `12%` rework, `22%` guards) | **HARD_FAIL (`G7`)** | `~27.2 yr` | `~31.4 yr` | **3%** | **Parametric sensitivity:** under stated coerced-labor penalties (`0.68×` output), reign closure fails (`~27.2 > 27.0 yr`) — not a law of thermodynamics, but a direct consequence of productivity/rework assumptions |
| **`nile_access = year_round_canal` / `green_sahara_catchment`** | PASS | `~21 yr` | `~23.1` / `~22.9 yr` | **96%** | **Tiny effect (`-0.2 to -0.4 yr`):** because **`>95%` of Khufu's mass is local Giza limestone**, seasonal barge windows for Tura/Aswan stone rarely govern the critical path |
| **`peak_workforce = 12,000` vs. `16,000` vs. `50,000`** | **FAIL** / PASS / PASS | `~21 yr` | `~23.3 yr` | **94%** | Below `~15.6k` (energy-consistent quarry + stacking + camp floor) `G7` fails; **above `~16k`, duration is completely flat (`0.0 yr` gain)** because ramps saturate on lane headway, not warm bodies |
| **`animals = 250` elephants (arid vs. wet `120`)** | **FAIL (`G7`)** / PASS | `~21 yr` | `~23.3` / `~22.8 yr` | 94% / 96% | Climate/epoch acts as a **resource gatekeeper** (fodder, timber `35k→120k m³`, kiln fuel) rather than accelerating normal stone ramps |

- **Resolving the 2025–2026 quarry-bound vs. lift-bound tension (Dubray & Choi 2026 vs. Rosell Roig
  2025/2026):** In this model the binding constraint switches with quarry configuration. The switch
  point is set by two unsourced constants (`quarrymen_per_m_face = 1.05`, `extra_bench_face_gain =
  0.55`, `evidence/engine-constants.yaml`), so this is a hypothesis to test, not a resolution. A
  **1-bench, 1-shift** Giza quarry
  (`~331 m³/day`) is strictly **quarry-bound** (`~30 yr`); opening **2+ stepped benches**
  (`~512+ m³/day`) or running staggered shifts flips Khufu back to **lift-bound**, where ramp
  headway and corner turning govern.

### Finding 3 — The `~200–250 t` Direct Human-Hauling Wall & Cross-Site Megalith Boundary (Exp 4)
Sweeping `grade ∈ [-1%, 0%, 0.5%, 1%, 2%, 3%, 5%, 8.5%] × corridor width ∈ [12..50 m]` (`56` cells
each, `48 × 90 mm` plant ropes, decoupled from bulk podium masonry) across Andean, Giza, and Roman
megalithic sites maps a clean mechanical phase boundary:

- **Khufu (`60 t` King's Chamber granite beams):** Continuous human pull (`190 N/worker`) at
  `8.5–9.5%` grade on wet tafla (`mu_k = 0.18`) needs **`~820–850` haulers** — impossible to pack
  inside an `8 m` corridor (`~340` max). Every viable Khufu plan must use either (1) synchronized
  burst heave-and-chock (`380 N`) on a `12–19 m` straight or stepped Hatnub ramp, or (2) a
  core-anchored internal counterweight (Grand Gallery or recessed South spine).
- **Sacsayhuamán (`120–128 t` limestone) & Puma Punku (`131 t` sandstone):** **`44/56`** and
  **`40/56` PASS** on earthen/tafla skidways (`width >= 12 m` and `>= 16 m`, up to `8.5%` uphill) at
  `2e9373b`, after the Phase 1 sourced merge `megalith_haulers_per_file = 43` (Djehutihotep scene);
  history: `47/56`, `44/56` (v3.2), `40/56`, `38/56` (v3.3 – v4.0 with 38 per file). Consistent with
  Protzen 1993 and Protzen & Nair 2013; **`0/56` PASS** on bare wooden rollers (Hertzian crushing
  `> 11.5 MPa`).
- **Giza Khafre & Menkaure Mortuary Temples — `200 t` wall monoliths:** **`14/56` PASS** at
  `2e9373b` (history: `8/56` v3.2, `4/56` v3.3 – v4.0 with 38 per file) — only on aprons
  `>= 20 m` wide and at most `+2%` uphill; steeper grades exceed `45 m`-lead direct human dragging.
- **Giza Khafre Mortuary Temple — `400 t` peak monolith:** **`0/56` PASS** on direct human pulling
  (`G5` margin `-0.37` at `0%` at `2e9373b`; `-0.45` before the `43`-per-rope merge). Under `v3.2`'s realistic `4.5 m` capstan sweep-bar circle spacing,
  even Bronze-Age wooden capstans (`wildcard-khafre-400t-bronze-age-v1`) **now fail `G5`** (`1,890 >
  1,152` operators in a `54 m` forecourt) — consistent with archaeology, which finds **no
  capstan sockets** on the cleared Khafre bedrock and instead observes **basal lever bosses**
  indicative of short-stroke lever-inching over `< 250 m` (not yet modeled as a dedicated edge type).
- **Baalbek Temple of Jupiter (`800 t` Trilithon → `1,050 t` → `1,650 t` DAI 2014):** **`0/56` PASS**
  on direct human hauling (`G5 -0.70` at `2e9373b`; `-0.73` before the `43`-per-rope merge), and under `v3.2` even Roman oak rollers **crush** (`22.9 MPa
  > 15.5 MPa` perp bearing, `FoS = 0.68`). Switching to **Adam (1977)'s greased oak skids
  (`flat_sledge`) + multi-row Roman capstan workyard (`>= 24 m` wide, iron-axled *polyspaston*,
  `MA = 6×`)** passes `800 t` cleanly (`~1.1 yr`, `G5 +0.09`). Pushing further, Vitruvian wooden
  sheaves saturate around `MA_eff <= 8.33×` (`η_s = 0.88`), placing `1,050 t` *Hajar al-Hibla* near
  its self-flexural cracking edge (`~2.1 MPa`) and breaking `1,650 t` DAI 2014 (`HARD_FAIL G5`).

### Finding 4 — Petrie's `2.09 m` Grand Gallery Envelope, `54.1 m → 8.25°` Slipway Geometry & Course-1 `6.34 t` Pinch (Exp 5)
Running **200 correlated T3 primitive + monolith-mass (`45–72 t`) Monte Carlo draws** highlights
three concrete geometric constraints on Khufu reconstructions:
1. **Real `2.09 m` Grand Gallery width (Petrie 1883):** Above its `0.52 m` benches (narrowing back
   to `1.04 m` at the corbelled ceiling), even **3 staggered longitudinal cross-beam tiers** cap
   parallel sheaves at **`27 × 85 mm`** or **`21 × 110 mm`** (`1.68–1.69 m <= 1.78 m`).
2. **Real 3D Grand Gallery orientation & termination (`v3.2`):** The Grand Gallery starts north of
   center at `z ≈ 21.3 m` (fed from the North), climbs southward at `26.2°`, and **terminates at
   `z = 42.9 m`** (`21.6 m` below Campbell's chevrons at `64.5 m`). An `8°` internal slipway from
   `z = 43 m` reaches only `z = 54.4 m` at pyramid center; only raising the handover deck to
   `z ≈ 54 m` lets an `8.25°` (`0.145`) internal slipway reach `64.6 m` cleanly without exceeding the
   `2.09 m` gallery rope limit.
3. **Course-1 `6.34 t` basal-block pinch:** Evaluating `G5` on the heaviest course (`6.34 t` Course
   1) rather than average `2.5 t` blocks exposes `28/200` `G5` failures on Houdin's `3.5 m` lower
   lanes and `84/200` `G5` failures on Rosell Roig's `3.6 m` channel, requiring `4.6–5.7 m` basal
   lanes on Courses `1–10`.

### Finding 5 — Uncapped Rankine Retaining-Wall Scaling & Mudbrick Crushing Reference Curve (Exp 2)
Standard Rankine gravity-wall mechanics (textbook geotech, included as a quantitative reference
curve rather than a discovery) separates straight-ramp wall materials cleanly under `v3.2`
cracked-base toe bearing (`q_max = 2W / 3x_res` when `e > B/6`):
- **Cellular mudbrick/tafla walls (`0.95 MPa` compressive ceiling):** Pass at **`H <= ~20–22 m`**
  (`FoS = 1.42` at `20 m`), then crush above **`~24–25 m`** (`FoS = 1.14` at `25 m`, `0.95` at
  `30 m`) — the same order of height as the mudbrick ramp remains reported at Meidum, Lisht, and
  Karnak (qualitative comparison; heights not digitized `[verify in E2]`).
- **Dressed-stone gravity walls (`8.25 MPa`):** Stay structurally stable (`FoS ≈ 1.73–1.76`) at all
  heights, but their masonry volume scales cubically ($V_{\text{walls}} \propto H^3 / \text{grade}$):
  `0.8%` of Khufu at `20 m`, `7.9%` at `43 m`, `21.4%` at `60 m`, `52.2%` at `81 m` (while
  overflowing Giza's `750 m` South plateau past `H ≈ 64 m` at `8.5%`).
- *(Exp 3 Bent Pyramid note: Flattening Dashur's Bent Pyramid `54.45° → 43.37°` at `z = 47 m` cut
  total volume by `8.7%` and remaining upper masonry by `32.5%`, subordinate archaeologically to
  soft-foundation differential settlement and inward-to-horizontal course transition.)*

### Finding 6 — Datum-Split Energy Floor, Neutral Fringe Bounds & Optional Subterranean `G8`
- **Datum-split gravity floor:** Lifting Khufu's `2.13M m³` (`4.97 Mt`) net masonry costs **`1.95 TJ`**
  above base (`z = 0`), plus **`0.70 TJ`** out of the `-15 m` quarry and **`0.09 TJ`** up the
  `+43.5 m` harbor escarpment (`2.74 TJ` pure gravity floor; **`~9.5–12.2 TJ`** mechanical work
  across passing Bronze-Age plans).
- **Neutral fringe evaluations:**
  - *Manual Nile-pumped water-lock (`08`):* `HARD_FAIL` (`~27.9 TJ` pumping work, `~64 yr`, karst
    seepage, `>60 m³` pontoon displacement per granite beam). Even under a hypothetical
    `green_sahara_wet` gravity catchment (`wildcard-water-lock-rescue-v1`), hydrostatic sliding caps
    lock head at `<= 6.1 m` and Giza watershed elevation caps gravity supply at `z <= 60 m`.
  - *High-lime cast geopolymer (`12`, `5%` CaO at `900 °C`):* Fails arid `2560 BCE` biomass fuel
    (`~207 kt > 140 kt` ceiling); rescues only under `green_sahara_wet` (`350 kt` ceiling,
    `wildcard-geopolymer-rescue-v1`), while low-lime recipes remain constrained by T1 petrography
    (horizontally bedded nummulites, Klemm & Klemm 2008) and Merer's solid-block logs.
  - *Arid `2560 BCE` oxen (`wildcard-arid-oxen-v1`):* Fails on multi-yoke harnessing (`28 > 24` cap)
    and steep wet-clay hoof slip rather than arid fodder (`3.6 / 15.0 kt/yr`).
- **Optional Subterranean Gate `G8` (`--subterranean`):**
  - *Mapped Khufu (`1×` scale):* Adds `~0.6–1.2 yr` site-leveling & seal friction (`PASS`,
    `wildcard-subterranean-g8-khufu-v1` at `~17.2 yr`), while its narrow `1.05 × 1.20 m` blind
    tunnel misses the Course-20 seal window — consistent with the unfinished Subterranean Chamber.
  - *Djoser (`5.7 km` real labyrinth):* Underground work takes `> 4–10 yr` even across `12` shafts,
    making subterranean excavation a primary schedule driver rather than an afterthought.
  - *Giza `42–45 m` Nile karst water-table wall vs. dry Saqqara (`59 m` ASL):* Deepening Giza shafts
    to `~45 m` below base intersects peak *Akhet* karst seepage (`~324 m³/d`), whereas Saqqara's
    higher terrace keeps Djoser's `28 m` shaft dry (`~1.4 m³/d`).

---

## 2. Surviving Arid `2560 BCE` Khufu Architectures & The `v3.2` Cold-Read Audit Casualty Log

### 2A. What Actually Survives `v3.2` Physics (3 Classic Families + 1 Theoretical AI Hybrid)
After `v3.2` closed the 10 cold-read physics and Giza geography bugs, the three published-theory
families still pass at baseline constants, while the unconventional Wildcards in 2B broke. Under joint
`±25%` variation of the unsourced engine constants they pass in `61%` (Strict W1a), `27%` (Houdin
2-shift) and `14%` (Rosell Roig IER) of draws, so this simulator does not rank them
([contested-constants.md](contested-constants.md) §3):

| Arid `2560 BCE` Khufu Architecture (`Simulator v3.2`) | Status / Lineage | Representative Plan | Base / P90 (On-Time) | Site HC | Exp 5 (`200` Draws) | Key Historical / Engineering Tension |
|---|---|---|---|---:|---:|---|
| **1. Lower Ramp + Tapering Spiral (or Open-Corner Zigzags) + Stepped Hatnub Monolith Ramp + Apex Cribbing** | **Core Classic (`ATTESTED`, 0-slack `W1a`)** | `agent3-strict-w1a-v7` / `wildcard-zero-sheave-open-corners-v1` / `wildcard-subterranean-g8-khufu-v1` | `~21 / 26 yr` (`94%`) / `~22 / 27 yr` (`89%`, 4 open corners) / `~17 / 23 yr` (`98%`, `G1–G8` 2-shift) | `~10.4–17.6k` | `94%` | Zero rotating sheaves & 100% attested tools; tensioned by missing `23–34 m` stone retaining-wall ruins & South ramp crossing Main Quarry (`412k m³` minimum zero-sheave floor). |
| **2. Lower Ramp (`43 m`) + Internal Spiral Tunnel + Grand Gallery Counterweight** | **Core Classic (`Houdin 2007`, `NOVEL_COMPATIBLE`)** | `04b-houdin-steelman-2shift` | `~19.5 / 30.9 yr` (`48%` under `v3.2` `1.35×` 2-shift) | `~15.1k` | `60.5%` | Open corners & uses Grand Gallery; tensioned by absence of *ScanPyramids* spiral tunnel, unattested 4th-Dynasty sheaves, & 2-shift twilight overhead. |
| **3. 4-Channel Recessed Integrated Edge-Ramp (IER) + Grand Gallery / Core Spine** | **Core Classic (`Rosell Roig 2025/26`, `NOVEL_COMPATIBLE`)** | `06b-rosell-roig-steelman` / `wildcard-20yr-1bench-speedrun-v1` | `~21 / 29 yr` (`71%`) / `~13.1 / 17.2 yr` (`100%`, 2-shift) | `~8.3–18.5k` | `44%` | Near-zero ramp spoil (`0.01M m³`) & open corners; tensioned by absence of 4-channel core seams, tight Course-1 `6.34 t` traction, & unattested sheaves. |
| **4. Lower Ramp (`43 m`) + Perched Living-Ballast `52°` Funiculars + Core Spine** | **Theoretical AI Hybrid (`NOVEL_COMPATIBLE` — Boundary Probe)** | `agent1-blind-balanced-funicular-hybrid` | `~18.6 / 24.9 yr` (`98%`) | `~22.9k` | **`100%`** | **Mathematically optimal under 1D energy/timber screens, physically high-risk & unattested in real rigging:** stitching 4 distinct lifting systems + sliding 50–80 live riders down `52°` wet-mud rails every 5 min has severe real-world safety/settlement hazards and zero Giza traces. |

> **Exp 5 column note:** the `200`-draw values above are from Simulator v3.2. At `2e9373b` (after
> the Phase 1 merge `rope_splice_efficiency 0.80 → 0.70`) Exp 5 gives Houdin `04b` `44.0%` as
> submitted (`74.0%` rope-equalized) and Rosell Roig `06b` `34.5%` (`54.0%`), from more G4 rope
> failures under adverse primitive draws (`reports/novel-insights-experiments.json`).

### 2B. The `v3.2` Cold-Read Audit Casualty Log (Wildcards Broken by `v3.2` Rules)
Prior to `v3.2`, several Wildcards passed our internal AI red-teamed simulator (`v2.6–v3.1`). A
zero-history 3-critic Cold-Read Audit (AI personas: Egyptologist, Civil/Rigging Engineer, Science
Editor; not human experts) reported **10 physical and geographic omissions**. Patching them in `v3.2`
broke every Wildcard below.

> **Rule-ablation qualifier** ([reports/rule-ablation-audit.md](../reports/rule-ablation-audit.md)):
> 6 Khufu plans passed in `v3.1` and fail in `v3.2` (Stealth, Herodotus-Isler, Desert Minimalist,
> Wind-Treadwheel, hydro-roll tower, green-Sahara elephants). For 5 of them every categorical rule
> that now blocks them was introduced in `v3.2` (`9` rules, none cited); Wind-Treadwheel is also
> blocked by a `v2.1` capstan rule that the `v3.2` `4.5 m` capstan spacing activated. Their other
> failures are duration, fuel or timber budgets. These failures are robust to `±25%` threshold changes but not yet to the question
> of whether each `v3.2` rule is correct. That needs a sourced or human-expert review of those 9
> rules (listed in the report).

| Archived Wildcard (`plans/wildcards/`) | Pre-`v3.2` Claim (withdrawn) | **`v3.2` Verdict** | Exact Simulator Bug(s) Exposed by Cold-Read Audit |
|---|---|---|---|
| **#10: Zero-Evidence Stealth Architect** (`wildcard-stealth-zero-trace-v1.yaml`) | *"Dissolves missing ramp paradox (`18.7 yr`, `0 m³` masonry)"* | **`HARD_FAIL` (`G2, G4, G5, G6, G7`) — `48.1 yr`** | (1) **Wrong end & height of Grand Gallery:** real gallery starts north of center (`z=21.3 m`), rises southward, and **ends at `42.9 m`** (`21.6 m` below Campbell's chevrons); (2) hardcoded `240 s` `FLANK_TRACK` headway hid `1.73 m/s` hoisting (`10×` cap); (3) impossible loose `rolling_wood` rollers on `20%` and `51.84°` slopes + wood crushing; (4) `633 > 270` crest-hauler crowding on Course 184 deck. |
| **#1: Herodotus-Isler Family #5** (`wildcard-herodotus-isler-steelman-v1.yaml`) | *"Resurrects zero-ramp Herodotus (`20.1 yr`)"* | **`HARD_FAIL` (`G2, G4, G5, G6, G7`) — `40.7 yr`** | (1) Khufu's `51.84°` step tread (`0.51–0.70 m`) is too narrow for `1.1–1.4 m` multi-tonne blocks + 14-man lever crew without exterior scaffolding; (2) loose `rolling_wood` on `51.84°` face; (3) height-independent `260 s` `ROLLING_CRADLE` headway. |
| **#7: `4,428`-Worker Desert Minimalist** (`wildcard-desert-minimalist-v1.yaml`) | *"Minimum viable state is `~4,400` people (`20.9 yr`)"* | **`HARD_FAIL` (`G2, G4, G5, G7`) — HC `5,514+`** | (1) Same impossible `z = 22.9 m` Grand Gallery handover (`G2`); (2) loose `rolling_wood` unstable on `16–22%` grade (`sin θ > μ_r cos θ`) + Hertzian crushing (`G4/G5`); (3) `supply.py` under-billed quarry haulers by `~4×` vs. work-energy (`752 MJ/day`), assigned `28` people to `550` donkeys, and used an ultra-lean `16%` camp ratio. |
| **#9: Wind-Sail & Treadwheel** (`wildcard-wind-treadwheel-v1.yaml`) | *"Zero-ramp, zero-CW PASS (`19.7 yr`)"* | **`HARD_FAIL` (`G2, G4, G5, G6, G7`) — `42.5 yr`** | Loose `rolling_wood` on `51.84°`, unshored `0.43 m` apex step-levers from Course 163, height-independent cradle kinematics, and `4.5 m` capstan circle spacing (`651 > 384`). *(Note: the separate wind-power estimate — Giza's `4–6 m/s` Etesian winds against a `5–7 kN` direct-torque requirement without gearing — does not depend on the bugs above.)* |
| **#4: Khafre `400 t` Bronze-Age Capstans** (`wildcard-khafre-400t-bronze-age-v1.yaml`) | *"60–80 wooden capstans solve Khafre `400 t` (`1.77 yr`)"* | **`HARD_FAIL` (`G5`: `1,890 > 1,152` operators)** | Realistic `4.5 m` capstan sweep-bar circle spacing (replacing `1.5 m`) blocks packing `1,890` capstan operators into a `54 m` yard — matching archaeology (no bedrock capstan sockets at Khafre; real blocks show basal lever bosses). |
| **#11: Baalbek `800 t` on Plain Oak Rollers** (`wildcard-baalbek-roman-limit-v1.yaml`) | *"800 t passes on Roman oak rollers (`1.08 yr`)"* | **`HARD_FAIL` (`G4` oak crushing `22.9 > 15.5 MPa` + `G5`)** | Removing the `has_hardened_tech` wood-crushing bypass shows `800 t` crushes plain oak rollers. Switching Archetype D to **Adam (1977)'s greased oak skids (`flat_sledge`) + `24 m` workyard** restores `800 t PASS` (`1.08 yr`) while `1,650 t` DAI still `HARD_FAIL`s `G5`. |

---

## 3. Eight Explicit Methodological & Archaeological Caveats

1. **Macro analytical bounds + 2D Micro-DES, NOT 3D FEA or dynamic rigging validation:** `G1–G8`
   use 1D closed-form mechanics, Rankine earth pressures, Hertzian line contact, and 2D
   `SimPy`/`shapely` queueing. They do not model 3D foundation karst settlement, dynamic rope
   snap-back waves, wooden axle thermal charring cadence, multi-line load-equalization across 40+
   parallel ropes, or quarry-to-base overland traffic queues.
2. **Automated AI red-teaming is NOT academic peer review:** All 5 internal review rounds were
   automated LLM subagent audits. As our `v3.2` Cold-Read Audit proved, LLM-on-LLM red-teaming is
   strong at catching algebraic/code loopholes (30+ closed), yet still misses real-world rigging and
   site-geography errors until fresh domain scrutiny is applied.
3. **Feasibility ≠ historical proof (`ATTESTED` tools ≠ attested ramp footprint):** Even among the 3
   surviving classic Khufu families, every single one carries a real archaeological tension: missing
   `23–34 m` stone retaining-wall ruins & quarry overlap (Family 1), no *ScanPyramids* spiral tunnel
   or 4th-Dynasty rotating sheaves (Family 2), or no observed 4-channel core backfill seams (Family
   3).
4. **Simplified subterranean rock & air models (`G8`):** Gate `G8` uses a simplified rock-mass
   bearing ratio (`0.22 × UCS`), a clamped bedded-slab flexural check (`2.0 m` Member II bed), and a
   1D exponential O₂/CO₂ lamp-endurance approximation (`exp(-L/95)`). These are order-of-magnitude
   systems screens, not full Hoek-Brown / Diederichs-Kaiser voussoir rock mechanics or 3D
   buoyancy-driven tunnel CFD.
5. **On-site workforce floor excludes the agricultural hinterland:** Even after `v3.2` fixed
   energy-consistent quarry haulers, donkey drovers, and raised on-site camp/trades support to `28%`
   (yielding `~15.6k` site workers on 0-slack `agent3-v7`; that figure entered Lehner's `15–25k`
   Heit el-Ghurab range only through the `support_ratio` change, so it is calibration, not
   validation), total *national* population required to feed, clothe, and rotate crews across Egypt was
   much larger.
6. **Khufu reign uncertainty (`~23–27 yr`) & wide empirical error bars (`2.5–6×`):** Stone-working
   rates (`Stocks 2003`: `3–18 cm³/hr` sawing, `5–25 cm³/hr` pounding) and quarry output (`0.20–0.55
   m³/worker-day`) span `2.5–6×` ranges. Always read headline durations as approximate ranges
   alongside `P10 / P50 / P90` Monte Carlo intervals rather than 2-decimal precision.
7. **Unmodeled mechanisms:** Short-stroke multi-lever inching (for Khafre's `200–400 t` temple
   blocks with basal lever bosses) is inferred from the direct-dragging ceiling rather than modeled
   as a dedicated edge type; steep `51.84°` wet-tafla retention uses uniform evaporation rather than
   runoff hydraulics; and our T3 lower rope bound (`18 MPa`) comes from a 4,500-year-old desiccated
   Tura papyrus specimen (fresh flax/halfa cordage reached `30–65 MPa`).
8. **Composite & non-Egyptian site abstraction:** `giza-khafre-temple` combines upper mortuary
   temple monoliths (`~68–70 m` ASL) and valley temple pillars (`~20 m` ASL) at a `58 m` ASL datum,
   and Andean/Roman sites reuse Giza-calibrated physical primitives without site-specific
   recalibration.

---

## 4. Audit & Hardening Changelog (`v2.0 → v3.2`)

- **`v2.0` (3-Agent Red-Team + Hard Realism):** Added quarry benches, granite deadline, copper
  ceiling, Rankine wall scaling, and Micro-DES corner deadlocks.
- **`v2.1 → v2.2` (AI Audit Rounds 1–2):** Uncapped Rankine $V \propto H^3$ + `0.95 MPa` mudbrick
  crushing; Menkaure `3,500`-block dolerite/anathyrosis model; typed `NovelAssumptionParams`;
  Newton's 3rd Law on capstans; Bronze-Age `flat_sledge` `mu_k >= 0.14`; megalith South plateau run.
- **`v2.3` (Mandatory Pharaoh Whistleblower Debrief — 12 of 15 exploits closed):** Fixed `p_ratio`
  cancellation (`coerced_slaves`); enforced Petrie's real `2.09 m` Grand Gallery width (`27×85` /
  `21×110 mm` 3-tier cap); `2T cos θ` crest pullout; living-climber gondola packing & `<= 0.18 m/s`
  hoist cap; Course-1 `6.34 t` traction pinch; `<= 110 mm` Bronze-Age rope cap.
- **`v2.4 → v2.5` (AI Audit Rounds 3–4 + Site #11):** Ground-fed rig timber height (`z_top`), 3D
  internal slipway reach (`z_handover + 0.5*deck*grade >= z_meg`), cedar cross-beam bending,
  continuous 4-face spiral wrap pitch, multi-lane Micro-DES corner capacity, and Site #11
  (`giza-khafre-temple`).
- **`v2.6 → v2.7` (Wildcards Waves 1–2 + Two-Sided Dissent):** Hardened 16 untested-branch checks
  (`LEVER_TIER`, `ROLLING_CRADLE`, `oxen_team`, `WATER_LOCK`, `IER`, `NovelAssumptionParams` T3
  scaling) + 2 valid dissent fixes (dry roller evap removal, `2×` cast-marl digging).
- **`v2.8 → v3.1` (Optional Gate `G8` Subterranean Hard-Realism + AI Audit Round 5):** Added
  toggleable `G8` (confined tunneling, O₂/CO₂ lamp endurance, karst aquifer flooding, bedded-slab
  flexure, two-way `G8 ↔ G7` coupling) and closed 9 P0/P1 findings (`+1.8 m` *Akhet* floodplain rise,
  Saqqara `59 m` ASL, `W1a` gating of New Kingdom shadufs/bellows/fire-setting & `40 m` shaft
  spacing, unified Pass-2 `G7`).
- **`v3.2` (Zero-History 3-Critic Cold-Read Audit — 10 Real Physics & Geography Fixes):**
  1. True 3D Grand Gallery North-to-South orientation & `z = 42.9 m` termination (`z_handover >= 41.5 m`).
  2. Kinematic round-trip hoist floors on `FLANK_TRACK` and `ROLLING_CRADLE`.
  3. Banned statically unstable loose `rolling_wood` rollers on slopes `> 10%` + added bulk-course
     wood-roller Hertzian crushing + removed `has_hardened_tech` oak-roller crushing bypass (updating
     Roman Baalbek Archetype D to Adam 1977 greased oak skids) + added `N-1` steep-incline rope
     redundancy.
  4. Enforced `FLANK_TRACK`/`ROLLING_CRADLE` crest-redirection footing & top-deck hauler crowding,
     and removed the `2.5 m` cap on wide-lane crest cross-beam spans.
  5. Enforced real step-tread width (`min_step_w >= 0.90 × block_depth`) on bulk unshored
     `LEVER_TIER` phases below `80%` monument height.
  6. Billed overland quarry haulers by actual work-energy conservation (`1.7×` return-walk overhead),
     added `n_donk / 5` donkey drovers, raised on-site camp/trades support to `28%`, and added
     realistic `2`-shift twilight/night-hauling overhead (`1.35×` + torch fuel).
  7. Coupled Grand Gallery counterweight friction to T3 corners, enforced `4.5 m` horizontal capstan
     sweep-bar spacing, fixed cracked-base masonry toe bearing (`e > B/6`), coupled cellular
     mudbrick wall volume to Rankine base width, and stripped inflated rock-mechanics & "peer-review"
     terminology.
