# Phase 6 Cross-Site Validation Matrix (10 Monuments, Simulator v2)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v2 (Gates `G1–G7`, 2D Micro-DES, 100 correlated shocks).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.141 TJ | **PASS** (15.6y / 98%) | **PASS** (10.2y / 100%) | **PASS** (15.9y / 98%) | **PASS** (13.4y / 98%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | **PASS** (9.5y / 100%) | **PASS** (6.6y / 100%) | **PASS** (8.0y / 100%) | **PASS** (6.8y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | **PASS** (16.0y / 98%) | **PASS** (11.7y / 100%) | **PASS** (15.8y / 98%) | **PASS** (13.6y / 100%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | **PASS** (18.5y / 94%) | **PASS** (13.4y / 100%) | **PASS** (18.7y / 95%) | **PASS** (16.1y / 98%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | **PASS** (21.5y / 48%) | **PASS** (16.6y / 96%) | **PASS** (20.5y / 79%) | **PASS** (19.2y / 94%) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 20 t | 2.171 TJ | **PASS** (19.3y / 86%) | **PASS** (14.9y / 98%) | **PASS** (18.9y / 95%) | **PASS** (16.9y / 98%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 7 t | 0.147 TJ | **PASS** (20.6y / 87%) | **PASS** (17.9y / 99%) | **PASS** (18.0y / 99%) | **PASS** (5.2y / 100%) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.009 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (1.1y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | FAIL (G5) | FAIL (G4) | FAIL (G4) | **PASS** (0.4y / 100%) |
| `cusco-sacsayhuaman` | 12.0 m | 52k m³ | 120 t | 0.007 TJ | FAIL (G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (0.7y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **PASS** | 15.6 yr | 21.5 yr | 2,992 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `saqqara-djoser` | `D_iron_capstan` | **PASS** | 13.4 yr | 21.1 yr | 2,249 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `A_attested_ramp` | **PASS** | 9.5 yr | 13.7 yr | 4,983 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `D_iron_capstan` | **PASS** | 6.8 yr | 11.0 yr | 3,634 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `A_attested_ramp` | **PASS** | 16.0 yr | 22.1 yr | 5,712 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `D_iron_capstan` | **PASS** | 13.6 yr | 19.0 yr | 4,126 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `A_attested_ramp` | **PASS** | 18.5 yr | 25.7 yr | 5,697 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `D_iron_capstan` | **PASS** | 16.1 yr | 22.1 yr | 4,172 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `giza-khufu` | `A_attested_ramp` | **PASS** | 21.5 yr | 30.6 yr | 7,930 | 7.1 yr (stall 0.0) | All G1–G7 pass |
| `giza-khufu` | `D_iron_capstan` | **PASS** | 19.2 yr | 26.1 yr | 6,490 | 0.3 yr (stall 0.0) | All G1–G7 pass |
| `giza-khafre` | `A_attested_ramp` | **PASS** | 19.3 yr | 27.1 yr | 7,986 | 3.3 yr (stall 0.5) | All G1–G7 pass |
| `giza-khafre` | `D_iron_capstan` | **PASS** | 16.9 yr | 23.3 yr | 6,694 | 0.2 yr (stall 0.0) | All G1–G7 pass |
| `giza-menkaure` | `A_attested_ramp` | **PASS** | 20.6 yr | 27.5 yr | 4,320 | 17.1 yr (stall 11.8) | All G1–G7 pass |
| `giza-menkaure` | `D_iron_capstan` | **PASS** | 5.2 yr | 8.8 yr | 4,068 | 1.1 yr (stall 0.0) | All G1–G7 pass |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 1.4 yr | 4.8 yr | 4,725 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.04 at z=7 m): Megalith 'baalbek_trilithon' (800 t) derated rope FoS=0.46 < 1.50 (tension=3033 kN, derate=0.40x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **PASS** | 1.1 yr | 4.4 yr | 2,691 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **HARD_FAIL** | 0.4 yr | 3.8 yr | 1,602 | 0.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.40 at z=3 m): Megalith 'puma_punku_sandstone_slabs' lift requires 892 haulers on grade 0.085, exceeding 12.0 m corridor capacity (532) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **PASS** | 0.4 yr | 3.8 yr | 1,478 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **HARD_FAIL** | 1.0 yr | 4.3 yr | 3,528 | 0.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.35 at z=2 m): Phase 'lower_straight_ramp': requires 137 haulers per block, exceeding approach lane packing capacity (92) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **PASS** | 0.7 yr | 4.1 yr | 2,366 | 0.0 yr (stall 0.0) | All G1–G7 pass |
