# Building the Pyramids

A constraint-based physical, logistical, and multi-agent engineering testbed for investigating how
the Great Pyramid of Giza (Khufu) could have been built — and a reusable framework for testing
construction hypotheses across other monumental and megalithic sites.

The repository houses both the full engineering specification (`docs/`) and a deterministic Python
3.12 simulation and multi-agent benchmark suite (`src/pyramids/`, `evidence/`, `worldviews/`,
`plans/`, `reports/`): closed-form bounds, Engine 1 ("Just Stack the Blocks", Gates `G1–G6`),
2D `SimPy`/`shapely` Micro-DES spot-checker with 100-seed Monte Carlo shocks, Engine 2 coupled
upstream supply (`G7`), **optional toggleable Gate `G8` Subterranean Hard-Realism** (confined-face
tunneling, O₂/CO₂ oil-lamp extinction, karst aquifer dewatering, Hoek-Brown crown-pillar + voussoir
roof-delamination rock mechanics, and two-way `G8 ↔ G7` coupling), 2,000-point Pareto sweeps with
shadow prices, and the Dual-Mode Pharaoh Agent Benchmark with Monotonic Tightening Ratchet.

## Overview

Most debates about pyramid construction fail in one of two opposite ways: either they over-conform
to a textbook narrative and quietly hand-wave real bottlenecks (ramp volume, 60-tonne granite corner
turns, mortar kiln fuel, survey sightlines), or they jump to exotic claims without checking whether
the alternative actually closes mass, energy, stress, geometry, and logistics.

This repository replaces prose advocacy with an open, physics-disciplined engineering sandbox:

- **Creativity disciplined by physics, not orthodoxy.** The goal is *not* to validate mainstream
  Egyptology. Many of the sharpest insights come from unconventional or fringe ideas — or from
  mechanisms nobody has proposed yet. Agents are explicitly encouraged to explore out-of-the-box
  hypotheses and declare novel or weird assumptions (`NovelAssumption`) as long as they state exact
  physical parameters (forces, power, geometry, consumables) and name the observable physical traces
  their assumptions predict.
- **Separate undisputed physical facts from disputed assumptions.** What is directly measurable on
  the plateau today (geometry, orientation, chambers, granite monoliths, stone petrography) is
  locked. Uncertain physical estimates (internal bedrock hillock volume, exact block count, seasonal
  Nile stage) carry explicit uncertainty bands. Genuinely disputed variables (age/climate, river
  configuration, technology level, population, draft animals including oxen or elephants, build
  duration, lifting architecture) stay explicit, editable parameters.
- **Run two complementary experimental modes.**
  - **Mode A — Open Creative Pharaoh Sandbox (run first):** Give agents only the locked physical
    monument and invariant laws of physics. Let them pick generous disputed facts — and invent novel
    assumptions — to find *any* end-to-end buildable plan first. Then tighten assumptions step by
    step to discover which assumptions actually do the real physics work and which bottlenecks are
    universal physical walls.
  - **Mode B — Fixed Worldviews & Wildcard Arena:** Test agents inside coherent named worlds
    (Mainstream 4th Dynasty, Expanded Bronze-Age Mechanics, Much Older / Green Sahara Pyramid,
    Ancient High-Tech Stone Manipulation, Cast Geopolymer, Mass Corvée / Multi-Generational) plus a
    dedicated Wildcard Track for agent-invented approaches.
- **Decouple "Just Stack the Blocks" from the full supply chain.** Build **Engine 1** first:
  assume the dressed blocks are already sitting at the base ($z = 0$) and pit lifting/stacking
  architectures (external ramps, internal ramps, water elevators, counterweights, levers, hybrids,
  and novel agent designs) head-to-head on six fail-fast physics gates plus a 2D discrete-event
  congestion spot-checker. Then bolt on **Engine 2** (quarries, seasonal Nile barges, tool wear,
  mortar fuel, human/animal logistics) across a clean staging-buffer boundary.
- **Optional Subterranean Engineering Toggle (`Gate G8`, Simulator v3.1).** Because underground
  extent is partially unmapped and researchers disagree on whether subterranean works belong in the
  same build scope, Gate `G8` defaults to OFF (`include_subterranean_works=False`) and toggles ON
  via `--subterranean` (with `--subterranean-scale` and `--subterranean-depth` stress overrides).
  When enabled, it models confined-face rock-cutting, downward O₂/CO₂ oil-lamp extinction, karst
  water-table flooding, Hoek-Brown sidewall + voussoir bedded-roof delamination, Old Kingdom
  underground method discipline (blind tunneling, open cut-and-cover trenching, rope-hoisted water
  bags), and two-way `G8 ↔ G7` resource & schedule coupling across Khufu, Djoser (`5.7 km`
  labyrinth), Khafre, and Menkaure.
- **One site first, extensible by design.** Khufu's Great Pyramid at Giza is Site #1 because it is
  the best-measured and most tightly constrained monument of antiquity. Site data stays cleanly
  isolated from the physics engine so other Egyptian pyramids (Djoser, Meidum, Bent, Red, Khafre,
  Menkaure) and non-Egyptian megalithic sites (Baalbek, Puma Punku, Sacsayhuamán, Göbekli Tepe) can
  plug in without modifying the engine.

## Document Map

| Document | Covers |
|---|---|
| [docs/key-insights-and-caveats.md](docs/key-insights-and-caveats.md) | **start here for results**: flagship Simulator v3.1 (`3/3 STEADY_STATE_CERTIFIED` + Round-5 peer-reviewed optional Gate `G8` subterranean Hard-Realism + Wildcards Waves 1–3) findings, 7 experiments (11 monuments, 22 Khufu variants), 7 caveats, and the full convergence log |
| [docs/methodology.md](docs/methodology.md) | **how we built and audited this**: the 5-stage Adversarial Co-Evolution Loop (Dual-Mode Optimization → Whistleblower Self-Audit → 3-Lens Peer Review → Patch/Freeze → Targeted Wildcard Boundary-Probing) |
| [docs/findings.md](docs/findings.md) | detailed simulator findings across Phases 0–6, Hard Realism stress tests, and Simulator v2 red-team audit |
| [reports/README.md](reports/README.md) | index of reproducible JSON and Markdown reports (Phase 4–6 benchmarks, Pharaoh Agent leaderboards, counterfactual experiments) |
| [AGENTS.md](AGENTS.md) | working rules for humans and AI agents: anti-overconformity charter, epistemic lock tags, `NovelAssumption` rules, SI units, and writing style |
| [docs/physical-model.md](docs/physical-model.md) | the engineering model: coupled mass/volume identity, Engine 1's six fail-fast physics gates (G1–G6), Engine 2's upstream supply and metabolic accounting, `NovelAssumption` physics contract, primitives, outputs, and open questions |
| [docs/evidence-and-epistemology.md](docs/evidence-and-epistemology.md) | how archaeological, geological, textual, and experimental evidence meets the model: orthogonal Source Tiers (`T1–T4`) vs. Epistemic Lock Status, the 2×3 feasibility-vs-concordance matrix, symmetric trace accounting, and Evidence Track (E1–E5) |
| [docs/scenarios.md](docs/scenarios.md) | the canonical Disputed-Facts Table, Mode A (Pharaoh Sandbox + Tightening Ratchet), Mode B (Worldviews W1–W6), orthogonal evaluation modifiers, and two-tier falsification rules |
| [docs/theories.md](docs/theories.md) | neutral engineering catalog of major, recent (through 2025/2026), and fringe pyramid construction theories — sequencing, external/internal/edge-integrated ramps, levers, rockers, counterweights, hydraulics, geopolymers, and alternative stone-working claims |
| [docs/prior-art.md](docs/prior-art.md) | inventory of prior quantitative/computational reconstructions (Rosell Roig 2025/2026, Dubray & Choi 2026, K-Dense, Craig Smith, Houdin/Dassault), the quarry-bound vs. ramp-bound tension, and reusable open E1–E3 datasets |
| [docs/framework.md](docs/framework.md) | software and multi-agent benchmark architecture: Engine 1 (macro + 2D micro-DES spot-checker) vs. Engine 2 (coupled supply network), compute budget & caching guardrails, invariants, and 6-phase vertical-slice build order |
| [docs/plan-schema-and-agent-protocol.md](docs/plan-schema-and-agent-protocol.md) | declarative YAML/JSON contracts (`ConstructionPlan`, `NovelAssumption`, `FeasibilityReport`) and the Pharaoh Agent experimental protocol (information barriers, iteration budgets, archival format) |
| [docs/sites/giza-khufu.md](docs/sites/giza-khufu.md) | Site #1 dossier: Khufu's Great Pyramid geometry, coupled masonry/bedrock bounds, granite monoliths, internal chambers/voids, quarries (including basalt), seasonal Nile/paleoclimate data, mortar C-14, draft animals, and the template contract for future sites |

## Project Roadmap & Current State

1. **Phase 1 — Specification (complete).** Markdown engineering specification, neutral theory
   catalog, Khufu site dossier, and vertical-slice simulation plan.
2. **Evidence Track (E1 + E3 core complete).** Primary-source compilation into structured, cited
   datasets under `evidence/` (`11` monumental sites + `35` T3 physical primitives).
3. **Simulation Track (Phases 0–6 + Simulator v2.5 Steady-State Certified).** Core schemas and closed-form bounds
   (Phase 0) → Engine 1 "Just Stack the Blocks" (Phase 1) → 2D Micro-DES spot-checker & stochastic
   shocks (Phase 2) → Engine 2 coupled upstream supply chain (Phase 3) → canonical theory baselines
   & shadow-price API (Phase 4) → Mode A & Mode B multi-agent Pharaoh benchmark (Phase 5) →
   11-monument cross-site validation (Phase 6) → 3-agent red-team (`v2`), **4 rounds of independent
   adversarial peer review (`3/3 STEADY_STATE_CERTIFIED, 0 P0s`)**, and **mandatory Pharaoh Agent
   whistleblower self-audits** (`v2.1 → v2.5`).

## Quick Start

```bash
uv sync
uv run pytest                  # unit, invariant, Engine 1, Micro-DES & Engine 2 tests
uv run pyramids bounds         # Phase 0 closed-form physical bounds
uv run pyramids benchmark      # Engine 1 ('Just Stack the Blocks') baseline benchmark
uv run pyramids audit          # Phase 2 2D SimPy/shapely Micro-DES + 100-seed Monte Carlo P50/P90
uv run pyramids coupled        # Phase 3 full Engine 1 + Engine 2 coupled supply audit (G1-G7)
uv run pyramids labor-compare  # compare slaves vs. corvee vs. pros, 2 shifts & 1-bench quarry
uv run pyramids phase4         # Phase 4 16-plan matrix, shadow prices & 2,000-pt Pareto sweep
uv run pyramids phase5         # Phase 5 Dual-Mode Pharaoh Agent leaderboard & ratchet report
uv run pyramids phase6         # Phase 6 Cross-Site Validation across 11 monuments (Simulator v2.5)
uv run python scripts/run_novel_insight_experiments.py  # 7 peer-reviewed counterfactual, census, sensitivity & 200-draw MC experiments (<3s)
uv run pyramids ratchet plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml
uv run pyramids sensitivity    # workforce, shift-hours & working-days sensitivity sweeps
uv run pyramids eval plans/baselines/04b-houdin-steelman-2shift.yaml --coupled --micro-des --shocks 100 --shadow-prices
uv run pyramids eval plans/wildcards/wildcard-subterranean-g8-khufu-v1.yaml --coupled --subterranean --subterranean-scale 1.0
uv run pyramids eval plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml --coupled --subterranean --subterranean-depth 45.0  # karst aquifer flooding test!
```

## Status

- **Spec Phase:** Complete (11 pure-markdown specification docs).
- **Evidence Track E1 + E3 core:** Complete (`evidence/sites/` covering **11 monuments**: Khufu,
  Djoser, Meidum, Bent, Red, Khafre, Menkaure, Khafre/Menkaure Mortuary Temples, Baalbek, Puma
  Punku, Sacsayhuamán; `evidence/primitives.yaml` with adverse T3 polarity; `docs/evidence-origins.md`
  including 2024–2026 primary-source updates).
- **Simulation Phases 0–6 + Simulator v3.1 (`3/3 STEADY_STATE_CERTIFIED` + Round-5 Peer-Reviewed Gate `G8` Subterranean Hard-Realism + Targeted Wildcard Waves 1–3):** Complete and verified
  (`ruff`, strict `mypy` across 24 source files, `pytest` 34/34 passing in `~4.5 s`):
  - [docs/key-insights-and-caveats.md](docs/key-insights-and-caveats.md) (start here: flagship v3.1 findings — **5 surviving arid Bronze-Age Khufu families** [3 classic + AI Family #4 + Herodotus Family #5], separated from **extreme/specialized builds** [`4,428`-worker minimalist, `13.1 yr` 1-bench speedrun, `0 m³`-masonry Stealth Champion, zero-ramp wind-treadwheel, `G1–G8` subterranean] and **boundary probes / fringe rescues** [Khafre `400 t` capstans, Baalbek `1,650 t` Roman wall, water-lock, cast geopolymer, arid oxen, `45 m` Giza karst flooding])
  - [docs/methodology.md](docs/methodology.md) (the 5-stage Adversarial Co-Evolution Loop & Two-Sided Agent Feedback Protocol)
  - [reports/phase4-baseline-matrix.md](reports/phase4-baseline-matrix.md) (16 Khufu baselines + 2,000-pt sweep)
  - [reports/phase5-agent-leaderboard.md](reports/phase5-agent-leaderboard.md) (3 live Pharaoh Agent runs + Tightening Ratchet)
  - [reports/phase6-cross-site-matrix.md](reports/phase6-cross-site-matrix.md) (11-monument cross-site validation matrix)
