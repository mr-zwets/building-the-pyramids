# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 128.6 yr | 149.6 / 171.5 yr | 0% | 0% | 22.30M m³ | 29.8 TJ | 14,385 | G2, G6, G7 | `phase0_lanes_up_plus1` (-28.36 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PHYSICALLY_BLOCKED** | 45.2 yr | 51.9 / 60.3 yr | 0% | 0% | 0.92M m³ | 10.0 TJ | 12,310 | G2, G3, G6, G7 | `quarry_benches_plus1` (-4.22 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 41.8 yr | 56.8 / 69.3 yr | 0% | 0% | 0.17M m³ | 10.9 TJ | 12,322 | G2, G3, G6, G7 | `phase0_lanes_up_plus1` (-8.51 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PHYSICALLY_BLOCKED** | 33.2 yr | 41.5 / 50.3 yr | 0% | 0% | 0.30M m³ | 10.9 TJ | 11,533 | G2, G3, G6, G7 | `working_days_plus10pct` (-2.99 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 101.0 yr | 122.0 / 147.4 yr | 0% | 0% | 0.55M m³ | 11.0 TJ | 10,239 | G2, G3, G6, G7 | `working_days_plus10pct` (-9.15 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PHYSICALLY_BLOCKED** | 43.5 yr | 51.8 / 61.7 yr | 0% | 0% | 0.28M m³ | 10.9 TJ | 15,377 | G2, G6, G7 | `working_days_plus10pct` (-3.89 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 69.5 yr | 81.5 / 95.2 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 7,274 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-9.08 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **PHYSICALLY_BLOCKED** | 41.0 yr | 46.7 / 53.5 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 12,861 | G2, G6, G7 | `working_days_plus10pct` (-3.67 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 23.3 yr | 25.6 / 28.2 yr | 77% | 0% | 0.01M m³ | 9.9 TJ | 10,824 | G2 | `quarry_benches_plus1` (-3.05 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PHYSICALLY_BLOCKED** | 23.2 yr | 25.3 / 27.8 yr | 81% | 0% | 0.01M m³ | 10.0 TJ | 11,229 | G2 | `quarry_benches_plus1` (-3.32 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 40.9 yr | 46.5 / 53.2 yr | 0% | 0% | 0.02M m³ | 7.4 TJ | 31,837 | G2, G5, G6, G7 | `working_days_plus10pct` (-3.68 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 66.0 yr | 76.2 / 89.0 yr | 0% | 0% | 0.04M m³ | 152.6 TJ | 15,368 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-21.34 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PHYSICALLY_BLOCKED** | 39.0 yr | 44.9 / 51.7 yr | 100% | 0% | 0.45M m³ | 9.1 TJ | 8,525 | G2 | `quarry_benches_plus1` (-4.58 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 41.9 yr | 48.1 / 53.7 yr | 0% | 0% | 0.52M m³ | 9.1 TJ | 10,950 | G2, G4, G6, G7 | `quarry_benches_plus1` (-5.08 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PHYSICALLY_BLOCKED** | 15.8 yr | 18.0 / 20.3 yr | 87% | 0% | 0.04M m³ | 7.4 TJ | 13,169 | G2 | `phase0_lanes_up_plus1` (-1.95 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **PHYSICALLY_BLOCKED** | 28.5 yr | 32.9 / 37.7 yr | 2% | 0% | 0.04M m³ | 13.1 TJ | 10,170 | G2, G6, G7 | `phase0_lanes_up_plus1` (-6.89 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Feasible region:** `0 / 2,000` points pass (`0.0%`)
- **Fastest passing build in sweep:** none passes
