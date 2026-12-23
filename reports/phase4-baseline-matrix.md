# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 75.4 yr | 79.1 / 84.4 yr | 0% | 0% | 22.64M m³ | 31.7 TJ | 14,982 | G2, G6, G7 | `quarry_benches_plus1` (-14.13 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PHYSICALLY_BLOCKED** | 27.6 yr | 32.7 / 38.8 yr | 7% | 0% | 0.53M m³ | 11.2 TJ | 16,420 | G3, G6, G7 | `working_days_plus10pct` (-2.42 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 31.5 yr | 41.0 / 48.4 yr | 0% | 0% | 0.21M m³ | 9.9 TJ | 9,201 | G3, G6, G7 | `phase0_lanes_up_plus1` (-6.05 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PHYSICALLY_BLOCKED** | 24.4 yr | 30.1 / 35.6 yr | 24% | 0% | 0.34M m³ | 10.0 TJ | 9,961 | G3 | `phase0_lanes_up_plus1` (-2.74 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 94.4 yr | 116.3 / 138.4 yr | 0% | 0% | 0.59M m³ | 12.2 TJ | 10,743 | G3, G6, G7 | `working_days_plus10pct` (-8.55 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **BUDGET_EXCEEDED** | 31.8 yr | 39.3 / 46.4 yr | 0% | 0% | 0.29M m³ | 12.2 TJ | 18,414 | G6, G7 | `working_days_plus10pct` (-2.80 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 68.8 yr | 81.1 / 93.3 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 6,012 | G4, G6, G7 | `phase0_lanes_up_plus1` (-9.80 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **BUDGET_EXCEEDED** | 38.7 yr | 45.0 / 51.6 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 11,863 | G6, G7 | `phase0_lanes_up_plus1` (-3.46 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 17.2 yr | 20.6 / 22.9 yr | 98% | 0% | 0.01M m³ | 9.9 TJ | 10,287 | G2 | `working_days_plus10pct` (-1.56 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PHYSICALLY_BLOCKED** | 17.1 yr | 19.5 / 21.8 yr | 98% | 0% | 0.01M m³ | 10.0 TJ | 10,799 | G2 | `working_days_plus10pct` (-1.49 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 38.2 yr | 44.4 / 51.0 yr | 0% | 0% | 0.02M m³ | 7.4 TJ | 31,746 | G5, G6, G7 | `working_days_plus10pct` (-3.41 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 64.9 yr | 75.2 / 86.7 yr | 0% | 0% | 0.02M m³ | 152.6 TJ | 22,035 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-21.00 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **CONDITIONAL** (43%, 4 conditions) | 32.4 yr | 39.0 / 43.8 yr | 100% | 67% | 0.47M m³ | 10.7 TJ | 7,285 | — | `phase0_lanes_up_plus1` (-3.63 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 32.1 yr | 39.0 / 44.7 yr | 0% | 0% | 0.54M m³ | 10.7 TJ | 11,759 | G4, G6, G7 | `working_days_plus10pct` (-2.86 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **CONDITIONAL** (79%, 3 conditions) | 12.0 yr | 15.2 / 17.3 yr | 98% | 67% | 0.04M m³ | 7.4 TJ | 13,355 | — | `working_days_plus10pct` (-1.03 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **BUDGET_EXCEEDED** | 27.1 yr | 31.4 / 36.1 yr | 6% | 44% | 0.04M m³ | 13.1 TJ | 10,053 | G6, G7 | `phase0_lanes_up_plus1` (-8.19 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Feasible region:** `210 / 2,000` points pass (`10.5%`)
- **Fastest passing build in sweep:** `21.35` yr
