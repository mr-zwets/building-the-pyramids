# Phase 4 Comparative Baseline Matrix (Coupled Engine 1 + Engine 2 + Micro-DES + 100 Shocks)

Generated deterministically via `uv run pyramids phase4`.

## 1. Full Theory & Steelman Comparison (`giza-khufu`, Coupled `G1–G7`)

| Plan | Physics | Base | P50 / P90 | On-Time | T3 Surv. | Temp Fill | Energy | Headcount | Failing Gates | Top Shadow-Price Lever | Concordance |
|---|---|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| `01-straight-ramp-full` | **HARD_FAIL** | 45.1 yr | 50.2 / 54.1 yr | 0% | 0% | 18.53M m³ | 22.5 TJ | 4,809 | G1, G2, G5, G6 | `working_days_plus10pct` (-4.10 yr) | `ATTESTED` |
| `02-hybrid-external-ramp` | **PASS** | 19.9 yr | 29.1 / 33.6 yr | 18% | 100% | 0.75M m³ | 6.0 TJ | 4,606 | — | `phase0_lanes_up_plus1` (-3.12 yr) | `ATTESTED` |
| `03-hatnub-steep-ramp` | **HARD_FAIL** | 25.4 yr | 37.8 / 44.0 yr | 0% | 0% | 0.27M m³ | 4.4 TJ | 4,358 | G5 | `phase0_lanes_up_plus1` (-6.40 yr) | `ATTESTED` |
| `03b-hatnub-plus-counterweight` | **PASS** | 19.0 yr | 28.1 / 32.8 yr | 29% | 100% | 0.35M m³ | 4.5 TJ | 4,496 | — | `phase0_lanes_up_plus1` (-3.18 yr) | `NOVEL_COMPATIBLE` |
| `04-houdin-internal-spiral` | **HARD_FAIL** | 41.7 yr | 50.5 / 61.6 yr | 0% | 0% | 0.37M m³ | 6.7 TJ | 4,350 | G6 | `working_days_plus10pct` (-3.79 yr) | `NOVEL_COMPATIBLE` |
| `04b-houdin-steelman-2shift` | **PASS** | 12.6 yr | 20.8 / 24.1 yr | 99% | 100% | 0.37M m³ | 6.7 TJ | 7,294 | — | `working_days_plus10pct` (-1.15 yr) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | **HARD_FAIL** | 37.3 yr | 48.1 / 55.8 yr | 0% | 0% | 0.01M m³ | 2.7 TJ | 3,667 | G6 | `phase0_lanes_up_plus1` (-7.52 yr) | `NOVEL_COMPATIBLE` |
| `05b-scheuring-steelman-4track` | **PASS** | 13.5 yr | 16.5 / 19.1 yr | 100% | 100% | 0.01M m³ | 2.7 TJ | 6,797 | — | `phase0_lanes_up_plus1` (-1.88 yr) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | **HARD_FAIL** | 21.4 yr | 26.6 / 30.9 yr | 54% | 0% | 0.00M m³ | 4.8 TJ | 4,268 | G5 | `phase0_lanes_up_plus1` (-5.85 yr) | `NOVEL_COMPATIBLE` |
| `06b-rosell-roig-steelman` | **PASS** | 20.7 yr | 25.8 / 30.1 yr | 65% | 100% | 0.00M m³ | 4.8 TJ | 4,268 | — | `phase0_lanes_up_plus1` (-5.85 yr) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | **HARD_FAIL** | 25.2 yr | 28.8 / 33.5 yr | 19% | 0% | 0.01M m³ | 2.3 TJ | 3,841 | G4, G5 | `working_days_plus10pct` (-2.29 yr) | `ATTESTED` |
| `08-water-lock-elevator` | **HARD_FAIL** | 64.1 yr | 74.6 / 86.8 yr | 0% | 0% | 0.01M m³ | 22.8 TJ | 3,501 | G4, G5, G6 | `phase0_lanes_up_plus1` (-21.00 yr) | `TENSIONED` |
| `09-green-sahara-elephants` | **PASS** | 27.2 yr | 32.5 / 36.9 yr | 100% | 100% | 0.67M m³ | 5.0 TJ | 4,593 | — | `phase0_lanes_up_plus1` (-6.02 yr) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **PASS** | 20.0 yr | 25.1 / 28.9 yr | 76% | 100% | 0.73M m³ | 4.9 TJ | 4,597 | — | `phase0_lanes_up_plus1` (-3.09 yr) | `NOVEL_COMPATIBLE` |
| `11-w3-ancient-high-tech-hybrid` | **PASS** | 7.7 yr | 9.6 / 11.0 yr | 100% | 100% | 0.01M m³ | 2.3 TJ | 7,866 | — | `quarry_benches_plus1` (-1.38 yr) | `TENSIONED` |
| `12-w4-cast-geopolymer-core` | **HARD_FAIL** | 14.8 yr | 18.8 / 21.8 yr | 100% | 0% | 0.01M m³ | 2.7 TJ | 5,039 | G7 | `pessimistic_t3_corner` (-4.26 yr) | `TENSIONED` |

## 2. 2,000-Point Coupled Phase-Diagram Sweep (`10-wildcard-novel-cradle`)

- **Points evaluated:** `2,000` (`workforce × shift_hours × working_days × quarry_benches`)
- **Wall-clock time:** **`1.11 s`** (0.56 ms/point single-threaded)
- **Feasible region:** `1,133 / 2,000` points pass (`56.7%`)
- **Fastest passing build in sweep:** `13.0` yr
