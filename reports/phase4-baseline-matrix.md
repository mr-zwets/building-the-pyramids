# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 96.8 yr | 103.9 / 111.5 yr | 0% | 0% | 22.64M m³ | 31.7 TJ | 19,685 | G1, G2, G5, G6, G7 | `working_days_plus10pct` (-8.79 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **BUDGET_EXCEEDED** | 27.4 yr | 32.0 / 35.6 yr | 2% | 44% | 1.04M m³ | 11.3 TJ | 14,941 | G6, G7 | `working_days_plus10pct` (-2.41 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 38.9 yr | 47.8 / 54.7 yr | 0% | 0% | 0.52M m³ | 10.1 TJ | 6,989 | G5, G6, G7 | `phase0_lanes_up_plus1` (-6.27 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **BUDGET_EXCEEDED** | 32.2 yr | 39.3 / 45.0 yr | 0% | 0% | 0.65M m³ | 10.1 TJ | 7,813 | G6, G7 | `working_days_plus10pct` (-2.89 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 36.8 yr | 45.5 / 53.5 yr | 0% | 0% | 0.60M m³ | 12.2 TJ | 9,225 | G3, G6, G7 | `working_days_plus10pct` (-3.32 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** (30%) | 16.0 yr | 22.6 / 25.4 yr | 96% | 67% | 0.56M m³ | 12.2 TJ | 17,995 | — | `working_days_plus10pct` (-1.42 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 68.2 yr | 80.5 / 92.7 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 5,881 | G4, G6, G7 | `phase0_lanes_up_plus1` (-9.80 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **BUDGET_EXCEEDED** | 38.1 yr | 44.4 / 51.0 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 11,738 | G6, G7 | `working_days_plus10pct` (-3.45 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 20.8 yr | 24.9 / 28.2 yr | 76% | 0% | 0.01M m³ | 9.9 TJ | 8,386 | G5 | `phase0_lanes_up_plus1` (-5.17 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** (16%) | 19.3 yr | 23.4 / 26.4 yr | 94% | 67% | 0.01M m³ | 10.0 TJ | 8,886 | — | `phase0_lanes_up_plus1` (-4.09 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 25.5 yr | 29.9 / 34.3 yr | 21% | 0% | 0.02M m³ | 7.4 TJ | 17,297 | G2, G4, G5 | `working_days_plus10pct` (-2.32 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 64.4 yr | 74.6 / 86.0 yr | 0% | 0% | 0.02M m³ | 152.6 TJ | 21,893 | G2, G4, G5, G6, G7 | `phase0_lanes_up_plus1` (-21.00 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PHYSICALLY_BLOCKED** | 38.3 yr | 45.6 / 51.0 yr | 100% | 0% | 1.17M m³ | 11.0 TJ | 6,041 | G5 | `phase0_lanes_up_plus1` (-4.04 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 37.9 yr | 45.5 / 51.8 yr | 0% | 0% | 1.24M m³ | 11.0 TJ | 9,141 | G4, G5, G6, G7 | `working_days_plus10pct` (-3.39 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** (68%) | 11.5 yr | 14.7 / 16.8 yr | 98% | 67% | 0.04M m³ | 7.4 TJ | 13,078 | — | `phase0_lanes_up_plus1` (-1.80 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **PHYSICALLY_BLOCKED** | 26.6 yr | 30.9 / 35.5 yr | 11% | 0% | 0.04M m³ | 13.1 TJ | 9,776 | G2, G7 | `phase0_lanes_up_plus1` (-8.15 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`2.14 s`** (1.07 ms/point single-threaded)
- **Feasible region:** `608 / 2,000` points pass (`30.4%`)
- **Fastest passing build in sweep:** `11.33` yr
