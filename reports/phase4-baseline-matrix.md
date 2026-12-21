# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 99.9 yr | 109.7 / 118.6 yr | 0% | 0% | 22.64M m³ | 31.7 TJ | 15,833 | G1, G2, G5, G6, G7 | `working_days_plus10pct` (-9.08 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PASS** (13%) | 26.8 yr | 31.3 / 34.7 yr | 3% | 56% | 1.04M m³ | 11.3 TJ | 15,010 | — | `working_days_plus10pct` (-2.35 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 37.1 yr | 45.5 / 52.1 yr | 0% | 0% | 0.52M m³ | 10.1 TJ | 7,045 | G5, G6, G7 | `phase0_lanes_up_plus1` (-6.31 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **BUDGET_EXCEEDED** | 31.2 yr | 38.1 / 43.7 yr | 0% | 11% | 0.65M m³ | 10.1 TJ | 7,674 | G6, G7 | `phase0_lanes_up_plus1` (-3.05 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 43.7 yr | 53.8 / 63.6 yr | 0% | 0% | 0.60M m³ | 12.2 TJ | 8,175 | G3, G6, G7 | `working_days_plus10pct` (-3.94 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** (33%) | 19.5 yr | 27.4 / 30.9 yr | 48% | 67% | 0.56M m³ | 12.2 TJ | 15,064 | — | `working_days_plus10pct` (-1.73 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 68.2 yr | 80.5 / 92.7 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 5,881 | G4, G6, G7 | `phase0_lanes_up_plus1` (-9.80 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **BUDGET_EXCEEDED** | 38.1 yr | 44.4 / 51.0 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 11,738 | G6, G7 | `working_days_plus10pct` (-3.45 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 21.5 yr | 26.1 / 29.3 yr | 64% | 0% | 0.01M m³ | 9.9 TJ | 8,037 | G5 | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** (17%) | 21.1 yr | 25.7 / 28.8 yr | 71% | 67% | 0.01M m³ | 10.0 TJ | 8,339 | — | `phase0_lanes_up_plus1` (-5.87 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 25.5 yr | 29.9 / 34.3 yr | 21% | 0% | 0.02M m³ | 7.4 TJ | 17,297 | G2, G4, G5 | `working_days_plus10pct` (-2.32 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 64.4 yr | 74.6 / 86.0 yr | 0% | 0% | 0.02M m³ | 152.6 TJ | 21,893 | G2, G4, G5, G6, G7 | `phase0_lanes_up_plus1` (-21.00 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PHYSICALLY_BLOCKED** | 45.4 yr | 54.2 / 60.4 yr | 100% | 0% | 1.17M m³ | 11.0 TJ | 5,833 | G5 | `phase0_lanes_up_plus1` (-6.37 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 40.8 yr | 49.1 / 56.0 yr | 0% | 0% | 1.24M m³ | 11.0 TJ | 8,134 | G4, G5, G6, G7 | `working_days_plus10pct` (-3.65 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** (63%) | 11.5 yr | 14.7 / 16.8 yr | 98% | 67% | 0.04M m³ | 7.4 TJ | 13,078 | — | `phase0_lanes_up_plus1` (-1.80 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **PHYSICALLY_BLOCKED** | 26.6 yr | 30.9 / 35.5 yr | 11% | 0% | 0.04M m³ | 13.1 TJ | 9,776 | G2, G7 | `phase0_lanes_up_plus1` (-8.15 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`2.00 s`** (1.00 ms/point single-threaded)
- **Feasible region:** `769 / 2,000` points pass (`38.5%`)
- **Fastest passing build in sweep:** `13.57` yr
