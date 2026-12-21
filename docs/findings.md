# Findings Log

Dated findings from closed-form bounds and simulation runs that refine what we believe about
Khufu's construction bottlenecks. Every entry states the exact commands and inputs that produced it.

---

## 2026-12-21 — Phase 0 Closed-Form Bounds, Engine 1 Benchmark & Labor/Calendar Margins

**Reproduction commands:**
```bash
uv run pyramids bounds
uv run pyramids benchmark
uv run pyramids eval plans/baselines/10-wildcard-novel-cradle.yaml
uv run pyramids sensitivity
```

**Dataset & Config:** `evidence/sites/giza-khufu/` (E1 anchored to Petrie 1883, Cole 1925, Goyon
1978, Dash 2015, Lehner 1985), `evidence/primitives.yaml` (Fall et al. 2014, Stocks 2003, ASTM
C880, Wood Database), `supply_mode="infinite_base"`, central T3 primitives.

### 1. Datum-Split Gravity Energy Floor (Correcting Single-Datum Estimates)
- Coupled volume identity (`V_gross = 2.593M m³`, central `10%` bedrock knoll + `8%` voids) yields
  **`2.13M m³` / `4.97 Mt` of actually lifted masonry** (range `4.79–4.97 Mt`).
- Gravitational potential energy above pyramid base ($z = 0$) is **`1.95 TJ`** (`1.85–1.97 TJ`),
  *but* lifting local core stone out of the depressed Giza Main Quarry (`~15 m` avg depth) adds
  **`+0.70 TJ`** and lifting Tura casing + Aswan granite up the `43.5 m` Nile escarpment adds
  **`+0.09 TJ`** — raising the true stone gravity floor to **`2.74 TJ`** before friction or
  temporary earthworks.

### 2. Straight Ramp Volume Explosion & South Plateau Boundary Pinch
- A full-height straight south ramp (`H = 146.6 m`, `w = 12 m`) at `7–10%` grade requires
  **`1,466–2,094 m`** of run (overflowing the `~750 m` south plateau boundary) and
  **`15.0–22.0M m³`** of unretained fill (`5.8–8.5×` the pyramid itself).
- Even a *lower-only* straight ramp reaching Campbell's Chamber (`z = 65–71 m`) is tightly pinched
  against Giza topography: at `8.5%` grade, `H = 65 m` needs `765 m` (`OVERFLOW`); at `9.5%`
  grade to Course 90 (`z = 71.1 m`), run length is `748 m` vs. `750 m` (`G2 MARGINAL`,
  `margin = +0.002`). Reaching `z = 43 m` (King's Chamber floor, ~65% of volume) stays cleanly
  inside the plateau (`430–614 m`, `0.45–0.66M m³` unretained / `0.10–0.15M m³` retained).

### 3. The 60-Tonne Granite Lane-Packing Wall (Surprise Engine 1 Finding)
- Hauling a **60 t Aswan granite beam** up an `8.5–9.5%` ramp on lubricated tafla sleepers
  ($\mu_k = 0.18$) requires **`155–161 kN`** steady pull (`227+ kN` design surge) and an
  **`8.83 m`** minimum square 90° turning pad (vs. `3.76 m` for a `2.5 t` core block).
- At continuous human sustained pull (`190 N`/worker), that demands **`817–847` haulers** — which
  **physically cannot fit** inside an `8 m` ramp corridor (`~342` haulers max across `9` parallel
  rope files × `38` ranks).
- **Four physically viable escapes surfaced by Engine 1:**
  1. Widen the lower granite haulway to `12–14 m` + use intermittent **heave-and-chock peak burst
     pulling** (`380 N`/worker, slower cadence) — unlocks `02-hybrid-external-ramp` (**PASS**,
     `18.8 yr`, `0.75M m³` temp fill, `6.0 TJ`, `ATTESTED`).
  2. Hand off the 43 granite beams to a **Grand Gallery counterweight** — solves G5 cleanly in
     `04-houdin-internal-spiral`, `05-scheuring-counterweight`, and `10-wildcard-novel-cradle`
     (**PASS**, `18.9 yr`, `0.73M m³` fill, `4.9 TJ`, `NOVEL_COMPATIBLE`).
  3. Use **draft megafauna** (`~46` Atlas elephants at `3.5 kN` each in Green Sahara W2) — unlocks
     `09-green-sahara-elephants` (**PASS** in Engine 1 at `25.8 yr`; faces the 365-day
     forage/water burden in Engine 2).
  4. Use roller-reduced friction ($\mu \approx 0.11$) on a wide haulway.

### 4. Head-to-Head Engine 1 Benchmark Summary (`supply_mode="infinite_base"`)

| Plan | Physics Verdict | Est. Years | Temp Fill | Embodied Energy | Failing Gate(s) | Concordance |
|---|---|---:|---:|---:|---|---|
| `01-straight-ramp-full` | `HARD_FAIL` | 44.1 | 18.53M m³ | 22.5 TJ | G1, G2, G5, G6 | `ATTESTED` |
| **`02-hybrid-external-ramp`** | **`PASS`** | **18.8** | 0.75M m³ | 6.0 TJ | — *(G2 marginal)* | `ATTESTED` |
| `03-hatnub-steep-ramp` | `HARD_FAIL` | 23.9 | 0.27M m³ | 4.4 TJ | G5 *(60 t on 20% slope)* | `ATTESTED` |
| `04-houdin-internal-spiral` | `HARD_FAIL` | 39.2 | 0.37M m³ | 6.7 TJ | G6 *(1-lane tunnel choke)* | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | `HARD_FAIL` | 35.1 | 0.01M m³ | **2.7 TJ** | G6 *(2-track bulk choke)* | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | `HARD_FAIL` | 20.1 | 0.00M m³ | 4.8 TJ | G5 *(5 m channel granite)* | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | `HARD_FAIL` | 4.1* | 0.01M m³ | 2.3 TJ | G4, G5 *(60 t beams)* | `ATTESTED` |
| `08-water-lock-elevator` | `HARD_FAIL` | 60.1 | 0.01M m³ | **22.8 TJ** | G4, G5, G6 | `TENSIONED` |
| **`09-green-sahara-elephants`** | **`PASS`** | **25.8** | 0.67M m³ | 5.0 TJ | — *(G2 marginal)* | `TENSIONED` |
| **`10-wildcard-novel-cradle`** | **`PASS`** | **18.9** | 0.73M m³ | **4.9 TJ** | — *(G2 marginal)* | `NOVEL_COMPATIBLE` |

*\*See §6 caveat on pipelined multi-tier lever crew counts.*

### 5. Workforce Size, Shift Hours, Working Days & "Slaves vs. Professionals" Margins

Running `uv run pyramids sensitivity` on `02-hybrid-external-ramp` (`27 yr` cap) exposes a sharp
asymmetry between **headcount** and **corridor operating hours**:

| Parameter Swept | Simulated Results | Margin Tightness | Engineering Interpretation |
|---|---|---|---|
| **Workforce size** (`8.5 h/d`, `300 d/yr`) | `2k` → `24.7 yr` · `10k` → `21.2 yr` · `25k` → `19.2 yr` · `100k` → `18.1 yr` | **Wide on the ramp; tighter in quarries (Engine 2)** | Bulk stacking saturates at `16.5 yr` across the entire `2k–100k` sweep because ramp corridor headway caps throughput. Adding 75,000 extra people (Herodotus's 100k) shaves only `1.1 yr` off ramp earthwork while exploding camp/food/water overhead in Engine 2. |
| **Working days/year** (`25k`, `8.5 h/d`) | `120 d` → **`47.9 yr` (FAIL)** · `200 d` → **`28.8 yr` (FAIL)** · `250 d` → `23.0 yr` · `300 d` → `19.2 yr` · `350 d` → `16.4 yr` | **Tight** | Directly refutes flood-season-only building (`~120 d/yr` fails by >20 yr). Stacking must run year-round (`≥ ~220–250 d/yr`), using the 3–4 month *Akhet* flood to stockpile Tura/Aswan stone and surge quarry/earthwork crews. |
| **Shift hours/day** (`25k`, `300 d/yr`) | `5.0 h` → **`30.7 yr` (FAIL)** · `6.5 h` → `24.2 yr` · `8.5 h` → `19.2 yr` · `10.0 h` → `16.7 yr` · `12.0 h` → `14.4 yr` | **Tight & high leverage** | Unlike adding bodies to a congested lane, extending active corridor hours (e.g., **two staggered shifts** at dawn + late afternoon avoiding midday desert heat) scales daily throughput linearly without lane crowding. |

**"Slaves vs. Professionals" as physical variables (queued for Engine 2 / Phase 3):**
Rather than treating labor organization as sociology, Engine 2 models `labor_regime`
(`permanent_professionals` | `rotating_corvee_plus_pros` | `coerced_slaves`) through four concrete
physical mechanisms:
1. **Sustained power & nutrition:** Undernourished/coerced labor drops continuous mechanical power
   (`45–65 W` vs. `80–100 W` for prime-beef/bread/beer-fed artisans evidenced at Heit el-Ghurab).
2. **Skill, dressing tolerances & rework/MTTR:** Unskilled/coerced crews raise stone breakage rates
   on `0.5 mm` casing joints and increase ramp-jam/rope-snap recovery times (`MTTR`).
3. **Overseer tax & 365-day camp cost:** Coerced labor requires non-productive guards and 365-day
   feeding/housing; rotating agricultural *phyle* conscripts return to farms 8–9 months/year.
4. **Multi-shift scheduling (`shifts_per_day`):** Smaller professional crews running staggered shifts
   can outperform giant single-shift crowds on congested corridors.

### 6. Hydrostatic Paradox & Known Engine 1 MVP Caveats
- **Hydrostatic & Water-Energy Paradox:** Even at `15 m` water head, a `4 m` thick unreinforced
  limestone shaft wall has horizontal sliding `FoS = 0.74 < 1.0` (`FoS = 0.22` at `50 m` head,
  `p = 0.49 MPa`), and manual makeup-water lifting from the Nile burns **`22.8 TJ`** — *more*
  mechanical energy than dragging blocks up an `18.5M m³` full straight ramp (`22.5 TJ`).
- **Known MVP simplification to tighten in Phase 2 (`07-herodotus-levers-only`):** The `4.1 yr`
  bulk stacking time assumes all perimeter lever tiers run simultaneously in a fully staffed
  vertical pipeline without yet enforcing the full multi-tier crew headcount (`lanes × active_tiers
  × crew_per_lever`, which quickly exceeds workforce and ledge-packing bounds on upper courses).
  Phase 2's 2D Micro-DES will enforce explicit per-tier crew occupancy and serial relay buffers.
- **Next major test (`Phase 3 / Engine 2`):** Coupling quarry-face concurrency (testing Dubray &
  Choi's 2026 quarry-bound finding), `labor_regime` + `shifts_per_day`, mortar kiln fuel
  (`~400–500 kt`), copper wear, seasonal Nile barges, and 365-day elephant/oxen upkeep.
