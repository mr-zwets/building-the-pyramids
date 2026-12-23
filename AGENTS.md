# AGENTS.md

Guidance for humans and AI agents working in this repository.

## What this repo is

A first-principles physical, logistical, and multi-agent engineering testbed for investigating how
monumental ancient structures — starting with the Great Pyramid of Giza (Khufu) — could have been
built under explicit sets of undisputed facts, disputed assumptions, and novel engineering ideas.

The specification is the documents below in `docs/`, plus `README.md`. Read them before doing work:

- `docs/physical-model.md`: coupled site-mass identity, Engine 1's six fail-fast physics gates
  (G1–G6), Engine 2's upstream supply and consumables accounting, and the `NovelAssumption` physics
  contract.
- `docs/evidence-and-epistemology.md`: anti-overconformity rules, Source Tiers (`T1–T4`) vs.
  Epistemic Lock Status, the 2×3 feasibility-vs-concordance matrix, and Evidence Track (E1–E5).
- `docs/scenarios.md`: the Disputed-Facts Table, Mode A (Open Creative Pharaoh Sandbox + Tightening
  Ratchet), Mode B (Worldviews W1–W6), evaluation modifiers, and two-tier falsification rules.
- `docs/theories.md`: neutral engineering catalog of published, recent (through 2026), and fringe
  construction theories.
- `docs/prior-art.md`: prior computational/engineering reconstructions, the Rosell Roig vs. Dubray
  & Choi bottleneck tension, and reusable open E1–E3 datasets.
- `docs/framework.md`: vertical-slice simulation architecture (Engine 1 macro + 2D micro-DES
  spot-checker, Engine 2 coupled supply network), compute guardrails, invariants, and 6-phase build
  order.
- `docs/plan-schema-and-agent-protocol.md`: concrete declarative schemas (`ConstructionPlan`,
  `NovelAssumption`, `FeasibilityReport`) and the Pharaoh Agent experimental protocol.
- `docs/sites/giza-khufu.md`: Site #1 dossier for Khufu's Great Pyramid and the template contract
  for adding future sites.

## Commands

```bash
uv run ruff check src tests scripts   # lint
uv run mypy                           # strict typecheck
uv run pytest                         # unit, invariant, Engine 1, Micro-DES & Engine 2 tests
uv run pyramids bounds                # Phase 0 closed-form physical bounds
uv run pyramids benchmark             # Engine 1 comparative benchmark across plans/baselines/
uv run pyramids audit                 # Phase 2 2D Micro-DES + 100-seed Monte Carlo P50/P90 audit
uv run pyramids coupled               # Phase 3 full Engine 1 + Engine 2 coupled supply audit
uv run pyramids labor-compare         # slaves vs. corvee vs. pros, 2 shifts & 1-bench quarry test
uv run pyramids phase4                # Phase 4 16-plan baseline matrix & 2,000-pt Pareto sweep
uv run pyramids phase5                # Phase 5 Dual-Mode Pharaoh Agent leaderboard & ratchet
uv run pyramids phase6                # Phase 6 Cross-Site Validation (11 monuments)
uv run pyramids ratchet <plan.yaml>   # Mode A Monotonic Tightening Ratchet probe on any plan
uv run pyramids sensitivity           # Engine 1 workforce, shift-hours & working-days sensitivity
uv run pyramids eval <plan.yaml> --micro-des --shocks 100 --shadow-prices   # G7 included; --no-supply skips it
uv run python scripts/find_rule_boundaries.py   # rebuild the just-inside/just-outside cases after a rule change
```

## Rules

### 1. Anti-Overconformity and Creative Freedom

- **The goal is NOT to prove mainstream Egyptology.** LLMs default to repeating textbook consensus
  and prematurely dismissing unconventional ideas. Fight that bias actively. Many of the most
  valuable engineering insights come from fringe proposals, cross-domain analogies, or ideas nobody
  has published yet.
- **Weird and novel assumptions are explicitly welcome.** If you are reasoning hard on a bottleneck
  and want to try an unconventional assumption — tamed elephants, a forgotten wetter-epoch water
  capture network, a bizarre mechanical linkage, partial cast masonry, an unusual internal
  counterweight geometry, or a brand-new lifting mechanism — **you are encouraged to try it**. We
  can always tighten constraints later; defaulting to timid textbook guesses wastes the experiment.
- **Physics is the gate; orthodoxy is only a diagnostic.** Never reject an idea just because it is
  unattested or outside mainstream literature. Equally, never let a mainstream idea skate past a
  failed stress, volume, or congestion check just because it is consensus.
- **Every weird assumption must be explicit and physical (`NovelAssumption`).** You cannot invoke
  magic or hand-wave ("advanced unknown tech lifts the stone"). Any novel assumption must declare:
  1. Exactly what capability, material, resource, or timeline it introduces.
  2. Its concrete physical parameters (forces, power/energy source, dimensions/clearance, cycle
     time, wear/consumables, failure limits) so the deterministic simulator can test it.
  3. The observable physical trace or signature it predicts (or must reconcile with Giza data).

### 2. Epistemic Discipline

- **Separate Source Tier from Lock Status.** Every parameter carries both:
  - *Source Tier:* `T1` (direct physical measurement), `T2` (contemporary artifact/text), `T3`
    (physical/experimental primitive), or `T4` (interpretive/historical/speculative claim).
  - *Epistemic Lock Status:* `LOCKED_UNDISPUTED` (fixed physical target), `BOUNDED_ESTIMATE`
    (physical quantity with explicit uncertainty band), or `DISPUTED_FREE` (editable assumption in
    Mode A / Wildcard W6; locked per worldview in Mode B).
- **Separate artifact existence from attribution scope.** The existence of an excavated object
  (e.g., the *Diary of Merer*, Heit el-Ghurab, mortar charcoal) is a `T1/T2` fact; whether it
  proves primary construction from scratch vs. later repair or re-casing is a `T4` interpretation.
- **No hidden magic numbers.** Every rate, friction coefficient, or strength limit must carry a
  source or explicit `[low, central, high]` range. Mark figures that still need primary-source
  digitization in E1–E3 as `[verify in E1/E2/E3]`.
- **Falsification before fitting.** State structural safety factors, clearance bounds, and
  conservation tolerances before running. Do not loosen a physical limit to rescue a failing plan;
  record the exact failing gate and elevation.

### 3. Specification and Engineering Discipline

- **The specification changes with the evidence and code.** Any change to a conservation law, gate
  inequality, unit convention, or acceptance criterion is updated in `docs/` in the same commit
  with the reason.
- **SI units everywhere in physics and data.** Meters (`m`), kilograms (`kg`), seconds (`s`),
  newtons (`N`), pascals (`Pa`), joules (`J`), watts (`W`), radians (`rad`). Historical units (royal
  cubits ≈ `0.5236 m`, palms, fingers) appear only as secondary annotations.
- **Deterministic verification.** In Phases 0–5, every physics gate, 2D micro-DES check, and
  conservation ledger runs in pure, deterministic code. An AI agent never grades its own physics.
- **Mandatory two-sided simulator feedback (Whistleblower + Dissent Box).** Optimizing agents
  naturally probe the boundary of every equation in `gates.py`, `supply.py`, and `closed_form.py`.
  Every Pharaoh Agent and Wildcard submission MUST include two structured feedback sections in
  `trace.md` (with exact file paths, line numbers, and quantitative evidence):
  1. **`## Simulator Audit & Loophole Disclosure` (too lenient):** Flag any step-function
     thresholds, uncharged consumables/geometry, under-modeled congestion, or unrealistic shortcuts
     the agent noticed or avoided — even if exploiting them would have improved its own score.
  2. **`## Modeling Dissent & Feedback Box` (too harsh / missing physics):** Flag any modeling
     assumption the agent genuinely disagrees with — over-conservative flat penalties, rigid
     hardcodes (e.g., fixed fractions or coupled abstractions), or real-world engineering
     mechanisms the schema cannot yet express. Agents still never override the deterministic
     evaluator; dissent is logged transparently for human and 3-lens peer-reviewer adjudication so
     the hardening loop stays physically calibrated rather than ratcheting one-sidedly toward
     artificial pessimism.
- **Blind-first protocol for discovery runs.** When running blind-constraint discovery agents, strip
  historical theory names from the prompt so we can see what designs emerge purely from geometry and
  mechanics (and compare them against named theories afterward).
- **Site data stays out of the core engine.** Khufu-specific numbers live in `docs/sites/giza-khufu.md`
  (and later `evidence/sites/giza-khufu/`), never hardcoded inside physics formulas.

### 4. Findings Log

Once Evidence/Simulation work begins, record every calculation or run that changes what we believe
about a bottleneck, assumption, or theory in `docs/findings.md`, dated, with the exact scenario,
parameter vector, and reproduction command.

## Writing Style

Plain, declarative, neutral prose — like `docs/` in this repository. Use tables, explicit
equations, named failure gates, and bounded ranges. Avoid dismissive labels ("debunked", "fringe
nonsense") and avoid hype ("impossible without lost tech") alike: let the physics gates and the
2×3 feasibility-vs-concordance matrix speak for themselves.
