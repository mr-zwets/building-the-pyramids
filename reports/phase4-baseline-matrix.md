# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 128.6 yr | 149.6 / 171.5 yr | 0% | 0% | 22.30M m³ | 29.8 TJ | 14,385 | G2, G6, G7 | `phase0_lanes_up_plus1` (-28.36 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PHYSICALLY_BLOCKED** | 46.4 yr | 53.1 / 61.9 yr | 0% | 0% | 0.92M m³ | 10.1 TJ | 12,353 | G2, G3, G6, G7 | `quarry_benches_plus1` (-4.27 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 41.8 yr | 56.8 / 69.3 yr | 0% | 0% | 0.17M m³ | 10.9 TJ | 12,327 | G2, G3, G6, G7 | `phase0_lanes_up_plus1` (-8.51 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PHYSICALLY_BLOCKED** | 33.2 yr | 41.5 / 50.3 yr | 0% | 0% | 0.30M m³ | 11.0 TJ | 11,539 | G2, G3, G6, G7 | `working_days_plus10pct` (-2.99 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 101.3 yr | 122.6 / 148.2 yr | 0% | 0% | 0.55M m³ | 11.0 TJ | 10,331 | G2, G3, G6, G7 | `working_days_plus10pct` (-9.18 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PHYSICALLY_BLOCKED** | 43.5 yr | 51.8 / 61.7 yr | 0% | 0% | 0.28M m³ | 10.9 TJ | 15,391 | G2, G6, G7 | `working_days_plus10pct` (-3.89 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 69.4 yr | 81.4 / 95.1 yr | 0% | 0% | 0.02M m³ | 9.1 TJ | 7,528 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-9.04 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **PHYSICALLY_BLOCKED** | 41.0 yr | 46.8 / 53.6 yr | 0% | 0% | 0.02M m³ | 9.1 TJ | 13,178 | G2, G6, G7 | `working_days_plus10pct` (-3.68 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 23.3 yr | 25.6 / 28.3 yr | 76% | 0% | 0.01M m³ | 11.0 TJ | 11,091 | G2 | `quarry_benches_plus1` (-3.02 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PHYSICALLY_BLOCKED** | 23.2 yr | 25.3 / 27.8 yr | 81% | 0% | 0.01M m³ | 11.2 TJ | 11,480 | G2 | `quarry_benches_plus1` (-3.33 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 40.9 yr | 46.5 / 53.2 yr | 0% | 0% | 0.02M m³ | 8.6 TJ | 32,080 | G2, G5, G6, G7 | `working_days_plus10pct` (-3.68 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 66.0 yr | 76.2 / 89.0 yr | 0% | 0% | 0.04M m³ | 153.7 TJ | 15,368 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-21.34 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PHYSICALLY_BLOCKED** | 38.6 yr | 44.1 / 50.6 yr | 100% | 0% | 0.45M m³ | 9.2 TJ | 8,569 | G2 | `quarry_benches_plus1` (-4.25 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 41.9 yr | 48.1 / 53.7 yr | 0% | 0% | 0.52M m³ | 9.2 TJ | 10,966 | G2, G4, G6, G7 | `quarry_benches_plus1` (-5.07 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PHYSICALLY_BLOCKED** | 15.8 yr | 17.9 / 20.3 yr | 87% | 0% | 0.04M m³ | 8.6 TJ | 13,547 | G2 | `phase0_lanes_up_plus1` (-1.93 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **PHYSICALLY_BLOCKED** | 28.5 yr | 32.9 / 37.7 yr | 2% | 0% | 0.04M m³ | 14.3 TJ | 10,575 | G2, G6, G7 | `phase0_lanes_up_plus1` (-6.87 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Feasible region:** `0 / 2,000` points pass (`0.0%`)
- **Fastest passing build in sweep:** none passes
