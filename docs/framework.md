# The Modelling and Agent-Benchmark Framework

How the physical model ([physical-model.md](physical-model.md)), the evidence and anti-overconformity
rules ([evidence-and-epistemology.md](evidence-and-epistemology.md)), the two experimental modes
([scenarios.md](scenarios.md)), the theory catalog ([theories.md](theories.md)), the prior-art
landscape ([prior-art.md](prior-art.md)), and the declarative schemas/agent protocol
([plan-schema-and-agent-protocol.md](plan-schema-and-agent-protocol.md)) will be built into a
vertical-slice simulation engine and multi-agent Pharaoh benchmark.

## Core Architectural Choices

**1. Vertical-slice "Stack-the-Blocks First" decoupling.**
Building ledgers horizontally (`Mass → Force → Geometry → Schedule → Simulator`) delays the first
runnable comparison of lifting methods until late in the project. Instead, we build **Engine 1
("Just Stack the Blocks", `supply_mode="infinite_base"`)** end-to-end right in Phase 1 — with all
six fail-fast physics gates (G1–G6) active at MVP fidelity — so ramps, water elevators,
counterweights, levers, hybrids, and novel agent inventions compete immediately. **Engine 2
(Coupled Upstream Supply)** attaches cleanly across the `StagingBuffer` interface in Phase 3.

**2. Multi-scale simulation: fast macro engine + 2D Micro-DES spot-checker.**
Simulating 2.3 million individual blocks in a 3D physics engine is too slow for iterative agent
design, while pure average-rate spreadsheets miss traffic jams, return-lane contention, and corner
deadlocks. We therefore pair:
- **Fast Macro Engine (milliseconds/run):** Course-by-course / weekly integration with kinematic
  headway, finite-buffer tandem queueing, availability ($A = \text{MTBF}/(\text{MTBF}+\text{MTTR})$),
  2D summit area packing, and Monte Carlo breakdown/drought shocks (reporting **P50 / P90**).
- **2D Micro-DES Spot-Checker (e.g., `SimPy` + `shapely`):** Automatically compiles 3–5 bottleneck
  courses (base peak tonnage, King's Chamber 60 t granite lift, mid-height ramp corner, narrow
  summit) into a 1-day/1-week discrete-event 2D spatial simulation tracking individual sledges,
  up/down traffic lanes, corner turning pads, and breakdowns — catching silent deadlocks and
  calibrating macro congestion penalties.

**3. Deterministic physics core, completely separate from AI agents.**
AI agents propose, invent (`NovelAssumption`), critique, and iterate on declarative construction
plans, but **never grade their own physics**. Every gate check, swept-path collision test, queueing
step, and footprint predicate runs in pure, deterministic, unit-tested code.

**4. Recommended stack (finalized at Phase 0 kickoff):**
Python 3.12+ with strict static typing (`mypy` / `pyright`), schema validation (`pydantic`),
numerical arrays (`numpy` / `scipy`), 2D swept-path geometry (`shapely`), discrete-event queueing
(`simpy`), and `pytest`. (Phase 1 stays pure markdown; no code or lockfiles enter until Phase 0.)

**5. Site-agnostic core.**
Khufu is `sites/giza-khufu`. Every formula takes a `SiteDossier` object so Djoser, Meidum, Bent,
Red, Khafre, Menkaure, and non-Egyptian megalithic sites plug in with zero engine changes.

---

## Core Data Contracts (Logical Schema)

Four cleanly separated schema layers ensure Mode A (Pharaoh Free-Choice + `NovelAssumption`) and
Mode B (Fixed Worldviews) run on the exact same engine with zero special-case branching:

| Schema | Mutability | Key Fields |
|---|---|---|
| **`SiteDossier` + `PhysicsConstants`** | Locked (`LOCKED_UNDISPUTED` + `BOUNDED_ESTIMATE` bands) | 201–210 course height/volume table, coupled `V_gross = V_bedrock + V_masonry + V_voids`, 43-beam granite inventory, internal chambers/voids, Giza DEM elevation grid, quarry coordinates/depths, invariant constants ($g$, material/hydrostatic/metabolic laws) |
| **`DisputedAssumptions` + `NovelAssumption[]`** | Editable in Mode A & Wildcard W6; frozen into `WorldviewPreset` in Mode B | All 8 disputed axes from [scenarios.md](scenarios.md) (`strict_anchor`, `generous_bound`, `unit`, `tier`, `lock_status`) plus optional list of explicit `NovelAssumption` blocks with concrete SI parameters, resource/energy costs, and predicted traces |
| **`ConstructionPlan`** | Agent decision artifact (declarative YAML/JSON DSL — never arbitrary code) | Elevation-band assignments using the unified `TransportEdge` plugin contract (`straight_ramp`, `spiral_ramp`, `zigzag_ramp`, `hatnub_ramp`, `internal_ramp`, `counterweight`, `water_lock`, `lever_tier`, `rolling_cradle`, `novel_edge`), dedicated megalith sub-plan & handover zone, crew/animal allocations by skill tier, seasonal schedule, staging buffers, surveying & decommissioning plan |
| **`FeasibilityReport`** | Deterministic audit output | Hard `PASS`/`FAIL` per gate (G1–G6), signed **`constraint_margins`** (FoS & clearance deltas), **`bottleneck_attribution`** (`% weeks binding` by subsystem & elevation), local **`shadow_prices`** ($\partial T/\partial\text{param}$), **`p50_p90_years`**, **`micro_des_audit`**, **`assumption_profile`** (disputed choices + novel assumptions), and **2×3 Concordance Matrix** (`ATTESTED` / `NOVEL_COMPATIBLE` / `TENSIONED`) |

### Unified `TransportEdge` Plugin Contract

Every lifting/transport mechanism (including novel agent-defined mechanisms) implements one common
interface connecting `Base_Staging` to `Course_k`:
- **Inputs:** Block class (mass, dimensions), $\Delta h$, $\Delta x$, grade/geometry, active crew /
  animals / device parameters.
- **Outputs:** Cycle time, minimum platoon headway, 2D spatial footprint & corner turn-pad polygon,
  parasitic build/maintain/dismantle mass & labor, consumables flux (water, rope, timber, fuel,
  counterweight reset work), and gate checks (G1–G6).

### `SimulatorConfig` Switches

```yaml
supply_mode: "infinite_base" | "coupled"   # Engine 1 standalone vs. Engine 1 + Engine 2
stochastic_runs: 100                        # 0 = deterministic central; >0 = Monte Carlo P50/P90
micro_des_courses: [1, 50, 75, 130, 195]   # bottleneck courses audited by 2D Micro-DES
```

---

## Invariants

Enforced automatically on every run; any invariant break halts execution as a simulator bug:

1. **Coupled volume & mass conservation:** `V_gross == V_bedrock + V_masonry + V_voids` and
   `quarried == placed + waste + inventory + disposed` within $10^{-6}$ relative tolerance.
2. **Strict SI units:** All internal physics uses `m`, `kg`, `s`, `N`, `Pa`, `J`, `W`, `rad`.
3. **No free energy or off-clock work:** Counterweight resets, hydraulic makeup water, and ramp
   construction/dismantling draw from the same clock, energy, and resource pools as stacking.
4. **Non-negativity & precedence integrity:** No negative buffers/clearances/crews; no course $k+1$
   before supporting course $k$ or enclosed internal monoliths are seated.
5. **Byte-identical determinism:** Identical inputs and RNG seed produce byte-identical reports.
6. **Narrative isolation:** Core physics modules never inspect historical theory names or orthodoxy
   labels.

---

## Multi-Agent Benchmark Protocols

- **Mode A (`PharaohSandboxRunner` — Creative Discovery + Optional Tightening Ratchet):**
  1. *Creative Bootstrap:* Agent starts with locked monument + physics, freely chooses
     `DisputedAssumptions` and may add `NovelAssumption` blocks, iterating via gradient-rich
     `FeasibilityReport` diagnostics (margins + shadow prices) until it achieves a Physics-PASS +
     Micro-DES-PASS build (first in `infinite_base`, then `coupled`).
  2. *Optional Tightening Ratchet:* Starting from any passing plan, the controller can tighten
     chosen assumptions one axis at a time toward stricter bounds to map the plan's **Minimal
     Necessary Assumptions Frontier** — revealing which assumption is actually carrying the physics.
- **Mode B (`WorldviewArenaRunner` — Fixed Worldviews W1–W5 + Wildcard W6):**
  - Locks `DisputedAssumptions` to a `WorldviewPreset` (except Wildcard `W6`, which remains open
    for novel agent inventions outside `docs/theories.md`).
  - Compares plans and models on a fixed evaluation call budget across four transparent criteria:
    (1) Zero Tier-1 physics/Micro-DES failures + P90 completion, (2) Peak resource & labor
    efficiency, (3) Survival under `M_Stochastic_Shocks` and T3 uncertainty sweeps, and (4) Clear
    2×3 concordance & testable trace predictions.

---

## Compute Budget, Performance Targets & Caching Guardrails

Unlike fine-grained economic agent-based models (where thousands of ticks per year each solve
nested per-actor best-response optimizations and sweeps can take hours), our physics + queueing
simulator is intentionally engineered to stay **interactive on CPU** (target hardware: 12 physical
cores / 24 threads):

| Workload | What It Computes | Target Wall-Clock |
|---|---|---|
| Single Engine 1 Macro Run (`infinite_base`) | ~210 courses + 43 granite monoliths, G1–G6 gates, queueing/headway | **2–20 ms** |
| Single Engine 1 + Engine 2 Run (`coupled`, 25 yr weekly) | ~1,300 weekly steps + quarries, seasonal Nile, consumables, fauna | **10–50 ms** |
| 100-Seed Monte Carlo Shock Run (`M_Stochastic_Shocks`) | Breakdowns + low-Nile droughts → P50 / P90 makespan | **0.2–2 s** |
| 2D Micro-DES Spot-Checker (`SimPy` + `shapely`) | 5 bottleneck courses × 1–7 simulated days (~1.5k–10k discrete events) | **0.1–1.5 s** |
| 2,000-Point Phase-Diagram Sweep (`jobs=12`) | Full Pareto frontier (macro + shocks) | **5–30 s** (2–5 min with per-point Micro-DES) |
| Full Canonical Baseline Suite | All theory families × worldviews × shocks + Micro-DES | **1–3 min** |

### Performance Guardrails (Preventing Accidental Multi-Hour Blowups)
1. **Never run a 25-year, 2.3M-block individual-sledge DES or 3D mesh FEA inside a sweep or agent
   loop.** Micro-DES stays strictly a sampled-course spot-checker (3–5 critical courses); any
   optional 3D FEA runs offline only on top surviving plans.
2. **Cache static geometry once per topology.** Precompute `shapely` swept-path corner-turn
   clearances and Giza DEM ramp cut/fill volumes once per `(block_class, corner_geometry)` or ramp
   specification rather than inside DES event ticks.
3. **Memoize unchanged elevation bands during local shadow-price perturbations.** Finite-difference
   `shadow_prices` only re-evaluate affected courses/weeks.
4. **Match worker count to workload.** On a 12-core/24-thread machine, run tail-bound sweeps at
   `jobs=12` (physical cores, avoiding SMT contention) and short uniform macro batches up to
   `jobs=20`.
5. **Where the real cost lives:** Wall-clock and cost during Phase 5 are dominated by **LLM
   inference tokens**, not CPU simulation. Keeping `evaluate_plan` under ~1–2 s with gradient-rich
   `constraint_margins` and `shadow_prices` lets Pharaoh agents converge in ~5–20 calls instead of
   blind trial-and-error.

---

## Planned Repository Layout (Phase 0+)

```
building-the-pyramids/
├── README.md
├── AGENTS.md
├── CLAUDE.md
├── docs/
│   ├── physical-model.md
│   ├── evidence-and-epistemology.md
│   ├── scenarios.md
│   ├── theories.md
│   ├── prior-art.md
│   ├── framework.md
│   ├── plan-schema-and-agent-protocol.md
│   ├── evidence-origins.md         # created in E1
│   ├── findings.md                 # created in Phase 0/1
│   └── sites/
│       └── giza-khufu.md
├── evidence/                       # E1–E5 cited JSON/CSV tables
├── worldviews/                     # W1–W6 presets + Mode A disputed-bounds config
├── plans/
│   ├── baselines/                  # Phase 4 steelmanned theory baselines
│   └── agent-runs/                 # Phase 5 archived Mode A, Mode B & Wildcard plans
├── src/
│   ├── core/                       # schemas, SI units, invariants, site/primitive loaders
│   ├── bounds/                     # Phase 0 closed-form analytical bounds
│   ├── engine1/                    # Engine 1: G1–G6 gates, TransportEdge plugins, macro loop
│   ├── micro_des/                  # Phase 2: 2D SimPy/Shapely bottleneck spot-checker
│   ├── engine2/                    # Phase 3: coupled quarry, Nile barge, consumables & fauna
│   ├── concordance/                # E4 2×3 footprint & trace predicates
│   └── benchmark/                  # Phase 5: Mode A Sandbox/Ratchet & Mode B Arena harness
├── tests/                          # unit, dimensional, mechanics, and invariant tests
└── reports/                        # committed summary tables, frontiers & discriminators
```

---

## Vertical-Slice Build Order (Phases 0–6)

Runs in parallel with the Evidence Track (E1–E5 in
[evidence-and-epistemology.md](evidence-and-epistemology.md)). Every phase ends with runnable,
tested software.

| Phase | Depends on | Builds | Done when |
|---|---|---|---|
| **Spec Phase (Current)** | — | Pure markdown specification (`README.md`, `AGENTS.md`, `CLAUDE.md`, `docs/*`) | All eight docs in `docs/` (including `prior-art.md`, `plan-schema-and-agent-protocol.md`, and Khufu dossier) are internally consistent, verified, and committed |
| **Phase 0 Foundations & Closed-Form Bounds** | Spec Phase, E1, E3 | Core schemas (`SiteDossier`, `PhysicsConstants`, `DisputedAssumptions`, `NovelAssumption`, `ConstructionPlan`), SI unit & invariant checks, and closed-form calculators (datum-split gravity floor, ramp volume vs. slope, hydrostatic head, turning-radius limits, granite/copper bounds) | Typecheck, lint, and tests pass; seeded violations of mass, stress, precedence, and free resets are caught; first closed-form bounds logged in `docs/findings.md` |
| **Phase 1 Engine 1: "Just Stack the Blocks" MVP** | 0 | Decoupled `supply_mode="infinite_base"` end-to-end simulator integrating all six fail-fast gates (G1–G6) + unified `TransportEdge` plugins (**Straight Ramp, Spiral/Internal Ramp, Hatnub Steep Ramp, Counterweight, Water Lock, Levers/Cradles, Hybrids, and `NovelEdge`**) | All major lifting archetypes run end-to-end across Khufu's ~210 courses + 43 granite beams, producing gate-by-gate `PASS`/`FAIL` margins and identifying exact elevation of failure |
| **Phase 2 2D Micro-DES Spot-Checker & Stochasticity** | 1 | `SimPy` + `shapely` 2D spatial-conflict spot-checker for bottleneck courses (return traffic, turn pads, megalith handover, summit crowding) + Monte Carlo shock engine (`M_Stochastic_Shocks`, P50/P90) | Spot-checker catches seeded corner collisions and single-lane deadlocks; macro congestion penalties calibrated against micro-DES; identical seeds produce byte-identical P50/P90 outputs |
| **Phase 3 Engine 2: Coupled Upstream Supply & Fauna** | 1, E2, E3 | `supply_mode="coupled"` network connecting Giza/Tura/Aswan/Widan el-Faras quarries (linear face caps), seasonal Nile barge fleet, staging buffers, mortar kiln fuel (~400–500 kt), copper/timber/rope wear, and human + draft-animal (donkey/ox/elephant) metabolic ledgers | Full closed-loop mass, calorie, water, fodder, fuel, and copper conservation passes; seasonal low-Nile droughts visibly propagate into staging starvation and P90 completion |
| **Phase 4 Baselines, Footprint & Shadow-Price API** | 2, 3, E4 | Steelmanned declarative baseline plans for every major family in [theories.md](theories.md), 2×3 E4 concordance predicates, and finite-difference `shadow_prices` + `bottleneck_attribution` in `FeasibilityReport` | Every theory family has a committed full report (Engine 1 + Engine 2 + 2×3 matrix); shadow prices accurately predict direction of makespan change on perturbation tests |
| **Phase 5 Dual-Mode Pharaoh Agent Benchmark** | 4 | Mode A (`PharaohSandboxRunner` + optional Tightening Ratchet with `NovelAssumption` support) and Mode B (`WorldviewArenaRunner` across W1–W5 + Wildcard W6) | Archived blind Mode A runs, W1–W5 worldview runs, and Wildcard W6 novel inventions compared against published baselines in a unified feasibility-frontier & discriminator report |
| **Phase 6 Cross-Site Validation & Expansion** | 5, E5 | Evaluate surviving methods and blind agents on Djoser, Meidum, Bent, Red, Khafre, and Menkaure; add first non-Egyptian megalithic site dossier | Engine evaluates multiple sites with zero physics-engine code changes; cross-site report identifies which mechanisms generalize beyond Khufu |
