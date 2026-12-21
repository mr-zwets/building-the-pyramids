# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **HARD_FAIL** | 95.8 yr | 104.0 / 112.0 yr | 0% | 0% | 22.64M m³ | 31.7 TJ | 13,737 | G1, G2, G5, G6, G7 | `working_days_plus10pct` (-8.71 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PASS** | 21.8 yr | 27.5 / 31.1 yr | 44% | 67% | 0.61M m³ | 11.6 TJ | 7,846 | — | `phase0_lanes_up_plus1` (-2.18 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **HARD_FAIL** | 26.9 yr | 32.7 / 37.6 yr | 2% | 0% | 0.40M m³ | 10.0 TJ | 6,689 | G3, G5 | `phase0_lanes_up_plus1` (-6.32 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **HARD_FAIL** | 20.6 yr | 25.5 / 28.6 yr | 72% | 33% | 0.48M m³ | 10.1 TJ | 7,216 | G3 | `working_days_plus10pct` (-1.84 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **HARD_FAIL** | 42.9 yr | 50.6 / 59.8 yr | 0% | 0% | 0.42M m³ | 12.2 TJ | 7,054 | G3, G6, G7 | `working_days_plus10pct` (-3.86 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** | 16.8 yr | 22.9 / 25.6 yr | 95% | 67% | 0.53M m³ | 12.2 TJ | 13,217 | — | `working_days_plus10pct` (-1.50 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **HARD_FAIL** | 68.0 yr | 80.7 / 92.9 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 4,652 | G4, G6, G7 | `phase0_lanes_up_plus1` (-9.81 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **HARD_FAIL** | 34.0 yr | 39.9 / 46.0 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 8,773 | G6, G7 | `working_days_plus10pct` (-3.09 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **HARD_FAIL** | 21.5 yr | 25.8 / 29.0 yr | 67% | 0% | 0.01M m³ | 9.9 TJ | 6,849 | G5 | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** | 21.0 yr | 25.3 / 28.4 yr | 75% | 67% | 0.01M m³ | 9.9 TJ | 6,869 | — | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **HARD_FAIL** | 25.5 yr | 29.9 / 34.3 yr | 21% | 0% | 0.02M m³ | 7.4 TJ | 5,313 | G4, G5 | `working_days_plus10pct` (-2.31 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **HARD_FAIL** | 64.3 yr | 74.3 / 85.7 yr | 0% | 0% | 0.02M m³ | 27.9 TJ | 4,222 | G4, G5, G6, G7 | `phase0_lanes_up_plus1` (-21.00 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **HARD_FAIL** | 28.1 yr | 31.5 / 35.1 yr | 100% | 33% | 0.92M m³ | 10.6 TJ | 6,743 | G3 | `phase0_lanes_up_plus1` (-5.62 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **HARD_FAIL** | 35.0 yr | 40.4 / 46.3 yr | 0% | 0% | 0.98M m³ | 10.5 TJ | 6,887 | G3, G6, G7 | `working_days_plus10pct` (-3.13 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** | 10.1 yr | 12.8 / 14.9 yr | 99% | 67% | 0.02M m³ | 7.4 TJ | 10,602 | — | `working_days_plus10pct` (-0.92 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **HARD_FAIL** | 15.5 yr | 17.1 / 19.8 yr | 100% | 0% | 0.13M m³ | 7.9 TJ | 8,026 | G2, G4, G7 | `quarry_benches_plus1` (-3.64 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`1.31 s`** (0.66 ms/point single-threaded)
- **Feasible region:** `1,299 / 2,000` points pass (`64.9%`)
- **Fastest passing build in sweep:** `11.63` yr
