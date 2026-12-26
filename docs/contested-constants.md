# Contested Engine Constants & Verdict Robustness (Simulator v3.2, `e02a15b`)

This document lists the numeric constants hardcoded inside `src/pyramids/engine1/gates.py` and
`src/pyramids/engine2/supply.py` that decide Khufu verdicts, states why each is contested, and records
how robust the current PASS / HARD_FAIL verdicts are to them. It applies the AGENTS.md rule
*"No hidden magic numbers. Every rate, friction coefficient, or strength limit must carry a source or
explicit `[low, central, high]` range"* to the engine code itself, which `evidence/primitives.yaml`
(35 sourced primitives) does not cover.

The audit was first run on a clean, frozen checkout of commit `e02a15b` (Simulator v3.2); Sections
3.1–3.4 report those numbers. It was re-run on `cadedb2` (v3.3) with identical joint pass fractions
for all 29 pre-existing Khufu plans (Section 3.5); the files in `reports/` hold the v3.3 run. No
engine file was modified. **Line references below are to those commits:** `gates.py` has since been
split into one module per gate (`engine1/g1_mass.py` … `g6_throughput.py`, shared helpers in
`gate_common.py`), and most of these constants now live in `evidence/engine-constants.yaml` (4 of 36 sourced as of
2026-12-22). The verdicts and pass fractions below predate `v4.1` and `v4.2`; current ones are in [constant-sensitivity-audit-joint.md](../reports/constant-sensitivity-audit-joint.md). A companion rule-ablation audit (Section 3.6) asks the question this
audit cannot: whether each categorical *rule* should exist at all.

## 1. Reproduction

```bash
uv run python scripts/constant_sensitivity_audit.py                       # one-at-a-time, x0.75 / x1.25
uv run python scripts/constant_sensitivity_audit.py --factors 0.9 1.1 \
    --out reports/constant-sensitivity-audit-10pct                         # one-at-a-time, x0.9 / x1.1
uv run python scripts/constant_sensitivity_audit.py --joint 400            # joint Monte Carlo over CONTESTED
```

Each run takes `< 10 s` on 24 cores. Outputs:
[constant-sensitivity-audit.md](../reports/constant-sensitivity-audit.md),
[constant-sensitivity-audit-10pct.md](../reports/constant-sensitivity-audit-10pct.md),
[constant-sensitivity-audit-joint.md](../reports/constant-sensitivity-audit-joint.md) (+ `.json`).

## 2. Method

- **Scope:** every `int`/`float` literal in `gates.py` and `supply.py` (`694` literals), except exact
  `0` and `±1`, `round()` digit arguments, and subscript indices. Primitives in
  `evidence/primitives.yaml`, plan YAML values, site dossiers, `simulator.py`, `micro_des/`,
  `subterranean.py` and `closed_form.py` are out of scope.
- **Plans:** all `29` `giza-khufu` plans in `plans/baselines/`, `plans/wildcards/` and
  `plans/agent-runs/`. Evaluation is `supply_mode="coupled"`, no Micro-DES, no stochastic shocks,
  `G8` off, so every difference is caused by the perturbed literal alone.
- **One-at-a-time:** each literal is scaled by each factor (integers move by at least `1`). The
  mutated module is compiled in memory and hot-swapped into every module that imported from it.
  A *flip* is a change between `PASS`/`MARGINAL` and `HARD_FAIL`.
- **Joint Monte Carlo:** the `31` `CONTESTED` groups in the script (Section 4) are each scaled
  independently by `U[0.75, 1.25]` per draw, `400` seeded draws (seed `20261221`). One physical
  parameter written on several lines (for example the shift heat factor in both `gates.py` and
  `supply.py`) moves as one group.
- **Identities:** literals that are mathematics or unit conversions (`d / 2` for radius, `** 2`,
  wedge `1/3`, `4` sides of a square, `3600 s/h`, `1e6 Pa/MPa`) are tagged `identity` in the report.
  Their flips only show how close a plan sits to a margin.
- **Why `±25%`:** the project's own sourced primitives carry wider bands than this (for example
  dolerite pounding `5–25 cm³/h`), so `±25%` on an unsourced engineering judgement is a conservative
  stand-in for "no source given". It is not a claim that each true value lies in that band.

## 3. Results

### 3.1 Counts

| Quantity | `±10%` | `±25%` |
|---|---:|---:|
| Literals audited | 694 | 694 |
| Literals with no effect on any Khufu plan's verdict, duration or headcount | 485 | 459 |
| Literals that flip ≥ 1 verdict | 29 | 69 |
| ... excluding math/unit identities | **21** | **56** |
| ... of the flippers, with a citation or `primitives.` reference within 3 lines | 0 | 4 |

The `459` inert literals sit in branches that none of the 29 Khufu plans exercise, or they only
move margins that are not binding. They are untested by this audit, not validated by it. Other sites
or new plans may activate them.

### 3.2 Verdict robustness under joint uncertainty (`±25%`, 400 draws)

| Plan | Baseline | Pass fraction | Years P10 / P50 / P90 |
|---|---|---:|---|
| `11-w3-ancient-high-tech-hybrid` | PASS | 66% | 9.9 / 12.1 / 15.6 |
| `agent-runs/…mode-b-strict-w1a-hatnub` (`agent3-strict-w1a-v7`) | PASS | 61% | 19.0 / 22.1 / 25.3 |
| `wildcard-subterranean-g8-khufu-v1` | PASS | 56% | 15.7 / 18.5 / 22.6 |
| `wildcard-zero-sheave-open-corners-v1` | PASS | 52% | 20.1 / 23.4 / 26.5 |
| `wildcard-geopolymer-rescue-v1` | PASS | 29% | 16.2 / 18.9 / 23.2 |
| `wildcard-20yr-1bench-speedrun-v1` | PASS | 28% | 11.3 / 13.1 / 15.9 |
| `04b-houdin-steelman-2shift` | PASS | 27% | 16.0 / 20.2 / 26.6 |
| `agent-runs/…mode-a-blind-funicular-hybrid` | PASS | 26% | 15.7 / 19.4 / 24.5 |
| `wildcard-water-lock-rescue-v1` | PASS | 26% | 17.5 / 20.3 / 23.4 |
| `06b-rosell-roig-steelman` | PASS | 14% | 16.9 / 21.1 / 27.7 |
| `02-hybrid-external-ramp` | PASS | 14% | 24.2 / 28.2 / 33.0 |
| `03b-hatnub-plus-counterweight` | HARD_FAIL | 3% | 25.6 / 31.0 / 39.0 |
| `agent-runs/…w6-wildcard-hydro-roll-tower` | HARD_FAIL | 2% | 22.7 / 28.6 / 37.0 |
| 16 other baseline-`HARD_FAIL` plans (incl. all `v3.2` casualty wildcards) | HARD_FAIL | 0% | — |

### 3.3 Interpretation

1. **PASS verdicts are knife-edge; HARD_FAIL verdicts are robust.** Counting only non-identity
   literals, 10 of the 11 passing plans flip under `±25%` of at least 4 single literals (up to 28 for
   `02-hybrid-external-ramp`), and 8 of 11 flip under `±10%` of at least one. Every passing plan
   fails in 34–86% of joint draws. Among the 18 baseline-fail plans, one-at-a-time perturbation
   rescues none at `±10%` and only `03b-hatnub-plus-counterweight` (2 literals) at `±25%`, and no
   baseline-fail plan passes in more than 3% of joint draws. This is
   the expected signature of plans that were iteratively optimized against the simulator until they
   just passed: they sit on the margins defined by these constants.
2. **The simulator does not rank the three classic Khufu families.** Strict W1a (61%), Houdin 2-shift
   (27%) and Rosell Roig IER (14%) overlap heavily, and which constant drives failure differs per
   family (Section 3.4). Statements of the form "family X survives, family Y is tensioned" depend
   on constant choices that have no source.
3. **The casualty log is robust to constant magnitudes, not to rule choice.** The `v3.2` casualties
   (Stealth, Herodotus-Isler, Desert Minimalist, Wind-Treadwheel) fail in 400/400 draws, usually on
   4–5 gates at once. Those gates are not independent evidence, however: Section 3.6 shows that for
   5 of the 6 Khufu plans that passed in v3.1 and fail in v3.2, every categorical blocker is one of
   the 9 uncited rules added in v3.2, and the remaining failures are budgets.
4. **Several `v3.2` cold-read additions are now the binding constraints.** The summit-cap height
   fraction and summit step width (`gates.py:636, 649`) are the top failure drivers for Strict W1a,
   the subterranean and zero-sheave wildcards. The IER check height (`gates.py:582`) is the top
   driver for the funicular hybrid and the high-tech hybrid. These rules were added in one review
   pass with no source.

### 3.4 Top failure drivers per passing plan

Mean multiplier in failing draws minus mean multiplier in passing draws (sign: `+` means raising the
constant causes failure). Full table in
[constant-sensitivity-audit-joint.md](../reports/constant-sensitivity-audit-joint.md).

| Plan | Top 3 drivers |
|---|---|
| Strict W1a | `summit_cap_height_frac` `+0.120`, `hatnub_max_grade` `−0.079`, `rope_diameter_cap_m` `−0.036` |
| Houdin 2-shift | `two_shift_daily_mult` `−0.083`, `haulers_per_m_lane` `−0.081`, `shift_heat_factor_2shift` `−0.078` |
| Rosell Roig IER | `haulers_per_m_lane` `−0.116`, `ier_check_height_frac` `+0.115`, `rope_derate_wear` `−0.050` |
| Blind funicular | `ier_check_height_frac` `+0.153`, `rope_diameter_cap_m` `−0.130`, `extra_bench_face_gain` `+0.043` |
| 1-bench speedrun | `rope_diameter_cap_m` `−0.183`, `ier_check_height_frac` `+0.136`, `earthwork_m3_day_masonry` `−0.037` |
| Hybrid external ramp | `shift_heat_factor_1shift` `−0.137`, `haulers_per_m_lane` `−0.094`, `headway_spiral_s` `+0.064` |

### 3.5 Re-run on v3.3 (`cadedb2`)

| Quantity | v3.2 | v3.3 |
|---|---:|---:|
| Literals audited | 694 | 728 |
| Non-identity literals flipping ≥ 1 verdict (`±10%` / `±25%`) | 21 / 56 | 25 / 59 |
| Joint pass fractions of the 29 pre-existing plans | — | identical to v3.2 |
| `wildcard-stealth-v33-honest-v1` (new, baseline PASS) | — | **8%** |

The new low-trace Stealth plan is the most fragile PASS in the repository: it fails on `G4` in 288
and on `G5` in 204 of 400 draws.

### 3.6 Rule-ablation audit (v3.3)

`uv run python scripts/rule_ablation_audit.py` →
[reports/rule-ablation-audit.md](../reports/rule-ablation-audit.md). Each of the `95`
`*_violations.append(...)` sites in `gates.py` / `supply.py` is one rule (83 categorical, 12 budget;
1 has a citation within 3 lines). For each failing Khufu plan the audit finds a 1-minimal set of
rules whose removal lets it pass, separately for categorical rules with all budgets lifted. Each rule
is dated by the first commit containing its condition line.

| Categorical blockers by version introduced | ATTESTED | NOVEL_COMPATIBLE | TENSIONED |
|---|---:|---:|---:|
| v1 | 6 | 4 | 4 |
| v2 – v2.6 | 7 | 3 | 2 |
| **v3.2 (9 rules, cold-read pass)** | **1** | **16** | **3** |

- The rule-site count rose at every engine commit, `32 → 95`, and was never reduced.
- 6 Khufu plans passed in v3.1 and fail in v3.2. For 5 (Stealth, Herodotus-Isler, Desert Minimalist,
  hydro-roll tower, green-Sahara elephants) every categorical blocker is a v3.2 rule; Wind-Treadwheel
  is also blocked by a v2.1 capstan rule activated by the v3.2 `4.5 m` capstan spacing.
- 2 failing plans (`03b-hatnub-plus-counterweight`, `05b-scheuring-steelman-4track`) fail on budgets
  only: they are too slow or too timber/fuel-hungry for the assumed limits, not physically blocked.
  `HARD_FAIL` currently does not distinguish the two.
- The failing published-theory baselines (Hatnub steep ramp, Houdin internal spiral, Scheuring,
  Rosell Roig un-steelmanned) are blocked by v1–v2.1 rules (crew packing, wall `FoS`, rope `FoS`),
  so the mainstream families are not shielded by rule choice either; they pass only in steelmanned
  form.

The v3.2 rules (step-tread width, Grand Gallery handover, roller crushing, loose rollers above 10%
grade, crest redirection on steep faces, deck packing) may each be physically right. None cites a
source, they were added in one AI review pass triggered by unconventional plans that passed, and
they now carry most of the categorical case against those plans. They are the first rules a human
rigging or geotechnical engineer should review.

## 4. Contested Constants

Columns: flips are verdict flips summed over the 29 plans at `±10%` / `±25%` one-at-a-time; `ΔYears`
and `ΔHC` are the largest change in coupled duration and peak headcount over all plans at `±25%`.
Locations are at `e02a15b`. The audit script matches by source line, not line number.

### 4.1 Rigging and rope strength (`G4`)

| Group | Value | Location | Flips ±10/±25 | Why contested | Needed |
|---|---:|---|---:|---|---|
| `rope_diameter_cap_m` | `0.11 m` | `gates.py:1266` | 2 / 7 | "Practical handling & bend-radius limit" with no source. Decides which plans may use heavy hawsers. | Archaeological rope finds (Wadi Gawasis, Giza boat pits) and hand-hauling practice `[verify in E2/E3]` |
| `rope_derate_splice` / `_bend` / `_wear` | `0.80` / `0.78` / `0.84` | `gates.py:130–132` | 0 / 2 each | Multiplied together they remove ~48% of rope strength. Plausible order of magnitude for plant-fibre rope, but each is a separate unsourced judgement. | Move to `primitives.yaml` with `[low, central, high]` from fibre-rope testing literature `[verify in E3]` |
| `sheave_min_width_m` | `0.18 m` | `gates.py:1317` | 0 / 2 | Floor on sheave width per rope. | Source or derive from rope diameter only |
| `gallery_sheave_width_frac` | `0.85` | `gates.py:1326` | 0 / 2 | Usable fraction of Grand Gallery width for sheaves. | Geometric derivation |

### 4.2 Geometry and clearance rules (`G2`)

| Group | Value | Location | Flips ±10/±25 | Why contested | Needed |
|---|---:|---|---:|---|---|
| `summit_cap_height_frac` | `0.80` | `gates.py:636` | 0 / 6 | Above 80% of height, step-lever phases skip the full tread-width check. A step function added in `v3.2`; top driver for 3 passing plans. | Replace the step with a continuous tread-vs-block-size check, or justify 0.80 |
| `summit_min_step_w_m` | `0.35 m` | `gates.py:649` | 0 / 6 | Minimum summit step width for lever staging. | Source (lever crew footing) |
| `ier_check_height_frac` | `0.88` | `gates.py:582` | 3 / 4 | IER width is checked at the course at 88% of height rather than across the whole phase. Already flagged by Agent #1's whistleblower notes and still open. | Check every course in the phase; remove the constant |
| `ier_min_vert_pitch_m` | `2.5 m` | `gates.py:614` | 0 / 3 | Vertical headroom between IER wraps. | Derive from load height + crew clearance |
| `hatnub_max_grade` | `0.25` | `gates.py:1494, 1830` | 2 / 8 | Error message calls it "Khufu-attested (14°)". The ramp is attested at the Hatnub travertine quarry and dated to Khufu's reign, not observed at Giza. `docs/external-validation-and-citations.md` records the published slope as `≥ 20%`; the engine cap of `25%` is not that number, and no Hatnub entry exists yet in `evidence/`. | Primary publication of the Hatnub ramp `[verify in E2]` |

### 4.3 Crew packing and traction (`G5`)

| Group | Value | Location | Flips ±10/±25 | Why contested | Needed |
|---|---:|---|---:|---|---|
| `haulers_per_m_lane` | `28 /m` | `gates.py:1651` | 2 / 6 | Bulk-block team cap per metre of lane width, independent of rope length. | Derive from rope length × packing density (`workers/m²`), as `docs/physical-model.md` describes |
| `meg_file_spacing_m` × `meg_haulers_per_file` | `0.85 m` × `38` | `gates.py:1849, 1853` | 0 / 3 each | Megalith teams pack `38 / 0.85 ≈ 44.7` haulers per metre of width, versus `28` for bulk blocks. The same act of hauling uses two packing densities. | One shared packing primitive |

### 4.4 Throughput, shifts and durations (`G6`)

> `v4.2` replaced the two site-wide earthwork rates below with output per worker (`1.6` loose, `0.8 m³` masonry
> a day), a crew share (`0.10` of the workforce cap) and room per worker (`10 m²`). All four are unsourced.

| Group | Value | Location | Flips ±10/±25 | ΔYears | ΔHC | Why contested |
|---|---:|---|---:|---:|---:|---|
| `shift_heat_factor_1shift` | `0.85` | `gates.py:1894`, `supply.py:364` | 1 / 3 | 22.2 | 14% | Fraction of a shift that is productive. Changes duration linearly for every plan. |
| `shift_heat_factor_2shift` / `two_shift_daily_mult` | `0.82` / `1.35` | `gates.py:1894, 1896` | 0 / 1 | 15.3 | 6% | `1.35` replaced `1.55` in `v3.2` with no source. It decides whether 2-shift plans (Houdin steelman, speedrun) pass. |
| `headway_*_s` (straight 180, spiral 210, IER 280, zigzag 360, internal 420) | s | `gates.py:2028–2036` | 0–1 / 0–2 | up to 7.7 | up to 19% | Fixed per edge type, not derived from speed, path length and corner dwell (unlike `FLANK_TRACK` after `v3.2`). Their ratios partly set the ranking between ramp architectures. For `06b-rosell-roig-steelman` (v3.3), bulk stacking is `19.77 yr` at every IER grade from `4°` to `10°` and scales linearly with this headway (`200 s → 15.5 yr`, `360 s → 26.7 yr` total), so ramp steepness does not slow hauling in the throughput model; only the `G5` traction check sees grade. |
| `pace_ref_mu` | `0.18` | `gates.py:2072` | 1 / 1 | 3.0 | 5% | Reference friction used to scale headway; should be the plan's own primitive. |
| `earthwork_m3_day_loose` / `_masonry` | `1200` / `600 m³/d` | `gates.py:2166–2167` | 1 / 1 | **27.3** / 1.0 | 0% | Site-wide temp-works rate that does not scale with crew size. The single largest duration effect found. |
| `lever_stack_workforce_frac` | `0.55` | `gates.py:2051` | 0 / 1 | 7.5 | 24% | Share of workforce available to lever tiers. |
| `temp_finish_serial_frac` | `0.65` | `gates.py:2196`, `supply.py:260` | 2 / 2 | 0.0 | 0% | Fraction of temp-works and finishing on the critical path. |

### 4.5 Quarry and supply (`G7`)

| Group | Value | Location | Flips ±10/±25 | ΔYears | ΔHC | Why contested |
|---|---:|---|---:|---:|---:|---|
| `quarrymen_per_m_face` | `1.05 /m` | `supply.py:148` | 0 / 4 | 6.4 | 14% | Sets quarry output and therefore the quarry-bound vs. lift-bound switch reported as Finding 2 in `key-insights-and-caveats.md`. |
| `extra_bench_face_gain` | `0.55` | `supply.py:147` | 0 / 0 | 1.6 | 6% | Face-length gain per extra bench. Also drives the "1-bench vs 2-bench phase flip" in Finding 2. |
| `camp_support_ratio` | `0.28` | `supply.py:433` | 0 / 0 | 0.0 | 5% | See Section 5. |
| `quarry_haul_overhead` | `1.7` | `supply.py:365` | 0 / 0 | 0.0 | 3% | Return-walk/rigging overhead on the work-energy hauler bill. |

The labour-regime profiles (`supply.py:46–75`: `power_multiplier`, `availability_multiplier`,
`breakage_rework_rate`, `guard_overseer_fraction`) are scenario definitions rather than engine
physics, but their values are also unsourced. The default (fall-through) profile's
`availability_multiplier = 0.98` (`supply.py:68`) flips
2 plans at `×0.75` and moves duration by up to `22.2 yr`. The `coerced_slaves` result in Finding 2
(`0.68×` output) follows directly from these numbers, as that finding already states.

## 5. Headcount Calibration Is Circular

`key-insights-and-caveats.md` at `v3.2` reported that the Strict W1a build needs `~15.6k` people, "aligning
directly with Lehner's `15,000–25,000` Heit el-Ghurab estimate". The same plan's headcount across
simulator versions:

| Simulator | Strict W1a headcount | Inside 15k–25k? |
|---|---:|---|
| `v2` Round 3 (`findings.md`) | 8,889 | no |
| `v3.1` (`ea80913`) | 13,451 | no |
| `v3.2` with `support_ratio = 0.16` (only change) | 14,404 | no |
| `v3.2` (`e02a15b`, `support_ratio = 0.28`) | 15,639 | yes |

The `v3.2` commit raised `support_ratio` from `0.16` to `0.28` as one of the AI cold-read audit
fixes, and added energy-billed quarry haulers and donkey drovers. That change
alone moves the result across the 15k lower bound. A target that informed the parameter change
cannot then serve as validation of it. **Heit el-Ghurab should be treated as held-out validation
data, and any parameter changed after comparing with it should be flagged as calibrated to it.**

## 6. Site Data Hardcoded in Engine Code

AGENTS.md: *"Site data stays out of the core engine."* These Khufu facts are literals in `gates.py`
or `supply.py` and belong in `evidence/sites/giza-khufu/site.yaml`:

| Literal | Location | Meaning |
|---|---|---|
| `41.5`, `45.0` m | `gates.py:720` | Grand Gallery handover / King's Chamber elevations |
| `26.2°` | `gates.py:1679, 1712` | Grand Gallery inclination (also reused for non-gallery counterweight tracks) |
| `84_876.0 m³` | `gates.py:2187` | Khufu casing volume used to scale every site's finishing time |
| `60_000.0 kg` | `gates.py:2161` | Reference megalith mass (King's Chamber beams) |
| `60.0 m` | `gates.py:1200` | Giza watershed elevation cap for gravity-fed water locks |
| `350.0 kt` | `supply.py:473` | Wet-climate fuel ceiling. The arid ceiling is read from the site dossier and the wet one is hardcoded. |

## 7. Recommended Changes (not yet applied)

The engine files currently carry uncommitted `v3.3` edits from another agent, so this audit changes
no engine code. In order of priority:

1. **[Done, v4.0 commit A: 26 groups (27 fields) now live in `evidence/engine-constants.yaml`,
   loaded as `PrimitiveSet.engine`; every `central` equals the former literal and all 198
   plan × corner × supply-mode evaluations, every gate margin and message, and the phase 4/5/6 and
   experiment reports reproduce exactly. They sit in a separate file from `primitives.yaml` so that
   cited primitives and uncited engine judgement stay distinguishable. Ranges are still the
   placeholder `±25%` band. The five ramp headways stay hardcoded until Item #4 replaces them.]**
   Originally: **Move every `CONTESTED` group into `evidence/primitives.yaml`** with `low / central / high`,
   `source_id`, `tier`, and `adverse_direction`. Keep the current value as `central` and mark it
   `[verify in E3]` until a source is found. The existing 3×3 T3 survival and shadow-price machinery
   then covers these constants automatically.
2. **Report PASS as a pass fraction** under joint primitive + constant uncertainty, not as a single
   deterministic verdict, wherever plans are compared or ranked.
3. **Derive instead of assert:** headways from kinematics (as `v3.2` already did for `FLANK_TRACK`);
   temp-works rate from crew size × per-worker productivity; hauler packing from one shared
   `workers/m²` primitive; IER clearance checked at every course.
4. **Move site literals (Section 6) into the site dossier.**
5. **Freeze before testing.** Re-run this audit (`< 10 s`) after every engine change and record the
   commit in the report header (the script does this automatically). Any finding produced before a
   later engine change is provisional until re-run.
6. **Treat Heit el-Ghurab headcount, Merer barge cadence and Rosell Roig's published IER timeline as
   held-out validation targets.** Do not tune engine constants while looking at them.

## 7m. Changes in `v4.30`

- Still 48 constants, and no new number. `extra_bench_face_gain` now says what it means: the length of the extra face, not crowding.
- **The strip counts as usable stone.** With none / 3 by 10 / 5 by 15 / 7 by 20 m the rubble ramp takes 22.1 / 22.6 / 23.4 / 24.5 years and the steep ramp 20.9 / 20.9 / 20.8 / 21.8.

## 7l. Changes in `v4.29`

- **Now 48 constants, 42 without a source.** New: `quarry_level_width_m` 15 m (10 to 20) and `quarry_level_height_m` 5 m (3 to 7), the strip a level must clear before the one below it starts; `rolling_stage_m` 15 m (10 to 40, the length of the ramp in Parry's trial), `rolling_reset_s` 120 s (60 to 300) and `rolling_fit_person_s` 1,200 (600 to 3,600) for blocks that roll; `rising_beam_setting_days` 1 (0.5 to 2.5).
- **The size of the strip matters for plans with many levels.** With none / 3 by 10 / 5 by 15 / 7 by 20 m the rubble ramp takes 22.1 / 22.6 / 23.5 / 24.8 years and the steep ramp 20.9 / 20.9 / 20.9 / 22.0.

## 7k. Changes in `v4.28`

- Still 42 constants, and no new number. The steps of a lane now lie half on each side of the sledge.

## 7j. Changes in `v4.27`

- Still 42 constants. The 0.2 m that a lane must have to spare (no source) now also sets how wide the wet strip under the sledge is on a stepped ramp. The shortest climb for counting turns is 3 m instead of 12 m.

## 7i. Changes in `v4.26`

- Still 42 constants. Two figures without a source were in the code before and are now named in a condition or here: the grip people lose on wet clay above a slope of 12%, and the shortest climb of 12 m between two pads that is used to count turns on plans that already fail.

## 7h. Changes in `v4.25`

- Still 42 constants. `hatnub_max_grade` (0.29) now applies to every ramp on the ground, not only to those named after Hatnub.

## 7g. Changes in `v4.24`

- Still 42 constants. The leaning ramp uses the ranges for rubble fill in `evidence/primitives.yaml` and the safety factor of 1.2 used for other sliding checks.

## 7f. Changes in `v4.22`

- **Now 42 constants, 37 without a source.** New: `empty_return_gap_m` 10 m (5 to 25), the free road between crews walking back down with an empty sledge. `v4.21` used the 25 m gap meant for a loaded sledge that breaks loose.
- **It matters for plans with one lane down.** At 25 m the Engineer's steep ramp takes about 24 years, at 10 m about 19.

## 7e. Changes in `v4.21`

- **Now 41 constants, 36 without a source.** New: `solid_ramp_batter` 0.10 (0.05 to 0.27), how far each side of a solid stone ramp leans in per metre of height. It was a fixed number before. The high end is about 75 degrees, the lean reported for Old Kingdom masonry layers.

## 7d. Changes in `v4.17`

- **Now 40 constants, 35 without a source.** New: `turn_box_margin_m` 0.45 m (0.3 to 0.75), room for the crew on each side of a turning sledge, and `levelling_delay_share` 1% (0 to 3%), the delay accepted to keep the crew even.
- **The room per sledge on a corner pad** (section 7c) is replaced by the turning formula with this margin. Since `v4.18` two sledges need two full boxes side by side: at 0.45 m one fits on the Engineer's 8 m pads (34.5 years on `v4.25`), at 0.3 m two (27.0).

## 7c. Changes in `v4.16`

- **Now 38 constants, 33 without a source.** New: `empty_turn_share` 0.25 (0.1 to 0.5) and `walk_back_speed_m_s` 1.0 (0.7 to 1.3), both judgements.
- **`quarrymen_per_m_face`** went from 1.05 to 1.5 (1.05 to 2.5) together with the quarry rate ([why](ai-workflow/v4.16-decisions.md)). It is now the strongest driver of the Traditionalist's verdict.
- **Room per sledge on a corner pad** (longest of block and sledge plus 1.5 m, at least 3.5 m) and **0.2 m of spare lane** are hardcoded and have no source. The first doubles the Engineer's time on its channel.

## 7b. Status after v4.0 Commits A–C and Phase 0 (`c66be5e`)

- `evidence/engine-constants.yaml` now holds **35** uncited fields: 27 from Commit A, 4 derived-headway
  parameters from Commit C (`ramp_safety_buffer_m`, `ramp_turn_90_dwell_s`, `ramp_turn_180_dwell_s`,
  `internal_tunnel_dwell_s`) and 4 literals Commit C introduced, moved in Phase 0
  (`hauler_rank_pitch_m`, `hauler_body_mass_kg`, `sledge_length_m`, `max_haul_speed_m_s`). No ramp
  headway is hardcoded any more.
- Joint `±25%` pass rates (400 draws, `reports/constant-sensitivity-audit-joint.md`): W3 high-tech
  `67%`, Strict W1a `61%`, subterranean `58%`, zero-sheave `55%`, Houdin 2-shift `31%`, 1-bench
  speedrun `27%`, Rosell Roig IER `15%`; `02-hybrid-external-ramp` is now `BUDGET_EXCEEDED` at
  baseline. These estimates carry roughly `±3–5` points of sampling noise (seed and draw count);
  `compute_engine_constant_pass_rate` (CLI, Phase 4/5) and the audit use the same clipped sampling.
- Rule-ablation results are unchanged (same 95 rules; 9 v3.2 rules still carry 16 of 23
  categorical blocker pairs on `NOVEL_COMPATIBLE` plans). The audit now also lists an
  enabling-options ledger: the only option added in v3.3, `drive_mode: lever_inching`, is used by
  one plan (`wildcard-khafre-400t-lever-inching-v1`), which passes, and its thresholds
  (`MA ≤ 8`, apron grade `≤ 4%`, `~35 m/day`) are still literals in `gates.py`.

## 8. Limits of This Audit

- One-at-a-time and independent-uniform joint sampling; no correlation structure between constants.
- `±25%` is a uniform stand-in, not an elicited range per constant.
- Only the 29 Khufu plans; other sites exercise other branches.
- Categorical rules (bans, enum checks, required hardware) are only perturbed through their numeric
  thresholds.
- `evidence/primitives.yaml` values are held at their `central`/selected corner; combining this audit
  with the existing T3 primitive sweeps would widen the spreads in Section 3.2, not narrow them.
