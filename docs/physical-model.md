# The Physical and Logistical Model

What the model describes: the coupled site-mass identity, the two decoupled simulation engines
(**Engine 1: Stack the Blocks** and **Engine 2: Upstream Supply & Metabolic Closure**), the six
fail-fast physics gates (G1–G6), the `NovelAssumption` physics contract, parameters, outputs, and
open questions. Why the repository exists is in [README.md](../README.md), epistemology and
evidence tiers are in [evidence-and-epistemology.md](evidence-and-epistemology.md), experimental
modes and scenarios are in [scenarios.md](scenarios.md), published and fringe theories are in
[theories.md](theories.md), the software and agent architecture is in
[framework.md](framework.md), and Khufu measurements are in
[sites/giza-khufu.md](sites/giza-khufu.md).

The model is built from first principles: mechanics, geotechnics, fluid mechanics, materials
science, 3D geometry, biomechanics, and queueing theory. No construction narrative — mainstream or
fringe — gets a free pass, and any novel or unconventional assumption is welcomed as long as it
closes the physics explicitly.

---

## 1. Coupled Site-Mass and Energy-Datum Identities

Before evaluating any lifting or supply plan, two identities are locked globally so no document or
scenario silently contradicts another:

### Coupled Volume & Mass Identity

$$V_{\text{gross}} = V_{\text{bedrock}} + V_{\text{masonry}} + V_{\text{voids}}$$

- For Khufu ($V_{\text{gross}} \approx 2.58\text{--}2.59 \times 10^6\text{ m}^3$), subtracting the
  unlifted internal natural bedrock knoll ($V_{\text{bedrock}} \approx 6\text{--}15\%$ baseline,
  i.e., $150\text{k--}400\text{k m}^3$; up to $23\%$ only as an extreme sensitivity bound) plus
  internal chambers and core mortar/rubble porosity ($\sim 5\text{--}15\%$) yields approximately
  **$4.4\text{--}5.0\text{ Mt}$ of actually quarried and lifted masonry** (versus
  $\sim 5.5\text{--}6.0\text{ Mt}$ total structure mass including bedrock).
- Block count ($\sim 1.5\text{--}2.6\text{M}$ blocks) is derived dynamically from $V_{\text{masonry}}$
  and the site's elevation-resolved block-size distribution, never hardcoded independently.

### Explicit Gravity-Floor Datum Split

A single "gravity floor" computed from $z = 0$ hides major vertical work. The model always reports
gravitational potential energy split by physical datum:

$$E_{g,\text{total}} = E_{g,\text{monument above base}} + E_{g,\text{quarry to base}} + E_{g,\text{harbor to plateau}} + E_{g,\text{temp works}}$$

- $E_{g,\text{monument above base}}$: lifting $M_{\text{masonry}}$ (excluding the natural bedrock
  knoll!) from $z = 0$ to its placed elevation ($\sim 1.6\text{--}1.8\text{ TJ}$ for Khufu).
- $E_{g,\text{quarry to base}}$: lifting local core stone out of the depressed Giza Main Quarry
  ($\sim 10\text{--}25\text{ m}$ below $z = 0$, adding $\sim 0.45\text{--}1.2\text{ TJ}$).
- $E_{g,\text{harbor to plateau}}$: lifting Tura casing, Aswan granite, and consumables from the
  Nile harbor ($\sim 15\text{--}20\text{ m}$ ASL) up the escarpment to pyramid base
  ($\sim 60\text{ m}$ ASL; $\Delta h \approx 40\text{--}45\text{ m}$).
- $E_{g,\text{temp works}}$: lifting ramp fill, retaining walls, timber scaffolds, ballast, or
  hydraulic makeup water ($\sim 0.2\text{--}1.5+\text{ TJ}$ depending on method).

---

## 2. Two-Engine Decoupled Architecture

To prevent polished supply spreadsheets from hiding physically impossible lifting machines — and to
let competing stacking methods (ramps vs. water elevators vs. counterweights vs. levers vs. novel
inventions) be tested immediately — the physical model is split cleanly across a **`StagingBuffer`
interface at pyramid base ($z = 0$)** into two engines:

1. **Engine 1 — "Just Stack the Blocks" Physics Kernel (`supply_mode="infinite_base"`):**
   Assumes dressed stone of every class is pre-staged at the plateau entry yard ($z = 0$) and tests
   whether a lifting, transport, and assembly plan actually survives all six fail-fast physics gates
   (G1–G6) and 2D spatial discrete-event verification.
2. **Engine 2 — Upstream Supply, Consumables & Metabolic Closure (`supply_mode="coupled"`):**
   Consumes Engine 1's block-demand schedule, parasitic temporary-works demand, and active deck
   workforce, and verifies whether quarries, seasonal Nile transport, tools/fuel/mortar, camps,
   and human/animal logistics can actually feed the base staging yard.

---

## 3. Engine 1: The Six Fail-Fast Physics Gates (G1–G6)

Every lifting or assembly method — straight ramp, spiral ramp, internal ramp, Hatnub steep ramp,
water elevator/lock, counterweight trolley, modular lever/cradle, hybrid, or a brand-new agent
`NovelAssumption` — is audited through the exact same six gates. Every gate outputs `PASS`,
`MARGINAL`, or `HARD_FAIL` with its governing equation, signed margin / Factor of Safety (FoS),
and exact elevation $z$ of violation.

### Gate G1 — Mass, Volume, Parasitic Work & Spoil-Sink Closure
- Conserves monument stone, mortar/backing fill, and temporary works:
  ```
  temporary material placed = temporary material recycled into upper monument
                            + temporary material dismantled and moved to named spoil sinks
  ```
- **No free resets or off-clock infrastructure:** Building, maintaining, and dismantling ramps,
  scaffolds, or water locks is paid inside the *same* timeline, labor, and energy budget.
  Counterweights must pay the real energy/labor to lift ballast back up every cycle; water lifts
  must pay the real energy/labor to replace drainage, karstic seepage, and evaporation.

### Gate G2 — 3D Geometric Clearance, Taper Crunch & Deck Bridging
- **Quadratic taper crunch:** Horizontal working deck area shrinks as
  $A(z) = L_0^2(1 - z/H)^2$ (from $\sim 53{,}050\text{ m}^2$ at $z = 0$ down to
  $\sim 5{,}300\text{ m}^2$ at $z = 100\text{ m}$ and $\sim 332\text{ m}^2$ at $z = 135\text{ m}$).
- **Non-uniform real courses:** Uses the measured ~201–210 course height profile ($\sim 0.5\text{--}1.5\text{ m}$
  with cyclical thick-course resets), not uniform average slices.
- **2D/3D swept-path & corner turning radii:** Sweeps the physical footprint of both a $2.5\text{ t}$
  sledge and an $8\text{ m}$, $60\text{--}70\text{ t}$ granite beam (plus haul team / pivot rig)
  through every corridor, switchback, doorway, and 90°/180° corner turn.
- **Plateau topography boundary:** External ramp footprints are projected onto the Giza plateau DEM;
  ramps cannot extend off the northern/eastern escarpments or sit atop active quarry faces without
  modeling relocation.
- **Internal-chamber bridging & sightlines:** Models temporary bridging/shoring across open
  internal trenches (e.g., the $47\text{ m} \times 8.6\text{ m}$ Grand Gallery) and tracks whether
  external works bury corners/faces needed to hold $\sim 3.4'$ cardinal orientation and apex closure.

### Gate G3 — Geotechnical & Earthworks Stability
- **Angle of repose & side-slope FoS:** Loose limestone rubble/tafla has an angle of repose
  $\phi \approx 32^\circ\text{–}38^\circ$. Any steeper/narrower ramp requires engineered mudbrick
  or stone retaining walls / cellular cribs checked against **lateral active earth pressure
  ($K_a \gamma H$) plus live haul surcharges** for sliding and overturning.
- **Subgrade & karst/wadi bearing:** Checks ramp-toe and scaffold bearing pressure against intact
  Mokattam limestone vs. fissured escarpment margins and sand-filled wadis.
- **Runner contact stress & track rutting:** Checks contact pressure $p = F_N / A_{\text{contact}}$
  under sledges, rollers, cribbing, and lever fulcrums; includes track rutting and timber-sleeper
  maintenance downtime (especially under $25\text{--}70\text{ t}$ beams).

### Gate G4 — Structural, Masonry, Rigging & Hydraulic Integrity
- **Unreinforced masonry shear & edge spalling:** Dry/gypsum-mortared horizontal joint sliding
  ($\tau \le \mu \sigma_n$) and local edge-crushing under levers, cantilevered tracks, or leaning
  ramps — accounting for core-fabric uncertainty (flat courses vs. stepped buttress walls with
  loose backing).
- **Timber, stone & rigging stress:** Bending, shear, and Euler buckling of timber levers, beams,
  cradles, and A-frames; flexural tensile limits of Aswan granite beams under uneven support;
  natural-fiber rope working load limits (with safety factor $S_{\text{rope}}$), minimum bend
  radius, and **capstan friction ($T_2 = T_1 e^{\mu\theta}$)** over fixed wooden/stone rope guides
  versus rotating sheaves.
- **Hydraulic & hydrogeological integrity (when water lifts/locks are used):**
  - Hydrostatic outward burst pressure $p = \rho_w g h$ ($\approx 0.5\text{ MPa}$ or
    $\sim 50\text{ t/m}^2$ at $50\text{ m}$ head!) checked against unreinforced masonry sliding and
    tensile burst limits.
  - Fractured/karstic Mokattam limestone permeability and Darcy seepage losses (requiring explicit
    clay/gypsum/bitumen liner thickness and mass).
  - Net submerged buoyancy displacement volume ($V_{\text{disp}} \ge m / \rho_w$, i.e.,
    $>60\text{--}80\text{ m}^3$ plus lock clearances for a single granite beam).

### Gate G5 — Traction, Crew/Animal Density & Runaway Safety
- **Static breakaway vs. kinetic friction & dynamic surge:** Evaluates both start-up breakaway
  ($\mu_s$) and continuous haul ($\mu_k$) with a $1.2\text{--}1.5\times$ dynamic load factor:
  $$F_{\text{pull}} = k_{\text{dyn}} \, m g (\sin\theta + \mu \cos\theta)$$
- **Spatial crew/animal packing:** Verifies the required haul team (or draft animals: oxen /
  elephants with real body widths, turning radii, and manure-fouling $\Delta\mu$ effects) physically
  fits on the available approach lane and active deck without exceeding hard $\text{workers/m}^2$
  caps.
- **Runaway arrest:** Any inclined haulage or counterweight track must specify a physically rated
  braking / runaway-arrest mechanism (chocks, bollards, ratchet posts) capable of stopping a
  snapped-rope load.

### Gate G6 — Discrete-Event Throughput & The 80-Tonne Granite Gauntlet
- **Two distinct load regimes verified together:**
  1. *Bulk Masonry Regime:* $\sim 1.5\text{--}2.6\text{M}$ limestone blocks across all ~210 courses.
  2. *Megalithic Precision Regime:* $\sim 43$ Aswan granite beams ($25\text{--}70+\text{ t}$, up to
     $8\text{ m}$ long) lifted to $z = 43\text{--}65\text{ m}$, plus granite walls, portcullises,
     sarcophagus, and gabled limestone rafters — including any physical handover zone if a hybrid
     heavy-lift subsystem is used.
- **Real traffic & operational taxes:** Models bidirectional traffic (loaded up, empty sledges and
  crews returning downhill), platoon headway ($C = v / L_{\text{headway}}$), corner-turning dwell,
  "last 10 meters" setting/bedding dwell (15–45 min/block for precision casing), shift walk-up
  transit overhead + midday heat derating, equipment/lane availability
  ($A = \text{MTBF}/(\text{MTBF}+\text{MTTR})$), and finite-buffer queueing so single-lane
  deadlocks and summit bottlenecks cannot hide behind average rates.

---

## 4. Engine 2: Upstream Supply, Consumables & Metabolic Closure

Once a plan passes Engine 1 (or in full `coupled` mode), Engine 2 closes five upstream resource
loops feeding the $z = 0$ staging yard:

1. **Quarrying & Linear Working-Face Concurrency:** Local Giza Main Quarry (capped by active linear
   meters of working face and chip-clearing, not raw headcount), Tura/Maasara gallery quarries
   ($\sim 13\text{--}15\text{ km}$ SE), Aswan granite quarries ($\sim 850\text{--}900\text{ km}$ S),
   and Widan el-Faras basalt ($\sim 65\text{--}70\text{ km}$ SW).
2. **Seasonal Nile Barge & Harbor Network:** Coupled to the Nile hydrograph ($\sim 5\text{--}8\text{ m}$
   *Akhet* inundation swing in ~2550 BCE, or wetter-epoch hydrographs in W2), barge draft/stability
   under 60 t granite loads, harbor unloading throughput, and finite plateau staging-yard buffers.
3. **The Hidden Consumables Iceberg:**
   - **Gypsum-lime mortar ($\sim 400\text{--}500\text{ kt}$):** Calcination ($\sim 130\text{--}170^\circ\text{C}$)
     requires tracked wood/brush/dung kiln fuel and mixing water.
   - **Tools & abrasives:** Copper/arsenical-copper abrasion mass loss per $\text{m}^2$ cut, daily
     chisel resharpening charcoal, quartz sand, and dolerite pounder wear (or explicit energy/wear
     consumables for any W3/novel tooling).
   - **Timber & rope:** Imported cedar vs. local acacia/sycamore replacement rates; natural-fiber
     rope fatigue retirement.
4. **Human Workforce, Labor Regime & Shift Scheduling:** Explicit `labor_regime`
   (`permanent_professionals` | `rotating_corvee_plus_pros` | `coerced_slaves`) and
   `shifts_per_day` (`1` vs. `2` staggered shifts avoiding midday heat). Couples skill
   stratification (master masons, surveyors, riggers, smiths vs. haulers), sustained mechanical
   power (`45–65 W` undernourished/coerced vs. `80–100 W` well-fed pros), stone breakage/rework
   rates and breakdown `MTTR`, guard/overseer overhead, caloric intake ($3{,}000\text{--}4{,}500\text{ kcal/day}$),
   potable water ($6\text{--}10\text{ L/day}$), and 365-day vs. seasonal agricultural camp upkeep.
5. **Draft-Animal Logistics (When Enabled):** Explicit biological ledger for donkeys, oxen
   ($\sim 10\text{--}15\text{ kg}$ dry fodder + $40\text{--}60\text{ L}$ water/day), and North
   African/Atlas elephants ($\sim 150\text{--}250\text{ kg}$ forage + $100\text{--}200\text{ L}$
   water/day) — including the **year-round upkeep trap** (peasant conscripts return to farms
   off-season; draft animals must be fed and watered 365 days/year).

---

## 5. The `NovelAssumption` Physics Contract

Agents in Mode A and Wildcard W6 are actively encouraged to propose unconventional or brand-new
assumptions and mechanisms not found in mainstream literature. To keep creativity grounded in real
engineering, every `NovelAssumption` plugs into Engine 1 and Engine 2 through a strict physical
contract:

| Required Field | Meaning |
|---|---|
| `name` & `category` | Short label and subsystem (`lifting`, `cutting`, `material`, `power`, `fauna`, `climate`, `other`) |
| `physical_mechanism` | Concrete physical principle (force/work transfer, material transformation, traction mode) |
| `quantitative_params` | Explicit SI numbers: payload limit (kg), power/force (W / N), cycle time (s), footprint ($\text{m}^2$), efficiency ($\eta \le 1$), friction/stress limits |
| `resource_and_energy_cost` | Fuel, water, timber, metal, chemical feedstock, or caloric cost per unit output (zero free energy) |
| `predicted_traces` | Physical/geochemical/archaeological traces this assumption *should* leave on the monument or plateau, plus any T1/T2 tensions it must reconcile |

---

## 6. Core Physical Primitives (Pinned & Cited in Evidence Track E3)

| Primitive | Symbol | Working Range | Lock / Tier | Notes |
|---|---|---|---|---|
| Gravity (Giza, $30^\circ\text{N}$) | $g$ | $9.793\text{ m/s}^2$ | `LOCKED` / T3 | Physical constant |
| Mokattam core limestone density | $\rho_{\text{core}}$ | $2{,}000\text{--}2{,}350\text{ kg/m}^3$ | `BOUNDED` / T1,T3 | Porous nummulitic limestone |
| Tura casing limestone density | $\rho_{\text{tura}}$ | $2{,}350\text{--}2{,}600\text{ kg/m}^3$ | `BOUNDED` / T1,T3 | Dense fine white limestone |
| Aswan pink granite density | $\rho_{\text{granite}}$ | $2{,}650\text{--}2{,}750\text{ kg/m}^3$ | `BOUNDED` / T1,T3 | King's Chamber & relieving beams |
| Ramp fill angle of repose | $\phi$ | $32^\circ\text{--}38^\circ$ | `BOUNDED` / T3 | Limestone rubble / tafla |
| Sledge friction (dry sand) | $\mu_{k,\text{dry}}$ | $0.45\text{--}0.60$ | `BOUNDED` / T3 | High ploughing drag ($\mu_s > \mu_k$) |
| Sledge friction (wetted sand) | $\mu_{k,\text{wet}}$ | $0.25\text{--}0.35$ | `BOUNDED` / T3 | Fall et al. (2014) capillary regime |
| Sledge friction (clay/sleeper track) | $\mu_{k,\text{track}}$ | $0.12\text{--}0.24$ | `BOUNDED` / T3 | Track rutting & sleeper wear apply |
| Dynamic haul/arrest surge factor | $k_{\text{dyn}}$ | $1.2\text{--}1.5$ | `BOUNDED` / T3 | Start-up, rhythmic pull, braking |
| Human sustained pull / power | $F_{\text{sus}}, P_{\text{sus}}$ | $150\text{--}250\text{ N}$ / $60\text{--}100\text{ W}$ | `BOUNDED` / T3 | 8–10 hr shift with heat derating |
| Ox continuous traction / upkeep | $F_{\text{ox}}$ | $0.5\text{--}1.0\text{ kN}$; $10\text{--}15\text{ kg}$ fodder + $40\text{--}60\text{ L/d}$ | `BOUNDED` / T3 | Year-round upkeep + ramp manure |
| Atlas elephant traction / upkeep | $F_{\text{el}}$ | $2.0\text{--}5.0\text{ kN}$; $150\text{--}250\text{ kg}$ forage + $100\text{--}200\text{ L/d}$ | `BOUNDED` / T3 | Year-round upkeep + wide turn radius |
| Rope tensile & capstan friction | $\sigma_{\text{rope}}, \mu_{\text{cap}}$ | `[verify in E3]` | `BOUNDED` / T3 | Papyrus/halfa/palm; bend radius limits |
| Timber bending/bearing strength | $\sigma_{\text{wood}}$ | `[verify in E3]` | `BOUNDED` / T3 | Cedar (~35–50 MPa), acacia, sycamore |
| Copper/sand cutting & copper wear | $r_{\text{cut}}, w_{\text{Cu}}$ | `[verify in E3]` | `BOUNDED` / T3 | Stocks (2003); track copper mass lost |
| Dolerite granite pounding rate | $r_{\text{pound}}$ | `[verify in E3]` | `BOUNDED` / T3 | $\text{cm}^3/\text{hr}$ per worker |

---

## 7. Standardized Outputs & Open Questions

Every simulation run produces:
- **Gate-by-Gate Audit (G1–G6):** `PASS` / `MARGINAL` / `HARD_FAIL`, exact governing equation,
  signed **constraint margins** (FoS / clearance delta), and elevation $z$ of failure.
- **Bottleneck Attribution & Shadow Prices:** `% of project weeks binding` per subsystem and
  elevation band, plus local finite-difference sensitivities ($\partial T / \partial \text{width}$,
  $\partial T / \partial \mu$, $\partial T / \partial \text{crew\_split}$) so AI agents can iterate
  systematically.
- **Stochastic & Micro-DES Risk Profile:** P50 / P90 makespan under breakdowns and low-Nile shocks,
  plus 2D Micro-DES deadlock audit on peak courses.
- **Parameter Survival Fraction & 2×3 Concordance Matrix:** Survival across `[low, central, high]`
  T3 bounds alongside the plan's predicted physical traces (`ATTESTED` / `NOVEL_COMPATIBLE` /
  `TENSIONED`).

### Hard Realism & Simulator v2 Calibration Notes (Engine 1 + Engine 2.2)
- **2nd-shift diminishing returns & true headcount:** Without artificial lighting, `shifts_per_day = 2`
  yields `1.50×` net daily throughput (`0.82` heat/twilight derating × `1.55` shift multiplier) and
  charges full multi-shift worker headcount in both quarrying and stacking (plus `1.7×` return-walk
  duty overhead and Little's Law stair-climbing ballast-reset crews).
- **Real geotechnical gravity-wall equilibrium (`G3`):** Retaining walls are evaluated via Rankine
  sliding, overturning, and fractured rock-mass toe-bearing (`~0.15 × UCS`) equilibrium; solid
  dressed-stone wall masonry volume is charged to Engine 2 quarry, labor, and copper budgets.
- **Derated rigging, perpendicular wood bearing & anchor pullout (`G4`):** Bronze-Age plant ropes
  include splice/bend/wear/multi-rope derating plus rope self-weight; rolling wood under monoliths
  is checked via Hertzian contact against perpendicular-to-grain acacia bearing (`11.5 MPa`); steep
  flank hoists (`grade >= 0.8`) check top-course masonry anchor pullout; all `NovelAssumptionParams`
  (`max_payload_kg`, `breakaway_friction_mu_s`, `energy_reset_mode`, kinematic `cycle_time_s` floor,
  physics-bounded `mechanical_efficiency`) are strictly enforced.
- **Gate G7 upstream ceilings & cross-site derivation:** Granite volume/deadline and casing dressing
  scale from `SiteDossier`; irrecoverable copper uses a stockpile + annual smelting budget
  (`35 t + 8.5 t/yr × (T + 2 yr)`); total biomass fuel sums mortar/lime kilns (`900 °C` charcoal
  conversion for CaO cast stone) + camp cooking/baking + chisel re-forging charcoal (`<= 140 kt`
  arid); uphill tafla wetting water, rope wear, ramp earthworks labor, and total *Akhet* harbor
  cargo are explicitly accounted.
- **Adverse T3 polarity & correlated desert shocks (`sensitivity.py`, `stochastic.py`):** Every
  `BoundedValue` declares `adverse_direction` so `"pessimistic"` pairs worst loads with worst
  resistances simultaneously; Monte Carlo shocks correlate Nile flood, drought, labor, and discrete
  monolith-drop replacement cliffs (`p = 0.08`, `+1.2–2.2 yr`).

### High-Priority Open Questions to Answer First
1. In **Engine 1 (`M_Stacking_Only`)**, which lifting mechanisms — straight ramp, spiral ramp,
   Hatnub ≥20% steep ramp, Houdin internal spiral, Scheuring internal counterweight, Parry cradles,
   water elevator, levers, or novel agent hybrids — actually pass all six gates G1–G6 for *both*
   bulk masonry and the 43 granite monoliths?
2. Which bottlenecks are **worldview-independent physical walls** that survive even in Mode A's most
   generous sandbox (unlimited timeline, 100k workers, elephants, high water)?
3. Under strict 4th-Dynasty assumptions (`W1a`), what is the *minimal* single relaxation or
   `NovelAssumption` that flips a failing plan into a robustly passing plan?
4. Do draft animals (oxen or elephants) actually improve net throughput once turning radii, ramp
   width, manure fouling, and 365-day fodder/water supply are simulated?
5. How much do **hidden consumables** (~400–500 kt mortar kiln fuel, copper replacement, scarce
   cedar timber) narrow the surviving candidate set once Engine 2 is coupled?
