# Pre-Registered External Validation Specification (Locked Prior to Simulator `v4.0`)

> **Note (2026-12-23):** this was tied to the `v4.0` freeze. The engine has changed since, so a new frozen version and new predictions are needed before it is used.
> Engine `v4.27` was [frozen](ai-workflow/sealed-test/README.md) on 2026-12-23 (`9759bc9`). The data were opened once that day. U1 and U2 failed, U3 and U4 passed: [results](ai-workflow/sealed-test/results.md).
> A [draft](ai-workflow/blind-test-predictions-draft.md) adds harder tests and says in advance what each result would mean. The limits below are unchanged.

**Pre-registration baseline:** Locked on Simulator `v3.3.1` **prior to any `v4.0` engine changes**
(before constant migration to `evidence/primitives.yaml`, verdict split, or physics-derived ramp
headways).

---

> **Deviation note (Claude, after Commits A–C):** Commit A moved 26 of the 31 audited groups
> (27 constants) into a *separate* file, `evidence/engine-constants.yaml`, not `primitives.yaml`,
> so that cited primitives and uncited engine judgement stay distinguishable. The remaining 5 groups
> (ramp headways) were replaced in Commit C by a derived formula whose 4 parameters, plus 4 literals
> it introduced, were moved to the same file in Phase 0 (`c66be5e`), giving 35 fields. Commit C's
> headway parameters were chosen by an agent that had seen Rosell Roig's published `13.8–20.6 yr`;
> `06b` at `7°` now gives `19.4 yr`, so RR-2/S1-type duration agreement remains *seen*, not blind.
> Commits B and C landed three minutes apart without cross-model review; they were reviewed
> afterwards (`docs/findings.md`).

## 1. Strict `v4.0` Change & Freeze Protocol

Every `v4.0` engine change follows strict one-change-per-commit discipline:

1. **Commit A (Constant Migration — zero behavior change):** Move the 31 contested constants from
   `gates.py` / `supply.py` into `evidence/primitives.yaml` with **each current literal as the
   `central` value**. Must reproduce every `v3.3.1` verdict identically (`0` flips). Any actual value
   change (such as reconciling `28` vs. `45` haulers/m or replacing flat `1,200 m³/d` earthworks
   with crew-scaled earthworks) goes in its own separate commit with a stated physical reason.
   Re-run both `scripts/constant_sensitivity_audit.py` and `scripts/rule_ablation_audit.py`.
2. **Commit B (Verdict Split + Pass Rates):** Split `HARD_FAIL` into `PHYSICALLY_BLOCKED`
   (categorical geometry/mechanics/stability blockers) vs. `BUDGET_EXCEEDED` (physically viable,
   over duration/headcount/fuel/timber/copper cap), and attach joint robustness pass-rates to every
   `PASS`. Re-run both audits.
3. **Commit C (Physics-Derived Ramp Headways):** Replace the 5 hardcoded ramp headways (`180 / 210 /
   280 / 360 / 420 s`) with grade-dependent speed, spacing, and corner-turn dwell. Re-run both
   audits.
4. **Freeze `v4.0`:** Tag/record the frozen commit hash. **Only after `v4.0` is frozen** may anyone
   download or open the unseen external dataset below.
5. **Run external comparison ONCE — zero post-hoc adjustments:** Record all passes and failures
   verbatim. Any engine constant changed after viewing the external output immediately invalidates
   that test as out-of-sample (must be relabeled *calibrated / exploratory*).

---

## 2. Contamination Audit: Already-Used vs. Genuinely Unseen Targets

Pre-registration is only valid for data that nobody has inspected or used to tune the simulator.
Every external reference is therefore explicitly classified below:

| External Dataset / Reference | Status | Why (Exact Contamination Accounting) |
|---|---|---|
| **Rosell Roig raw Figshare bundle** (`10.6084/m9.figshare.c.8341519`) | **`GENUINELY UNSEEN`** *(strictly unopened until `v4.0` freeze!)* | Nobody in this project has downloaded, opened, or inspected any file inside the Figshare collection (course-by-course dispatch logs, elevation-band throughput curves, per-stage durations, geometry/FEA tables). **Primary true out-of-sample test.** |
| **Diary of Merer per-crew rate** (`Tallet 2017`, `~200` blocks/mo per 40-man *phyle*) | **`ALREADY USED (CALIBRATED)`** | `supply.py:170` hardcodes `220 m³/month/phyle` (`40` men/phyle) directly from Merer. Disqualified as an independent validation test; useful only as a consistency check. |
| **Heit el-Ghurab headcount** (`Lehner / AERA`, `15,000–25,000`) | **`ALREADY USED (CALIBRATED)`** | Commit `e02a15b` raised `support_ratio` from `0.16 → 0.28`, moving Strict `W1a` headcount from `14,404 → 15,639` across Lehner's `15,000` bound. Disqualified as an independent test. |
| **Rosell Roig published paper summary** (`arXiv:2511.06112`: `13.8–20.6 yr` on-site, `4–6 min` headway, `~24–25` haulers) | **`ALREADY USED (SEEN)`** | `06b-rosell-roig-steelman.yaml` was constructed from his paper, and `gates.py`'s `280 s` IER headway sits inside his `4–6 min` band. Only valid after Commit C removes the hardcoded `280 s` literal, and still classified as *previously seen*. |
| **Protzen Andean dragging (`120–131 t`), Khafre (`400 t`), Baalbek (`800 t` / `1,650 t`)** | **`ALREADY SEEN (ITERATIVELY TESTED)`** | Evaluated repeatedly across `v2.5–v3.3` while tuning roller crushing, capstan spacing, and lever-inching. Kept solely as regression checks, NOT blind out-of-sample tests. |

---

## 3. Pre-Registered Tests, Agreement Thresholds & Explicit Failure Criteria

### Part A — Primary Genuinely Unseen Out-of-Sample Tests (Rosell Roig Raw Figshare `10.6084/m9.figshare.c.8341519`)
*(Opened ONLY after `v4.0` is frozen; run by translating the Figshare IER geometry/calendar inputs
into a standard `ConstructionPlan` without editing any `v4.0` engine code or constants.)*

| Test ID | Unseen Figshare Observable | Agreement Threshold (`PASS`) | Explicit Failure Criterion (`FAIL`) |
|---|---|---|---|
| **U1 — Elevation-Profile Shape** | Relative block-placement rate (blocks/day) across lower (`C1–50`), middle (`C51–140`), and upper (`C141–210`) elevation bands | Spearman rank correlation `rho >= 0.85` across course bands AND upper-to-lower throughput ratio within `±30%` of Figshare curve | `rho < 0.85` OR throughput ratio differs by `> 30%` (indicates our 1D taper/headway physics disagrees with full 3D DES geometry) |
| **U2 — Un-Tuned Per-Configuration Figshare Durations** | Raw per-configuration on-site stacking durations stored inside the Figshare files (NOT the already-seen `13.8–20.6 yr` paper summary!), run with `v4.0` physics-derived headways (NO hardcoded `280 s`) under Figshare's exact geometry/calendar inputs | Within **`±20%`** of Figshare's per-configuration raw stacking durations | Differs by **`> 20%`** (records systematic speed or corner-dwell bias in `v4.0` derived headways) |
| **U3 — Parameter-Matched Sledge Force** | Haulers per block when substituting Figshare's exact published friction `mu_k`, block mass, and per-worker pull force directly into our `closed_form.py` equation | Within **`±10%`** (`±3` haulers) of Figshare's hauler count once identical input primitives are supplied | Differs by **`> 10%`** (indicates a mechanical equation discrepancy rather than a friction-parameter choice) |
| **U4 — Course-by-Course Volume & Mass Closure** | Cumulative masonry volume curve `V(z)` (`m³`) across elevation bands vs. Figshare's course dataset | Mean absolute percentage error **`<= 5%`** across elevation bands (accounting for bedrock-knoll offset) | `MAPE > 5%` (indicates a discrepancy in `evidence/sites/giza-khufu/courses.csv` geometry) |

*(Fallback rule if Figshare does not contain one of U1–U4 as tabular data: mark that specific test
`NOT_IN_DATASET` verbatim — do NOT substitute an un-registered metric and call it pre-registered.)*

### Part B — Already-Seen Structural Sanity & Regression Checks (Explicitly Labeled Non-Blind)
These checks verify that `v4.0` fixed known `v3.3` flaws without breaking established physical
regimes, while **never** being cited as blind validation:

| Test ID | Contamination Status | Observable | Pass Criterion | Explicit Failure Criterion |
|---|---|---|---|---|
| **S1 — Grade-Sensitive IER** | Seen (`arXiv:2511.06112`) | `v4.0` `infinite_base` IER duration at `4°` vs. `10°` grade | `duration(10°) >= 1.15 × duration(4°)` | `< 1.15×` (physics-derived headway failed to remove `v3.3` grade invariance) |
| **S2 — Merer Fleet Consistency** | Calibrated (`220 m³/mo`) | Implied Tura barge phyles & critical-path impact | `<= 15` phyles AND `tura_barge_years <= bulk_years` on `>= 90%` of passing Khufu plans | `> 15` phyles OR barges govern critical path on `> 10%` of plans |
| **S3 — Heit el-Ghurab Interval** | Calibrated (`v3.2`) | Joint `P10–P90` peak site HC under `v4.0` `primitives.yaml` ranges | Reported honestly as an uncertainty interval (`P10–P90`), never as a point match | Any claim in docs equating a tuned central point to `15,000` |
| **S4 — Cross-Site Megalith Regimes** | Iteratively seen (`v2.5–v3.3`) | Andean `120–131 t` dragging PASS; `400 t` direct drag BLOCKED & lever-inching PASS; `800 t` Roman skids PASS & `1,650 t` DAI BLOCKED | All 5 regime signs preserved under `v4.0` central primitives | Any regime flip without an explicit, documented physical cause |

> **Status 2026-12-22 (`v4.1`, `v4.2`): S1 is no longer met.** The ratio was `1.14×` in `v4.1` and is `1.03×` in `v4.2`, against the locked `1.15×`.
> In `v4.2` a gentle channel is longer and takes more time to fill in at the end (2.2 years at 4°, 1.0 at 10°), which
> nearly cancels its faster hauling.
> The headway no longer adds the safety gap to the corner time, and corners do not depend on grade, so they now
> set the pace more often. The threshold is unchanged and the test is marked as an expected failure.

> **Status 2026-12-22 (`v4.5`): S4 changed.** The `1,650 t` case is now `CONDITIONAL` instead of blocked, because the capstan crowding
> limit that blocked it has no source. The other regimes keep their sign apart from the same relabelling. The blind
> tests U1 to U4 have not been run.
