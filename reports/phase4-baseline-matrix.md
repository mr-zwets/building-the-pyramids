# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 79.4 yr | 82.7 / 90.7 yr | 0% | 0% | 22.30M m³ | 31.4 TJ | 13,933 | G2, G6, G7 | `quarry_benches_plus1` (-18.00 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PHYSICALLY_BLOCKED** | 43.1 yr | 49.6 / 57.8 yr | 0% | 0% | 0.73M m³ | 11.3 TJ | 12,446 | G2, G3, G6, G7 | `quarry_benches_plus1` (-3.98 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 39.5 yr | 53.6 / 65.4 yr | 0% | 0% | 0.17M m³ | 11.7 TJ | 12,472 | G2, G3, G6, G7 | `phase0_lanes_up_plus1` (-8.10 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PHYSICALLY_BLOCKED** | 32.0 yr | 39.1 / 47.1 yr | 0% | 0% | 0.30M m³ | 11.8 TJ | 11,781 | G2, G3, G6, G7 | `working_days_plus10pct` (-2.88 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 101.3 yr | 122.6 / 148.5 yr | 0% | 0% | 0.55M m³ | 12.2 TJ | 10,423 | G2, G3, G6, G7 | `working_days_plus10pct` (-9.18 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PHYSICALLY_BLOCKED** | 43.5 yr | 51.9 / 62.0 yr | 0% | 0% | 0.28M m³ | 12.2 TJ | 15,702 | G2, G6, G7 | `working_days_plus10pct` (-3.90 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 69.5 yr | 81.5 / 95.2 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 7,501 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-9.13 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **PHYSICALLY_BLOCKED** | 41.0 yr | 46.8 / 53.6 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 13,469 | G2, G6, G7 | `working_days_plus10pct` (-3.68 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 21.8 yr | 24.2 / 27.0 yr | 90% | 0% | 0.01M m³ | 9.9 TJ | 10,784 | G2 | `quarry_benches_plus1` (-3.05 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PHYSICALLY_BLOCKED** | 21.4 yr | 23.7 / 26.5 yr | 93% | 0% | 0.01M m³ | 10.0 TJ | 11,368 | G2 | `quarry_benches_plus1` (-3.31 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 40.9 yr | 46.5 / 53.2 yr | 0% | 0% | 0.02M m³ | 7.4 TJ | 31,687 | G2, G5, G6, G7 | `working_days_plus10pct` (-3.69 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 65.5 yr | 75.6 / 88.4 yr | 0% | 0% | 0.02M m³ | 152.6 TJ | 15,055 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-21.19 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PHYSICALLY_BLOCKED** | 38.6 yr | 43.2 / 47.7 yr | 100% | 0% | 0.45M m³ | 10.7 TJ | 8,617 | G2 | `quarry_benches_plus1` (-4.93 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 42.0 yr | 48.4 / 54.2 yr | 0% | 0% | 0.52M m³ | 10.7 TJ | 10,966 | G2, G4, G6, G7 | `quarry_benches_plus1` (-5.21 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PHYSICALLY_BLOCKED** | 15.8 yr | 18.0 / 20.4 yr | 86% | 0% | 0.04M m³ | 7.4 TJ | 13,115 | G2 | `phase0_lanes_up_plus1` (-1.95 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **PHYSICALLY_BLOCKED** | 28.5 yr | 32.9 / 37.7 yr | 2% | 0% | 0.04M m³ | 13.1 TJ | 10,771 | G2, G6, G7 | `phase0_lanes_up_plus1` (-6.88 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Feasible region:** `0 / 2,000` points pass (`0.0%`)
- **Fastest passing build in sweep:** none passes
