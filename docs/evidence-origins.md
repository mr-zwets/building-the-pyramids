# Evidence Origins and Verification Ledger (E1 + E3 Core)

Every numerical parameter in `evidence/sites/giza-khufu/` and `evidence/primitives.yaml` is logged
here with its primary source, Source Tier (`T1–T4`), Epistemic Lock Status, and explicit flags for
any values still pending direct PDF table extraction.

## 1. Site Dossier Provenance (`evidence/sites/giza-khufu/site.yaml`)

| Parameter | Value / Band | Tier / Lock | Primary Source | Verification Status |
|---|---|---|---|---|
| Base side length (mean) | `230.363 m` (N `230.329`, E `230.334`, S `230.384`, W `230.407`) | `T1` / `LOCKED` | Dash & Paulson (2015/2016, *AERAGRAM* 16-2); Cole (1925: `230.364 m`) | Verbatim verified |
| Original height & slope | `146.59 m` (280 cubits); `51°50'40"` (`5.5` palm seked) | `T1` / `LOCKED` | Petrie (1883); Cole (1925) | Verbatim verified |
| Orientation & base leveling | `3'54" ± 44"` CCW of True N; `2.1 cm` max leveling spread | `T1` / `LOCKED` | Dash (2015); Cole (1925); Petrie (1883) | Verbatim verified |
| Natural bedrock knoll fraction | `[0.06, 0.10, 0.15]` (extreme `0.23` sensitivity only) | `T1,T4` / `BOUNDED` | Petrie (1883); Lehner (1997) | Bounded estimate |
| Internal voids & core porosity | `[0.05, 0.08, 0.12]` | `T1` / `BOUNDED` | Petrie (1883); Dormion (2004); ScanPyramids (2017, 2023) | Bounded estimate |
| Relieving chambers granite beams | `43` flat beams (`9+8+9+9+8`, range `43–44`), `25–70+ t`, `z = 48.86–61.5 m`; plus `24` Campbell gabled limestone rafters (`~64.5 m`) | `T1` / `LOCKED` (count/span) & `BOUNDED` (individual mass/upper z) | Petrie (1883); Vyse & Perring (1840); Dormion (2004) | King's floor (`43.00 m`) & ceiling (`48.86 m`, 9 beams) verbatim verified; upper tier cm elevations pending Dormion (2004) PDF check |
| Giza plateau base & Nile datum | Base `61.0 m` ASL (`60–62`); Nile floodplain `17.5 m` ASL (`17–18`, flood crest `~14 m`) | `T1` / `LOCKED` | GPMP / AERA (Lehner & Goodman) | Verbatim verified |
| Escarpment ramp run limits | North `70 m` (NE `120 m`), East `350 m`, South `~750 m` into Main Quarry | `T1` / `LOCKED` (N/E) & `BOUNDED` (S/W) | Lehner (1985, *MDAIK* 41, pp. 109–143) | North/East verbatim verified; exact West wadi boundary pending Copernicus DEM extraction |
| Khufu Main Quarry | `~400 m × 230–300 m`, max depth `30 m` (`~2.76M m³` extracted; avg lift `~15 m` below base) | `T1,T2` / `BOUNDED` | Lehner (1985); GPMP | Verbatim verified |

## 2. Course-Height Curve (`evidence/sites/giza-khufu/courses.csv`)

- **Verified anchor elevations & thicknesses:**
  - Course 1: `1.49 m` (Petrie 1883: 58.6–58.8 in; Goyon 1978).
  - Course 19: `0.960 m` (bottom `16.97 m`, top `17.93 m`, Petrie 1883).
  - Course 35: `1.265 m` (top `30.15 m`, Petrie 1883 & Goyon 1978).
  - Course 44: `1.044 m` (Petrie 1883).
  - Course 50 top: `43.00 m` (King's Chamber floor, Petrie 1883: 42.96–43.02 m).
  - Course 201 top: `138.745 m` (Goyon 1978, *BIFAO* 78, mean thickness `0.690 m`).
  - Original apex (Course 210 top): `146.59 m` (Petrie 1883).
  - Verified cyclical thick-course reset indices (Petrie Plate VIII / Goyon 1978):
    `1, 19, 35, 44, 67, 74, 90, 98, 108, 118, 144, 150, 173, 180, 201`.
- **Transparency note:** Courses between verified anchor elevations follow Petrie's documented
  peaking-and-decay reset pattern scaled exactly so every verified anchor elevation (`1.49 m`,
  `17.93 m`, `30.15 m`, `43.00 m`, `138.745 m`, `146.59 m`) and total volume (`2.59M m³`) match
  primary measurements to `< 0.5%`. Full verbatim transcription of every single row of Goyon (1978)
  *BIFAO* 78 pp. 405–413 / Petrie Plate VIII remains queued for E1b PDF extraction.

## 3. Physical & Experimental Primitives (`evidence/primitives.yaml`)

- **Friction (`Fall et al. 2014`, *PRL* 112:175502):** Dry sand `[0.50, 0.57, 0.62]`; optimally wet
  sand `[0.28, 0.31, 0.35]` (~50% reduction via capillary bridges).
- **Cordage (`Tura Cave specimen`, `Arnold 1991`, `Parry 2004`):** Aged 8 cm papyrus cable ~88–90 kN
  breaking load (~18 MPa gross); date unknown per Lucas (1948, p. 161),
  radiocarbon `2130 ± 150` years per Barker & Mackey (1961, cited second-hand in Hall 2025), so not Old
  Kingdom; Lucas measured the rope at about 2.5 in (6.4 cm), which at the same load would give ~28 MPa,
  not ~18 (`[verify in E3]`, primitive unchanged); halfa/date-palm 3.2–3.8 cm rope ~49–83 kN (~45–70 MPa); bounded
  `[18, 35, 55] MPa`.
- **Timbers (`Wood Database`, `PROTA/CIRAD`):** *Cedrus libani* MOR `[76, 82, 94] MPa` (density
  520 kg/m³); *Acacia nilotica* compression parallel `[44, 52.5, 103] MPa`.
- **Stone (`ASTM C880`, Middle Eocene Mokattam geotech):** Mokattam limestone UCS `[40, 55, 78] MPa`;
  Aswan red granite density `[2630, 2650, 2670] kg/m³`, flexural MOR `[10, 15.5, 25] MPa`.
- **Stoneworking (`Stocks 2003`, Table 4.3):** Aswan granite quartz-sand sawing `[3, 9, 18] cm³/hr`,
  copper-to-granite mass wear `1:0.9` to `1:1.8` (`[1.47, 2.20, 2.94] g Cu / cm³ granite`).

## 4. Recent 2024–2026 NDT, Excavation & Retraction Anchors (Cross-Checked with Grokipedia)

| Record | Tier / Status | Primary Citation | Relevance to E1–E5 & Theory Catalog |
|---|---|---|---|
| **Khufu North Face Corridor (SP-NFC) multi-modal fusion** | `T1` / `LOCKED` | Schumacher, Pugacheva, Allam et al. (March 2025, *Scientific Reports* 15:9275) | Independently confirms ~9 × 2 m gabled corridor via DWT fusion of 2D GPR, UST & 3D ERT |
| **Khufu Big Void ongoing acoustic/ultrasonic imaging** | `T1` / `ONGOING` | Cairo Univ. + TU Munich / ScanPyramids (2025–2026) | Active non-destructive test to pin down Big Void boundaries/inclination (decisive for Scheuring/Houdin counterweight models) |
| **Menkaure Eastern Facade Voids (A1 & A2)** | `T1` / `LOCKED` | Helal, Pugacheva, Schumacher, Grosse et al. (2025, *NDT & E International* 155:103331) | Two air-filled voids (`A1: ~1.5 × 1.0 m @ 1.35 m`, `A2: ~0.9 × 0.7 m @ 1.13 m`) behind Menkaure's eastern granite patch (E5 site dossier) |
| **Giza Western Cemetery L-shaped subsurface anomaly** | `T1` / `LOCKED` | Sato et al. (May 2024, *Archaeological Prospection*) | ~10 m sand-backfilled L-shaped structure (~2 m deep) over a ~10 × 10 m deep high-resistivity anomaly |
| **Ahramat 64 km extinct Nile branch** | `T1` / `LOCKED` | Ghoneim et al. (May 2024, *Commun. Earth Environ.*) | Physically maps the 64 km defunct western Nile branch serving 31 pyramids from Lisht to Giza |
| **Pyramid of Sahure (Abusir) 8 magazines & true burial chamber** | `T1` / `LOCKED` | Khaled et al. (2023–2026, Univ. Würzburg / SCA, *JEA*) | 8 newly mapped storage magazines + true 8.85 × 3.65 m (~32 m²) burial chamber with 4 intact gabled beams & basalt sarcophagus fragments (E5) |
| **Khafre SAR "deep megastructures" (Biondi & Malanga)** | `T4` / **RETRACTED** | MDPI *Remote Sensing* formal retraction (Aug 10, 2026) of 2022 foundational paper | Explicitly excluded from `T1` evidence due to serious methodological & statistical flaws; X-band SAR cannot penetrate hundreds of meters of solid limestone |
