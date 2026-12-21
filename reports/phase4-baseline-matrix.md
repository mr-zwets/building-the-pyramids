# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **HARD_FAIL** | 95.5 yr | 103.6 / 111.5 yr | 0% | 0% | 22.64M m³ | 31.7 TJ | 13,949 | G1, G2, G5, G6, G7 | `working_days_plus10pct` (-8.68 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PASS** | 21.5 yr | 27.2 / 30.6 yr | 48% | 67% | 0.65M m³ | 11.6 TJ | 7,946 | — | `working_days_plus10pct` (-1.93 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **HARD_FAIL** | 26.7 yr | 32.4 / 37.2 yr | 2% | 0% | 0.52M m³ | 10.1 TJ | 6,778 | G5 | `phase0_lanes_up_plus1` (-6.19 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PASS** | 20.6 yr | 25.5 / 28.4 yr | 74% | 67% | 0.59M m³ | 10.1 TJ | 7,330 | — | `working_days_plus10pct` (-1.84 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **HARD_FAIL** | 42.0 yr | 49.6 / 58.6 yr | 0% | 0% | 0.42M m³ | 12.2 TJ | 7,119 | G3, G6, G7 | `working_days_plus10pct` (-3.78 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** | 16.6 yr | 22.5 / 25.2 yr | 97% | 67% | 0.56M m³ | 12.2 TJ | 13,423 | — | `working_days_plus10pct` (-1.48 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **HARD_FAIL** | 66.5 yr | 78.9 / 90.9 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 4,669 | G4, G6, G7 | `phase0_lanes_up_plus1` (-9.58 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **HARD_FAIL** | 33.2 yr | 39.1 / 45.0 yr | 0% | 0% | 0.02M m³ | 8.0 TJ | 8,832 | G6, G7 | `phase0_lanes_up_plus1` (-3.03 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **HARD_FAIL** | 21.1 yr | 25.6 / 28.4 yr | 74% | 0% | 0.01M m³ | 9.9 TJ | 6,914 | G5 | `phase0_lanes_up_plus1` (-5.45 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** | 20.5 yr | 25.0 / 27.8 yr | 79% | 67% | 0.01M m³ | 9.9 TJ | 6,934 | — | `phase0_lanes_up_plus1` (-5.44 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **HARD_FAIL** | 25.5 yr | 29.9 / 34.3 yr | 21% | 0% | 0.02M m³ | 7.4 TJ | 5,313 | G4, G5 | `working_days_plus10pct` (-2.32 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **HARD_FAIL** | 64.3 yr | 74.3 / 85.7 yr | 0% | 0% | 0.02M m³ | 27.9 TJ | 4,222 | G4, G5, G6, G7 | `phase0_lanes_up_plus1` (-20.99 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PASS** | 28.1 yr | 31.4 / 35.0 yr | 100% | 67% | 1.17M m³ | 10.8 TJ | 6,886 | — | `phase0_lanes_up_plus1` (-3.17 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **HARD_FAIL** | 34.8 yr | 40.1 / 45.8 yr | 0% | 0% | 1.23M m³ | 10.6 TJ | 7,015 | G6, G7 | `working_days_plus10pct` (-3.11 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** | 10.1 yr | 12.8 / 14.9 yr | 99% | 67% | 0.02M m³ | 7.4 TJ | 10,934 | — | `working_days_plus10pct` (-0.92 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **HARD_FAIL** | 15.1 yr | 16.7 / 19.4 yr | 100% | 0% | 0.02M m³ | 7.8 TJ | 7,900 | G7 | `quarry_benches_plus1` (-3.64 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`04b-houdin-steelman-2shift`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`1.59 s`** (0.80 ms/point single-threaded)
- **Feasible region:** `1,297 / 2,000` points pass (`64.8%`)
- **Fastest passing build in sweep:** `11.49` yr
