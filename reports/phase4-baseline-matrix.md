# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **PHYSICALLY_BLOCKED** | 128.6 yr | 149.6 / 171.5 yr | 0% | 0% | 22.30M m³ | 29.8 TJ | 14,385 | G2, G6, G7 | `phase0_lanes_up_plus1` (-28.08 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PHYSICALLY_BLOCKED** | 46.7 yr | 52.9 / 59.6 yr | 0% | 0% | 0.92M m³ | 10.1 TJ | 12,363 | G2, G3, G6, G7 | `working_days_plus10pct` (-4.16 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **PHYSICALLY_BLOCKED** | 44.4 yr | 58.9 / 69.6 yr | 0% | 0% | 0.17M m³ | 10.9 TJ | 13,020 | G2, G3, G6, G7 | `phase0_lanes_up_plus1` (-9.35 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PHYSICALLY_BLOCKED** | 34.1 yr | 43.8 / 51.9 yr | 0% | 0% | 0.30M m³ | 11.0 TJ | 11,772 | G2, G3, G6, G7 | `working_days_plus10pct` (-3.06 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **PHYSICALLY_BLOCKED** | 101.6 yr | 122.7 / 147.9 yr | 0% | 0% | 0.55M m³ | 11.0 TJ | 10,330 | G2, G3, G6, G7 | `working_days_plus10pct` (-9.21 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PHYSICALLY_BLOCKED** | 43.7 yr | 51.9 / 61.6 yr | 0% | 0% | 0.28M m³ | 10.9 TJ | 15,389 | G2, G6, G7 | `working_days_plus10pct` (-3.91 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **PHYSICALLY_BLOCKED** | 69.6 yr | 81.5 / 95.2 yr | 0% | 0% | 0.02M m³ | 9.6 TJ | 7,641 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-9.00 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **PHYSICALLY_BLOCKED** | 41.2 yr | 47.0 / 53.8 yr | 0% | 0% | 0.02M m³ | 9.6 TJ | 13,330 | G2, G6, G7 | `working_days_plus10pct` (-3.70 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **PHYSICALLY_BLOCKED** | 24.3 yr | 27.1 / 30.2 yr | 47% | 0% | 0.01M m³ | 11.3 TJ | 11,071 | G2 | `quarry_benches_plus1` (-2.72 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PHYSICALLY_BLOCKED** | 24.3 yr | 27.0 / 30.0 yr | 49% | 0% | 0.01M m³ | 11.4 TJ | 11,562 | G2 | `quarry_benches_plus1` (-2.99 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **PHYSICALLY_BLOCKED** | 41.1 yr | 46.8 / 53.5 yr | 0% | 0% | 0.02M m³ | 8.9 TJ | 32,138 | G2, G5, G6, G7 | `working_days_plus10pct` (-3.71 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **PHYSICALLY_BLOCKED** | 66.0 yr | 76.2 / 89.0 yr | 0% | 0% | 0.04M m³ | 154.3 TJ | 15,368 | G2, G4, G6, G7 | `phase0_lanes_up_plus1` (-21.34 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PHYSICALLY_BLOCKED** | 39.0 yr | 45.0 / 51.7 yr | 100% | 0% | 0.45M m³ | 9.2 TJ | 8,545 | G2 | `quarry_benches_plus1` (-4.07 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PHYSICALLY_BLOCKED** | 42.2 yr | 48.4 / 54.0 yr | 0% | 0% | 0.52M m³ | 9.2 TJ | 10,964 | G2, G4, G6, G7 | `quarry_benches_plus1` (-4.74 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PHYSICALLY_BLOCKED** | 16.0 yr | 18.2 / 20.6 yr | 84% | 0% | 0.04M m³ | 8.9 TJ | 13,558 | G2 | `phase0_lanes_up_plus1` (-1.92 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **PHYSICALLY_BLOCKED** | 28.8 yr | 33.1 / 37.9 yr | 2% | 0% | 0.04M m³ | 9.3 TJ | 8,508 | G2, G6, G7 | `phase0_lanes_up_plus1` (-6.82 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Feasible region:** `0 / 2,000` points pass (`0.0%`)
- **Fastest passing build in sweep:** none passes
