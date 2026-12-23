# Phase 6 Cross-Site Validation Matrix (11 Monuments, Simulator v4.16)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v4.16 (Gates `G1–G7`, 2D Micro-DES, 10,000 correlated shock runs).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + Giza Temples + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.144 TJ | **CONDITIONAL** (16.1y / 100%) | **CONDITIONAL** (11.5y / 100%) | FAIL (G2) | **CONDITIONAL** (15.8y / 100%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | FAIL (G3) | **CONDITIONAL** (12.3y / 100%) | FAIL (G2) | **CONDITIONAL** (8.4y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | FAIL (G3,G7) | **CONDITIONAL** (25.8y / 14%) | FAIL (G2) | **CONDITIONAL** (15.7y / 100%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | FAIL (G3,G7) | **CONDITIONAL** (27.0y / 2%) | FAIL (G2) | **CONDITIONAL** (18.2y / 96%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | FAIL (G2,G3,G6,G7) | FAIL (G6,G7) | FAIL (G2) | FAIL (G2,G7) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 20 t | 2.171 TJ | FAIL (G3,G6,G7) | FAIL (G6,G7) | FAIL (G2) | **CONDITIONAL** (19.6y / 92%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 7 t | 0.147 TJ | FAIL (G3) | **CONDITIONAL** (18.3y / 97%) | FAIL (G2) | **CONDITIONAL** (5.3y / 100%) |
| `giza-khafre-temple` | 12.0 m | 38k m³ | 400 t | 0.006 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G2,G4,G5) | **CONDITIONAL** (1.6y / 100%) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.009 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G2,G4,G5) | **CONDITIONAL** (1.2y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | **CONDITIONAL** (0.4y / 100%) | FAIL (G4,G5) | FAIL (G2,G4) | **CONDITIONAL** (0.9y / 100%) |
| `cusco-sacsayhuaman` | 12.0 m | 52k m³ | 120 t | 0.007 TJ | **CONDITIONAL** (1.1y / 100%) | FAIL (G5) | FAIL (G2) | **CONDITIONAL** (1.1y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **CONDITIONAL** | 16.1 yr | 22.9 yr | 5,758 | 0.0 yr (stall 0.0) | G2 (MARGINAL, margin=+0.07 at z=47 m): Phase 'apex_lever_tier': levers work from steps only 0.53 m deep (the scaffolding this needs is not designed or charged) |
| `saqqara-djoser` | `D_iron_capstan` | **CONDITIONAL** | 15.8 yr | 22.1 yr | 4,012 | 0.0 yr (stall 0.0) | G7 (MARGINAL, margin=+0.42 at z=0 m): Main quarry 'saqqara_dry_moat': its volume was never measured, so its stone was not checked |
| `meidum-sneferu` | `A_attested_ramp` | **HARD_FAIL** | 14.9 yr | 20.5 yr | 6,929 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.73 at z=77 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.8 deg pyramid face (FoS=0.47 < 1.20); needs 28 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `meidum-sneferu` | `D_iron_capstan` | **CONDITIONAL** | 8.4 yr | 12.9 yr | 5,707 | 0.0 yr (stall 0.0) | G7 (MARGINAL, margin=+0.66 at z=0 m): Main quarry 'meidum_local_quarry': its volume was never measured, so its stone was not checked |
| `dashur-bent` | `A_attested_ramp` | **HARD_FAIL** | 28.4 yr | 37.0 yr | 8,837 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.66 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 48.0 deg pyramid face (FoS=0.54 < 1.20); needs 36 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-bent` | `D_iron_capstan` | **CONDITIONAL** | 15.7 yr | 22.1 yr | 6,918 | 0.0 yr (stall 0.0) | G7 (MARGINAL, margin=+0.42 at z=0 m): Main quarry 'dashur_local_quarry': its volume was never measured, so its stone was not checked |
| `dashur-red` | `A_attested_ramp` | **HARD_FAIL** | 29.9 yr | 38.5 yr | 9,172 | 0.0 yr (stall 0.0) | G3 (HARD_FAIL, margin=-0.56 at z=88 m): Phase 'upper_spiral_wrap': ramp body slides on the 43.4 deg pyramid face (FoS=0.64 < 1.20); needs 26 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `dashur-red` | `D_iron_capstan` | **CONDITIONAL** | 18.2 yr | 25.3 yr | 6,920 | 0.0 yr (stall 0.0) | G7 (MARGINAL, margin=+0.32 at z=0 m): Main quarry 'dashur_red_quarry': its volume was never measured, so its stone was not checked |
| `giza-khufu` | `A_attested_ramp` | **HARD_FAIL** | 49.7 yr | 65.3 yr | 11,795 | 7.1 yr (stall 0.0) | G7 (HARD_FAIL, margin=-0.84 at z=0 m): Coupled schedule (49.7 yr incl. 0.0 yr granite stall & 0.7 yr transitions) exceeds 27.0 yr limit |
| `giza-khufu` | `D_iron_capstan` | **HARD_FAIL** | 28.0 yr | 34.8 yr | 11,300 | 0.9 yr (stall 0.0) | G7 (HARD_FAIL, margin=-0.08 at z=0 m): Coupled schedule (28.0 yr incl. 0.0 yr granite stall & 0.3 yr transitions) exceeds 27.0 yr limit |
| `giza-khafre` | `A_attested_ramp` | **HARD_FAIL** | 41.0 yr | 56.8 yr | 10,857 | 3.3 yr (stall 1.1) | G3 (HARD_FAIL, margin=-0.75 at z=120 m): Phase 'upper_spiral_wrap': ramp body slides on the 53.1 deg pyramid face (FoS=0.45 < 1.20); needs 48 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-khafre` | `D_iron_capstan` | **CONDITIONAL** | 19.6 yr | 26.7 yr | 8,628 | 0.6 yr (stall 0.0) | G7 (MARGINAL, margin=+0.27 at z=0 m): Main quarry 'khafre_giza_quarry': its volume was never measured, so its stone was not checked |
| `giza-menkaure` | `A_attested_ramp` | **HARD_FAIL** | 21.9 yr | 29.4 yr | 5,713 | 17.1 yr (stall 12.9) | G3 (HARD_FAIL, margin=-0.72 at z=55 m): Phase 'upper_spiral_wrap': ramp body slides on the 51.3 deg pyramid face (FoS=0.48 < 1.20); needs 27 kPa of declared face_interface_cohesion_pa (stepped or keyed seating) |
| `giza-menkaure` | `D_iron_capstan` | **CONDITIONAL** | 5.3 yr | 8.4 yr | 4,899 | 2.9 yr (stall 0.0) | G3 (PASS, margin=+0.49 at z=0 m): Geotechnical & Gravity-Wall Stability |
| `giza-khafre-temple` | `A_attested_ramp` | **HARD_FAIL** | 2.1 yr | 5.1 yr | 7,409 | 0.6 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.81 at z=3 m): Megalith 'khafre_temple_400t_monoliths' lift requires 3185 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `giza-khafre-temple` | `D_iron_capstan` | **CONDITIONAL** | 1.6 yr | 4.5 yr | 4,222 | 0.1 yr (stall 0.0) | G5 (MARGINAL, margin=-0.47 at z=3 m): Megalith 'khafre_temple_400t_monoliths' capstan/gantry requires 904 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 1.4 yr | 4.3 yr | 11,793 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.10 at z=7 m): Megalith 'baalbek_trilithon' (800 t) derated rope FoS=0.40 < 1.50 (tension=3033 kN, derate=0.35x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **CONDITIONAL** | 1.2 yr | 4.1 yr | 3,519 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.31 at z=7 m): Megalith 'baalbek_trilithon' capstan/gantry requires 698 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **CONDITIONAL** | 0.4 yr | 3.2 yr | 9,910 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.42 at z=3 m): Megalith 'puma_punku_sandstone_slabs' lift requires 1043 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **CONDITIONAL** | 0.9 yr | 3.8 yr | 7,688 | 0.0 yr (stall 0.0) | G7 (MARGINAL, margin=+0.68 at z=0 m): Main quarry 'kimsachata_sandstone_quarry': its volume was never measured, so its stone was not checked |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **CONDITIONAL** | 1.1 yr | 4.0 yr | 5,299 | 0.0 yr (stall 0.0) | G5 (MARGINAL, margin=-0.40 at z=12 m): Phase 'lower_straight_ramp': requires 216 haulers per block, exceeding approach lane packing capacity (129) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **CONDITIONAL** | 1.1 yr | 3.9 yr | 4,087 | 0.0 yr (stall 0.0) | G7 (MARGINAL, margin=+0.84 at z=0 m): Main quarry 'sacsayhuaman_local_outcrop': its volume was never measured, so its stone was not checked |
