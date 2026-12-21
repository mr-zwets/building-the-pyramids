# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **HARD_FAIL** | 95.8 yr | 104.0 / 112.0 yr | 0% | 0% | 22.64M m³ | 31.7 TJ | 13,737 | G1, G2, G5, G6, G7 | `working_days_plus10pct` (-8.71 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PASS** | 23.3 yr | 28.9 / 32.5 yr | 23% | 67% | 1.04M m³ | 11.7 TJ | 8,204 | — | `working_days_plus10pct` (-2.09 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **HARD_FAIL** | 27.4 yr | 33.2 / 38.2 yr | 2% | 0% | 0.57M m³ | 10.1 TJ | 6,908 | G5, G6, G7 | `phase0_lanes_up_plus1` (-6.33 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PASS** | 21.2 yr | 26.1 / 29.2 yr | 61% | 67% | 0.65M m³ | 10.2 TJ | 7,445 | — | `working_days_plus10pct` (-1.89 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **HARD_FAIL** | 42.9 yr | 50.6 / 59.8 yr | 0% | 0% | 0.42M m³ | 12.2 TJ | 7,054 | G3, G6, G7 | `working_days_plus10pct` (-3.86 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** | 16.9 yr | 23.0 / 25.7 yr | 94% | 67% | 0.56M m³ | 12.2 TJ | 13,227 | — | `working_days_plus10pct` (-1.51 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **HARD_FAIL** | 68.0 yr | 80.7 / 92.9 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 4,652 | G4, G6, G7 | `phase0_lanes_up_plus1` (-9.80 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **HARD_FAIL** | 33.9 yr | 39.9 / 46.0 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 8,773 | G6, G7 | `phase0_lanes_up_plus1` (-3.09 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **HARD_FAIL** | 21.5 yr | 25.8 / 29.0 yr | 67% | 0% | 0.01M m³ | 9.9 TJ | 6,849 | G5 | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** | 21.0 yr | 25.3 / 28.4 yr | 75% | 67% | 0.01M m³ | 9.9 TJ | 6,869 | — | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **HARD_FAIL** | 25.5 yr | 29.9 / 34.3 yr | 21% | 0% | 0.02M m³ | 7.4 TJ | 5,313 | G4, G5 | `working_days_plus10pct` (-2.32 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **HARD_FAIL** | 64.3 yr | 74.3 / 85.7 yr | 0% | 0% | 0.02M m³ | 27.9 TJ | 4,222 | G4, G5, G6, G7 | `phase0_lanes_up_plus1` (-20.99 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PASS** | 28.6 yr | 32.0 / 35.6 yr | 100% | 67% | 1.17M m³ | 10.8 TJ | 6,825 | — | `phase0_lanes_up_plus1` (-3.67 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **HARD_FAIL** | 35.5 yr | 40.9 / 46.7 yr | 0% | 0% | 1.24M m³ | 10.6 TJ | 6,937 | G6, G7 | `working_days_plus10pct` (-3.17 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** | 10.2 yr | 12.9 / 15.0 yr | 99% | 67% | 0.05M m³ | 7.4 TJ | 10,975 | — | `working_days_plus10pct` (-0.92 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **HARD_FAIL** | 15.2 yr | 16.8 / 19.5 yr | 100% | 0% | 0.04M m³ | 7.9 TJ | 7,938 | G7 | `quarry_benches_plus1` (-3.64 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`1.62 s`** (0.81 ms/point single-threaded)
- **Feasible region:** `1,281 / 2,000` points pass (`64.0%`)
- **Fastest passing build in sweep:** `11.69` yr
