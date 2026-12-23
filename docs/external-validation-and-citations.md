# Citation Verification & External Validation

> **Correction (2026-12-23):** this page called its comparison "strictly blind". It was not: the published results had been seen before. Read it as a comparison without tuning, on an old engine version.

This document records two concrete checks requested during our independent cross-model audit
([docs/contested-constants.md](contested-constants.md)):

1. **Web verification of all 2025–2026 and primary-source citations** (confirming zero hallucinated
   papers or DOIs).
2. **Strictly blind, zero-tuning external validation** against published benchmarks (**Rosell Roig
   2025/2026**, **Diary of Merer / Tallet 2017**, and **Dubray & Choi 2026**). **Hard rule:** no
   engine constant was adjusted while inspecting these targets; both agreements and discrepancies
   are reported raw.

---

## 1. Citation Verification Log (Verified 2026-12-21)

| Citation in Repo | Verification Status | Confirmed Primary Metadata |
|---|---|---|
| **Vicente Luis Rosell Roig (2025/2026)** — *A computational framework for evaluating an edge-integrated, multi-ramp construction model of the Great Pyramid of Giza* | **VERIFIED REAL** | Preprint `arXiv:2511.06112` (Nov 2025); peer-reviewed in ***npj Heritage Science*** (2026); supplementary Figshare collection DOI `10.6084/m9.figshare.c.8341519`. Published model: 4-channel helical IER (`7°–7.4°`), `~24–25` haulers per `3 t` sledge, `4–6 min` dispatch headways, `13.8–20.6 yr` on-site (`20–27 yr` total). |
| **Jean-Jacques Dubray & Jong-Hun (Huni) Choi (2026)** — *A Critical Review of the Logistics and Construction Methods for the Great Pyramid Using a Discrete-Event Digital Twin* | **VERIFIED REAL** | Preprints.org DOI `10.20944/preprints202609.1287` (un-peer-reviewed preprint; companion digital-twin modeling via Cognitive Fab / Pyramid Explorer). Argues quarry face (`~283 m³/day`) starves lifting ramps (`~5,800–6,900` avg workers). |
| **Hatnub Quarry Ramp (Gourdon & Enmarch 2018)** | **VERIFIED REAL (with scope caveat)** | IFAO / University of Liverpool excavation at Hatnub alabaster quarry, dated to Khufu's reign; measured slope `>= 20%` (`~11.3°+`) with flanking staircases and post-holes. **Important scope note:** attested at Hatnub, *not* directly observed on Giza itself. **Phase 1 correction (2026-12-21):** the 2020 excavation report (Gourdon et al., *BAEFE* 2020, DOI `10.4000/baefe.1028`) gives the ramp slope as *"avoisinerait 29 %"* (≈ `29%`, ≈ `16°`); the 2018 "≥ 20%" was a preliminary press figure. See `evidence/source-verification-log.md` P1-12-01. |
| **Diary of Merer / Papyrus Jarf (Tallet 2017)** | **VERIFIED REAL** | Wadi al-Jarf papyri (`~40`-man boat *phyle*/*za*), hauling `~30` fine Tura (*Ro-Au*) limestone blocks (`2–3 t` each) per trip to Giza (*Akhet-Khufu*); `2` days laden + `1` day empty return (`~200` blocks/month during inundation). |

---

## 2. Blind Zero-Tuning External Validation (Simulator v3.2/v3.3 Frozen Constants)

No simulator constants were changed before, during, or after these comparisons.

### 2.1 Rosell Roig (2025/2026, `arXiv:2511.06112`) — Partial Agreement + Sharp Physics Disagreement
Feeding Rosell Roig's published `7.0°–7.4°` (`12.3–13.0%`) 4-channel IER directly into our un-tuned
Engine 1 (`supply_mode="infinite_base"`) and Engine 2 (`supply_mode="coupled"`):

| Rosell Roig Published Grade | Un-Tuned `E1` Total | Un-Tuned `E2` Total | Our `3 t` Haulers (`mu_k=0.18`, `190 N`) | Rosell Roig Published | Comparison |
|---|---:|---:|---:|---|---|
| **`7.0°` (`12.3%`)** | **`21.07 yr`** (`PASS`) | **`21.07 yr`** (`PASS`) | **`47` haulers** | `13.8–20.6 yr` on-site (`20–27 yr` total), `~24–25` haulers | **Timeline agrees** (`21.1 yr` sits right at top of E1 / inside total), **but hauler count disagrees by `~1.9×`!** |
| **`7.2°` (`12.6%`)** | `21.07 yr` (`G5 FAIL`) | `21.07 yr` (`G5 FAIL`) | **`47` haulers** | `PASS` (`~24–25` haulers) | **Disagreement:** Course-1 `6.34 t` blocks require `102 > 100` haulers in `3.6 m` lane under barefoot wet-tafla slip (`>12%`). |
| **`7.4°` (`13.0%`)** | `21.07 yr` (`G5 FAIL`) | `21.07 yr` (`G5 FAIL`) | **`48` haulers** | `PASS` (`~24–25` haulers) | **Disagreement:** Course-1 `6.34 t` blocks require `105 > 100` haulers in `3.6 m` lane. |

**Why our un-tuned model disagrees with Rosell Roig on haulers (`47` vs. `24–25`):** Under Fall et al.
(2014) wet-tafla friction (`mu_k = 0.18`) and `190 N` sustained pull, a `3 t` block at `12.3%` takes
`3,000 × 9.793 × (0.123 + 0.18) = 8.9 kN → 47` haulers. Getting `~24–25` haulers requires either
burst pulling (`~360 N/worker`) or half the friction (`mu_k ≈ 0.08`, e.g., rollers/lubricated
runners). This is an authentic, falsifiable assumption difference — *not* a bug to tune away.

**Qualifier on the timeline agreement (added after a follow-up check, `cadedb2`):** the `21.07 yr`
figure is not an independent reproduction of Rosell Roig's schedule. (1) The comparison plan is
`06b-rosell-roig-steelman`, which was built from his published geometry and parameters. (2) In the
throughput model the IER timeline does not depend on grade: bulk stacking is `19.77 yr` at every IER
grade from `4°` to `10°`, and it is set by the hardcoded `headway_s = 280.0` (`gates.py`), which lies
inside his published `4–6 min` dispatch headway. Sweeping that constant across his range
(`240–360 s`) gives `18.3–26.7 yr` total. The agreement therefore restates an input. The hauler-count
disagreement (`47` vs. `24–25`) is the informative part of this comparison. See
[contested-constants.md](contested-constants.md) §4.4.

### 2.2 Diary of Merer (Tallet 2017) — Explicit Anti-Circularity Disclosure
- **NOT independent on per-phyle rate:** `supply.py:170` hardcodes `220 m³/month/phyle` (`~200`
  blocks/month at `~1.1 m³`/block, `40` men/phyle), which was **directly calibrated to Merer** —
  so reproducing `~200` blocks/month/phyle is calibration, *not* out-of-sample validation.
- **What IS a genuine downstream consequence:** Applied un-tuned across Khufu's locked `~84,876 m³`
  (`~74,000` blocks) of Tura limestone casing during `3.5`-month *Akhet* floods, Merer's rate
  requires only **`8` simultaneous 40-man phyles (`320` Tura boatmen + `160` Aswan granite boatmen =
  `480` total)** delivering all casing in **`14.4 yr`**, quantitatively explaining why seasonal Tura
  barging is non-binding on Khufu's critical path.

### 2.3 Dubray & Choi (2026, `10.20944/preprints202609.1287`) — Mechanism Agreement + Earthworks Divergence
Running all 4 Khufu architectures un-tuned at `quarry_active_benches = 1`, `shifts_per_day = 1`:

| Plan (1-Bench, 1-Shift, Un-Tuned) | Quarry-Bound? | Un-Tuned Total | Un-Tuned Site HC | Dubray & Choi Published | Comparison |
|---|---|---:|---:|---|---|
| `06b-rosell-roig-steelman` (IER) | **Yes** | `22.8 yr` | **`7,240`** | `283 m³/d`, `~5.8–6.9k` workers | **Close match on low-ramp HC** (`7.2k` vs `5.8–6.9k`); our quarry rate is `+17%` higher (`331` vs `283 m³/d`, driven by unsourced `1.05` men/m face). |
| `04b-houdin-steelman-2shift` (1-shift) | **Yes** | `27.0 yr` | `7,961` | Nearly ramp-invariant | **Diverges by `+4.2 yr`** due to external lower-ramp earthworks (`temp_work_days`). |
| `agent3-strict-w1a-v7` (Hybrid) | **Yes** | `29.9 yr` | `13,633` | Nearly ramp-invariant | **Diverges by `+7.1 yr`** due to `0.77M m³` ramp build/teardown (`1,200 m³/d` rate flagged in `docs/contested-constants.md`). |
| `02-hybrid-external-ramp` | **Yes** | `34.4 yr` | `13,535` | Nearly ramp-invariant | **Diverges by `+11.6 yr`** for the same earthworks-teardown reason. |

**Takeaway:** Both models agree that a 1-bench, 1-shift Giza quarry starves lifting lanes, **but**
our un-tuned model disagrees sharply with Dubray & Choi's "ramp-invariant schedule" claim whenever
an external ramp adds `0.5–0.8M m³` of temporary earthworks — a difference directly traceable to our
unsourced `1,200 m³/day` earthworks rate and `1.05` quarrymen/m face density (now flagged in
[docs/contested-constants.md](contested-constants.md) for migration into `evidence/primitives.yaml`).
