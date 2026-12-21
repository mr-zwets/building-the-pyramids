# Plan Schema and Pharaoh Agent Protocol

Concrete declarative data contracts for the simulation engine and the experimental protocol for
running AI engineering agents ("Pharaoh Agents") in **Mode A (Open Creative Sandbox)** and **Mode B
(Fixed Worldviews & Wildcard Arena)**.

This document plays the role of a shared interface specification before Phase 0 code is written, so
every simulation module, baseline plan, and agent harness builds against one consistent schema. All
physical quantities use strict SI units (`m`, `kg`, `s`, `N`, `Pa`, `J`, `W`, `rad`).

---

## 1. Declarative `ConstructionPlan` Schema

An agent never writes ad-hoc physics code during evaluation. It submits a declarative YAML/JSON
`ConstructionPlan` specifying its chosen disputed assumptions (in Mode A / Wildcard W6), any
`NovelAssumption` blocks, its elevation-band lifting topology using the unified `TransportEdge`
contract, its dedicated heavy-lift megalith sub-plan, and its scheduling/supply allocations.

```yaml
plan_id: "hybrid-lower-ramp-upper-novel-001"
site_id: "giza-khufu"
mode: "mode_a_sandbox"            # or "mode_b_worldview"
worldview_id: null                # e.g. "W1a", "W2", "W3b", "W6" when in Mode B

# Editable in Mode A and Wildcard W6; ignored/locked to preset in Mode B (W1-W5)
disputed_assumptions:
  epoch_bce: 2560                 # e.g. 2560 (4th Dyn) or 8500 (Green Sahara)
  climate_regime: "late_ahp_arid" # "late_ahp_arid" | "green_sahara_wet"
  max_duration_years: 27
  peak_workforce: 28000
  working_days_per_year: 300
  effective_shift_hours: 8.5
  shifts_per_day: 1               # 1 or 2 (staggered dawn + late-afternoon shifts avoiding midday heat)
  labor_regime: "rotating_corvee_plus_pros" # permanent_professionals | rotating_corvee_plus_pros | coerced_slaves
  nile_access: "khufu_branch_seasonal"
  stone_form: "solid_quarried"    # "solid_quarried" | "partial_cast_core" | ...
  draft_animals:
    donkeys: 1200
    oxen: 0
    elephants: 0
  allowed_tech_tiers: ["old_kingdom_attested", "unpreserved_bronze_age_wood_rope"]

# Optional: explicitly welcome in Mode A & Wildcard W6 (zero magic fudge factors)
novel_assumptions:
  - id: "dual_ballast_water_counterweight"
    category: "lifting"           # lifting | cutting | material | power | fauna | climate | other
    summary: "Staged external counterweighted timber cradle using quarried rubble ballast recycled into lower fill"
    physical_mechanism: "Gravity-assisted inclined timber track with 1:1 rolling-sheave redirect and ratchet arrest"
    quantitative_params:
      max_payload_kg: 3500.0
      effective_friction_mu_k: 0.14
      breakaway_friction_mu_s: 0.20
      cycle_time_s: 420.0
      lane_width_m: 3.2
      turn_pad_min_m: 4.5
      mechanical_efficiency: 0.82
      safety_factor_min: 2.0
    resource_and_energy_cost:
      timber_m3_per_1000_blocks: 4.5
      rope_kg_per_1000_blocks: 18.0
      reset_work_mode: "rubble_gravity_down_then_incorporated" # explicit energy conservation check
      water_l_per_block: 12.0
    predicted_traces:
      - "Minor dressed-timber wear notches along stepped backing courses above z=50 m"
      - "No multi-million m3 upper external ramp spoil deposit"
    reconciliation_notes:
      - "Unattested in surviving 4th-Dynasty reliefs; timber components would be dismantled/reused"

# Engine 1: Bulk Masonry Elevation-Band Lifting Topology
lifting_phases:
  - name: "lower_bulk_straight_ramp"
    course_range: [1, 68]         # z = 0 to ~49 m (~70% of masonry volume)
    edge_type: "straight_ramp"    # straight_ramp | spiral_ramp | zigzag_ramp | hatnub_ramp
                                  # | internal_ramp | counterweight | water_lock
                                  # | lever_tier | rolling_cradle | novel_edge
    geometry:
      face: "south"
      grade_tan_theta: 0.085      # 8.5% slope
      lanes_up: 3
      lanes_down: 2
      lane_width_m: 4.0
      retaining_wall_type: "tafla_mudbrick_cellular"
    traction:
      lubricant: "wetted_tafla_sleepers"
      haul_unit: "human_gang"     # human_gang | oxen_team | elephant_team | novel_device
      runaway_arrest: "bollard_chock_stations_15m"
    decommissioning:
      recycle_into_upper_core_fraction: 0.25
      spoil_sink: "giza_main_quarry_depression"

  - name: "upper_bulk_novel_cradle"
    course_range: [69, 210]
    edge_type: "novel_edge"
    novel_assumption_ref: "dual_ballast_water_counterweight"
    geometry:
      active_faces: ["south", "west"]
      parallel_tracks_per_face: 2
    decommissioning:
      recycle_into_upper_core_fraction: 0.0
      spoil_sink: "timber_reclaimed"

# Engine 1: Dedicated Megalithic Precision Sub-Plan (The 80-Tonne Granite Gauntlet)
megalith_plan:
  target_elements: ["kings_chamber_walls", "relieving_beams_43", "campbell_chevrons", "sarcophagus"]
  delivery_to_handover_z_m: 49.0
  handover_edge: "lower_bulk_straight_ramp"
  final_lift_mechanism: "grand_gallery_counterweight_plus_cribbing"
  max_beam_mass_kg: 70000.0
  beam_length_m: 8.0
  min_turning_radius_m: null      # null = straight pull (no turns)
  bridging_over_grand_gallery: "heavy_cedar_crib_deck"

# Alignment & Finishing
surveying_and_finishing:
  sightline_protocol: "three_corners_exposed_plus_plumb_reset_every_10_courses"
  casing_sequence: "casing_first_rough_boss_top_down_dress"

# Engine 2: Upstream Supply & Resource Allocation (used when supply_mode == "coupled")
supply_and_staffing:
  workforce_split:
    quarry_extraction: 0.30
    dressing_and_masonry: 0.18
    hauling_and_lifting: 0.24
    ramp_build_and_teardown: 0.12
    support_baking_water_smithing: 0.16
  seasonal_nile_strategy: "surge_tura_aswan_barges_in_akhet_buffer_at_harbor"
  staging_buffer_days: 45
```

---

## 2. Deterministic `FeasibilityReport` Schema

Every simulator invocation (`evaluate_plan(plan, config)`) returns a gradient-rich diagnostic
object so agents can reason mechanically instead of guessing blindly:

```yaml
plan_id: "hybrid-lower-ramp-upper-novel-001"
input_hash: "sha256:..."
supply_mode: "coupled"            # "infinite_base" | "coupled"
overall_physics_verdict: "PASS"   # "PASS" | "HARD_FAIL"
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
