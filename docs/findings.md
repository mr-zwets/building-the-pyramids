# Findings Log

Dated findings from closed-form bounds and simulation runs that refine what we believe about
Khufu's construction bottlenecks. Every entry states the exact command and inputs that produced it.

---

## 2026-12-21 — Phase 0 Closed-Form Bounds & Engine 1 ("Just Stack the Blocks") MVP

**Commands:**
```bash
uv run pyramids bounds
uv run pyramids benchmark
```

**Dataset & Config:** `evidence/sites/giza-khufu/` (E1 anchored to Petrie 1883, Cole 1925, Goyon
1978, Dash 2015, Lehner 1985), `evidence/primitives.yaml` (Fall et al. 2014, Stocks 2003, ASTM
C880, Wood Database), `supply_mode="infinite_base"`, central T3 primitives.

### 1. Datum-Split Gravity Energy Floor (Correcting Common Single-Datum Estimates)
- Coupled volume identity (`V_gross = 2.593M m³`, central `10%` bedrock knoll + `8%` voids) yields
  **`2.13M m³` / `4.97 Mt` of actually lifted masonry** (range `4.79–4.97 Mt`).
- Gravitational potential energy above pyramid base ($z = 0$) is **`1.95 TJ`** (`1.85–1.97 TJ`),
  *but* lifting local core stone out of the depressed Giza Main Quarry adds **`+0.70 TJ`** and
  lifting Tura casing + Aswan granite up the `43.5 m` Nile escarpment adds **`+0.09 TJ`** — raising
  the true stone gravity floor to **`2.74 TJ`** before friction or temporary earthworks.

### 2. The 60-Tonne Granite Traction Packing Wall (Surprise Engine 1 Finding)
- Hauling a **60 t Aswan granite beam** up an `8.5–9.5%` ramp on lubricated tafla sleepers
  ($\mu_k = 0.18$) requires **`155–161 kN`** steady pull (`227+ kN` design surge).
- At continuous human sustained pull (`190 N`/worker), that demands **`817–847` haulers** — which
  **physically cannot fit** inside an `8 m` ramp corridor (`~342` haulers max across `9` parallel
  rope files × `38` ranks).
- **Four physically viable escapes surfaced by Engine 1:**
  1. Widen the lower granite ramp to `12–14 m` + use intermittent **heave-and-chock peak burst
     pulling** (`380 N`/worker, slower cadence) — unlocks `02-hybrid-external-ramp` (**PASS**,
     `18.8 yr`, `0.75M m³` temp fill, `6.0 TJ`, `ATTESTED`).
  2. Hand off the 43 granite beams to a **Grand Gallery counterweight** — solves G5 cleanly in
     `04-houdin-internal-spiral`, `05-scheuring-counterweight`, and `10-wildcard-novel-cradle`
     (**PASS**, `18.9 yr`, `0.73M m³` fill, `4.9 TJ`, `NOVEL_COMPATIBLE`).
  3. Use **draft megafauna** (e.g., `~46` Atlas elephants at `3.5 kN` each in Green Sahara W2) —
     unlocks `09-green-sahara-elephants` (**PASS** in Engine 1 at `25.8 yr`; still faces the
     365-day forage/water test in Engine 2!).
  4. Use roller-reduced friction ($\mu \approx 0.11$) on a wide haulway.

### 3. Head-to-Head Engine 1 Benchmark Summary (`supply_mode="infinite_base"`)

| Plan | Physics Verdict | Est. Years | Temp Fill | Embodied Energy | Failing Gate(s) | Concordance |
|---|---|---:|---:|---:|---|---|
| `01-straight-ramp-full` | `HARD_FAIL` | 44.1 | 18.53M m³ | 22.5 TJ | G1, G2, G5, G6 | `ATTESTED` |
| `02-hybrid-external-ramp` | **`PASS`** | **18.8** | 0.75M m³ | 6.0 TJ | — (G2 marginal) | `ATTESTED` |
| `03-hatnub-steep-ramp` | `HARD_FAIL` | 23.9 | 0.27M m³ | 4.4 TJ | G5 (60 t on 20% slope) | `ATTESTED` |
| `04-houdin-internal-spiral` | `HARD_FAIL` | 39.2 | 0.37M m³ | 6.7 TJ | G6 (1-lane tunnel choke) | `NOVEL_COMPATIBLE` |
| `05-scheuring-counterweight` | `HARD_FAIL` | 35.1 | 0.01M m³ | **2.7 TJ** | G6 (2-track bulk choke) | `NOVEL_COMPATIBLE` |
| `06-rosell-roig-edge-ramp` | `HARD_FAIL` | 20.1 | 0.00M m³ | 4.8 TJ | G5 (5 m channel granite) | `NOVEL_COMPATIBLE` |
| `07-herodotus-levers-only` | `HARD_FAIL` | 4.1 | 0.01M m³ | 2.3 TJ | G4, G5 (60 t beams) | `ATTESTED` |
| `08-water-lock-elevator` | `HARD_FAIL` | 60.1 | 0.01M m³ | **22.8 TJ** | G4, G5, G6 | `TENSIONED` |
| `09-green-sahara-elephants` | **`PASS`** | **25.8** | 0.67M m³ | 5.0 TJ | — (G2 marginal) | `TENSIONED` |
| `10-wildcard-novel-cradle` | **`PASS`** | **18.9** | 0.73M m³ | **4.9 TJ** | — (G2 marginal) | `NOVEL_COMPATIBLE` |

### 4. Key Takeaways Driving Next Phases (Phase 2 Micro-DES & Phase 3 Engine 2)
- **Hydrostatic & Water-Energy Paradox:** Even at `15 m` water head, a `4 m` thick unreinforced
  limestone shaft wall has horizontal sliding `FoS = 0.74 < 1.0` (`FoS = 0.22` at `50 m` head,
  `p = 0.49 MPa`), and manual makeup-water lifting from the Nile burns **`22.8 TJ`** — *more*
  mechanical energy than dragging blocks up a full `18.5M m³` straight ramp (`22.5 TJ`).
- **Scheuring (2025) & Houdin (2007) pinpoint exact design upgrades:** Both clear all static/force
  gates (`G1–G5`) and fail *only* `G6` bulk throughput — showing that adding parallel tracks
  (Scheuring) or a two-lane / lower-ramp split (Houdin) is the decisive test for Phase 2 Micro-DES.
- **Next major test (`Phase 3 / Engine 2`):** Coupling quarry face concurrency (to test Dubray &
  Choi's 2026 quarry-bound claim), mortar kiln fuel (`~400–500 kt`), copper wear, and 365-day
  elephant/oxen fodder & water supply.
