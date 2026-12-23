# Plan Schema and Pharaoh Agent Protocol

Concrete declarative data contracts for the simulation engine and the experimental protocol for
running AI engineering agents ("Pharaoh Agents") in **Mode A (Open Creative Sandbox)** and **Mode B
(Fixed Worldviews & Wildcard Arena)**.

This document plays the role of a shared interface specification so that
every simulation module, baseline plan, and agent harness builds against one consistent schema. All
physical quantities use strict SI units (`m`, `kg`, `s`, `N`, `Pa`, `J`, `W`, `rad`).

---

## 1. Declarative `ConstructionPlan` Schema

An agent never writes ad-hoc physics code during evaluation. It submits a declarative YAML/JSON
`ConstructionPlan` specifying its chosen disputed assumptions (in Mode A / Wildcard W6), any
`NovelAssumption` blocks, its elevation-band lifting topology using the unified `TransportEdge`
contract, its dedicated heavy-lift megalith sub-plan, and its scheduling/supply allocations.

The example is a plan the simulator loads (it does not pass every gate). Unknown keys are rejected.
`src/pyramids/core/schemas.py` holds every field; see `plans/wildcards/` for `novel_assumptions`.

```yaml
plan_id: "02-hybrid-external-ramp"
site_id: "giza-khufu"
mode: "mode_b_worldview"
worldview_id: "W1a"
description: "Combined lower straight south ramp to z~49.6 m (Course 58, geotechnically sound dressed-stone gravity walls) + upper clinging spiral wrap-around ramp (Lehner/Stadelmann/Smith)."
disputed_assumptions:
  max_duration_years: 27.0
  peak_workforce: 35000
lifting_phases:
  - name: "lower_straight_ramp"
    course_start: 1
    course_end: 58
    edge_type: "straight_ramp"
    active_faces: ["south"]
    grade_tan_theta: 0.085
    lanes_up: 5
    lanes_down: 2
    lane_width_m: 3.4
    retaining_wall_type: "dressed_stone_retained"  # or rubble_clay_embankment (v4.4; ground ramps only, no reuse)
    lubricant: "wetted_tafla_sleepers"
    runaway_arrest: "bollard_chock_stations"
    recycle_into_upper_core_fraction: 0.35
  - name: "mid_spiral_wrap"
    course_start: 59
    course_end: 145
    edge_type: "spiral_ramp"
    active_faces: ["south", "west", "north", "east"]
    grade_tan_theta: 0.105
    lanes_up: 2
    lanes_down: 1
    lane_width_m: 3.0
    corner_turn_pad_m: 4.5
    face_interface_cohesion_pa: 30000.0   # declared grip on the 51.8 degree face
    face_interface_mechanism: "gypsum-bedded key stones"
    step_staging: ""                      # levers only: what holds a block on a step under half its depth (v4.14)
    retaining_wall_type: "dressed_stone_retained"
    lubricant: "wetted_tafla_sleepers"
    runaway_arrest: "bollard_chock_stations"
    recycle_into_upper_core_fraction: 0.15
  - name: "upper_spiral_taper"
    course_start: 146
    course_end: 190
    edge_type: "spiral_ramp"
    active_faces: ["south", "west", "north", "east"]
    grade_tan_theta: 0.105
    lanes_up: 1
    lanes_down: 1
    lane_width_m: 3.0
    corner_turn_pad_m: 4.2
    retaining_wall_type: "dressed_stone_retained"
    lubricant: "wetted_tafla_sleepers"
    runaway_arrest: "bollard_chock_stations"
    recycle_into_upper_core_fraction: 0.15
  - name: "apex_lever_tier"
    course_start: 191
    course_end: 210
    edge_type: "lever_tier"
    active_faces: ["south", "west", "north", "east"]
    grade_tan_theta: 1.273
    lanes_up: 2
    lanes_down: 1
    lane_width_m: 2.8
    corner_turn_pad_m: 4.0
    retaining_wall_type: "internal_masonry"
    lubricant: "wetted_tafla_sleepers"
    runaway_arrest: "ratchet_timber_posts"
megalith_plan:
  delivery_mechanism: "straight_ramp"
  handover_elevation_m: 65.0
  final_lift_mechanism: "straight_ramp"
  grade_tan_theta: 0.10
  corridor_width_m: 12.0
  has_90deg_turns: false
  burst_heave_and_chock: true
  rope_count: 16
  rope_diameter_m: 0.07
  runaway_arrest: "bollard_chock_stations"
  bridging_over_grand_gallery: true
surveying_and_finishing:
  corners_kept_exposed: 0
  has_internal_or_notched_sightlines: true
```

A novel machine may also state `timber_m3_per_line` (at least 50) under `quantitative_params`: all timber for one line of
machines, replacements included. Without it `G7` charges 2,800 m³ per line. The figure is not checked against the
loads, so explain it in `trace.md`.

---

## 2. Deterministic `FeasibilityReport` Schema

Every simulator invocation (`evaluate_plan(plan, config)`) returns a gradient-rich diagnostic
object so agents can reason mechanically instead of guessing blindly:

```yaml
plan_id: "hybrid-lower-ramp-upper-novel-001"
input_hash: "sha256:..."
supply_mode: "coupled"            # "infinite_base" | "coupled"
overall_physics_verdict: "PASS"   # "PASS" | "CONDITIONAL" | "HARD_FAIL"; detailed_verdict splits the latter into
                                  # "BUDGET_EXCEEDED" | "PHYSICALLY_BLOCKED"
overall_worldview_verdict: "N/A"  # "PASS" | "WORLDVIEW_FAIL" | "N/A" (Mode A / W6)

# Six Engine 1 Fail-Fast Gates (G1-G6)
gates:
  G1_mass_and_spoil:
    status: "PASS"
    min_margin: 0.18              # fractional headroom above fail threshold
    ramp_fill_volume_m3: 640000
    spoil_deficit_m3: 0
  G2_geometry_and_clearance:
    status: "PASS"
    min_clearance_m: 0.65
    worst_course: 192
    sightline_status: "PASS"
  G3_geotechnical_stability:
    status: "MARGINAL"
    min_fos: 1.24                 # retaining wall active earth pressure FoS
    worst_elevation_m: 47.5
  G4_structural_and_hydraulic:
    status: "PASS"
    min_fos: 1.85
    governing_element: "granite_beam_70t_rope_capstan"
  G5_traction_and_safety:
    status: "PASS"
    max_deck_density_workers_per_m2: 0.34
    runaway_arrest_fos: 2.10
  G6_throughput_and_granite:
    status: "PASS"
    deterministic_years: 21.4
    p50_years: 22.8
    p90_years: 25.1
    granite_campaign_weeks: 38.0

# 2D Micro-DES Spot-Checker (when M_MicroDES_Audit enabled)
micro_des_audit:
  courses_checked: [1, 50, 68, 130, 195]
  deadlocks_detected: 0
  max_queue_utilization: 0.84
  worst_course: 195
  congestion_penalty_applied: 1.12

# Bottleneck Attribution & Local Shadow Prices (agent engineering gradient)
bottleneck_attribution_pct_weeks:
  giza_quarry_face: 54.0
  upper_lift_headway: 21.0
  granite_monolith_handover: 11.0
  ramp_dismantling_and_dressing: 9.0
  harbor_barge_window: 5.0

shadow_prices_years_per_plus10pct:
  quarry_working_face_m: -1.45
  lower_ramp_lanes: -0.08         # confirms lift slack while quarry-bound!
  upper_cradle_cycle_time: +0.62
  sledge_friction_mu_k: +0.41

# Robustness across T3 primitive uncertainty box [low, central, high]
primitive_survival_fraction: 0.86

# 2x3 Concordance Matrix (separate from physics verdict!)
concordance:
  category: "NOVEL_COMPATIBLE"    # "ATTESTED" | "NOVEL_COMPATIBLE" | "TENSIONED"
  attested_matches:
    - "Lower south quarry ramp matches Giza plateau haul alignment"
    - "Workforce (28k peak) & copper wear consistent with Heit el-Ghurab & harbor cores"
  novel_unattested:
    - "dual_ballast_water_counterweight (unpreserved timber mechanism)"
  t1_t2_tensions: []              # populated with exact T1/T2 citations if any exist
  predicted_testable_traces:
    - "Check NE/SW upper backing courses for uniform timber-track wear slots above z=50 m"
```

---

## 3. Pharaoh Agent Experimental Protocol

### Information Barrier (Anti-Anchoring Isolation)

| Run Type | Docs Shown to Agent | Docs Withheld | Purpose |
|---|---|---|---|
| **Mode A Blind Discovery** | `sites/giza-khufu.md` (T1/T2 numbers), `physical-model.md`, `scenarios.md` (Disputed-Facts Table), `plan-schema-and-agent-protocol.md`, simulator CLI | `docs/theories.md`, `docs/prior-art.md` | See what architectures & `NovelAssumption` ideas emerge purely from physics and geometry without mimicking published theories |
| **Mode B Steelman & Adversarial** | All specification docs including `docs/theories.md` & `docs/prior-art.md`, locked `WorldviewPreset`, simulator CLI | None | Optimize named theories to their strongest physical form and red-team rival proposals |
| **Wildcard W6 (Pure Invention)** | All docs + explicit instruction: *do not replicate any existing family in `docs/theories.md`; invent a genuinely novel buildable mechanism or assumption bundle* | None | Force out-of-the-box exploration and test whether creative weird assumptions beat conventional baselines |

### Iteration Loop & Budget
1. **Stage 1 (`M_Stacking_Only` first):** Each agent gets up to **15 simulator calls** in
   `infinite_base` mode (taking `< 1 s` per call) to clear Engine 1 Gates G1–G6 and the 2D
   Micro-DES spot-checker.
2. **Stage 2 (`M_Coupled_Supply` + `M_Stochastic_Shocks`):** Once Engine 1 passes, the agent gets
   up to **20 coupled simulator calls** to close quarries, seasonal Nile, mortar fuel, copper,
   fauna/food/water, and P90 shocks.
3. **Stage 3 (Optional Tightening Ratchet — Mode A only):** Starting from a passing plan, the
   harness tightens one disputed assumption at a time (e.g., removing elephants, shortening duration,
   raising friction, removing novel tech) for up to **10 adaptation calls per step** to trace the
   plan's **Minimal Necessary Assumptions Frontier**.

### Archival Rule & Mandatory Loophole Disclosure
Every completed agent run (whether it passes or hits an instructive physics wall) is archived under
`plans/agent-runs/<date>-<mode>-<model>-<slug>/` containing:
- `plan.yaml` (final submitted plan),
- `report.yaml` (deterministic `FeasibilityReport`), and
- `trace.md` containing:
  1. A brief log of which gate failures drove each design pivot and what `NovelAssumption` ideas
     succeeded or failed.
  2. **Mandatory `## Simulator Audit & Loophole Disclosure` section (too lenient):** Because
     optimizing Pharaoh Agents read the physics engine closely to find margins, every agent MUST
     explicitly flag any simulator loopholes, step-function thresholds, uncharged
     geometry/consumables, or under-modeled physical bottlenecks it encountered or could have
     exploited — citing exact file paths and line numbers so maintainers can harden the engine
     before the next benchmark round.
  3. **Mandatory `## Modeling Dissent & Feedback Box` section (too harsh / missing physics):** Every
     agent is also invited to challenge parts of the physical model it disagrees with — e.g.,
     over-conservative flat charges, rigid hardcodes, missing real-world construction degrees of
     freedom, or boundary conditions that penalize legitimate engineering. Agents never override the
     deterministic evaluator on their own; structured dissent is reviewed alongside whistleblower
     reports by maintainers and the 3-lens peer-review panel so patches correct bias in *both*
     directions.
