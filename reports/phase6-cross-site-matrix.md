# Phase 6 Cross-Site Validation Matrix (11 Monuments, Simulator v2.5)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v2.5 (Gates `G1–G7`, 2D Micro-DES, 100 correlated shocks).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + Giza Temples + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.141 TJ | **PASS** (17.7y / 98%) | **PASS** (11.1y / 100%) | FAIL (G2) | **PASS** (13.4y / 98%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | **PASS** (12.5y / 100%) | **PASS** (7.6y / 100%) | FAIL (G2) | **PASS** (6.8y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | **PASS** (19.6y / 92%) | **PASS** (12.5y / 100%) | **PASS** (16.1y / 98%) | **PASS** (13.6y / 100%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | **PASS** (22.2y / 51%) | **PASS** (14.2y / 99%) | **PASS** (19.1y / 94%) | **PASS** (16.1y / 98%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | FAIL (G2,G6,G7) | **PASS** (17.2y / 83%) | FAIL (G5) | FAIL (G2) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 20 t | 2.171 TJ | **PASS** (24.2y / 23%) | **PASS** (15.6y / 98%) | **PASS** (19.2y / 94%) | **PASS** (16.9y / 98%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 7 t | 0.147 TJ | **PASS** (21.8y / 76%) | **PASS** (18.9y / 99%) | FAIL (G2) | **PASS** (5.2y / 100%) |
| `giza-khafre-temple` | 12.0 m | 38k m³ | 400 t | 0.006 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (1.4y / 100%) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.009 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (1.1y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | FAIL (G5) | FAIL (G4) | FAIL (G4) | **PASS** (0.4y / 100%) |
| `cusco-sacsayhuaman` | 12.0 m | 52k m³ | 120 t | 0.007 TJ | FAIL (G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (0.7y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **PASS** | 17.7 yr | 24.2 yr | 5,674 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `saqqara-djoser` | `D_iron_capstan` | **PASS** | 13.4 yr | 21.3 yr | 2,786 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `A_attested_ramp` | **PASS** | 12.5 yr | 17.5 yr | 8,056 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `D_iron_capstan` | **PASS** | 6.8 yr | 11.1 yr | 4,325 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `A_attested_ramp` | **PASS** | 19.6 yr | 26.8 yr | 11,814 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `D_iron_capstan` | **PASS** | 13.6 yr | 19.1 yr | 4,934 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `A_attested_ramp` | **PASS** | 22.2 yr | 30.1 yr | 12,131 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `D_iron_capstan` | **PASS** | 16.1 yr | 22.4 yr | 4,949 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `giza-khufu` | `A_attested_ramp` | **HARD_FAIL** | 30.0 yr | 40.6 yr | 15,638 | 7.1 yr (stall 0.0) | G6 (HARD_FAIL, margin=-0.11 at z=1 m): Total stacking + monolith + temp-works + transition duration (30.0 yr) exceeds plan limit (27.0 yr) |
| `giza-khufu` | `D_iron_capstan` | **HARD_FAIL** | 22.4 yr | 30.5 yr | 6,773 | 0.9 yr (stall 0.0) | G2 (HARD_FAIL, margin=+1.50 at z=129 m): Megalith 'arbuthnot_ceiling' incline run (769 m at z=61.5 m) overflows south plateau boundary (750 m) |
| `giza-khafre` | `A_attested_ramp` | **PASS** | 24.2 yr | 33.0 yr | 16,337 | 3.3 yr (stall 0.3) | All G1–G7 pass |
| `giza-khafre` | `D_iron_capstan` | **PASS** | 16.9 yr | 23.5 yr | 6,727 | 0.6 yr (stall 0.0) | All G1–G7 pass |
| `giza-menkaure` | `A_attested_ramp` | **PASS** | 21.8 yr | 28.6 yr | 5,948 | 17.1 yr (stall 11.8) | All G1–G7 pass |
| `giza-menkaure` | `D_iron_capstan` | **PASS** | 5.2 yr | 8.9 yr | 3,724 | 2.9 yr (stall 0.0) | All G1–G7 pass |
| `giza-khafre-temple` | `A_attested_ramp` | **HARD_FAIL** | 2.1 yr | 5.5 yr | 5,668 | 0.6 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.80 at z=3 m): Phase 'lower_straight_ramp': requires 205 haulers per block, exceeding approach lane packing capacity (92) |
| `giza-khafre-temple` | `D_iron_capstan` | **PASS** | 1.4 yr | 4.7 yr | 3,430 | 0.1 yr (stall 0.0) | All G1–G7 pass |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 1.5 yr | 4.8 yr | 8,352 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.04 at z=7 m): Megalith 'baalbek_trilithon' (800 t) derated rope FoS=0.46 < 1.50 (tension=3033 kN, derate=0.40x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **PASS** | 1.1 yr | 4.4 yr | 2,894 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **HARD_FAIL** | 0.4 yr | 3.8 yr | 2,124 | 0.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.40 at z=3 m): Megalith 'puma_punku_sandstone_slabs' lift requires 892 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (532) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **PASS** | 0.4 yr | 3.7 yr | 1,699 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **HARD_FAIL** | 1.0 yr | 4.3 yr | 3,651 | 0.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.35 at z=2 m): Phase 'lower_straight_ramp': requires 137 haulers per block, exceeding approach lane packing capacity (92) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **PASS** | 0.7 yr | 4.1 yr | 2,577 | 0.0 yr (stall 0.0) | All G1–G7 pass |
