# Pre-Registered External Validation Specification (Locked Prior to Simulator `v4.0`)

**Pre-registration baseline:** Commit `6f35f34` (Simulator `v3.3.1`, prior to any `v4.0` engine
changes — specifically before migrating the 31 contested constants into `evidence/primitives.yaml`,
splitting `HARD_FAIL`, or deriving ramp headways from grade and hauling speed).

## Anti-Circularity Protocol (Hard Rules)

1. **Freeze first, compare once:** All `v4.0` physics changes (Items #2–#4 in our follow-up plan:
   verdict split, moving the 31 contested constants to `evidence/primitives.yaml` with sourced
   ranges, and deriving ramp headways from speed/grade/turns) MUST be finalized and committed
   **without looking at or tuning against the target numbers below**.
2. **Zero post-hoc constant edits:** After `v4.0` is frozen, run the comparison script once and
   record **both matches and misses verbatim**. Any engine constant modified after seeing the `v4.0`
   comparison output invalidates the affected test as out-of-sample and must be relabeled
   *calibrated / exploratory*.
3. **Separate calibrated inputs from independent observables:** Whenever a benchmark directly
   supplied a simulator parameter (such as Merer's `220 m³/month/phyle` Tura barge rate), that
   parameter is explicitly disqualified as a validation test.

---

## Pre-Registered External Benchmarks & Agreement Thresholds

### Benchmark 1 — Rosell Roig (2025/2026) Integrated Edge-Ramp (`arXiv:2511.06112`, *npj Heritage Science*, Figshare `10.6084/m9.figshare.c.8341519`)
**Why this is a real test for `v4.0`:** In `v3.3`, our IER stacking time is `19.77 yr` at every grade
from `4°` to `10°` because `headway_s = 280 s` is hardcoded inside Rosell Roig's `4–6 min` range.
Once `v4.0` derives ramp headways from grade-dependent hauling speed and corner dwell (with zero
hardcoded `280 s` literal):

| Test ID | Observable | External Target | Pre-Registered Agreement / Outcome Rule |
|---|---|---|---|
| **RR-1** | Grade sensitivity of IER stacking duration (`4°` vs. `10°`, `infinite_base`) | Strictly positive slope (steeper grades slow sledges) | **PASS** if `duration(10°) >= 1.15 × duration(4°)` (confirms physics-derived headway eliminated the `v3.3` flat-duration bug). |
| **RR-2** | Un-tuned `E1` stacking duration at `7.0°–7.4°` (`12.3–13.0%`), 4-channel IER | Published on-site range: **`13.8–20.6 yr`** | **AGREE** if `v4.0` central prediction falls in `[12.0, 23.0] yr` (published range `±15%`) without tuning headway; otherwise report exact signed error and trace to speed/dwell primitives. |
| **RR-3** | Steady haulers per `3 t` sledge at `7.0°–7.4°` | Published: **`~24–25` haulers** | **DIAGNOSED DIVERGENCE EXPECTED:** Under Fall et al. (`mu_k = 0.18`) + `190 N`, our model predicts `~47–48` haulers. Pre-registered check: test whether substituting Rosell Roig's exact Figshare friction/pull parameters reproduces `24–25 ± 3` haulers (isolating parameter difference vs. equation bug). |

### Benchmark 2 — Diary of Merer / Papyrus Jarf (Tallet 2017)
- **Disqualified (Calibrated Input):** Per-phyle monthly throughput (`~200` blocks/month ≈ `220 m³/month`
  per 40-man *phyle*) is already an input to `supply.py` and is **NOT** an independent test.
- **Independent Downstream Checks:**

| Test ID | Observable | External Anchor | Pre-Registered Agreement / Outcome Rule |
|---|---|---|---|
| **MR-1** | First-principles round-trip check (`~30` blocks × `2.5 t`, `3–4` day round trip, `3.5`-mo *Akhet*) | `~7–10` trips/mo = `~210–300` blocks/mo (`~220–330 m³/mo`) | **CONSISTENT** if `supply.py`'s primitive range `[low, central, high]` brackets `210–330 m³/mo/phyle`. |
| **MR-2** | Tura casing fleet size & non-binding critical path across passing Khufu plans | Small dedicated elite boat corps (Merer = 1 *phyle* of ~40 men) | **CONSISTENT** if `v4.0` requires `<= 15` concurrent phyles (`<= 600` Tura boatmen) and `tura_barge_years <= bulk_stacking_years` across `>= 90%` of passing Khufu plans. |

### Benchmark 3 — Heit el-Ghurab Workers' Town (Lehner / AERA)
- **Explicit Anti-Circularity Rule:** In `v3.2`, raising `support_ratio` from `0.16 → 0.28` pushed
  Strict `W1a` headcount from `14,404 → 15,639` across Lehner's `15,000` lower bound — that was
  **circular**. In `v4.0`, `support_ratio` must carry a wide `[low, central, high]` range sourced
  from pre-industrial construction logistics, NEVER tuned to hit `15,000`.

| Test ID | Observable | External Anchor | Pre-Registered Agreement / Outcome Rule |
|---|---|---|---|
| **HG-1** | Joint `P10–P90` peak site headcount interval for 1-shift attested Khufu builds (under sourced `primitives.yaml` ranges) | Lehner / AERA estimate: **`15,000–25,000`** total town population (incl. temple/valley crews & some support families) | **CONSISTENT** if our model's `P10–P90` direct+camp site workforce falls in **`[6,000, 22,000]`** (at or below total town population, since our model excludes concurrent mortuary/valley temple builds and families). Do **NOT** claim a point match to `15,000`. |

### Benchmark 4 — Protzen's Andean Megalith Dragging Trials (Protzen 1993; Protzen & Nair 2013)
**Truly out-of-sample (non-Egyptian sites, zero Giza tuning):**

| Test ID | Observable | External Target | Pre-Registered Agreement / Outcome Rule |
|---|---|---|---|
| **AN-1** | Sacsayhuamán (`120–128 t` limestone) & Puma Punku (`131 t` sandstone) direct human dragging (`0–8.5%` grade, `width >= 16 m`) | Archaeologically attested direct human dragging (`Protzen 1993`) | **PASS** if both sites remain physically viable (`PASS` / non-blocked) on earthen/wetted-clay skidways across `0–8.5%` grade (`width >= 16 m`) under `v4.0` central primitives. |
| **AN-2** | Bare hardwood rollers on `120–131 t` Andean monoliths | Absent archaeologically; high Hertzian contact stress | **CONSISTENT** if bare wooden rollers remain `PHYSICALLY_BLOCKED` (`G4` wood crushing) on both sites under `v4.0` central primitives. |

### Benchmark 5 — Heavy-Rigging Phase Boundary: Khafre (`400 t`), Baalbek (`800 t`), DAI (`1,650 t`)
**Anchored to Arnold (1991), Fontana (1586, `327 t` Vatican Obelisk), and Adam (1977, `800 t` Baalbek):**

| Test ID | Observable | External Anchor | Pre-Registered Agreement / Outcome Rule |
|---|---|---|---|
| **HR-1** | Direct human dragging (`<= 45 m` lead ropes, `0%` grade) at `400 t` and `800 t` | Unattested above `~200–250 t`; Fontana (1586) needed `40` capstans for `327 t` | **PASS** if direct human dragging is `PHYSICALLY_BLOCKED` at both `400 t` (`giza-khafre-temple`) and `800 t` (`baalbek-trilithon`). |
| **HR-2** | Bronze-Age short-stroke lever-inching (`old_kingdom_attested`) at `400 t` vs. `800 t` | Khafre `400 t` shows basal lever bosses (`Arnold 1991`); Baalbek `800 t` required Roman capstans (`Adam 1977`) | **PASS** if lever-inching is viable at `400 t` (`giza-khafre-temple`, central) and `PHYSICALLY_BLOCKED` at `800 t` (`baalbek-trilithon`). |
| **HR-3** | Roman compound *polyspaston* + greased skids at `800 t` vs. `1,650 t` (`DAI 2014`) | `800 t` Trilithon was moved `900 m` & emplaced; `1,650 t` block remained unmoved in quarry | **PASS** if Roman Archetype D is viable at `800 t` and `PHYSICALLY_BLOCKED` at `1,650 t` (`DAI 2014`). |

---

## Reporting Checklist When `v4.0` Freezes
When `v4.0` is committed, run the pre-registered check once and append a dated results table to
[docs/external-validation-and-citations.md](external-validation-and-citations.md) listing:
- Exact `v4.0` commit hash,
- Raw output for all 10 test IDs (`RR-1..3`, `MR-1..2`, `HG-1`, `AN-1..2`, `HR-1..3`),
- Explicit count of `PASS / AGREE` vs. `MISS / DIVERGE`, with zero hidden retuning.
