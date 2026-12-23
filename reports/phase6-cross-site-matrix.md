# Phase 6 Cross-Site Validation Matrix (11 Monuments, Simulator v4.11)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v4.11 (Gates `G1–G7`, 2D Micro-DES, 100 correlated shocks).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + Giza Temples + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.144 TJ | **CONDITIONAL** (9.0y / 100%) | **CONDITIONAL** (8.5y / 100%) | FAIL (G2) | **CONDITIONAL** (17.3y / 98%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | FAIL (G3) | **CONDITIONAL** (8.0y / 100%) | FAIL (G2) | **CONDITIONAL** (9.0y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | FAIL (G3) | **CONDITIONAL** (18.0y / 94%) | FAIL (G2) | **CONDITIONAL** (16.6y / 98%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | FAIL (G3) | **CONDITIONAL** (19.2y / 80%) | FAIL (G2) | **CONDITIONAL** (19.0y / 85%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | FAIL (G2,G3,G6,G7) | FAIL (G6,G7) | FAIL (G2) | FAIL (G2) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 20 t | 2.171 TJ | FAIL (G3) | FAIL (G6,G7) | FAIL (G2) | **CONDITIONAL** (20.1y / 78%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 7 t | 0.147 TJ | FAIL (G3) | **CONDITIONAL** (18.1y / 99%) | FAIL (G2) | **CONDITIONAL** (6.2y / 100%) |
| `giza-khafre-temple` | 12.0 m | 38k m³ | 400 t | 0.006 TJ | FAIL (G4,G5) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (2.0y / 100%) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.009 TJ | FAIL (G4,G5) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (1.7y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | **CONDITIONAL** (0.5y / 100%) | FAIL (G4) | FAIL (G2,G4) | **CONDITIONAL** (1.1y / 100%) |
| `cusco-sacsayhuaman` | 12.0 m | 52k m³ | 120 t | 0.007 TJ | **CONDITIONAL** (1.6y / 100%) | **CONDITIONAL** (1.3y / 100%) | FAIL (G2) | **CONDITIONAL** (1.4y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **CONDITIONAL** | 9.0 yr | 13.8 yr | 5,351 | 0.0 yr (stall 0.0) | G2 (MARGINAL, margin=+0.07 at z=47 m): Phase 'apex_lever_tier': levers work from steps only 0.53 m deep near the top (the scaffolding this needs is not designed or charged) |
| `saqqara-djoser` | `D_iron_capstan` | **CONDITIONAL** | 17.3 yr | 25.0 yr | 3,081 | 0.0 yr (stall 0.0) | G6 (PASS, margin=+0.36 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `meidum-sneferu` | `A_attested_ramp` | **HARD_FAIL** | 8.9 yr | 12.8 yr | 8,126 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.73 at z=77 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.8 deg pyramid face (FoS=0.47 < 1.20); needs 28 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `meidum-sneferu` | `D_iron_capstan` | **CONDITIONAL** | 9.0 yr | 13.6 yr | 4,686 | 0.0 yr (stall 0.0) | G6 (PASS, margin=+0.67 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `dashur-bent` | `A_attested_ramp` | **HARD_FAIL** | 17.0 yr | 22.8 yr | 9,380 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.66 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 48.0 deg pyramid face (FoS=0.54 < 1.20); needs 36 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-bent` | `D_iron_capstan` | **CONDITIONAL** | 16.6 yr | 23.9 yr | 5,903 | 0.0 yr (stall 0.0) | G6 (PASS, margin=+0.39 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `dashur-red` | `A_attested_ramp` | **HARD_FAIL** | 18.5 yr | 25.0 yr | 9,457 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.56 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 43.4 deg pyramid face (FoS=0.64 < 1.20); needs 26 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-red` | `D_iron_capstan` | **CONDITIONAL** | 19.0 yr | 27.5 yr | 5,962 | 0.0 yr (stall 0.0) | G6 (PASS, margin=+0.29 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `giza-khufu` | `A_attested_ramp` | **HARD_FAIL** | 31.4 yr | 43.0 yr | 12,764 | 7.1 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.73 at z=124 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.8 deg pyramid face (FoS=0.47 < 1.20); needs 46 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-khufu` | `D_iron_capstan` | **HARD_FAIL** | 22.9 yr | 33.1 yr | 11,133 | 0.9 yr (stall 0.0) | G2 (HARD_FAIL, margin=+2.20 at z=124 m): Megalith 'arbuthnot_ceiling' incline run (769 m at z=61.5 m) overflows south plateau boundary (750 m) |
| `giza-khafre` | `A_attested_ramp` | **HARD_FAIL** | 25.9 yr | 36.5 yr | 11,168 | 3.3 yr (stall 0.1) | G3 (HARD_FAIL, margin=-0.75 at z=120 m): Phase 'upper_spiral_wrap': ramp body slides on the 53.1 deg pyramid face (FoS=0.45 < 1.20); needs 48 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-khafre` | `D_iron_capstan` | **CONDITIONAL** | 20.1 yr | 28.6 yr | 7,721 | 0.6 yr (stall 0.0) | G6 (PASS, margin=+0.26 at z=0 m): Discrete-Event Throughput, Kinematics & Monolith Gauntlet |
| `giza-menkaure` | `A_attested_ramp` | **HARD_FAIL** | 20.3 yr | 27.2 yr | 6,707 | 17.1 yr (stall 12.2) | G3 (HARD_FAIL, margin=-0.72 at z=55 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.3 deg pyramid face (FoS=0.48 < 1.20); needs 27 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-menkaure` | `D_iron_capstan` | **CONDITIONAL** | 6.2 yr | 9.8 yr | 4,328 | 2.9 yr (stall 0.0) | G3 (PASS, margin=+0.49 at z=0 m): Geotechnical & Gravity-Wall Stability |
| `giza-khafre-temple` | `A_attested_ramp` | **HARD_FAIL** | 2.7 yr | 6.1 yr | 6,806 | 0.6 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.81 at z=3 m): Megalith 'khafre_temple_400t_monoliths' lift requires 3185 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `giza-khafre-temple` | `D_iron_capstan` | **CONDITIONAL** | 2.0 yr | 5.3 yr | 3,721 | 0.1 yr (stall 0.0) | G5 (MARGINAL, margin=-0.47 at z=3 m): Megalith 'khafre_temple_400t_monoliths' capstan/gantry requires 904 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 2.0 yr | 5.4 yr | 11,224 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.10 at z=7 m): Megalith 'baalbek_trilithon' (800 t) derated rope FoS=0.40 < 1.50 (tension=3033 kN, derate=0.35x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **CONDITIONAL** | 1.7 yr | 5.0 yr | 4,038 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.31 at z=7 m): Megalith 'baalbek_trilithon' capstan/gantry requires 698 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **CONDITIONAL** | 0.5 yr | 3.9 yr | 10,626 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.42 at z=3 m): Megalith 'puma_punku_sandstone_slabs' lift requires 1043 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **CONDITIONAL** | 1.1 yr | 4.5 yr | 9,633 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.61 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **CONDITIONAL** | 1.6 yr | 4.9 yr | 4,989 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.40 at z=12 m): Phase 'lower_straight_ramp': requires 216 haulers per block, exceeding approach lane packing capacity (129) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **CONDITIONAL** | 1.4 yr | 4.8 yr | 4,533 | 0.0 yr (stall 0.0) | G7 (PASS, margin=+0.82 at z=0 m): Coupled Upstream Supply, Consumables & Macro-Logistics |
