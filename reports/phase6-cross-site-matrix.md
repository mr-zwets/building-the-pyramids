# Phase 6 Cross-Site Validation Matrix (10 Monuments, Simulator v2)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v2 (Gates `G1–G7`, 2D Micro-DES, 100 correlated shocks).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.141 TJ | **PASS** (15.8y / 98%) | **PASS** (10.3y / 100%) | **PASS** (16.2y / 98%) | **PASS** (19.4y / 54%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | **PASS** (9.2y / 100%) | **PASS** (6.6y / 100%) | **PASS** (8.2y / 100%) | **PASS** (9.9y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | **PASS** (16.2y / 98%) | **PASS** (11.9y / 100%) | **PASS** (16.1y / 98%) | **PASS** (20.0y / 89%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | **PASS** (18.8y / 94%) | **PASS** (13.5y / 99%) | **PASS** (19.1y / 94%) | **PASS** (23.7y / 37%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | **PASS** (21.7y / 47%) | **PASS** (16.9y / 94%) | **PASS** (21.0y / 75%) | FAIL (G6,G7) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 22 t | 2.171 TJ | FAIL (G7) | **PASS** (26.6y / 2%) | FAIL (G7) | **PASS** (25.4y / 20%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 18 t | 0.146 TJ | FAIL (G7) | FAIL (G7) | FAIL (G7) | **PASS** (6.6y / 100%) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.015 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (1.1y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | FAIL (G5) | FAIL (G4) | FAIL (G4) | **PASS** (0.8y / 100%) |
| `cusco-sacsayhuaman` | 18.0 m | 68k m³ | 125 t | 0.028 TJ | FAIL (G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (1.0y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **PASS** | 15.8 yr | 21.8 yr | 2,962 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `saqqara-djoser` | `D_iron_capstan` | **PASS** | 19.4 yr | 30.5 yr | 1,962 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `A_attested_ramp` | **PASS** | 9.2 yr | 13.8 yr | 4,990 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `D_iron_capstan` | **PASS** | 9.9 yr | 14.3 yr | 2,883 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `A_attested_ramp` | **PASS** | 16.2 yr | 22.4 yr | 5,639 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `D_iron_capstan` | **PASS** | 20.0 yr | 27.1 yr | 3,276 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `A_attested_ramp` | **PASS** | 18.8 yr | 26.1 yr | 5,630 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `D_iron_capstan` | **PASS** | 23.7 yr | 31.9 yr | 3,366 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `giza-khufu` | `A_attested_ramp` | **PASS** | 21.7 yr | 31.0 yr | 7,827 | 7.1 yr (stall 0.0) | All G1–G7 pass |
| `giza-khufu` | `D_iron_capstan` | **HARD_FAIL** | 28.2 yr | 38.7 yr | 5,429 | 0.3 yr (stall 0.0) | G6 (HARD_FAIL, margin=-0.04 at z=1 m): Total stacking + monolith + temp-works + transition duration (28.2 yr) exceeds plan limit (27.0 yr) |
| `giza-khafre` | `A_attested_ramp` | **HARD_FAIL** | 32.5 yr | 43.2 yr | 7,510 | 15.3 yr (stall 12.5) | G7 (HARD_FAIL, margin=-0.21 at z=0 m): Coupled schedule (32.6 yr incl. 12.5 yr granite stall & 0.3 yr transitions) exceeds 27.0 yr limit |
| `giza-khafre` | `D_iron_capstan` | **PASS** | 25.4 yr | 34.2 yr | 5,605 | 0.7 yr (stall 0.0) | All G1–G7 pass |
| `giza-menkaure` | `A_attested_ramp` | **HARD_FAIL** | 45.2 yr | 59.2 yr | 4,546 | 37.3 yr (stall 35.0) | G7 (HARD_FAIL, margin=-0.67 at z=0 m): Coupled schedule (45.2 yr incl. 35.0 yr granite stall & 0.3 yr transitions) exceeds 27.0 yr limit |
| `giza-menkaure` | `D_iron_capstan` | **PASS** | 6.6 yr | 10.3 yr | 4,064 | 1.8 yr (stall 0.0) | All G1–G7 pass |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 1.4 yr | 4.8 yr | 4,652 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.04 at z=7 m): Megalith (800 t) derated rope FoS=0.46 < 1.50 (tension=3030 kN, derate=0.40x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **PASS** | 1.1 yr | 4.4 yr | 2,157 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **HARD_FAIL** | 0.8 yr | 4.2 yr | 2,339 | 2.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.40 at z=3 m): Megalith lift requires 892 haulers on grade 0.09, exceeding 12.0 m corridor capacity (532) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **PASS** | 0.8 yr | 4.1 yr | 2,884 | 0.1 yr (stall 0.0) | All G1–G7 pass |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **HARD_FAIL** | 1.4 yr | 4.8 yr | 4,781 | 0.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.40 at z=18 m): Phase 'lower_straight_ramp': requires 164 haulers per block, exceeding approach lane packing capacity (98) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **PASS** | 1.0 yr | 4.3 yr | 2,278 | 0.0 yr (stall 0.0) | All G1–G7 pass |
