# Phase 6 Cross-Site Validation Matrix (11 Monuments, Simulator v4.16)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v4.16 (Gates `G1–G7`, 2D Micro-DES, 10,000 correlated shock runs).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + Giza Temples + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.144 TJ | **CONDITIONAL** (9.5y / 100%) | **CONDITIONAL** (7.3y / 100%) | FAIL (G2) | **CONDITIONAL** (15.2y / 99%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | FAIL (G3) | **CONDITIONAL** (11.3y / 100%) | FAIL (G2) | **CONDITIONAL** (8.2y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | FAIL (G3) | **CONDITIONAL** (23.2y / 43%) | FAIL (G2) | **CONDITIONAL** (15.3y / 99%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | FAIL (G3) | **CONDITIONAL** (24.5y / 24%) | FAIL (G2) | **CONDITIONAL** (17.8y / 92%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | FAIL (G2,G3,G6,G7) | FAIL (G6,G7) | FAIL (G2) | FAIL (G2,G7) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 20 t | 2.171 TJ | FAIL (G3,G6,G7) | FAIL (G6,G7) | FAIL (G2) | **CONDITIONAL** (19.2y / 88%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 7 t | 0.147 TJ | FAIL (G3) | **CONDITIONAL** (18.4y / 97%) | FAIL (G2) | **CONDITIONAL** (6.2y / 100%) |
| `giza-khafre-temple` | 12.0 m | 38k m³ | 400 t | 0.006 TJ | FAIL (G4,G5) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (1.6y / 100%) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.009 TJ | FAIL (G4,G5) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (1.2y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | **CONDITIONAL** (0.4y / 100%) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (0.9y / 100%) |
| `cusco-sacsayhuaman` | 12.0 m | 52k m³ | 120 t | 0.007 TJ | **CONDITIONAL** (1.1y / 100%) | **CONDITIONAL** (1.0y / 100%) | FAIL (G2) | **CONDITIONAL** (1.1y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **CONDITIONAL** | 9.5 yr | 14.5 yr | 6,174 | 0.0 yr (stall 0.0) | G2 (MARGINAL, margin=+0.07 at z=47 m): Phase 'apex_lever_tier': levers work from steps only 0.53 m deep near the top (the scaffolding this needs is not designed or charged) |
| `saqqara-djoser` | `D_iron_capstan` | **CONDITIONAL** | 15.2 yr | 22.6 yr | 3,976 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.44 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `meidum-sneferu` | `A_attested_ramp` | **HARD_FAIL** | 13.1 yr | 18.7 yr | 6,840 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.73 at z=77 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.8 deg pyramid face (FoS=0.47 < 1.20); needs 28 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `meidum-sneferu` | `D_iron_capstan` | **CONDITIONAL** | 8.2 yr | 12.7 yr | 5,732 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.66 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `dashur-bent` | `A_attested_ramp` | **HARD_FAIL** | 24.1 yr | 30.7 yr | 8,716 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.66 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 48.0 deg pyramid face (FoS=0.54 < 1.20); needs 36 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-bent` | `D_iron_capstan` | **CONDITIONAL** | 15.3 yr | 22.7 yr | 6,889 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.43 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `dashur-red` | `A_attested_ramp` | **HARD_FAIL** | 25.6 yr | 32.6 yr | 9,048 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.56 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 43.4 deg pyramid face (FoS=0.64 < 1.20); needs 26 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-red` | `D_iron_capstan` | **CONDITIONAL** | 17.8 yr | 26.5 yr | 6,900 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.34 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `giza-khufu` | `A_attested_ramp` | **HARD_FAIL** | 43.6 yr | 57.2 yr | 11,929 | 7.1 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.73 at z=124 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.8 deg pyramid face (FoS=0.47 < 1.20); needs 46 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-khufu` | `D_iron_capstan` | **HARD_FAIL** | 27.6 yr | 35.3 yr | 11,060 | 0.9 yr (stall 0.0) | G7 (HARD_FAIL, margin=-0.08 at z=0 m): Coupled schedule (27.6 yr incl. 0.0 yr granite stall & 0.3 yr transitions) exceeds 27.0 yr limit |
| `giza-khafre` | `A_attested_ramp` | **HARD_FAIL** | 35.8 yr | 47.8 yr | 10,714 | 3.3 yr (stall 1.1) | G3 (HARD_FAIL, margin=-0.75 at z=120 m): Phase 'upper_spiral_wrap': ramp body slides on the 53.1 deg pyramid face (FoS=0.45 < 1.20); needs 48 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-khafre` | `D_iron_capstan` | **CONDITIONAL** | 19.2 yr | 27.5 yr | 8,613 | 0.6 yr (stall 0.0) | G7 (PASS, margin=+0.29 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `giza-menkaure` | `A_attested_ramp` | **HARD_FAIL** | 21.0 yr | 28.6 yr | 5,549 | 17.1 yr (stall 12.6) | G3 (HARD_FAIL, margin=-0.72 at z=55 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.3 deg pyramid face (FoS=0.48 < 1.20); needs 27 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-menkaure` | `D_iron_capstan` | **CONDITIONAL** | 6.2 yr | 9.2 yr | 4,784 | 2.9 yr (stall 0.0) | G3 (PASS, margin=+0.49 at z=0 m): Geotechnical & Gravity-Wall Stability |
| `giza-khafre-temple` | `A_attested_ramp` | **HARD_FAIL** | 2.1 yr | 5.1 yr | 7,409 | 0.6 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.81 at z=3 m): Megalith 'khafre_temple_400t_monoliths' lift requires 3185 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `giza-khafre-temple` | `D_iron_capstan` | **CONDITIONAL** | 1.6 yr | 4.5 yr | 4,222 | 0.1 yr (stall 0.0) | G5 (MARGINAL, margin=-0.47 at z=3 m): Megalith 'khafre_temple_400t_monoliths' capstan/gantry requires 904 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 1.4 yr | 4.3 yr | 11,793 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.10 at z=7 m): Megalith 'baalbek_trilithon' (800 t) derated rope FoS=0.40 < 1.50 (tension=3033 kN, derate=0.35x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **CONDITIONAL** | 1.2 yr | 4.1 yr | 3,510 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.31 at z=7 m): Megalith 'baalbek_trilithon' capstan/gantry requires 698 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **CONDITIONAL** | 0.4 yr | 3.2 yr | 9,910 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.42 at z=3 m): Megalith 'puma_punku_sandstone_slabs' lift requires 1043 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **CONDITIONAL** | 0.9 yr | 3.8 yr | 7,688 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.68 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **CONDITIONAL** | 1.1 yr | 4.0 yr | 5,299 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.40 at z=12 m): Phase 'lower_straight_ramp': requires 216 haulers per block, exceeding approach lane packing capacity (129) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **CONDITIONAL** | 1.1 yr | 3.9 yr | 4,082 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.84 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
