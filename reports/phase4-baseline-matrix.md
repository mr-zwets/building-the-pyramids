# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **HARD_FAIL** | 99.9 yr | 109.7 / 118.6 yr | 0% | 0% | 22.64M m³ | 31.7 TJ | 13,852 | G1, G2, G5, G6, G7 | `working_days_plus10pct` (-9.08 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PASS** | 26.8 yr | 31.3 / 34.7 yr | 3% | 56% | 1.04M m³ | 11.3 TJ | 13,242 | — | `working_days_plus10pct` (-2.35 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **HARD_FAIL** | 37.1 yr | 45.5 / 52.1 yr | 0% | 0% | 0.52M m³ | 10.1 TJ | 6,143 | G5, G6, G7 | `phase0_lanes_up_plus1` (-6.31 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **HARD_FAIL** | 31.2 yr | 38.1 / 43.7 yr | 0% | 11% | 0.65M m³ | 10.1 TJ | 6,640 | G6, G7 | `phase0_lanes_up_plus1` (-3.05 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **HARD_FAIL** | 43.1 yr | 53.1 / 62.8 yr | 0% | 0% | 0.42M m³ | 12.2 TJ | 7,239 | G3, G6, G7 | `working_days_plus10pct` (-3.89 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** | 17.4 yr | 24.6 / 27.5 yr | 83% | 67% | 0.56M m³ | 12.2 TJ | 13,559 | — | `working_days_plus10pct` (-1.56 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **HARD_FAIL** | 68.2 yr | 80.5 / 92.7 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 5,212 | G4, G6, G7 | `phase0_lanes_up_plus1` (-9.80 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **HARD_FAIL** | 33.4 yr | 38.8 / 44.7 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 10,503 | G6, G7 | `working_days_plus10pct` (-3.02 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **HARD_FAIL** | 21.5 yr | 26.1 / 29.3 yr | 64% | 0% | 0.01M m³ | 9.9 TJ | 6,858 | G5 | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** | 21.1 yr | 25.7 / 28.8 yr | 71% | 67% | 0.01M m³ | 10.0 TJ | 7,137 | — | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **HARD_FAIL** | 25.5 yr | 29.9 / 34.3 yr | 21% | 0% | 0.02M m³ | 7.4 TJ | 15,346 | G4, G5 | `working_days_plus10pct` (-2.32 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **HARD_FAIL** | 64.4 yr | 74.6 / 86.0 yr | 0% | 0% | 0.02M m³ | 152.6 TJ | 19,830 | G2, G4, G5, G6, G7 | `phase0_lanes_up_plus1` (-21.00 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PASS** | 31.7 yr | 37.7 / 42.0 yr | 100% | 67% | 1.17M m³ | 11.0 TJ | 6,119 | — | `phase0_lanes_up_plus1` (-4.79 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **HARD_FAIL** | 40.8 yr | 49.1 / 56.0 yr | 0% | 0% | 1.24M m³ | 11.0 TJ | 7,131 | G4, G5, G6, G7 | `working_days_plus10pct` (-3.65 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** | 10.2 yr | 13.0 / 15.2 yr | 98% | 67% | 0.04M m³ | 7.4 TJ | 11,272 | — | `working_days_plus10pct` (-0.93 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **HARD_FAIL** | 26.6 yr | 30.9 / 35.5 yr | 11% | 0% | 0.04M m³ | 13.1 TJ | 8,485 | G7 | `phase0_lanes_up_plus1` (-8.15 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`1.94 s`** (0.97 ms/point single-threaded)
- **Feasible region:** `1,275 / 2,000` points pass (`63.7%`)
- **Fastest passing build in sweep:** `12.24` yr
