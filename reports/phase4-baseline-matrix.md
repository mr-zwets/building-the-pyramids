# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **HARD_FAIL** | 45.5 yr | 52.6 / 56.5 yr | 0% | 0% | 18.53M m³ | 22.5 TJ | 5,376 | G1, G2, G5, G6, G7 | `working_days_plus10pct` (-4.13 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PASS** | 20.4 yr | 31.8 / 36.6 yr | 5% | 67% | 0.75M m³ | 6.0 TJ | 5,173 | — | `phase0_lanes_up_plus1` (-3.12 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **HARD_FAIL** | 25.9 yr | 41.1 / 47.5 yr | 0% | 0% | 0.27M m³ | 4.4 TJ | 4,925 | G5 | `phase0_lanes_up_plus1` (-6.39 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PASS** | 19.6 yr | 30.9 / 35.8 yr | 9% | 67% | 0.35M m³ | 4.5 TJ | 5,063 | — | `phase0_lanes_up_plus1` (-3.17 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **HARD_FAIL** | 42.3 yr | 54.3 / 65.9 yr | 0% | 0% | 0.37M m³ | 6.7 TJ | 4,917 | G6, G7 | `working_days_plus10pct` (-3.82 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** | 16.1 yr | 28.2 / 32.6 yr | 28% | 100% | 0.37M m³ | 6.7 TJ | 7,557 | — | `working_days_plus10pct` (-1.44 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **HARD_FAIL** | 37.7 yr | 51.6 / 59.7 yr | 0% | 0% | 0.01M m³ | 2.7 TJ | 4,234 | G6, G7 | `phase0_lanes_up_plus1` (-7.52 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **PASS** | 17.1 yr | 22.3 / 26.2 yr | 94% | 100% | 0.01M m³ | 2.7 TJ | 7,126 | — | `phase0_lanes_up_plus1` (-2.37 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **HARD_FAIL** | 21.7 yr | 29.0 / 33.5 yr | 21% | 0% | 0.00M m³ | 4.8 TJ | 4,835 | G5 | `phase0_lanes_up_plus1` (-5.84 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** | 21.0 yr | 28.3 / 32.7 yr | 28% | 67% | 0.00M m³ | 4.8 TJ | 4,835 | — | `phase0_lanes_up_plus1` (-5.84 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **HARD_FAIL** | 25.6 yr | 31.4 / 36.4 yr | 8% | 0% | 0.01M m³ | 2.3 TJ | 4,408 | G4, G5 | `working_days_plus10pct` (-2.32 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **HARD_FAIL** | 64.4 yr | 79.7 / 92.5 yr | 0% | 0% | 0.01M m³ | 22.8 TJ | 4,068 | G4, G5, G6, G7 | `phase0_lanes_up_plus1` (-21.01 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PASS** | 27.8 yr | 33.7 / 38.5 yr | 100% | 100% | 0.67M m³ | 5.0 TJ | 5,160 | — | `phase0_lanes_up_plus1` (-6.02 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PASS** | 21.4 yr | 28.6 / 32.9 yr | 22% | 67% | 0.73M m³ | 4.9 TJ | 5,148 | — | `phase0_lanes_up_plus1` (-3.09 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** | 8.0 yr | 10.8 / 13.5 yr | 100% | 100% | 0.01M m³ | 2.3 TJ | 8,795 | — | `working_days_plus10pct` (-0.72 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **HARD_FAIL** | 15.2 yr | 20.6 / 24.4 yr | 98% | 0% | 0.01M m³ | 2.7 TJ | 6,551 | G7 | `pessimistic_t3_corner` (-4.26 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`10-wildcard-novel-cradle`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`1.15 s`** (0.57 ms/point single-threaded)
- **Feasible region:** `886 / 2,000` points pass (`44.3%`)
- **Fastest passing build in sweep:** `14.1` yr
