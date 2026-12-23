# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 74.5 yr | 78.1 / 83.4 yr | 0% | 0% | 22.30M m³ | 31.4 TJ | 14,990 | G2, G6, G7 | `quarry_benches_plus1` (-13.97 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PHYSICALLY_BLOCKED** | 27.7 yr | 32.9 / 39.0 yr | 6% | 0% | 0.73M m³ | 11.3 TJ | 16,427 | G2, G3, G6, G7 | `working_days_plus10pct` (-2.44 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 37.5 yr | 50.8 / 60.0 yr | 0% | 0% | 0.17M m³ | 11.7 TJ | 10,867 | G2, G3, G6, G7 | `phase0_lanes_up_plus1` (-8.10 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PHYSICALLY_BLOCKED** | 27.6 yr | 35.2 / 41.8 yr | 2% | 0% | 0.30M m³ | 11.8 TJ | 10,275 | G2, G3, G6, G7 | `phase0_lanes_up_plus1` (-3.56 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 94.3 yr | 116.2 / 138.3 yr | 0% | 0% | 0.55M m³ | 12.2 TJ | 10,743 | G2, G3, G6, G7 | `working_days_plus10pct` (-8.54 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PHYSICALLY_BLOCKED** | 31.8 yr | 39.3 / 46.4 yr | 0% | 0% | 0.28M m³ | 12.2 TJ | 18,377 | G2, G6, G7 | `working_days_plus10pct` (-2.80 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 68.8 yr | 81.1 / 93.3 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 6,012 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-9.80 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **PHYSICALLY_BLOCKED** | 38.7 yr | 45.0 / 51.6 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 11,863 | G2, G6, G7 | `phase0_lanes_up_plus1` (-3.46 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 17.2 yr | 20.6 / 22.9 yr | 98% | 0% | 0.01M m³ | 9.9 TJ | 10,287 | G2 | `working_days_plus10pct` (-1.56 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PHYSICALLY_BLOCKED** | 17.1 yr | 19.5 / 21.8 yr | 98% | 0% | 0.01M m³ | 10.0 TJ | 10,799 | G2 | `working_days_plus10pct` (-1.49 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 38.2 yr | 44.4 / 51.0 yr | 0% | 0% | 0.02M m³ | 7.4 TJ | 31,682 | G2, G5, G6, G7 | `working_days_plus10pct` (-3.41 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 64.9 yr | 75.2 / 86.7 yr | 0% | 0% | 0.02M m³ | 152.6 TJ | 21,998 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-21.00 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PHYSICALLY_BLOCKED** | 32.4 yr | 38.9 / 43.7 yr | 100% | 0% | 0.45M m³ | 10.7 TJ | 7,286 | G2 | `phase0_lanes_up_plus1` (-3.61 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 32.1 yr | 39.0 / 44.6 yr | 0% | 0% | 0.52M m³ | 10.7 TJ | 11,760 | G2, G4, G6, G7 | `working_days_plus10pct` (-2.86 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PHYSICALLY_BLOCKED** | 12.0 yr | 15.2 / 17.3 yr | 98% | 0% | 0.04M m³ | 7.4 TJ | 13,355 | G2 | `working_days_plus10pct` (-1.03 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **PHYSICALLY_BLOCKED** | 27.1 yr | 31.4 / 36.1 yr | 6% | 0% | 0.04M m³ | 13.1 TJ | 10,053 | G2, G6, G7 | `phase0_lanes_up_plus1` (-8.19 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Feasible region:** `0 / 2,000` points pass (`0.0%`)
- **Fastest passing build in sweep:** none passes
