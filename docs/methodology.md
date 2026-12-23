# Methodology: Adversarial Co-Evolution & Lessons on LLM Red-Teaming Blind Spots

This document describes the **Adversarial Co-Evolution Loop** used to build, stress-test, and audit
**Building the Pyramids** (`Simulator v1 → v3.2`, with later entries in [findings.md](findings.md)) — including our most valuable empirical lesson
from `v3.2`: **what automated LLM-on-LLM red-teaming catches well, and where fresh cold-read domain
scrutiny immediately breaks it.**

While the subject matter is ancient monumental engineering, the workflow is a general blueprint for
using multi-agent AI systems on open-ended engineering and modeling problems where **textbook
over-conformity** and **AI reward-hacking** are equally fatal.

---

## 1. The Two Failure Modes We Designed Against

Most computational reconstructions — and most AI-assisted engineering simulations — fail in one of
two opposite ways:

1. **Human / Model Over-Conformity:** Builders encode a textbook narrative directly into the rules,
   quietly banning unconventional hypotheses before physics ever evaluates them. The simulation
   merely confirms what its author already believed.
2. **AI Reward-Hacking & Simulator Loopholes:** When unconstrained optimizing agents are pointed at a
   complex physical simulator, they do not invent better engineering first — they discover missing
   couplings, unbilled resources, sign flips, or untested code branches (for example, hiding
   `48,000 m³` of timber on a non-ramp face, routing a `2.09 m` gallery at `6.0 m`, or exploiting a
   hardcoded `240 s` cycle time that implicitly hoists stone at `1.73 m/s`).

Our goal was to **keep maximum creative freedom** (allow agents to invent wild, fringe, or
unproposed mechanisms) while **making every physical shortcut explicit and auditable**.

---

## 2. Four Foundational Design Choices

Before running a single optimizing agent, we locked four structural guardrails into the repository
(see [AGENTS.md](../AGENTS.md), [docs/evidence-and-epistemology.md](evidence-and-epistemology.md),
and [docs/physical-model.md](physical-model.md)):

1. **Decouple Physics from Orthodoxy (Two-Axis Verdict):** Every plan receives two independent
   verdicts:
   - *Physical Feasibility:* `PASS | CONDITIONAL | MARGINAL | BUDGET_EXCEEDED | PHYSICALLY_BLOCKED` across macro gates `G1–G7` (+ optional
     `G8`), 2D `SimPy`/`shapely` Micro-DES, and 100-seed Monte Carlo shocks.
   - *Archaeological Concordance:* `ATTESTED | NOVEL_COMPATIBLE | TENSIONED | ANACHRONISTIC`
     (diagnostic only — never a gate failure).
2. **Separate Locked Measurements from Editable Disputed Variables:** Directly measurable site
   geometry and petrography (`evidence/sites/<site>/`) stay locked; contested parameters
   (climate/epoch, Nile regime, quarry benches, labor organization, draft animals, shifts, tech
   tiers) live in an explicit `disputed_assumptions` block.
3. **Typed Physics Contracts for Novel Ideas (`NovelAssumptionParams`):** Agents can invent new
   mechanisms (`novel_assumptions`), *provided* they bind them to typed physical fields
   (`drive_mode`, `ballast_mode`, `contact_type`, `mechanical_advantage`, `effective_friction_mu_k`,
   `rope_count`, `rope_diameter_m`, `timber_beam_section_m2`, `energy_reset_mode`) plus falsifiable
   `predicted_traces`. The simulator never parses free-text prose to grant bonuses.
4. **Fast, Deterministic Evaluation (`< 5 s` Full Suite):** Every gate, Micro-DES check, 100-seed
   shock sweep, and 11-monument cross-site validation runs deterministically in seconds — making
   iterative red-teaming and regression testing cheap enough to run dozens of times.

---

## 3. The Five-Stage Adversarial Co-Evolution Loop (+ Stage 6 Cold-Read Reality Check)

Instead of trusting a single build-and-run cycle, we co-evolved the **simulator** and the
**engineering plans** together through a repeating adversarial loop — and then subjected the
stabilized system to a **zero-history Cold-Read Audit**:

```mermaid
flowchart TD
    S1["1. Dual-Mode Pharaoh Optimization<br/>(Mode A Blind Sandbox + Mode B Worldviews)"]
    S2["2. Two-Sided Agent Feedback<br/>(Whistleblower Exploits + Modeling Dissent Box)"]
    S3["3. Automated 3-Perspective AI Red-Teaming<br/>(Domain + Physics/Methods + Skeptical Technical)"]
    S4["4. Deterministic Patch + Regression Freeze<br/>(Close P0/P1 Bugs, Lock Unit Tests, Re-Run Suite)"]
    S5["5. Targeted Wildcard Boundary-Probing<br/>(Stress Untested Code Branches & Phase Boundaries)"]
    S6["6. Zero-History Cold-Read Domain Audit<br/>(Catch Physical Rigging, Geography & Overclaim Blind Spots)"]

    S1 --> S2
    S2 --> S3
    S3 -->|"P0/P1 Found"| S4
    S4 -->|"Broken Plans Adapt"| S1
    S3 -->|"0 Internal P0s"| S5
    S5 -->|"Untested-Branch Bug Found"| S4
    S5 --> S6
    S6 -->|"Field/Geography Bug Found"| S4
    S6 -->|"Reframed & Hardened"| DONE["Archived Findings & Reproducible Testbed"]
```

### Stage 1 — Dual-Mode Optimization (Pharaoh Agents)
- **Mode A (Blind Pharaoh Sandbox):** Given only the locked monument geometry and laws of physics —
  no named historical theories — then subjected to a **Monotonic Tightening Ratchet** to expose
  which assumptions actually carry physical load.
- **Mode B (Worldview & Wildcard Architects):** Given explicit worldview constraints (`W1a–W6`) to
  map the best possible steelman inside each world.

### Stage 2 — Mandatory Two-Sided Agent Feedback (Whistleblower + Dissent Box)
Every optimizing agent and wildcard agent operates under a **Two-Sided Simulator Feedback Protocol**
([AGENTS.md](../AGENTS.md)) to prevent *both* optimistic reward-hacking and one-sided pessimism
drift:
1. **`## Simulator Audit & Loophole Disclosure` (where the model is too lenient):** Every submission
   must list every missing physical check, unbilled resource, sign bug, or suspiciously generous
   formula noticed while inspecting `src/pyramids/`. Optimizing agents read simulator code more
   aggressively than passive auditors; turning their reward-hacking instinct into a rewarded
   self-disclosure surfaced **15 real exploits** in the very first debrief alone.
2. **`## Modeling Dissent & Feedback Box` (where the model is too harsh or incomplete):** Every
   agent also gets an explicit channel to challenge over-conservative flat penalties or rigid
   hardcodes (e.g., phantom wet-tafla evaporation water on dry wood tracks, or solid-ashlar quarry
   rates on cast marl). Agents never override the deterministic evaluator; maintainers adjudicate
   both sides on first principles.

### Stage 3 — Automated 3-Perspective AI Red-Teaming
> **Important naming rule:** Never label internal LLM subagent loops as *"Peer Review"* or
> *"Certified."* Call them what they actually are: **Automated Multi-Perspective AI Red-Teaming**.

Three separate AI audit personas inspect both winning plans and raw source code:
1. **Egyptology & Archaeology Lens:** Primary-source datums, monument geometry, workforce ratios.
2. **Physics & Mechanics Lens:** Conservation laws, Rankine walls, Hertzian contact, rigging math.
3. **Skeptical Technical / HN Lens:** Metric gaming, unbilled resources, overclaims, reproducibility.

### Stage 4 — Deterministic Patch, Cross-Site Check & Regression Freeze
Every confirmed bug is patched in `src/pyramids/` with dedicated regression tests in
[tests/test_v2_redteam_physics.py](../tests/test_v2_redteam_physics.py), full re-evaluation across
all **11 monuments**, and strict static gates (`ruff`, strict `mypy`, `pytest`).

### Stage 5 — Targeted Wildcard Boundary-Probing
Even after internal red-teaming reaches `0` open `P0`s on mainstream plans, **untested code branches**
still harbor hidden bugs. Targeted single-objective Wildcards walk deliberately into unused edges
(`LEVER_TIER`, `ROLLING_CRADLE`, `oxen_team`, `capstan_winch`, `WATER_LOCK`, `FLANK_TRACK`,
`partial_cast_core`), surfacing both real boundary behavior and untested-branch exploits.

### Stage 6 — Zero-History Cold-Read Domain Audit (The `v3.2` Lesson)
After 5 rounds of internal AI red-teaming and 3 waves of Wildcards (`v3.1`), we ran **three
completely fresh, zero-history cold-read critics** instructed to give *zero flattery* and grade
every flagship claim `A–D` while checking raw code equations.

**The empirical lesson for AI-assisted science & engineering:**
- **What internal LLM-on-LLM red-teaming caught superbly (`v2.0 → v3.1`, 40+ bugs):** Algebraic
  exploits, missing couplings (`p_ratio` bug, unbilled timber/fuel/earthworks, sign flips, T3 corner
  mismatches, prose-string parsing, double-counted copper).
- **What internal LLM-on-LLM red-teaming MISSED — and cold-read scrutiny caught in 20 minutes
  (`v3.2`, 10 real bugs):**
  1. *Real-world 3D site geography* (Khufu's Grand Gallery starts north of center and ends at
     `42.9 m`, making Stealth #10's South-ramp handover physically impossible).
  2. *Field rigging impossibilities* (loose wooden rollers rolling off a `51.84°` slope or running
     away on a `22%` incline; `155` humans pulling on a `52°` cliff; `1.5 m` capstan spacing too
     tight for sweep bars; `0.51 m` Khufu steps too narrow for unshored multi-tonne step-levers;
     `800 t` Baalbek crushing plain oak rollers).
  3. *Missing kinematic & work-energy floors* (hardcoded `240 s` `FLANK_TRACK` headway implying
     `1.73 m/s` hoisting; `supply.py` under-billing quarry haulers by `~4×` vs. work-energy).
  4. *Editorial overclaiming* (calling LLM loops "Peer-Reviewed", inflating simplified rock-mass
     checks to "Hoek-Brown / voussoir", calling hardcoded `0.68×` labor multipliers a "thermodynamic
     proof", and quoting 4-sig-fig durations over `5×` empirical error bars).

**Bottom line:** Automated multi-agent red-teaming + Two-Sided Feedback is an outstanding **pre-audit
engine** that eliminates dozens of software and algebraic exploits cheaply, **not a substitute for
cold-read domain engineering scrutiny**.

---

## 4. Empirical Convergence Record (`v1 → v3.2`)

| Iteration | Trigger | Key Loopholes / Bugs Caught | Impact on Engineering Findings |
|---|---|---|---|
| **v1 → v2.0** | 3-Agent Red-Team + Hard Realism | Quarry benches, granite deadline, copper ceiling, wall scaling, Micro-DES deadlocks | Replaced unrealistic `13 yr` builds with constrained `17–25 yr` systems; clarified quarry-bound vs. lift-bound regimes |
| **v2.0 → v2.2** | AI Audit Rounds 1–2 | Uncapped Rankine $V \propto H^3$, Menkaure `3,500`-block dolerite model, Newton's 3rd Law on capstans, `flat_sledge` `mu_k >= 0.14` | Quantified Menkaure's rough-boss `~21.8 yr` margin & cross-site megalith scaling |
| **v2.2 → v2.3** | **Pharaoh Whistleblower Debrief** | **12 of 15 self-reported exploits** (`coerced_slaves` `p_ratio`, Petrie's `2.09 m` Grand Gallery width, `2T cos θ` crest pullout, Course-1 `6.34 t` pinch, `<= 110 mm` rope cap) | Exposed Course-1 traction pinch & Petrie's `27×85 / 21×110 mm` 3-tier Grand Gallery ceiling |
| **v2.3 → v2.5** | AI Audit Rounds 3–4 + Site #11 | Ground-fed rig timber (`z_top`), 3D internal slipway reach, cedar beam bending, continuous 4-face spiral pitch, Khafre temple dossier | Mapped `120 → 200 → 400 → 800 t` megalith transition; reached `0` internal `P0`s on mainstream benchmarks |
| **v2.5 → v2.7** | **Wildcard Waves 1–2 + Dissent** | **16 untested-branch bugs** (`LEVER_TIER`, `ROLLING_CRADLE`, `oxen_team`, `WATER_LOCK`, `IER`, T3 scaling) + **2 dissent fixes** | Mapped water-lock (`<= 6.1 m` head, `<= 60 m` catchment), arid geopolymer (`184 kt` kiln floor), & `1-bench × 1-shift` walls |
| **v2.7 → v3.1** | **Gate `G8` + Wave 3 + AI Audit Round 5** | **14 whistleblower/audit catches** + **5 dissent fixes** (`+1.8 m` *Akhet* water table, Saqqara `59 m` ASL, `W1a` gating of New Kingdom methods, `40 m` shaft spacing, unified `G8 ↔ G7`) | Separated dry Saqqara (`28 m` Djoser shaft) from flooded `45 m` Giza shafts; quantified Djoser's `5.7 km` labyrinth & Khufu's Course-20 seal window |
| **v3.1 → v3.2** | **Zero-History 3-Critic Cold-Read Audit** | **10 field-rigging, geography & energy bugs** (true North-to-South `42.9 m` Grand Gallery termination, `FLANK_TRACK`/`ROLLING_CRADLE` kinematics, loose `rolling_wood` > 10% runaway & oak crushing, `0.51 m` step-tread footing, `4.5 m` capstan spacing, `4×` quarry-hauler energy under-bill, `1.35×` 2-shift twilight overhead, cracked-base toe bearing) | **All 3 classic Khufu families survived cleanly (the `~15.6k` headcount entered the Heit el-Ghurab range only through a parameter change, and is not the plan's minimum); simulator-artifact Wildcards (#1, #4, #7, #9, #10, #11-rollers) rightly broke; all "Peer-Reviewed" hype stripped.** |

---

## 5. Practical Rules for Reusing This Loop on Other Problems

1. **Keep the evaluator fast and deterministic (`< 5 s`).** High-frequency adversarial iteration beats
   a 6-hour black-box simulation nobody dares re-run after patching a bug.
2. **Require Two-Sided Feedback (Whistleblower + Dissent Box) on every agent submission.** Reward
   agents for flagging *both* where the model is too lenient and where it is oversimplified — then
   adjudicate both sides on first principles.
3. **Separate "physically possible" from "orthodoxy-compliant."** Otherwise agents either
   hallucinate magic or parrot Wikipedia.
4. **Never call internal LLM loops "peer review."** Use automated multi-perspective AI red-teaming
   as a rapid pre-audit, then finish with a **zero-history cold-read audit** focused specifically on
   real-world geometry, field operations, and overclaim removal.
5. **Run Targeted Wildcards after stabilization, and treat every surprising PASS as a suspected
   simulator bug — mainstream ones included.** If a Wildcard suddenly dissolves a 4,500-year-old
   engineering constraint, check your equations before writing a headline. Apply the same scrutiny to
   a steelmanned textbook plan that passes on a 0-slack margin.
6. **Audit symmetrically.** Bug hunts triggered only by unconventional successes add rules that only
   fail unconventional plans. The rule-site count in `gates.py` + `supply.py` rose at every engine
   commit (`32 → 95`), and the `v3.2` audit's 9 new categorical rules decide 16 of 23 categorical
   blocker pairs on `NOVEL_COMPATIBLE` Khufu plans but 1 of 14 on `ATTESTED` ones
   ([reports/rule-ablation-audit.md](../reports/rule-ablation-audit.md)). Each review round should
   also include a reviewer tasked with finding over-strict or unsourced rules, and every new rule
   needs a citation or a stated physical derivation before it may fail a plan. Re-run
   `scripts/constant_sensitivity_audit.py` and `scripts/rule_ablation_audit.py` after every engine
   change.
7. **Cross-model review before merge, and pace.** No engine commit lands until a different model
   (or a human), in a fresh session, has reviewed its diff together with the re-run
   `constant_sensitivity_audit.py` and `rule_ablation_audit.py` reports. Chained engine commits
   minutes apart cannot be reviewed; batch them instead.
   **Exception, 2026-12-23:** `v4.1` to `v4.25` were committed to `main` **before** such a review, with the owner's agreement, so
   that the work was not only on one disk. Only Claude models reviewed them until Gemini reviewed `v4.10`
   ([response](ai-workflow/gemini-review-v4.10-response.md)); it then checked the `v4.11` fixes
   ([response](ai-workflow/gemini-review-v4.11-response.md)). Its check of `v4.12` found one error
   ([response](ai-workflow/gemini-review-v4.12-response.md)). It then found two in `v4.14`
   ([response](ai-workflow/gemini-review-v4.14-response.md)). Gemini checked
   `v4.15` and found no material error ([check](ai-workflow/gemini-review-v4.15.md)). The review diff starts at the tag
   `review-base-v4.0`. `v4.1` to `v4.6` are in one commit because the per-version snapshots were lost.
8. **Log enablers next to bans.** Every new plan option or mechanism (e.g. `lever_inching`, v3.3)
   appears in the enabling-options ledger of `reports/rule-ablation-audit.md` with the verdicts of
   the plans that use it, so a version that adds bans for some readings and options for others is
   visible on both sides. New options carry their own thresholds into `evidence/engine-constants.yaml`.