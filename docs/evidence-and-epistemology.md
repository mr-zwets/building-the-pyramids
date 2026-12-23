# Evidence and Epistemology

How archaeological, geological, textual, and experimental evidence meets the physical model: our
anti-overconformity charter, the orthogonal separation of Source Tiers (`T1–T4`) from Epistemic
Lock Status, the 2×3 feasibility-vs-concordance matrix, symmetric trace accounting, and the build
order of the Evidence Track (E1–E5). The physics gates are in [physical-model.md](physical-model.md);
the experimental modes and worldviews are in [scenarios.md](scenarios.md); the neutral theory
catalog is in [theories.md](theories.md); and the Khufu measurements are in
[sites/giza-khufu.md](sites/giza-khufu.md).

## Anti-Overconformity and Epistemic Symmetry

Most ancient-construction investigations drift into one of two traps:

1. **Consensus over-conformity:** Treating mainstream historical reconstructions as fixed truth,
   discarding unconventional ideas before testing them, and quietly fudging friction, ramp volume,
   or granite logistics until a familiar story looks comfortable.
2. **Unconstrained speculation:** Invoking exotic tools, lost civilizations, or clever mechanisms
   without closing conservation of mass, energy, structural stress, 3D geometry, or queueing
   throughput.

Because AI models strongly default to Trap 1 (repeating textbook consensus), this repository
adopts an explicit **anti-overconformity rule**:

- **Inventive freedom is the default.** Unconventional, fringe, and brand-new agent-invented
  assumptions are actively welcomed — especially in Mode A (Open Creative Pharaoh Sandbox) and
  Worldview W6 (Wildcard Track). We can always tighten constraints later; we will not choke off
  creative engineering solutions upfront.
- **Physics is symmetric.** A mainstream straight ramp and a wild hydraulic, counterweight,
  elephant-hauled, or novel-tooling plan pass through the *exact same* conservation laws, stress
  limits, swept-path collision checks, and discrete-event traffic queues.
- **No magic fudge factors.** Any unconventional assumption is permitted *if and only if* it is
  declared explicitly as a `NovelAssumption` with concrete physical parameters (forces, power,
  dimensions, cycle time, consumables) and explicit predicted physical traces.

## Two Orthogonal Tags: Source Tier vs. Epistemic Lock Status

Conflating *where a claim comes from* with *whether a simulator should lock it* causes subtle bias
(for example, locking an uncertain interior block count as if it were directly measured, or letting
a historical interpretation silently forbid a paleoclimate shift). Every parameter in this project
therefore carries **two independent tags**:

### Axis 1: Source Tier (`T1–T4`)

| Tier | Name | What It Covers | Example (Giza / Khufu) |
|---|---|---|---|
| **T1** | Direct Physical Measurement | Instrumental measurements of the standing monument, quarry cuts, bedrock, petrography, tool marks, mortar C-14, and internal NDT anomalies | Base side lengths (Cole 1925 / Dash 2015), orientation ($\sim 3.4'$), granite beam spans, ScanPyramids voids, petrographic provenance, ~40+ mortar radiocarbon dates |
| **T2** | Contemporary Primary Artifact or Text | Excavated objects, settlements, harbors, ramps, quarry inscriptions, reliefs, and administrative papyri | *Diary of Merer* (Wadi al-Jarf papyri), Heit el-Ghurab settlement, Giza harbor basins & copper sediment spikes, Hatnub steep ramp, Old Kingdom copper chisels & dolerite pounders |
| **T3** | Experimental & Physical Primitive | Material strengths, rock/soil mechanics, fluid mechanics, human/animal biomechanics, and reproducible experimental archaeology trials | Wetted-sand friction (Fall et al. 2014), copper-plus-sand granite cutting & copper loss (Stocks 2003), timber/rope strength, human & animal power/fodder/water requirements |
| **T4** | Interpretive, Secondary, or Speculative Claim | Later classical accounts (Herodotus ~2,100 years later), Egyptological or alternative reconstructions of unobserved mechanisms, attribution scope, reign-length or epoch hypotheses | Primary construction vs. re-casing attribution, exact reign duration, internal ramps, counterweight engines, hydraulic lifts, Green Sahara / pre-dynastic dating, lost high-tech or novel agent mechanisms |

### Axis 2: Epistemic Lock Status

| Lock Status | Meaning | Treatment in Simulator | Examples |
|---|---|---|---|
| **`LOCKED_UNDISPUTED`** | Directly measured geometric, structural, or petrographic target on the standing monument, plus invariant physical laws | Fixed in **all** modes (Mode A and Mode B) | Exterior geometry, base leveling (~2.1 cm), orientation (~3.4'), visible chambers, 43 Aswan granite beams at 43–65 m, petrographic provenance of core/Tura/Aswan/basalt, Newton's laws, hydrostatics |
| **`BOUNDED_ESTIMATE`** | Physically real quantity whose exact interior or ancient value is only partially observed | Carried as an explicit `[low, central, high]` uncertainty band (never a silent point constant) | Natural bedrock hillock volume (6–15% baseline; up to 23% extreme), internal core block count (~1.5–2.6M) & rubble/mortar fraction, seasonal Nile flood stage (~5–8 m swing), experimental cutting/hauling rates |
| **`DISPUTED_FREE`** | Worldview-dependent or genuinely contested historical, environmental, or technological variable | **Editable** by the agent in Mode A & Wildcard W6; **frozen** per preset in Mode B | Age/epoch & paleoclimate, build duration, population & workforce size, draft animals (oxen, elephants), technology/tooling, lifting architecture, `NovelAssumption` parameters |

### Splitting Artifact Existence from Attribution Scope

A subtle source of bias is bundling physical artifacts with historical narratives. In this
repository:

- The *physical existence and properties* of Heit el-Ghurab, the *Diary of Merer* (Khufu Year 27),
  quarry gang graffiti in the relieving chambers, and the ~2850–2550 BCE mortar radiocarbon cluster
  are `T1/T2` facts.
- The *interpretive claim* that these prove Khufu built 100% of the monument from scratch in ≤27
  years (versus completing, re-casing, or re-mortaring an older core) is a `T4` attribution claim.

Keeping existence separate from attribution lets an "Older Pyramid" scenario accept every excavated
object while explicitly stating how it reconciles the mortar radiocarbon dates and Year-27 Tura
deliveries.

## The 2×3 Feasibility-vs-Concordance Matrix

Collapsing "unattested" and "actively contradicted" into one bucket unfairly penalizes creative,
physically sound mechanisms that simply left no surviving text. Every evaluated plan is therefore
graded on **two separate axes** forming a **2×3 matrix**:

| | **Directly Attested** (uses T2-documented tools/methods & matches traces) | **Unattested / Novel & Compatible** (no surviving ancient record, yet no T1/T2 contradiction) | **In Tension with Specific T1/T2 Data** (predicts traces absent at Giza, or requires reconciling specific T1/T2 anchors) |
|---|---|---|---|
| **Physically Feasible** (passes Engine 1 G1–G6 + Engine 2) | **Attested Buildable Candidate** | **Viable Novel / Unattested Candidate** *(high-value discovery zone!)* | **Physically Viable Boundary / Reconcile-Required Candidate** *(explicitly lists the T1/T2 tension to explain or re-test)* |
| **Physically Infeasible** (fails ≥ 1 hard gate) | **Refuted Mainstream Sketch** *(identifies missing mechanism or broken primitive)* | **Refuted Novel / Engineering Idea** *(identifies exact physics wall)* | **Refuted Speculation** *(fails physics even before archaeological checks)* |

The top-middle cell (**Physically Feasible + Unattested/Novel & Compatible**) is explicitly treated
as a **first-class discovery target**, not a second-class fallback. And even the top-right cell is
scientifically valuable: it tells us *what physical advantage* a radical assumption buys and *which
exact measurement* separates it from reality.

## Symmetric Trace Accounting and Anti-Bias Guards

1. **Symmetric `E4` footprint ledger:** Every plan — mainstream, fringe, or novel — must output its
   predicted physical footprint on the plateau and rock:
   - *Mainstream ramp plans* must account for millions of $\text{m}^3$ of dismantled ramp spoil,
     copper wear & harbor copper spikes, ~400–500 kt of gypsum mortar & kiln fuel, and worker
     settlement capacity.
   - *Older-epoch plans* must reconcile ~2850–2550 BCE mortar radiocarbon dates (and old-wood
     bounds), Heit el-Ghurab, and regional demography.
   - *High-tech / novel-tooling plans* must specify energy source, tool wear/residue, cutting
     petrography/thermal signatures, and explain why Giza's excavated workshops yield copper slag,
     dolerite pounders, and cattle bones alongside no alloy/power-plant traces (or propose a hybrid
     or off-site explanation to test).
   - *Geopolymer / cast-stone plans* must account for lime/natron/fuel mass balance, granite beam
     lifting, and petrographic nummulite bedding orientation.
2. **Blind-first agent runs:** In Phase 5 discovery runs, blind agents receive only the locked
   geometry, bounded primitives, and scenario rules — with historical theory names withheld — so
   we see what architectures emerge from physics alone before comparing them against published
   theories.
3. **Steelmanning across the full spectrum:** Every theory family in [theories.md](theories.md) —
   mainstream and fringe alike — is implemented in its *strongest physically charitable* form
   (optimizing its free parameters) before declaring a failure.
4. **Origin ledger (`docs/evidence-origins.md`, created in E1):** Every number carries a primary
   citation, Source Tier (`T1–T4`), and Lock Status. Unsourced folk numbers are disallowed.
5. **Cross-site calibration without circular dating (`E5`):** Testing surviving Khufu mechanisms
   against Djoser, Meidum, Bent, Red, Khafre, and Menkaure (e.g., Menkaure's ~200 t temple blocks)
   is an *engineering generalization* check, never a circular dating veto against older-pyramid
   hypotheses.

## Priority Primary Sources to Compile (Evidence Track)

See [prior-art.md](prior-art.md) §3 for the full reusable open-dataset table (including URLs, DOIs,
and formats for Birdsall's online Petrie, Oaten's Plate VIII fixes, Goyon's 201 NE-ridge courses,
Dash & Paulson's 84-point GPS base survey, Copernicus DEM GLO-30 via OpenTopography, Bonani 2001 &
Bronk Ramsey 2010 radiocarbon tables, and Rosell Roig's Figshare cross-validation bundle).

- **Geometry, Survey & Internal NDT (T1):** Petrie (1883); Cole (1925); Dash (2012, 2015, 2017);
  Goyon (1977) course-height surveys; Kato (2023) core concavity analysis; ScanPyramids (Morishima
  et al. 2017 *Nature* Big Void; Procureur et al. 2023 *Nature Communications* North Face Corridor);
  EDF microgravimetry (Lakshmanan & Montluçon 1986–87).
- **Geology, Quarries, Paleohydrology & Dating (T1/T2):** Klemm & Klemm (2008) *Stones and
  Quarries in Ancient Egypt* (Mokattam, Tura, Aswan, Widan el-Faras basalt); Sheisha et al. (2022)
  Khufu Nile branch & harbor copper contamination; Ghoneim et al. (2024, *Communications Earth &
  Environment*) Ahramat Nile Branch; Bonani et al. (1995, 2001) & Dee et al. Old Kingdom mortar
  radiocarbon datasets; African Humid Period paleoclimate reconstructions.
- **Contemporary Texts, Settlements & Quarries (T2):** Tallet (2017) *Diary of Merer* (Wadi
  al-Jarf); Lehner & AERA reports on Heit el-Ghurab (galleries, bakeries, prime-cattle fauna,
  copper workshops); Arnold (1991) *Building in Egypt*; Gourdon & Enmarch (2018) Hatnub Khufu-era
  steep bollard ramp.
- **Experimental Archaeology, Biomechanics & Materials (T3):** Stocks (2003) copper sawing/drilling
  rates & copper wear; Fall et al. (2014, *PRL*) wet-sand sledge friction; Parry (2004) rolling
  cradle trials; USDA Wood Handbook / Egyptian timber species (*Cedrus libani*, *Acacia nilotica*,
  *Ficus sycomorus*); natural-fiber rope tensile/capstan tests; human heat-stress ergonomics and
  draft-animal (donkey, ox, Atlas elephant) traction/fodder/water physiology.

## Build Order of the Evidence Track

Runs alongside the Simulation Track in [framework.md](framework.md), producing cited,
machine-readable datasets under `evidence/`.

| Phase | Depends on | Builds | Done when |
|---|---|---|---|
| **E1 Geometry, Mass & Course Ledger** | Phase 1 closed | 210-course height/volume table for Khufu (measured anchor courses, interpolated between them; full transcription of Goyon 1978 / Petrie Plate VIII still queued as E1b), coupled bedrock-knoll & void uncertainty bands, 43-beam granite inventory, Giza plateau DEM contours, quarry distances/depths (Giza, Tura, Aswan, Widan el-Faras) | Integrated course volumes reconcile with `V_gross = V_bedrock + V_masonry + V_voids` within 1%; every entry tagged with `T1–T4` + Lock Status; `docs/evidence-origins.md` initialized |
| **E2 Archaeology, Paleoclimate & Dating Ledger** | Phase 1 closed | Structured T1/T2 catalog separating artifact existence from attribution scope: Merer rates, Heit el-Ghurab food/population bounds, mortar C-14 (~2850–2550 BCE + old-wood band), harbor copper spikes, Hatnub ramp, Ahramat/Khufu Nile seasonality (~2550 BCE vs. Green Sahara ~6000–9000 BCE) | Every entry carries dynasty/epoch tag, existence vs. attribution split, and exact primary reference |
| **E3 Physical, Material & Biological Primitives** | Phase 1 closed | Cited `[low, central, high]` tables for stone/soil/karst mechanics, $\mu_s/\mu_k$ tribology, rope tensile & capstan limits, timber mechanics, cutting/pounding & copper-loss rates, mortar kiln fuel, and human + draft-animal (donkey/ox/elephant) physiology | Every primitive passes dimensional analysis, cites source or physical law, and documents scale-up caveats |
| **E4 Symmetric Footprint & Concordance Rules** | E1, E2 | Machine-checkable predicates mapping any plan's predicted traces (spoil volume, mortar fuel, copper/alloy residues, petrography, C-14 reconciliation, settlement scale, muon voids) onto the 2×3 concordance matrix | Each predicate outputs `ATTESTED` / `NOVEL_COMPATIBLE` / `TENSIONED` with exact cited `T1/T2` reference (never silently vetoes physics) |
| **E5 Cross-Site Calibration & Expansion Dossiers** | E1–E4 | Shared-schema dossiers for Djoser, Meidum, Bent, Red, Khafre, and Menkaure, plus template preparation for the first non-Egyptian megalithic site (Baalbek / Puma Punku / Sacsayhuamán / Göbekli Tepe) | Same engine validates Khufu plus at least two comparison pyramids with zero engine code changes |
