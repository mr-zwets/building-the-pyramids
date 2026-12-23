# Project Overview, Document Map & Commands

The longer companion to the [README](../README.md): design principles, every document, every command,
and the engine's status and history.

The repository houses both the engineering specification (`docs/`) and a deterministic Python 3.12
simulation and multi-agent benchmark suite (`src/pyramids/`, `evidence/`, `worldviews/`, `plans/`,
`reports/`): closed-form bounds, Engine 1 ("Just Stack the Blocks", Gates `G1–G6`), 2D
`SimPy`/`shapely` Micro-DES spot-checker with 100-seed Monte Carlo shocks, Engine 2 coupled
upstream supply (`G7`), **optional toggleable Gate `G8` Subterranean Engineering** (confined-face
tunneling, downward O₂/CO₂ lamp-endurance model, karst water-table dewatering, simplified rock-mass
bearing + clamped bedded-slab flexure, and two-way `G8 ↔ G7` coupling), 2,000-point Pareto sweeps
with shadow prices, and the Dual-Mode Pharaoh Agent Benchmark with Monotonic Tightening Ratchet.

## Principles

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
  - *Physical Feasibility:* `PASS | CONDITIONAL | MARGINAL | BUDGET_EXCEEDED | PHYSICALLY_BLOCKED` across macro gates `G1–G7` (+ optional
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
| [key-insights-and-caveats.md](key-insights-and-caveats.md) | **start here for results**: current findings across 11 monuments, how robust they are, the `v3.2` cold-read audit log, and the methodological caveats |
| [contested-constants.md](contested-constants.md) | **robustness check on the results above**: which unsourced engine constants decide Khufu verdicts, joint `±25%` pass fractions per plan, the circular headcount calibration, site data hardcoded in the engine, and the recommended fixes |
| [external-validation-and-citations.md](external-validation-and-citations.md) | **citation check & blind external validation**: web-verified 2025–2026 citations (`Rosell Roig arXiv:2511.06112 / npj Heritage Science`, `Dubray & Choi`, `Hatnub`, `Merer`) and strictly un-tuned out-of-sample comparisons |
| [preregistered-validation.md](preregistered-validation.md) | **pre-registered `v4.0` external validation spec**: locked comparison targets (Rosell Roig Figshare, Merer, Heit el-Ghurab, Protzen Andean trials, Fontana/Adam heavy-rigging ceiling) and agreement bands written *before* `v4.0` engine changes |
| [human-engineer-review-sheet.md](human-engineer-review-sheet.md) | **2-page review sheet for a real civil / geotech / rigging engineer**: ready to send, not yet reviewed by anyone; the exact 9 `v3.2` categorical rules, 7 highest-leverage unsourced constants, and 3 open physical-judgment questions with checkboxes |
| [methodology.md](methodology.md) | **AI modeling case study**: the 5-Stage Adversarial Co-Evolution Loop (Dual-Mode Optimization → Two-Sided Feedback [Whistleblower + Dissent] → Automated 3-Perspective AI Red-Teaming → Patch/Freeze → Wildcards) AND our key lesson on LLM red-team blind spots exposed by cold-read domain audits |
| [plans/agent-runs/](../plans/agent-runs/) | plans designed by AI agents, each with its design log (`trace.md`), report and tightening-ratchet result |
| [findings.md](findings.md) | detailed simulator findings by date, including superseded ones |
| [reports/README.md](../reports/README.md) | index of reproducible JSON and Markdown reports (Phase 4–6 benchmarks, Pharaoh Agent leaderboards, counterfactual experiments) |
| [AGENTS.md](../AGENTS.md) | working rules for humans and AI agents: anti-overconformity charter, epistemic lock tags, `NovelAssumption` rules, Two-Sided Feedback protocol, SI units, and neutral prose style |
| [physical-model.md](physical-model.md) | engineering model specification: coupled mass/volume identity, Engine 1 gates (`G1–G6`), Engine 2 supply (`G7`), `NovelAssumption` contract, primitives, and open questions |
| [evidence-and-epistemology.md](evidence-and-epistemology.md) | orthogonal Source Tiers (`T1–T4`) vs. Epistemic Lock Status, feasibility-vs-concordance matrix, symmetric trace accounting, and Evidence Track (`E1–E5`) |
| [scenarios.md](scenarios.md) | Disputed-Facts Table, Mode A (Pharaoh Sandbox + Tightening Ratchet), Mode B (Worldviews `W1–W6`), and falsification rules |
| [theories.md](theories.md) | neutral engineering catalog of major, recent (through 2025/2026), and fringe pyramid construction theories |
| [prior-art.md](prior-art.md) | inventory of prior quantitative reconstructions (Rosell Roig 2025/2026, Dubray & Choi 2026, Craig Smith, Houdin/Dassault) and the quarry-bound vs. ramp-bound tension |
| [framework.md](framework.md) | software and multi-agent benchmark architecture, compute/caching guardrails, invariants, and 6-phase vertical-slice build order |
| [plan-schema-and-agent-protocol.md](plan-schema-and-agent-protocol.md) | declarative YAML/JSON contracts (`ConstructionPlan`, `NovelAssumption`, `FeasibilityReport`) and Pharaoh Agent protocol |
| [sites/giza-khufu.md](sites/giza-khufu.md) | Site #1 dossier: Khufu geometry, coupled masonry/bedrock bounds, granite monoliths, internal chambers, quarries, Nile/paleoclimate data, and site template |

## All Commands

```bash
uv sync
uv run pytest                  # unit, invariant, Engine 1, Micro-DES, Engine 2 & regression tests
uv run pyramids bounds         # Phase 0 closed-form physical bounds
uv run pyramids benchmark      # Engine 1 ('Just Stack the Blocks') baseline benchmark
uv run pyramids audit          # Phase 2 2D SimPy/shapely Micro-DES + 100-seed Monte Carlo P50/P90
uv run pyramids coupled        # Phase 3 full Engine 1 + Engine 2 coupled supply audit (G1-G7)
uv run pyramids labor-compare  # compare labor-efficiency regimes, 2 shifts & 1-bench quarry
uv run pyramids phase4         # Phase 4 16-plan matrix, shadow prices & 2,000-pt Pareto sweep
uv run pyramids phase5         # Phase 5 Dual-Mode Pharaoh Agent leaderboard & ratchet report
uv run pyramids phase6         # Phase 6 Cross-Site Validation across 11 monuments
uv run python scripts/run_novel_insight_experiments.py  # counterfactual, census, sensitivity, minimum-workforce & 200-draw MC experiments
uv run pyramids ratchet plans/agent-runs/2026-12-21-mode-a-blind-funicular-hybrid/plan.yaml
uv run pyramids sensitivity    # workforce, shift-hours & working-days sensitivity sweeps
uv run pyramids eval plans/baselines/04b-houdin-steelman-2shift.yaml --micro-des --shocks 100 --shadow-prices
uv run pyramids eval plans/wildcards/wildcard-subterranean-g8-khufu-v1.yaml --subterranean --subterranean-scale 1.0
uv run pyramids eval plans/agent-runs/2026-12-21-mode-b-strict-w1a-hatnub/plan.yaml --subterranean --subterranean-depth 45.0
```

## Status

- **Specification and evidence:** 11 specification documents, `evidence/sites/` covering 11 monuments,
  35 cited physical primitives (`evidence/primitives.yaml`) and 37 engine constants
  (`evidence/engine-constants.yaml`), most of which still have no published source.
- **Code checks:** `ruff`, strict `mypy` and `pytest` run on every push (`.github/workflows/ci.yml`).
- **Code layout:** `src/pyramids/engine1/` holds one module per gate (`g1_mass` … `g6_throughput`),
  run in order by `gates.py`; `engine2/` holds supply (`G7`) and underground works (`G8`).
- **Review status:** every audit round so far was done by AI agents. No civil, geotechnical or rigging
  engineer has reviewed the rules yet ([human-engineer-review-sheet.md](human-engineer-review-sheet.md)).
- **History:** the version-by-version changelog is in
  [key-insights-and-caveats.md](key-insights-and-caveats.md) §4 and the dated entries are in
  [findings.md](findings.md).
