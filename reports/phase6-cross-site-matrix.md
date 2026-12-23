# Phase 6 Cross-Site Validation Matrix (11 Monuments, Simulator v4.16)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v4.16 (Gates `G1–G7`, 2D Micro-DES, 10,000 correlated shock runs).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + Giza Temples + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.144 TJ | **CONDITIONAL** (9.4y / 100%) | **CONDITIONAL** (7.2y / 100%) | FAIL (G2) | **CONDITIONAL** (15.2y / 99%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | FAIL (G3) | **CONDITIONAL** (11.2y / 100%) | FAIL (G2) | **CONDITIONAL** (8.1y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | FAIL (G3) | **CONDITIONAL** (23.1y / 51%) | FAIL (G2) | **CONDITIONAL** (15.2y / 99%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | FAIL (G3) | **CONDITIONAL** (24.3y / 31%) | FAIL (G2) | **CONDITIONAL** (17.7y / 94%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | FAIL (G2,G3,G6,G7) | FAIL (G6,G7) | FAIL (G2) | FAIL (G2,G7) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 20 t | 2.171 TJ | FAIL (G3,G6,G7) | FAIL (G6,G7) | FAIL (G2) | **CONDITIONAL** (19.0y / 89%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 7 t | 0.147 TJ | FAIL (G3) | **CONDITIONAL** (19.0y / 96%) | FAIL (G2) | **CONDITIONAL** (6.2y / 100%) |
| `giza-khafre-temple` | 12.0 m | 38k m³ | 400 t | 0.006 TJ | FAIL (G4,G5) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (1.6y / 100%) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.009 TJ | FAIL (G4,G5) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (1.2y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | **CONDITIONAL** (0.4y / 100%) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (0.9y / 100%) |
| `cusco-sacsayhuaman` | 12.0 m | 52k m³ | 120 t | 0.007 TJ | **CONDITIONAL** (1.1y / 100%) | **CONDITIONAL** (1.0y / 100%) | FAIL (G2) | **CONDITIONAL** (1.1y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **CONDITIONAL** | 9.4 yr | 14.0 yr | 6,455 | 0.0 yr (stall 0.0) | G2 (MARGINAL, margin=+0.07 at z=47 m): Phase 'apex_lever_tier': levers work from steps only 0.53 m deep near the top (the scaffolding this needs is not designed or charged) |
| `saqqara-djoser` | `D_iron_capstan` | **CONDITIONAL** | 15.2 yr | 22.5 yr | 3,985 | 0.0 yr (stall 0.0) | G6 (PASS, margin=+0.44 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `meidum-sneferu` | `A_attested_ramp` | **HARD_FAIL** | 13.0 yr | 17.0 yr | 7,147 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.73 at z=77 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.8 deg pyramid face (FoS=0.47 < 1.20); needs 28 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `meidum-sneferu` | `D_iron_capstan` | **CONDITIONAL** | 8.1 yr | 12.6 yr | 5,797 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.65 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `dashur-bent` | `A_attested_ramp` | **HARD_FAIL** | 23.9 yr | 29.7 yr | 8,799 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.66 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 48.0 deg pyramid face (FoS=0.54 < 1.20); needs 36 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-bent` | `D_iron_capstan` | **CONDITIONAL** | 15.2 yr | 22.6 yr | 6,938 | 0.0 yr (stall 0.0) | G6 (PASS, margin=+0.44 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `dashur-red` | `A_attested_ramp` | **HARD_FAIL** | 25.4 yr | 31.4 yr | 9,134 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.56 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 43.4 deg pyramid face (FoS=0.64 < 1.20); needs 26 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-red` | `D_iron_capstan` | **CONDITIONAL** | 17.7 yr | 26.1 yr | 7,036 | 0.0 yr (stall 0.0) | G6 (PASS, margin=+0.35 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `giza-khufu` | `A_attested_ramp` | **HARD_FAIL** | 43.3 yr | 55.2 yr | 12,061 | 7.1 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.73 at z=124 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.8 deg pyramid face (FoS=0.47 < 1.20); needs 46 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-khufu` | `D_iron_capstan` | **HARD_FAIL** | 27.5 yr | 34.5 yr | 11,336 | 0.9 yr (stall 0.0) | G7 (HARD_FAIL, margin=-0.08 at z=0 m): Coupled schedule (27.5 yr incl. 0.0 yr granite stall & 0.3 yr transitions) exceeds 27.0 yr limit |
| `giza-khafre` | `A_attested_ramp` | **HARD_FAIL** | 35.5 yr | 46.0 yr | 10,895 | 3.3 yr (stall 1.1) | G3 (HARD_FAIL, margin=-0.75 at z=120 m): Phase 'upper_spiral_wrap': ramp body slides on the 53.1 deg pyramid face (FoS=0.45 < 1.20); needs 48 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-khafre` | `D_iron_capstan` | **CONDITIONAL** | 19.0 yr | 27.3 yr | 8,685 | 0.6 yr (stall 0.0) | G7 (PASS, margin=+0.30 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `giza-menkaure` | `A_attested_ramp` | **HARD_FAIL** | 22.1 yr | 29.2 yr | 6,758 | 17.1 yr (stall 13.6) | G3 (HARD_FAIL, margin=-0.72 at z=55 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.3 deg pyramid face (FoS=0.48 < 1.20); needs 27 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-menkaure` | `D_iron_capstan` | **CONDITIONAL** | 6.2 yr | 9.2 yr | 4,882 | 2.9 yr (stall 0.0) | G3 (PASS, margin=+0.49 at z=0 m): Geotechnical & Gravity-Wall Stability |
| `giza-khafre-temple` | `A_attested_ramp` | **HARD_FAIL** | 2.1 yr | 5.1 yr | 7,409 | 0.6 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.81 at z=3 m): Megalith 'khafre_temple_400t_monoliths' lift requires 3185 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `giza-khafre-temple` | `D_iron_capstan` | **CONDITIONAL** | 1.6 yr | 4.5 yr | 4,222 | 0.1 yr (stall 0.0) | G5 (MARGINAL, margin=-0.47 at z=3 m): Megalith 'khafre_temple_400t_monoliths' capstan/gantry requires 904 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 1.4 yr | 4.3 yr | 11,793 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.10 at z=7 m): Megalith 'baalbek_trilithon' (800 t) derated rope FoS=0.40 < 1.50 (tension=3033 kN, derate=0.35x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **CONDITIONAL** | 1.2 yr | 4.1 yr | 3,983 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.31 at z=7 m): Megalith 'baalbek_trilithon' capstan/gantry requires 698 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **CONDITIONAL** | 0.4 yr | 3.2 yr | 9,910 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.42 at z=3 m): Megalith 'puma_punku_sandstone_slabs' lift requires 1043 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **CONDITIONAL** | 0.9 yr | 3.8 yr | 590 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.68 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **CONDITIONAL** | 1.1 yr | 4.0 yr | 5,299 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.40 at z=12 m): Phase 'lower_straight_ramp': requires 216 haulers per block, exceeding approach lane packing capacity (129) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **CONDITIONAL** | 1.1 yr | 3.9 yr | 4,212 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.83 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
