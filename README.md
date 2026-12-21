# Building the Pyramids

An open, deterministic **constraint-modeling and sensitivity testbed** for investigating the
physical, geometric, and logistical boundary conditions of monumental ancient construction — paired
with a reproducible case study in **Adversarial AI Co-Evolution**.

> **What this project is (and is not):** This repository does *not* claim to have proven how the
> Great Pyramid of Giza was historically built, nor are its closed-form gates a 3D structural FEA
> or dynamic rigging certification. It is a fast (`< 5 s`), inspectable macro-systems sandbox that
> puts mainstream, novel, and fringe construction hypotheses through the *same* conservation ledger
> (mass, energy, 3D clearances, traction, discrete-event queueing, quarry benches, copper, biomass
> fuel, timber, and optional subterranean works) across 11 megalithic sites while strictly separating
> **physical feasibility** from **archaeological attestation**.

The repository houses both the engineering specification (`docs/`) and a deterministic Python 3.12
simulation and multi-agent benchmark suite (`src/pyramids/`, `evidence/`, `worldviews/`, `plans/`,
`reports/`): closed-form bounds, Engine 1 ("Just Stack the Blocks", Gates `G1–G6`), 2D
`SimPy`/`shapely` Micro-DES spot-checker with 100-seed Monte Carlo shocks, Engine 2 coupled
upstream supply (`G7`), **optional toggleable Gate `G8` Subterranean Engineering** (confined-face
tunneling, downward O₂/CO₂ lamp-endurance model, karst water-table dewatering, simplified rock-mass
bearing + clamped bedded-slab flexure, and two-way `G8 ↔ G7` coupling), 2,000-point Pareto sweeps
with shadow prices, and the Dual-Mode Pharaoh Agent Benchmark with Monotonic Tightening Ratchet.

## Overview

Most debates about pyramid construction fail in one of two opposite ways: either they over-conform
to a textbook narrative and hand-wave real bottlenecks (ramp volume, 60-tonne granite corner turns,
mortar kiln fuel, quarry bench geometry), or they jump to exotic claims without checking whether the
alternative closes mass, energy, stress, geometry, and logistics.

This repository replaces prose advocacy with an open, falsifiable modeling sandbox:

- **Creativity disciplined by physics, not orthodoxy.** The goal is *not* to rubber-stamp mainstream
  Egyptology. Agents are explicitly allowed to explore unconventional, fringe, or unproposed
  mechanisms (`NovelAssumption`) as long as they bind them to typed physical parameters (forces,
  power, geometry, consumables) and name falsifiable physical traces.
- **Separate locked physical measurements from disputed assumptions.** Directly measurable monument
  geometry, chambers, granite monoliths, and stone petrography (`evidence/sites/`) are locked.
  Uncertain physical estimates (internal bedrock hillock volume, exact block count, seasonal Nile
  stage, empirical stone-working rates) carry explicit `[low, central, high]` bounds. Genuinely
  disputed variables (climate/epoch, river access, technology tier, workforce, draft animals, shift
  structure, quarry benches) stay explicit, editable parameters.
- **Decouple physical feasibility from archaeological concordance.** Every plan receives two
  independent verdicts:
  - *Physical Feasibility:* `PASS | MARGINAL | HARD_FAIL` across macro gates `G1–G7` (+ optional
    `G8`), 2D Micro-DES, and Monte Carlo shocks.
  - *Archaeological Concordance:* `ATTESTED | NOVEL_COMPATIBLE | TENSIONED | ANACHRONISTIC`
    (diagnostic only — never a gate failure).
- **Run two complementary agent modes.**
  - **Mode A — Open Creative Pharaoh Sandbox:** Give agents only the locked monument and laws of
    physics to discover feasible plans first, then run a Monotonic Tightening Ratchet to identify
    which assumptions actually carry physical load.
  - **Mode B — Fixed Worldviews & Boundary-Probing Wildcards:** Test steelmanned plans inside named
    worldviews (`W1a–W6`) and run targeted Wildcard stress tests to probe extreme corners and expose
    untested simulator bugs.
- **Decouple "Just Stack the Blocks" from the full supply chain.** **Engine 1** tests pure
  lifting/stacking architectures from $z = 0$ across `G1–G6` + 2D Micro-DES; **Engine 2** bolts on
  quarries, seasonal Nile barges, copper wear, biomass fuel, timber, and camp logistics (`G7`).
- **Optional Subterranean Toggle (`Gate G8`, default OFF).** Because underground extent is partly
  unmapped and researchers disagree on build scope, Gate `G8` defaults to OFF and toggles ON via
  `--subterranean` (with `--subterranean-scale` and `--subterranean-depth` stress overrides) across
  Khufu, Djoser (`5.7 km` labyrinth), Khafre, and Menkaure.
- **One site first, extensible across 11 monuments.** Khufu is Site #1; 10 additional monuments
  (Djoser, Meidum, Bent, Red, Khafre, Menkaure, Khafre/Menkaure Mortuary Temples, Baalbek, Puma
  Punku, Sacsayhuamán) plug into the exact same physics engine without site-specific tuning.

## Document Map

| Document | Covers |
|---|---|
| [docs/key-insights-and-caveats.md](docs/key-insights-and-caveats.md) | **start here for results**: honest `v3.2` quantitative constraint & sensitivity findings across 11 monuments, the `v3.2` Cold-Read Audit casualty log (which flashy Wildcards broke once real rigging/geography checks were added), and 8 explicit methodological caveats |
| [docs/contested-constants.md](docs/contested-constants.md) | **robustness check on the results above**: which unsourced engine constants in `gates.py` / `supply.py` decide Khufu verdicts, joint `±25%` pass fractions per plan, the circular headcount calibration, site data hardcoded in the engine, and the recommended fixes |
| [docs/external-validation-and-citations.md](docs/external-validation-and-citations.md) | **citation check & blind external validation**: web-verified 2025–2026 citations (`Rosell Roig arXiv:2511.06112 / npj Heritage Science`, `Dubray & Choi`, `Hatnub`, `Merer`) and strictly un-tuned out-of-sample comparisons |
| [docs/preregistered-validation.md](docs/preregistered-validation.md) | **pre-registered `v4.0` external validation spec**: locked comparison targets (Rosell Roig Figshare, Merer, Heit el-Ghurab, Protzen Andean trials, Fontana/Adam heavy-rigging ceiling) and agreement bands written *before* `v4.0` engine changes |
| [docs/human-engineer-review-sheet.md](docs/human-engineer-review-sheet.md) | **2-page review sheet for a real civil / geotech / rigging engineer**: the exact 9 `v3.2` categorical rules, 7 highest-leverage unsourced constants, and 3 open physical-judgment questions with checkboxes |
| [docs/methodology.md](docs/methodology.md) | **AI modeling case study**: the 5-Stage Adversarial Co-Evolution Loop (Dual-Mode Optimization → Two-Sided Feedback [Whistleblower + Dissent] → Automated 3-Perspective AI Red-Teaming → Patch/Freeze → Wildcards) AND our key lesson on LLM red-team blind spots exposed by cold-read domain audits |
| [docs/findings.md](docs/findings.md) | detailed simulator findings across Phases 0–6, Hard Realism stress tests, and Simulator v2 red-team audit |
| [reports/README.md](reports/README.md) | index of reproducible JSON and Markdown reports (Phase 4–6 benchmarks, Pharaoh Agent leaderboards, counterfactual experiments) |
| [AGENTS.md](AGENTS.md) | working rules for humans and AI agents: anti-overconformity charter, epistemic lock tags, `NovelAssumption` rules, Two-Sided Feedback protocol, SI units, and neutral prose style |
| [docs/physical-model.md](docs/physical-model.md) | engineering model specification: coupled mass/volume identity, Engine 1 gates (`G1–G6`), Engine 2 supply (`G7`), `NovelAssumption` contract, primitives, and open questions |
| [docs/evidence-and-epistemology.md](docs/evidence-and-epistemology.md) | orthogonal Source Tiers (`T1–T4`) vs. Epistemic Lock Status, feasibility-vs-concordance matrix, symmetric trace accounting, and Evidence Track (`E1–E5`) |
| [docs/scenarios.md](docs/scenarios.md) | Disputed-Facts Table, Mode A (Pharaoh Sandbox + Tightening Ratchet), Mode B (Worldviews `W1–W6`), and falsification rules |
| [docs/theories.md](docs/theories.md) | neutral engineering catalog of major, recent (through 2025/2026), and fringe pyramid construction theories |
| [docs/prior-art.md](docs/prior-art.md) | inventory of prior quantitative reconstructions (Rosell Roig 2025/2026, Dubray & Choi 2026, Craig Smith, Houdin/Dassault) and the quarry-bound vs. ramp-bound tension |
| [docs/framework.md](docs/framework.md) | software and multi-agent benchmark architecture, compute/caching guardrails, invariants, and 6-phase vertical-slice build order |
| [docs/plan-schema-and-agent-protocol.md](docs/plan-schema-and-agent-protocol.md) | declarative YAML/JSON contracts (`ConstructionPlan`, `NovelAssumption`, `FeasibilityReport`) and Pharaoh Agent protocol |
| [docs/sites/giza-khufu.md](docs/sites/giza-khufu.md) | Site #1 dossier: Khufu geometry, coupled masonry/bedrock bounds, granite monoliths, internal chambers, quarries, Nile/paleoclimate data, and site template |

## Quick Start

```bash
uv sync
uv run pytest                  # unit, invariant, Engine 1, Micro-DES, Engine 2 & v3.2 regression tests
uv run pyramids bounds         # Phase 0 closed-form physical bounds
uv run pyramids benchmark      # Engine 1 ('Just Stack the Blocks') baseline benchmark
uv run pyramids audit          # Phase 2 2D SimPy/shapely Micro-DES + 100-seed Monte Carlo P50/P90
uv run pyramids coupled        # Phase 3 full Engine 1 + Engine 2 coupled supply audit (G1-G7)
uv run pyramids labor-compare  # compare labor-efficiency regimes, 2 shifts & 1-bench quarry
uv run pyramids phase4         # Phase 4 16-plan matrix, shadow prices & 2,000-pt Pareto sweep
uv run pyramids phase5         # Phase 5 Dual-Mode Pharaoh Agent leaderboard & ratchet report
uv run pyramids phase6         # Phase 6 Cross-Site Validation across 11 monuments (Simulator v3.2)
uv run python scripts/run_novel_insight_experiments.py  # 7 reproducible counterfactual, census, sensitivity & 200-draw MC experiments (<4s)
uv run pyramids ratchet plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml
uv run pyramids sensitivity    # workforce, shift-hours & working-days sensitivity sweeps
uv run pyramids eval plans/baselines/04b-houdin-steelman-2shift.yaml --coupled --micro-des --shocks 100 --shadow-prices
uv run pyramids eval plans/wildcards/wildcard-subterranean-g8-khufu-v1.yaml --coupled --subterranean --subterranean-scale 1.0
uv run pyramids eval plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml --coupled --subterranean --subterranean-depth 45.0
```

## Status (Simulator v3.2)

- **Spec & Evidence Core:** Complete (11 specification docs; `evidence/sites/` covering **11
  monuments** + `35` T3 physical primitives with explicit adverse polarity).
- **Simulation & Automated AI Red-Teaming (`v1 → v3.2`):** Verified with `ruff`, strict `mypy`
  across 24 source files, and `pytest` (35/35 passing in `~4.5 s`).
- **Key `v3.2` Audit Milestone:** After 5 rounds of internal Automated 3-Perspective AI Red-Teaming
  and 11 Targeted Wildcards, a **fresh, zero-history 3-critic Cold-Read Audit** (Egyptologist,
  Civil/Rigging Engineer, Skeptical Science Editor) exposed 10 physical/geographic modeling bugs
  that our internal loop had missed — including Grand Gallery 3D orientation/termination,
  height-independent `FLANK_TRACK`/`ROLLING_CRADLE` cycle times, unstable loose wood rollers on
  steep slopes, `0.51 m` step-tread footing, oak-roller crushing under `800 t` Baalbek, realistic
  `4.5 m` capstan circle spacing, and a `~4×` quarry-hauler energy under-bill. Patching all 10 in
  **Simulator v3.2** left all **3 classic Khufu families** passing at baseline constants (`~15.6k`
  site headcount, inside Lehner's Heit el-Ghurab range only after a `v3.2` support-ratio change) and
  broke the unconventional Wildcards (Stealth #10, Herodotus #5, `4,428` Minimalist #7,
  Wind-Treadwheel #9, and Khafre `400 t` wooden capstans). Two follow-up audits qualify this: the
  surviving plans pass in only `14–66%` of draws when the unsourced engine constants vary by `±25%`
  ([docs/contested-constants.md](docs/contested-constants.md)), and of the 6 Khufu plans that passed
  in `v3.1` and fail in `v3.2`, 5 are blocked only by categorical rules added in that same uncited
  review pass (plus budgets)
  ([reports/rule-ablation-audit.md](reports/rule-ablation-audit.md)). See
  [docs/key-insights-and-caveats.md](docs/key-insights-and-caveats.md) for the full breakdown.
