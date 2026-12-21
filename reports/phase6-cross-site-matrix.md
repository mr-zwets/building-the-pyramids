# Phase 6 Cross-Site Validation Matrix (11 Monuments, Simulator v3.3)

Generated deterministically via `uv run pyramids phase6`. Zero engine edits between sites: every monument plugs in purely via `evidence/sites/<site_id>/site.yaml` + `courses.csv` and is evaluated through Simulator v3.3 (Gates `G1–G7`, 2D Micro-DES, 100 correlated shocks).

## 1. Cross-Site Generalization Matrix (7 Egyptian Pyramids + Giza Temples + 3 Megalithic Stress Tests)

| Site ID | Height | Gross Vol. | Max Monolith | Gravity Floor | A: Bronze-Age Ramp | B: Houdin 2-Shift | C: Rosell Roig IER | D: Iron Capstan / Crane |
|---|---:|---:|---:|---:|---|---|---|---|
| `saqqara-djoser` | 62.5 m | 275k m³ | 0 t | 0.144 TJ | **PASS** (11.3y / 100%) | **PASS** (7.7y / 100%) | FAIL (G2) | **PASS** (13.4y / 98%) |
| `meidum-sneferu` | 91.7 m | 636k m³ | 0 t | 0.450 TJ | **PASS** (10.9y / 100%) | **PASS** (7.6y / 100%) | FAIL (G2) | **PASS** (6.8y / 100%) |
| `dashur-bent` | 104.7 m | 1,447k m³ | 0 t | 1.174 TJ | **PASS** (17.0y / 98%) | **PASS** (10.8y / 100%) | **PASS** (14.8y / 99%) | **PASS** (13.6y / 100%) |
| `dashur-red` | 105.0 m | 1,694k m³ | 0 t | 1.369 TJ | **PASS** (18.8y / 94%) | **PASS** (12.0y / 100%) | **PASS** (17.4y / 98%) | **PASS** (16.1y / 98%) |
| `giza-khufu` | 146.6 m | 2,593k m³ | 60 t | 2.740 TJ | FAIL (G2,G6,G7) | **PASS** (16.4y / 94%) | FAIL (G5) | FAIL (G2) |
| `giza-khafre` | 143.5 m | 2,216k m³ | 20 t | 2.171 TJ | **PASS** (23.5y / 27%) | **PASS** (14.6y / 98%) | **PASS** (18.4y / 98%) | **PASS** (16.9y / 98%) |
| `giza-menkaure` | 65.5 m | 233k m³ | 7 t | 0.147 TJ | **PASS** (21.8y / 76%) | **PASS** (18.9y / 99%) | FAIL (G2) | **PASS** (5.3y / 100%) |
| `giza-khafre-temple` | 12.0 m | 38k m³ | 400 t | 0.006 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G5) |
| `baalbek-trilithon` | 13.5 m | 57k m³ | 800 t | 0.009 TJ | FAIL (G4,G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (1.1y / 100%) |
| `tiwanaku-puma-punku` | 5.0 m | 45k m³ | 131 t | 0.002 TJ | FAIL (G5) | FAIL (G4) | FAIL (G4) | **PASS** (0.4y / 100%) |
| `cusco-sacsayhuaman` | 12.0 m | 52k m³ | 120 t | 0.007 TJ | FAIL (G5) | FAIL (G4,G5) | FAIL (G4,G5) | **PASS** (0.7y / 100%) |

## 2. Diagnostic Breakdown: Bronze-Age Ramp (A) vs. Iron/Mechanized Capstan (D)

| Site ID | Archetype | Verdict | Base | P90 | Headcount | Granite Prep (Stall) | Governing Bottleneck / Failure |
|---|---|---|---:|---:|---:|---|---|
| `saqqara-djoser` | `A_attested_ramp` | **PASS** | 11.3 yr | 16.0 yr | 6,662 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `saqqara-djoser` | `D_iron_capstan` | **PASS** | 13.4 yr | 21.3 yr | 3,053 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `A_attested_ramp` | **PASS** | 10.9 yr | 15.6 yr | 9,455 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `meidum-sneferu` | `D_iron_capstan` | **PASS** | 6.8 yr | 11.1 yr | 5,054 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `A_attested_ramp` | **PASS** | 17.0 yr | 23.4 yr | 13,788 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-bent` | `D_iron_capstan` | **PASS** | 13.6 yr | 19.1 yr | 5,893 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `A_attested_ramp` | **PASS** | 18.8 yr | 25.5 yr | 14,133 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `dashur-red` | `D_iron_capstan` | **PASS** | 16.1 yr | 22.4 yr | 5,857 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `giza-khufu` | `A_attested_ramp` | **HARD_FAIL** | 30.0 yr | 40.6 yr | 17,604 | 7.1 yr (stall 0.0) | G6 (HARD_FAIL, margin=-0.11 at z=1 m): Total stacking + monolith + temp-works + transition duration (30.0 yr) exceeds plan limit (27.0 yr) |
| `giza-khufu` | `D_iron_capstan` | **HARD_FAIL** | 23.5 yr | 31.7 yr | 8,172 | 0.9 yr (stall 0.0) | G2 (HARD_FAIL, margin=+1.50 at z=129 m): Megalith 'arbuthnot_ceiling' incline run (769 m at z=61.5 m) overflows south plateau boundary (750 m) |
| `giza-khafre` | `A_attested_ramp` | **PASS** | 23.5 yr | 32.1 yr | 18,253 | 3.3 yr (stall 0.3) | All G1–G7 pass |
| `giza-khafre` | `D_iron_capstan` | **PASS** | 16.9 yr | 23.5 yr | 7,682 | 0.6 yr (stall 0.0) | All G1–G7 pass |
| `giza-menkaure` | `A_attested_ramp` | **PASS** | 21.8 yr | 28.6 yr | 6,606 | 17.1 yr (stall 11.8) | All G1–G7 pass |
| `giza-menkaure` | `D_iron_capstan` | **PASS** | 5.3 yr | 8.9 yr | 4,221 | 2.9 yr (stall 0.0) | All G1–G7 pass |
| `giza-khafre-temple` | `A_attested_ramp` | **HARD_FAIL** | 2.1 yr | 5.5 yr | 6,251 | 0.6 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.78 at z=3 m): Phase 'lower_straight_ramp': requires 205 haulers per block, exceeding approach lane packing capacity (92) |
| `giza-khafre-temple` | `D_iron_capstan` | **HARD_FAIL** | 1.4 yr | 4.7 yr | 3,835 | 0.1 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.16 at z=3 m): Megalith 'khafre_temple_400t_monoliths' capstan/gantry requires 571 operators (MA=4.7x), exceeding workyard/workforce capacity (480) |
| `baalbek-trilithon` | `A_attested_ramp` | **HARD_FAIL** | 1.5 yr | 4.8 yr | 9,978 | 0.0 yr (stall 0.0) | G4 (HARD_FAIL, margin=-1.10 at z=7 m): Megalith 'baalbek_trilithon' (800 t) derated rope FoS=0.40 < 1.50 (tension=3033 kN, derate=0.35x across 20 ropes) |
| `baalbek-trilithon` | `D_iron_capstan` | **PASS** | 1.1 yr | 4.4 yr | 4,079 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `tiwanaku-puma-punku` | `A_attested_ramp` | **HARD_FAIL** | 0.4 yr | 3.8 yr | 10,389 | 0.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.33 at z=3 m): Megalith 'puma_punku_sandstone_slabs' lift requires 892 haulers on grade 0.085, exceeding 12.0 m / 20-rope corridor capacity (602) |
| `tiwanaku-puma-punku` | `D_iron_capstan` | **PASS** | 0.4 yr | 3.7 yr | 9,871 | 0.0 yr (stall 0.0) | All G1–G7 pass |
| `cusco-sacsayhuaman` | `A_attested_ramp` | **HARD_FAIL** | 1.0 yr | 4.3 yr | 5,095 | 0.0 yr (stall 0.0) | G5 (HARD_FAIL, margin=-0.33 at z=12 m): Phase 'lower_straight_ramp': requires 137 haulers per block, exceeding approach lane packing capacity (92) |
| `cusco-sacsayhuaman` | `D_iron_capstan` | **PASS** | 0.7 yr | 4.1 yr | 4,652 | 0.0 yr (stall 0.0) | All G1–G7 pass |
