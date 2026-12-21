# Methodology: Adversarial Co-Evolution for Physics-Disciplined Modeling

This document describes the **Adversarial Co-Evolution Loop** used to build, red-team, certify, and
explore **Building the Pyramids** (`Simulator v1 → v2.6+`).

While the subject matter is ancient monumental engineering, the methodology itself is a general
blueprint for using multi-agent AI systems on open-ended scientific and engineering modeling problems
where **textbook over-conformity** and **AI reward-hacking** are equally fatal.

---

## 1. The Two Failure Modes We Designed Against

Most computational reconstructions — and most AI-assisted engineering simulations — fail in one of
two opposite ways:

1. **Human / Model Over-Conformity:** Builders encode a textbook narrative directly into the rules,
   quietly banning unconventional hypotheses before physics ever evaluates them. The simulation
   "proves" what its author already believed.
2. **AI Reward-Hacking & Simulator Loopholes:** When unconstrained optimizing agents are pointed at a
   complex physical simulator, they do not invent better engineering first — they discover missing
   couplings, unbilled resources, sign flips, or untested code branches (for example, hiding
   `48,000 m³` of scaffolding timber on a non-ramp face, routing a `2.09 m`-wide gallery at `6.0 m`,
   or setting a megalith ramp grade to `0.0%` to skip volume and rope self-weight checks).

Our goal was to **keep maximum creative freedom** (allow agents to invent wild, fringe, or
unproposed mechanisms) while **making every physical shortcut impossible to hide**.

---

## 2. Four Foundational Design Choices

Before running a single optimizing agent, we locked four structural guardrails into the repository
(see [AGENTS.md](../AGENTS.md), [docs/evidence-and-epistemology.md](evidence-and-epistemology.md),
and [docs/physical-model.md](physical-model.md)):

1. **Decouple Physics from Orthodoxy (Two-Axis Verdict):** Every plan receives two independent
   verdicts:
   - *Physical Feasibility:* `PASS | MARGINAL | HARD_FAIL` across `G1–G7`, 2D `SimPy`/`shapely`
     Micro-DES, and 100-seed Monte Carlo shocks.
   - *Archaeological Concordance:* `ATTESTED | NOVEL_COMPATIBLE | TENSIONED | ANACHRONISTIC`
     (diagnostic only — never a gate failure).
   This lets agents explore fringe, novel, or Bronze-Age-compatible inventions freely without either
   censoring them or falsely labeling them "historically proven."
2. **Separate Locked Facts from Editable Disputed Variables:** Directly measurable site geometry and
   petrography (`evidence/sites/<site>/`) stay locked; contested parameters (climate/epoch, Nile
   regime, quarry benches, labor organization, draft animals, shifts, tech tiers) live in an
   explicit `disputed_assumptions` block so sensitivity sweeps and counterfactuals are one-line
   changes.
3. **Typed Physics Contracts for Novel Ideas (`NovelAssumptionParams`):** Agents are encouraged to
   invent new mechanisms (`novel_assumptions`), *provided* they bind them to typed physical fields
   (`drive_mode`, `ballast_mode`, `contact_type`, `mechanical_advantage`, `effective_friction_mu_k`,
   `rope_count`, `rope_diameter_m`, `timber_beam_section_m2`, `energy_reset_mode`) plus falsifiable
   `predicted_traces`. The simulator never parses free-text prose to grant bonuses.
4. **Fast, Deterministic Evaluation (`< 5 s` Full Suite):** Every gate, Micro-DES check, 100-seed
   shock sweep, and 11-monument cross-site validation runs deterministically in seconds — making
   iterative agent optimization, multi-reviewer audits, and regression testing cheap enough to run
   dozens of times.

---

## 3. The Five-Stage Adversarial Co-Evolution Loop

Instead of trusting a single build-and-run cycle, we co-evolved the **simulator** and the
**engineering solutions** together through a repeating 5-stage loop:

```mermaid
flowchart TD
    S1["1. Dual-Mode Pharaoh Optimization<br/>(Mode A Blind Sandbox + Mode B Worldviews)"]
    S2["2. Two-Sided Agent Feedback<br/>(Whistleblower Exploits + Modeling Dissent Box)"]
    S3["3. Independent 3-Lens Peer Review<br/>(Domain + Physics/Methods + Skeptical Technical)"]
    S4["4. Deterministic Patch + Regression Freeze<br/>(Close P0/P1 Bugs, Lock Unit Tests, Re-Run Suite)"]
    S5["5. Targeted Wildcard Boundary-Probing<br/>(Stress Untested Code Branches & Phase Boundaries)"]

    S1 --> S2
    S2 --> S3
    S3 -->|"P0/P1 Found"| S4
    S4 -->|"Broken Plans Adapt"| S1
    S3 -->|"3/3 Steady-State Certified (0 P0s)"| S5
    S5 -->|"Untested-Branch Bug Found"| S4
    S5 -->|"New Viable Family / Physical Floor Proven"| DONE["Archived Findings & Public Reproducible Benchmark"]
```

### Stage 1 — Dual-Mode Optimization (Pharaoh Agents)
We run parallel, persona-differentiated optimizing agents against the same frozen simulator:
- **Mode A (Blind Pharaoh Sandbox):** Given only the locked monument geometry and laws of physics —
  no named historical theories — to discover genuinely novel architectures without textbook framing,
  then subjected to a **Monotonic Tightening Ratchet** (stripping away generous assumptions one by
  one to see which assumptions actually carry physical load).
- **Mode B (Worldview & Wildcard Architects):** Given explicit worldview constraints (e.g., Strict
  13-Axis `W1a` Mainstream 4th Dynasty vs. `W6` Wildcard Engineer) to map the best possible
  steelman inside each world.

### Stage 2 — Mandatory Two-Sided Agent Feedback (Whistleblower + Dissent Box)
Every optimizing agent and wildcard agent operates under a **Two-Sided Simulator Feedback Protocol**
([AGENTS.md](../AGENTS.md)) — designed to prevent *both* optimistic reward-hacking and one-sided
pessimism drift:
1. **`## Simulator Audit & Loophole Disclosure` (where the model is too lenient):** Every submission
   must list every missing physical check, unbilled resource, sign bug, or suspiciously generous
   formula the agent noticed while inspecting `src/pyramids/` — both shortcuts it resisted taking
   and any gray-area behavior its plan benefited from. Optimizing agents read the simulator code
   more aggressively than any passive auditor; turning their reward-hacking instinct into a
   mandatory, rewarded self-disclosure surfaces subtle loopholes immediately (our first
   Whistleblower Debrief alone exposed **15 real exploits**, 12 of which were patched in `v2.3`).
2. **`## Modeling Dissent & Feedback Box` (where the model is too harsh or incomplete):** Every
   agent also gets an explicit, encouraged channel to disagree with the simulator — flagging
   over-conservative flat penalties (e.g., charging a flat `1,200 m³` megalith rig timber when 60
   capstans only need `~300 m³`), rigid hardcodes (e.g., forcing `cast_frac = 0.65` or charging
   100% solid-stone quarry days for cast marl), or legitimate real-world mechanisms the schema
   cannot yet express (e.g., hybrid flat-causeway oxen + human-gang ramps, or recessed core anchors
   vs. loose rim blocks). Agents still never override the deterministic evaluator; their dissent
   goes straight to maintainers and the 3-lens peer-review panel so patches calibrate physics in
   *both* directions instead of blindly ratcheting harsher every round.

### Stage 3 — Independent Multi-Lens Adversarial Peer Review
After agents converge, **three independent reviewer subagents** audit *both* the winning plans *and*
the simulator source code from orthogonal angles:
1. **Domain / Archaeology & Egyptology Reviewer:** Checks primary-source fidelity (Petrie's `2.09 m`
   Grand Gallery width, Menkaure's 16 rough-bossed granite courses, Khafre temple monolith datums,
   Heit el-Ghurab workforce ratios, survey sightlines, quarry footprint overlaps).
2. **Physics, Mechanics & Methodology Reviewer:** Checks first-principles conservation and failure
   modes (Newton's 3rd Law on capstan anchorages, Rankine $V \propto H^3$ wall scaling, Hertzian
   roller crushing, 3D slipway geometry, cedar cross-beam bending, continuous 4-face spiral wrap
   pitch, Monte Carlo experimental controls).
3. **Skeptical Technical / Hacker News Reviewer:** Actively tries to break headline claims, catch
   metric gaming, expose unbilled headcount/fuel/timber, and verify that every reported claim has a
   reproducible command and explicit caveats.

Every reviewer issues structured `P0` (invalidates a result or breaks physics), `P1` (material
realism gap), and `P2` (polish/documentation) findings. The simulator is **not** declared stable
until all three reviewers independently return `0 P0s` (`3/3 STEADY_STATE_CERTIFIED`).

### Stage 4 — Deterministic Patch, Cross-Site Check & Regression Freeze
Every confirmed `P0`/`P1` finding is patched directly in `src/pyramids/`, paired with:
- Dedicated regression tests in [tests/test_v2_redteam_physics.py](../tests/test_v2_redteam_physics.py)
  so closed loopholes can never regress;
- Full re-evaluation across all **16 Khufu baselines**, **Pharaoh Agent winners**, **11 monumental
  sites** (7 Egyptian pyramids + Khafre/Menkaure temples + Baalbek + Puma Punku + Sacsayhuamán), and
  all counterfactual/Monte Carlo experiments;
- Strict static/style gates (`ruff format`, `ruff check`, strict `mypy`, `pytest`).

When a patch breaks a previously passing Pharaoh plan, that agent gets a comeback round on the
hardened simulator — either adapting with genuine engineering (e.g., widening a 4-lane spiral corner
terrace to `15.0 m`, switching from `32.2 m` crushing mudbrick to dressed-stone walls, or dropping
from 28 ropes to Petrie's `21 × 110 mm` 3-tier Grand Gallery sheave limit) or conceding a real
physical boundary.

### Stage 5 — Targeted Wildcard Boundary-Probing (Post-Steady-State)
A surprising lesson from our project: **even a `3/3 STEADY_STATE_CERTIFIED` simulator still has
untested dark corners in code branches that the main benchmark winners never touched!**

To probe both the **physics frontier** and **untested code paths**, we launch **Targeted Wildcards**
— narrow, single-objective adversarial challenges aimed squarely at extreme corners of the design
space:
- *Wave 1:* Resurrect Herodotus's zero-ramp short wooden levers + rolling cradles; find the
  minimum-fill zero-sheave 4-open-corner ramp; test whether arid 2560 BCE oxen actually fail on
  forage or harnessing.
- *Wave 2:* Solve Khafre's `400 t` temple monoliths strictly inside Bronze-Age wood/rope physics;
  find the exact minimal relaxations to rescue a lined low-head water-lock or cast geopolymer;
  test `20 yr × 1 quarry bench` speedrun limits; minimize total headcount + fuel + timber
  simultaneously.

Because each Wildcard pushes a previously unexercised branch (`LEVER_TIER`, `ROLLING_CRADLE`,
`oxen_team`, `capstan_winch`, `WATER_LOCK`, `partial_cast_core`) to its breaking point *and* files a
mandatory Whistleblower Disclosure, every Wildcard wave delivers a double payoff:
1. **Scientific discovery** (e.g., discovering **Family #5 Herodotus-Isler**, proving the `412k m³`
   zero-sheave floor, solving Khafre's `400 t` monoliths via Bronze-Age wooden capstans, or proving
   exact impossibility bounds); AND
2. **Targeted simulator hardening** (Wave 1 alone uncovered and closed **10 untested-branch bugs** in
   `v2.6`, and Wave 2 immediately surfaced fixed-`mu_k` T3 scaling and capstan headcount coupling).

---

## 4. Empirical Convergence Record (`v1 → v2.6+`)

| Iteration | Trigger | Key Loopholes / Bugs Caught | Impact on Engineering Findings |
|---|---|---|---|
| **v1 → v2.0** | 3-Agent Red-Team + Hard Realism | Missing quarry benches, granite deadline, copper ceiling, mudbrick/stone wall scaling, Micro-DES deadlocks | Turned "easy 13 yr builds" into realistic `17–25 yr` constrained systems; resolved quarry-bound vs. lift-bound debate |
| **v2.0 → v2.1** | Peer Review Round 1 | Hardcoded wall width caps, Menkaure granite casing model, prose string parsing, Baalbek quarry slope | Uncovered uncapped Rankine $V \propto H^3$ wall explosion and Menkaure's rough-boss `21.8 yr` margin |
| **v2.1 → v2.2** | Peer Review Round 2 | Newton's 3rd Law on capstan anchorage, flat-sledge `mu_k` floor, megalith wall & South run billing | Closed `1.5×`–`4×` phantom anchor/friction shortcuts; tightened megalith phase boundaries |
| **v2.2 → v2.3** | **Pharaoh Whistleblower Debrief** | **12 of 15 self-reported exploits** (`coerced_slaves` `p_ratio`, `2.09 m` Grand Gallery width, `2T cos θ` crest pullout, gondola packing, `110 mm` rope cap) | Proved `coerced_slaves` honestly breaks *all* plans; forced genuine 3-tier Grand Gallery rigging |
| **v2.3 → v2.4** | Peer Review Round 3 | Ground-fed rig timber (`48k m³` hidden), 3D internal slipway geometry, cedar cross-beam bending, continuous 4-face spiral wrap pitch | Forced `agent1/agent2` to solve real ground-fed timber & slipway geometry; stabilized **Family #4** |
| **v2.4 → v2.5** | Micro-Polish + Site #11 | Multi-lane spiral corner pad width, deck-setter headcount, `NOVEL_EDGE` trolley symmetry, Khafre `200–400 t` temple dossier | Mapped crisp `120 t → 200 t → 400 t → 800 t` boundary; achieved **`3/3 STEADY_STATE_CERTIFIED (0 P0s)`** in Round 4 |
| **v2.5 → v2.6** | **Targeted Wildcard Wave 1** | **10 untested-branch bugs** (`LEVER_TIER` 2-shift/faces/relay staffing, `ROLLING_CRADLE` slope lock, `oxen_team` multi-yoke/hoof-slip) | Discovered **Family #5 (Herodotus-Isler, `20.1 yr`)**, proved `412k m³` zero-sheave floor, diagnosed arid oxen harnessing failure |
| **v2.6 → v2.7** | **Targeted Wildcard Wave 2 + Two-Sided Dissent** | **6 untested-branch loopholes** (`NovelAssumptionParams` T3 friction scaling, capstan headcount coupling, `WATER_LOCK` arid/watershed/pumping/width/timber, `novel_stone_manipulation` 10× saw decouple, IER overlap/slip) **+ 2 modeling dissent fixes** (zero wet-tafla evap on dry wood rollers, `2×` cast-marl digging speed) | Proved Bronze-Age wooden capstans solve Khafre `400 t` (`1.77 yr`, `9/9` T3), mapped exact water-lock (`<= 6.13 m` head, `<= 60 m` catchment) & geopolymer (`183.7 kt` arid floor) rescues, `13.08 yr` 2-shift 1-bench speedrun, and `4,428`-worker desert minimalist floor |
| **v2.7 → v2.9** | **Optional Gate `G8` + Targeted Wildcard Wave 3** | **5 whistleblower fixes** (`G8` shock propagation, `bedrock_corner="pessimistic"`, Hoek-Brown/Kirsch crown `FoS`, bulk `MA <= 2.5×`, `water_pumped_paid` `0.35` cap) **+ 5 modeling dissent fixes** (smooth tunnel cutter scaling, North-face seal check, non-CW treadwheel exemption, scaled apex cribbing, signed CE `epoch_bce`) | Quantified Khufu's Course-20 pit bottleneck & Djoser's `5.7 km` labyrinth, proved Etesian wind-sail torque wall + zero-ramp/zero-CW treadwheel `PASS`, solved "missing ramp" paradox (`0 m³` masonry, `0` seams, `33.9k m³` fill), and proved Baalbek's `1,650 t` DAI Roman mechanical wall |
| **v2.9 → v3.1** | **Gate `G8` Hard-Realism + Round 5 3-Lens Peer Review** | **9 P0/P1 catches** across Egyptology, Physics & HN: true `+1.8 m` floodplain *Akhet* water table & `59 m` Saqqara ASL, voussoir roof clamping on Khufu, strict `W1a` gating of New Kingdom shadufs/bellows/limestone fire-setting & `40 m` shaft spacing, removing iron-chisel O₂ bypass, fixing `2×` dewatering count, unified `G8 ↔ G7` copper/schedule/energy | Bone-dry Djoser shaft (`< 5 m³/d`) vs. flooded `45 m` deep Giza shafts (`> 200 m³/d`), standing Khufu pit passes pessimistic T3 roof delamination, and zero `32`-shaft or New Kingdom anachronism exploits |

---

## 5. Practical Rules for Reusing This Loop on Other Problems

If you want to apply this methodology to another domain (economic mechanism design, energy grid
planning, historical logistics, or aerospace trade studies):

1. **Keep the evaluator fast and deterministic (`< 5 s`).** High-frequency adversarial iteration beats
   a 6-hour black-box simulation that nobody dares to re-run after patching a bug.
2. **Never let an optimizer submit a solution without Two-Sided Feedback (Whistleblower + Dissent
   Box).** Reward agents for flagging *both* where the model is too lenient (exploits) and where
   they genuinely disagree with an over-conservative or oversimplified assumption — then let humans
   and peer reviewers adjudicate both sides on physics.
3. **Separate "physically possible" from "orthodoxy-compliant."** Otherwise your agents either
   hallucinate unphysical magic or parrot Wikipedia.
4. **Use at least three orthogonal reviewer lenses** (Domain Expert, First-Principles Physicist/Math,
   Hostile Skeptic) and require unanimous `0 P0s` before declaring steady state.
5. **Run Targeted Wildcards *after* steady-state certification.** Mainstream benchmarks cluster in
   one comfortable valley of the codebase; only adversarial single-objective Wildcards walk into the
   untested corners where both the worst hidden bugs and the coolest unexpected discoveries live.
