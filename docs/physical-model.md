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
`MARGINAL`, or `HARD_FAIL` with its governing equation, signed margin / Factor of Safety (FoS), any conditions (`v4.5`, below),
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
- **Non-uniform courses:** Uses a 210-course height profile ($\sim 0.5\text{--}1.5\text{ m}$ with
  cyclical thick-course resets), not uniform average slices. The profile is measured at a handful of
  anchor courses and interpolated between them; most individual course heights are not measured
  values ([evidence-origins.md](evidence-origins.md) §2).
- **2D/3D swept-path & corner turning radii:** Sweeps the physical footprint of both a $2.5\text{ t}$
  sledge and an $8\text{ m}$, $60\text{--}70\text{ t}$ granite beam (plus haul team / pivot rig)
  through every corridor, switchback, doorway, and 90°/180° corner turn.
- **Plateau topography boundary:** External ramp footprints are projected onto the Giza plateau DEM;
  ramps cannot extend off the northern/eastern escarpments or sit atop active quarry faces without
  modeling relocation.
- **Internal-chamber bridging & sightlines:** Models temporary bridging/shoring across open
  internal trenches (e.g., the $47\text{ m} \times 8.6\text{ m}$ Grand Gallery) and tracks whether
  external works bury corners/faces needed to hold $\sim 3.4'$ cardinal orientation and apex closure.

- **Channel count (`v4.1`):** a spiral or internal ramp is one helix, so its channel count is
  `parallel_tracks_per_face`, whatever number of faces it crosses. Edge, zigzag and straight ramps have one
  channel per active face per track. G1, G2, G5, G6 and the Micro-DES share this count.
- **Open edge channels (`v4.1`):** the wall behind an open channel of width $w$ on a face of slope $\beta$ is
  $w \tan\beta$ high. The vertical pitch between channels must be at least $\max(2.5\text{ m}, w\tan\beta)$;
  before, only the 2.5 m headroom was checked, which let channels cut into each other. Widths and pitches are checked at the
  last course each phase reaches (`v4.11`); up to `v4.10` the check stopped at 88% of the courses, so the tip was unchecked. Since `v4.26` the road is followed from every course instead, see below.

- **Ramp footprint (`v4.2`):** the outer width of a ground-standing ramp, side walls included, must stay within 90%
  of the face at its base and at its top. Before, only the road was checked. Unretained ramps and separate granite ramps are included since `v4.11`.
- **Ramp body (`v4.11`, `bounds/ground_ramp.py`):** a ground ramp of grade $s$ is highest at the base edge, $H(1 - s/\tan\beta)$, and thins out up the
  face. Height squared summed along it is $H^3(1 - s/\tan\beta)^2/(3s)$. G1, G2, G3 and G7 now use this one section; before, sides and walls were
  sized for the full $H$. The wall of a ramp on the face is $w\tan\beta$ high, not at least 12 m, and holds no more stone than the ramp itself.
- **Hairpin legs (`v4.2`):** each zigzag leg must rise by at least the height of the ramp body below it
  ($w\tan\beta$), or stacked legs overlap.
- **Reused ramps (`v4.2`):** if a lower ramp's stone is reused higher up, the ramp is gone by then. An open channel
  above it must then climb from the ground, and its path must fit around the pyramid beside the ramp. A ramp
  that feeds a spiral, a zigzag or levers directly above it gets no reuse credit. A separate granite ramp gets none either (`v4.11`).
- **Lever steps (`v4.14`):** a block resting on less than half its depth tips off. The step is the course height divided by $\tan\beta$, with each course's own slope (`v4.15`). The block depth is the site's own block width, or for
  Khufu, whose data has none, a square block of the course's mass and height. Steps under 1.05 m are a condition either way.
- **Granite route (`v4.17`):** followed from the ground to the beams, or to the point where a counterweight or machine takes over. Each phase must be a ramp (or the declared machine), no narrower than the declared corridor and no steeper than the declared slope.
  On ramps with corners each beam must be able to turn: pads below its diagonal fail, less than 0.75 m of room on each side is a condition. Levers fail where less than half of the beam's width rests on the step. Before, only the last phase was checked and levers were exempt.
  **Since `v4.19`** the granite can use a ground ramp for the blocks only if that one ramp is high enough, no steeper and no narrower than the granite's declared road. Otherwise a ramp of its own is charged (`separate_granite_ramp`), extended from the blocks' ramp with walls and fill or in solid stone, whichever takes less work. What is already there is the overlap of the two side outlines times the narrower road; a narrower ramp gives at most one of the two walls. A ground ramp that feeds a counterweight must be at least as wide as the beam, and since `v4.20` the ropes and crew for that trip are checked at its real slope and width. Only a stepped ramp counts as one for granite on steps.
- **Pads and lanes (`v4.16`):** a corner pad may take at most half the narrowest side it
  serves; a pad wider than the ramp is charged for its stone. A lane narrower than the block fails; less than 0.2 m to spare is a condition.
- **Machine width (`v4.2`):** parallel lines of a declared machine must be at least as far apart as the machine is wide.
- **Ramps over the quarry (`v4.3`):** checked as a stone-supply question in `G7` (Section 4).

### What fails a plan and what is a condition (`v4.5`, `core/conditions.py`)
- **Fails:** impossible geometry, a calculated load above the calculated strength (safety factor below 1), or contradicting the plan's
  own declared limits, such as a crew that cannot stand in the corridor it declares (`v4.7`). Also a needed support that the plan does not declare:
  a ramp on the sloping face without seating, and levers on steps under half the block's depth without `step_staging` (`v4.14`). Declared, both are conditions.
- **Condition:** any limit that rests on a chosen number, such as a safety factor between 1 and its target, crowding and
  spacing allowances, supply ceilings, spoil capacity, the quarry margin and grade caps. So are things no gate checks:
  a tall dry-stone ramp as one rigid block, a declared bond with the face, summit scaffolding, and the motion of a novel machine.
- A plan with conditions and no failure is `CONDITIONAL`. Added because most limits had no source, so failing a
  plan on them claimed more than we know. Safety factors below 1 still rest on central input values, which are uncertain too.

### Gate G3 — Geotechnical & Earthworks Stability
- **Solid stone ramps (`v4.2`):** two gravity walls retaining fill grow with the square of the height and can need more
  stone than the ramp itself. The model now compares worker-days and uses a solid stone ramp (sides leaning
  1:10) when that is cheaper. The solid ramp is checked for overturning under a sideways load of 0.10 g and for
  toe pressure. Both numbers are engineering assumptions without a source. `internal_masonry` ramps are charged as
  quarried stone.
- **Rubble-and-clay ramps (`v4.4`, `rubble_clay_embankment`):** ground ramps only. The side slope at each height comes from a
  log-spiral slip surface (Chen 1975) with a safety factor of $1.3$, friction $[32, 35, 38]^\circ$, cohesion $[0, 14, 50]$ kPa
  and the 15 kPa haul load. Limestone is $[0.50, 0.69, 0.88]$ of the mass: quarry waste first, the rest dug at half the
  labour of blocks and counted in `G7`. No reuse as core. Added because excavated ramp remains are rubble and tafla.
- **Sliding on the face (`v4.1`):** a ramp footed on the sloping face (spirals and, since `v4.2`, every zigzag) needs a safety factor of at least $1.20$ against sliding:
  $\mathrm{FoS} = \mu/\tan\beta + c\,A/(W\sin\beta)$, with $\mu = 0.6$. The first term is $0.47$ at Khufu's
  $51.8^\circ$, for any ramp width. The second needs a seating strength $c$ that the plan declares
  (`face_interface_cohesion_pa`, at most 200 kPa) with its mechanism (`face_interface_mechanism`). It was added
  because G3 checked the ramp's outer wall but never whether the ramp stays on the pyramid. Sites whose
  casing is built in steps (`stepped_terraces`, Djoser) are exempt.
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
  $k_{\text{dyn}}$ is a surge on ropes and anchors. Crews, also for the granite, are sized without it.
- **Sustained pull (`v4.6`):** 110 / 120 / 196 N. The centre is the median of nine published values for pulls kept up for hours; the high
  end was measured only at 0.17 m/s. It was 190 N before, without a source. No instrumented full-day haul was found.
- **Room to stand (`v4.7`):** a crew fails the plan if people x 0.21 m2 exceeds lane or corridor width x the side length at that height (or the whole deck
  for crews on it). That is a shoulder-to-shoulder crowd, so it only catches the impossible. Working spacing stays a condition.
- **Bends (`v4.7`):** where the crew is longer than the turning pad, pulling round a post multiplies the force by exp(mu x angle). This, and a crew longer than a whole
  side, are conditions; the extra people are not charged.
  A turn takes 30 / 120 / 240 s per right angle and 30 / 210 / 480 s per hairpin (`v4.8`), plus the time for the crew to clear the pad. Nobody has measured a turn.
  One lever step takes 3.7 / 45 / 90 min (`v4.9`): the ends are timed trials, the centre is a judgement.
  Every step from the start of the lever phase up to the course being laid has a crew of 14 at the same time (`v4.10`); 14 people and one lane per 16 m of face have no source.
  With too few people for one full lane, that lane runs proportionally slower (`v4.11`).
- **Closed gaps (`v4.20`):** blocks must fit a water shaft, and every shaft is charged. Water locks, tunnel roofs, and animals pulling round a bend are conditions, because nobody has designed or tried them. Animals on the bare face are blocked, and so is a corner pad shorter than the sledge. Animals add power only to phases that use them, and only on the ramp. Ballast crews count only on courses where a counterweight runs. Spoil is added up per heap. Filling the open channels uses the same lane, availability and rework factors as hauling.
- **Ramp stone on the ramp (`v4.21`):** the stone a ground or face ramp grows with uses the lanes of the ramp in use at that course. A ground ramp's stone goes half the way up on average; a face ramp grows at its end, so its stone goes all the way. Lane time already covered by the years charged for ramp building in series is not charged twice. The granite's own ramp is left out, also from that credit, which is shared over all stone of the ramps (`v4.22`). Bricks count like stone and rubble.
- **Lanes down (`v4.21`):** returning crews need road too, at walking speed, with a gap of their own (10 m, since `v4.22`). The slower direction sets the pace.
- **Filling open channels (`v4.21`):** from the inside outward, one lane width at a time. Only the lanes still open carry stone; the last strip shares one lane. The corner pad shrinks with them (`v4.22`).
- **Footing (`v4.21`):** on wet clay without steps steeper than 12%, one factor (down to 0.45) sets the crew. The speed stays that of the crew good footing would need (`v4.22`).
- **Distance from the quarry (`v4.21`):** from the measured quarry area to the foot of the ramp in use at that height. Without a ground ramp it runs to the sides where the way up starts (`v4.22`). Sites without a measured quarry keep the distance in their site file.
- **Sides that blocks can reach (`v4.21`):** levers count only on sides where the ramp below delivers. Since `v4.22` a ramp delivers where it ends: one winding road on one side, two on two. Since `v4.23` it cannot deliver on more sides than it is supplied on, and levers get no more blocks a day than the way below them brings. Tracks up the face are charged from the ground and keep their own sides. A road that starts on a side without blocks is a condition: the level road to it is neither designed nor charged.
- **Reused and narrowing ramps (`v4.21`):** a ramp that narrows costs only its new layer. Its stone counts from the course after the last beam that uses it. A steeper ramp still in use gives the granite's ramp no credit.
- **New conditions (`v4.21`):** two ramps on one side that overlap, a shortage against the central quarry volume, the wall behind an open channel, beam crews at bends, and machines that climb steps too narrow for their block.
- **Closed gaps (`v4.22`):** a corner pad must hold the sledge on its diagonal. Separate ramps over the quarry are added up, and a permanent ramp is not hidden by a temporary part of it (`v4.23`). The widest part of a narrowing ramp counts for overlap at the ground. A machine that lifts step by step pays for every cycle if the plan gives `cycle_rise_m`, and gets a condition if it does not; a handover height counts only if a ramp delivers there (`v4.23`). Lanes without a way down are slowed only on ramps, because tracks already pay for up and back (`v4.23`).
- **Rope bends and heaving (`v4.11`):** friction where a rope turns loads the crew and its work as well as the rope. This includes oxen, elephants and novel machines hauled directly by people (`v4.12`).
  Counterweights and novel machines with their own drive keep their own efficiency. Levers and water locks need no return lane. A heave-and-chock crew starts from rest each time, so it is sized for static friction. Levers and water locks are not checked for haul ropes.
- **Leaning ramps (`v4.24`, `stands_on_ground`):** one road of rubble and clay whose body fills the space from the face out to its own slope and down to the ground. For road height $z$, road width $w$, side run $c$ and face slope $t$ the foot lies $c z + w - z/t$ outside the base, and the section is $z(w + \text{foot})/2$.
  Stability: the wedge above the face pushes the wedge on the ground outward, with no joint and no friction between them. The outer slope is made flatter until the safety factor is 1.2. The foot must fit on the plateau. Fill below the start of its road comes up the ramp under it, the rest up its own road. Added because the engine only knew ramps that rest on the sloping face and slide off. Settlement, rain and shaking are unchecked, which is always a condition ([decisions](ai-workflow/v4.24-decisions.md)).
- **Closed gaps (`v4.25`):** the height between turns of an open channel must clear the wall behind its corner pad. Opposite roads are compared for any number of channels; a single one passes half a turn lower. The crew on a pad includes its sledge. The open road leaves no room to set blocks. Each shift needs its own animals, and animals cannot pull on a bare slope steeper than friction holds (0.6). Granite bent beyond its strength fails, below 1.5 times it is a condition.
  Now also conditions: rubble ramps (settlement, rain, shaking), ramps between stone walls (bulging), any ground ramp steeper than 0.29, people on steep invented lines, blocks hauled straight up the face, and a quarry whose volume was never measured.
  A narrow lane adds uncertainty only for the lifting that uses it, and channels are filled with the average block ([decisions](ai-workflow/v4.25-decisions.md)).
- **Open roads between level pads (`v4.26`, `engine1/winding_road.py`):** a sledge turns on a level pad, so a road of grade $g$ climbs only between the pads. Walking up one side of length $L$ it gains $\Delta z = g\,(L - 2p) / (1 + g/\tan\beta)$, with $p$ the larger of pad and road width; the sides get shorter by $2\Delta z/\tan\beta$. From every course the road is walked up, also into the next phase, to where it passes above itself: $4/n$ sides for $n$ roads. That rise must be at least $\max(h_{\min}, p\tan\beta)$ for an open road, and $h_{\min}$ for a tunnel. Until `v4.25` the road climbed straight through its pads, $4Lg/n$, which let six archived designs overlap themselves.
  A pad leaves out $p^3\tan\beta/3$ of stone. Room to set blocks is the square deck minus the open roads that have just reached it, drawn on a grid of 80 by 80; overlaps count once. Filling the roads at the end gets the same setbacks as other hauling. People pulling on wet clay without steps above 12% are a condition. Ramps that cling to the outside keep $4Lg$, because their pads lie outside the corner ([decisions](ai-workflow/v4.26-decisions.md)).
- **Stepped ramps (`v4.27`, `v4.28`):** a lane of width $w$ holds $\lfloor w/0.85\rfloor$ files of people. The sledge needs a wet strip as wide as the block plus 0.2 m; the sledge runs in the middle, so the steps lie half on each side; the files that fit wholly on each half walk on steps with full grip, the others lose grip as on ramps without steps, $\max(0.45, 1 - 3.5\,(g - 0.12))$. The crew is sized on the average. Beams follow the same rule, on the stepped ramp at their own height or the last one below it. Until `v4.26` everyone had full grip. Always a condition, because the grip was never measured.
- **Open roads that change number (`v4.27`):** where roads stop, the way still to go to the next road above stays the same. Where new ones start, the nearest counts. Until `v4.26` the way was scaled, which gave roads height they do not have. Pads of open roads are as wide as the road in every check, and the corners above them are filled strip by strip, first the part of a pad that sticks out beyond the road (`v4.28`) ([decisions](ai-workflow/v4.27-decisions.md), [`v4.28`](ai-workflow/v4.28-decisions.md)).
- **Blocks that roll (`v4.29`, `lubricant: rolling_block`):** a rope over the top halves the pull and doubles the crew's walk. The crew stops every `rolling_stage_m` to wedge the block and lay the rope again, and needs that road free ahead. Resistance 0.20 of the weight (0.15 to 0.30). Only for people on straight ground ramps, because no trial of turning is known.
- **Granite that rises (`v4.29`, `drive_mode: rise_with_building`):** crews lever the beams up in small bites after each course, beside the laying. A course waits only if they need longer than it takes to lay. The beams must be ready when the building passes the handover height. Bending is checked for a beam held only at its ends. If a ramp brings the beams to the handover height, that trip takes as long per beam as on any other ramp, and the ramp's ropes and crews are always checked (`v4.30`).
- **Tipping of a solid stone ramp** cannot decide a plan: with sides leaning in 1:10 the safety factor stays above 2 at any height under a sideways load of 0.10 g. Bulging and settlement are the open risks.
- **Rollers (`v4.6`):** carrying them forward is not charged. Plans that use rollers carry this as a condition.
- **Course 1 (`v4.1`):** blocks of the first course are set at ground level and are left out of the up-ramp
  traction check. They were tested on the ramp grade before, which was too strict.
- **Spatial crew/animal packing:** Verifies the required haul team (or draft animals: oxen /
  elephants with real body widths, turning radii, and manure-fouling $\Delta\mu$ effects) physically
  fits on the available approach lane and active deck without exceeding hard $\text{workers/m}^2$
  caps.
- **Runaway arrest:** Any inclined haulage or counterweight track must specify a physically rated
  braking / runaway-arrest mechanism (chocks, bollards, ratchet posts) capable of stopping a
  snapped-rope load.

### Gate G6 — Discrete-Event Throughput & The 80-Tonne Granite Gauntlet
- **Course order (`v4.16`, `engine2/schedule.py`):** with $L_i$ the lifting time of course $i$, $Q_i$ the time to cut its stone (with its share of ramp stone) and $E_i$ pauses for granite or a change of method,
  $t_i = \max(t_{i-1} + E_i + L_i,\ \sum_{j \le i} Q_j - h)$. The head start $h$ is the part of ramp building charged in series. The stockpile has no limit. Before, only the totals were compared, which let late stone be used early.
- **Ramp crews (`v4.16`):** where people pull, people = blocks per second × (loaded trip + turns + walk back) × crew. Before, the haulers' own climb was left out.
- **Places on a pad (`v4.18`):** with $b$ the sledge's diagonal plus 0.45 m on both sides, $n$ sledges turning together need $n\,b$: a full box each, side by side. A diagonal layout (`v4.17`) fits loose sledges in less, but puts the outer rope team in the lane for the empty sledges. Two or more teams at once is a condition, because it is untested.
- **Empty sledges (`v4.16`):** if the pad has no separate place for the way down, each loaded turn also carries an empty turn of 25% of its time.
- **Ramp building (`v4.2`):** worker-days are ramp stone / 0.8 m³ plus loose fill and clearing / 1.6 m³ per worker-day.
  The crew is the smallest of 10% of the workforce cap, the ramp surface / 10 m², and the crew that would finish in
  one working year. `G7` bills that same crew. Before, `G6` used fixed site-wide rates and `G7` a different crew.
  Quarrying the ramp stone is counted in the quarry's total time.
- **Filling open channels (`v4.2`):** the notch $\tfrac{1}{2} w^2 \tan\beta$ per metre of path is filled after the last
  course, at the channel's own hauling pace, and added to the schedule.
- **Headway at corners (`v4.1`):** the time between blocks is the larger of the straight-lane time (train
  length plus a 25 m safety gap, divided by speed) and the corner time (turning plus clearing the corner,
  multiplied by lanes over turning slots when the pad holds fewer sledges than there are lanes). The two were
  added before, which double-counted the safety gap. The Micro-DES uses the same function
  (`engine2/ramp_kinematics.py`).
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

0. **Quarry levels in turn (`v4.29`, `engine2/schedule.py`):** a level can start once the level above it has cut a strip of `quarry_level_width_m` by `quarry_level_height_m` along the whole face. The wait is the usable stone in that strip (12% is waste, `v4.30`) divided by one level's rate, about 0.8 years for Khufu. A deeper level has a shorter face and fewer people, so its wait is the same. Before `v4.29`, all levels were open on the first day ([decisions](ai-workflow/v4.29-decisions.md)).
0. **Quarry volume (`v4.3`, `engine2/quarry.py`):** core and ramp stone, with rework and 12% waste, must fit in the measured
   volume of the main quarry: [2.21, 2.76, 3.31]M m³. While a south ramp stands, including one built only for the granite (`v4.11`; also a novel ramp up to where it enters the face, `v4.12`), the rock under it (average width with the sides of its own wall type, plus a
   setback of 13 m a side, times 26 m mean depth) is not available. The quarry's near edge is [240, 268, 314] m from the base.
   Needing more than the central volume gives `MARGINAL`, more than the high volume fails. The band and the setback have
   no source. Not counted: other quarry fields, credit for reused ramp stone, and the ground's slope under the ramp.
   **Peak headcount (`v4.16`):** the busiest course at its real pace. Quarry crews count until the last stone is cut, ramp builders until the last ramp stone.
   **Level crew (`v4.17`, `level_crew`):** the smallest crew that delays laying by at most 1%, using only time left before the deadline, with waiting for granite and barges counted (`v4.18`). The delay is charged. Before, stone piled up during a granite pause was laid in a 12-day sprint that set the headcount.
   Crews at work before the first course also count. Each ramp's reused stone is credited from the course after that ramp ends; a ramp written in parts counts as one.
1. **Quarrying & Linear Working-Face Concurrency:** 0.19 m³ per worker-day (0.07 to 0.35) and 1.5 workers per metre of face (1.05 to 2.5), changed together in `v4.16` ([why](ai-workflow/v4.16-decisions.md)). Local Giza Main Quarry (capped by active linear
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
   - **Declared timber (`v4.2`):** a novel machine may state `timber_m3_per_line`, all timber for one line including
     replacements. Otherwise 2,800 m³ per line is charged. The declared figure is not checked against the loads.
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
| Human sustained pull / power | $F_{\text{sus}}, P_{\text{sus}}$ | $110\text{--}196\text{ N}$ / $60\text{--}100\text{ W}$ | `BOUNDED` / T3 | 8–10 hr shift with heat derating |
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
  yields `1.30×` the output of one shift (`0.82 × 1.35` against `0.85`). Lifting, quarrying and the
  Micro-DES all read the same `two_shift_daily_multiplier`; until 2026-12-22 the quarry and Micro-DES
  still used the pre-`v3.2` value `1.55`. Underground work (`G8`) keeps `1.55`, because it is lamp-lit
  at any hour and has no extra night penalty (uncited, `[verify in E3]`). The model also charges full multi-shift worker headcount in both quarrying and stacking (plus `1.7×` return-walk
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
