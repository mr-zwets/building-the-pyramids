# Key Findings, Audit Record & Methodological Caveats

This page summarizes the current findings: Engine 1 (`G1–G6`), the 2D `SimPy`/`shapely` Micro-DES,
Engine 2 coupled supply (`G7`), optional Gate `G8`, cross-site checks on 11 monuments, and the
counterfactual experiments. Section 2 lists the Khufu plans that pass and the audit that broke others;
Section 3 lists the caveats.

> **What these results are:** simplified physical and logistical bounds, not historical proof and not
> 3D structural analysis. They identify which parameters move the bottlenecks and which ideas fail a
> conservation law. Every audit round was done by AI agents; no human engineer or Egyptologist has
> reviewed the model.

> **Status `v4.19` (23 December 2026).** Since `v4.16` courses are built in order, which made both ramp designs much slower; `v4.17` to `v4.19` fixed the errors Gemini then found ([latest changes](ai-workflow/gemini-review-v4.18-response.md)). Limits without a decisive basis are mostly conditions. The engine was then compared
> with 24 real jobs ([real-cases.md](real-cases.md)). On the held-out part it scored 6 hits, 9 misses and 5 uninformative: crew sizes had no
> overall bias, times were mostly wrong. Finding 1 is updated. Finding 3 was redone on `v4.29`, Finding 4 on `v4.28`. **The other findings on this page still quote `v4.4` numbers unless they say otherwise;** the
> current ones are in [reports/](../reports/README.md).

> **How to read robustness:** the share of 400 joint draws in which *this exact plan* still passes when all
> 38 engine constants vary over their bands ([contested-constants.md](contested-constants.md)). Friction,
> pulling force and rope strength stay fixed, nobody re-rigs the plan after a draw, and sampling noise is
> about ±5 points (95%). Where "with pull" is stated, pulling force, friction and rope strength vary too. It is not the probability that a method was used.

Numbers reproduce with:
```bash
uv run pyramids phase4
uv run pyramids phase5
uv run pyramids phase6
uv run python scripts/run_novel_insight_experiments.py
uv run python scripts/constant_sensitivity_audit.py --joint 400
uv run python scripts/rule_ablation_audit.py
```
Outputs are indexed in [reports/README.md](../reports/README.md). Dated history, including superseded
numbers, is in [findings.md](findings.md).

---

## 1. Findings

### Finding 1 — The First Two New Ramp Designs Miss 27 Years as Drawn; Four Later Designs Fit Under Conditions, Three of Them After a Repair; the Four Older Family Plans Fail

**1A. New designs (`plans/agent-runs/2026-12-22-*`)**, unchanged since they were drawn, on `v4.30`:

| Plan | Result | Base / `P90` | People | Stays possible | Main points |
|---|---|---|---:|---:|---|
| **Engineer** (Mode A) | **Blocked** (`G2`), and late | 35.4 / 44.5 yr | 13,756 | 0% | Its open road overlaps from course 168. One sledge team at a time can turn on its 8 m corner pads. With 8.4 m pads and two teams at once, which nobody has tried: 28.1 yr. The 65 m dry-stone ramp is treated as one block. [Repaired](../plans/agent-runs/2026-12-25-engineer-long-channel-repaired/trace.md): 35.9 / 45.6 yr, still blocked, because its levers lack cribs |
| **Traditionalist** (strict `W1a`) | **Over budget** (`G7`) | 28.0 / 34.5 yr | 11,878 | 42% | 1.0 year too slow since the quarry levels open in turn (`v4.29`) and ramp stone uses the ramp; 31 kPa bond with the face, unmeasured; rope posts in loose fill; on the hairpins pulling round a post takes 196 people where 86 fit |
| **Dreamer** (`W6`) | **Blocked** (`G2`) | 25.6 / 30.9 yr | 12,296 | 0% | Levers at the tip without staging; the swings probably stall at 42 of 45 degrees. Set in 4500 BCE for its timber |
| **Inheritor** (Mode A) | **Blocked** (`G2`) | 29.6 / 37.0 yr | 15,338 | 0% | Its new channels cut through the ramp whose stone it reuses |

**1A-2. Second round (`plans/agent-runs/2026-12-23-*`)**, drawn on `v4.20`, shown here on `v4.30`. **"Repaired":** as drawn, the open road cuts into itself near the top (`G2`), because corner pads are level. By one fixed rule the road there became a single narrow lane ([rule and results](ai-workflow/v4.26-decisions.md)):

| Plan | Result | Base / `P90` | People | Stays possible | Main points |
|---|---|---|---:|---:|---|
| **Engineer, one steep ramp** ([repaired](../plans/agent-runs/2026-12-23-engineer-one-steep-ramp-repaired/trace.md)) | **CONDITIONAL** (10) | 20.8 / 28.6 yr | 17,793 | 58% | In time in 78% of the shock runs. Three of the five files in a lane walk on the wet strip under the sledge (`v4.27`, `v4.28`); 19.1 years if all had steps, 22.9 if none. 101 m dry-stone ramp treated as one block; 14% more stone than the central quarry volume. At a 25 m gap between empty sledges, instead of our unsourced 10 m, it takes 26.2 years |
| **Sequencer, roads of missing stone** ([repaired](../plans/agent-runs/2026-12-23-sequencer-road-of-missing-stone-repaired/trace.md)) | **Over budget** (`G7`) | 33.7 / 45.3 yr | 15,207 | 18% | The first repair (23.6 years) rested on an error in the engine. The same rule now needs one narrow lane from course 107 up. Not tuned; a new design might do better. No filled roads have been identified |
| **Mason, two stone ramps** (strict `W1a`) | **Over budget** (`G7`) | 33.2 / 41.2 yr | 12,275 | 5% | Its levers work only on the south side, where blocks arrive. On its narrow lanes few or none of the people stand on steps |
| **Dreamer, air cushions** (Mode A) | **CONDITIONAL** (16) | 18.0 / 22.4 yr | 21,646 | 100% | The motion is not simulated; the steps support too little of the block. The six messages about operators for the beams come from a rope-tackle rule that does not suit cushions. No find supports it |

**1A-3. Third round**, drawn on `v4.24`, shown here on `v4.30`:

| Plan | Result | Base / `P90` | People | Stays possible | Main points |
|---|---|---|---:|---:|---|
| **Minimalist, one rubble ramp** ([repaired](../plans/agent-runs/2026-12-23-minimalist-one-rubble-ramp-repaired/trace.md)) | **CONDITIONAL** (11) | 23.4 / 30.6 yr | 19,161 | 64% | Rubble ramp to 65 m, one open channel, levers for the tip. In time in 52% of the shock runs. It needs 8% more fuel than our ceiling (3% on `v4.28`). With turns of 3 or 4 minutes instead of 2 it takes 27.7 or 32.1 years. A wall of up to 21 m behind the pads is unchecked |
| **Dreamer, ropes over the edge** (Mode A) | **Blocked** (`G5`) | 20.5 / 26.5 yr | 28,342 | 0% | Needs 3,216 oxen in two shifts and keeps 3,000. Its granite would arrive 1.6 to 3.8 years late, by its agent's own figures |

- **Two ideas from a brainstorm (`v4.29`).** [Rolling blocks](../plans/agent-runs/2026-12-25-steep-ramp-rolling-blocks/trace.md) in the steep ramp: 64.2 / 86.6 yr, 13,682 people, over budget. [Granite that rises with the building](../plans/agent-runs/2026-12-25-edge-ramp-rising-granite/trace.md) in the edge ramp: 40.4 / 52.0 yr, 11,271 people, no longer blocked by its corners but over budget.
- **Second round.** [Two roads at the head of the steep ramp](../plans/agent-runs/2026-12-25-steep-ramp-two-roads/trace.md): **CONDITIONAL** (14), 19.8 / 27.0 yr, 17,950 people. [Granite that rises from 20 m](../plans/agent-runs/2026-12-25-edge-ramp-granite-from-20m/trace.md): over budget, 35.5 / 46.8 yr. [The same with four narrow lanes](../plans/agent-runs/2026-12-25-edge-ramp-low-ramp-four-lanes/trace.md), designed after seeing the results: **CONDITIONAL** (25), 26.6 / 33.8 yr, 10,856 people, in time in 9% of the shock runs.
- **The Red Pyramid** can be built in the engine in 14.5 years with 16,743 people, or 17.9 with 12,071. Dated marks are read as about 17 years, or 10 to 11. With a quarry as large as Giza's it fits the long reading, not the short one, so the engine is not too slow everywhere. This does not confirm it: the workforce and the quarry front are unknown ([result](ai-workflow/red-pyramid-test-rules.md)).

"Stays possible" varies only the engine's own constants. It does not say that a plan is likely.

- **Scaffolding for the levers** is designed separately and not charged by the simulator: 116 to 155 m³ of timber and 0.6 to 0.8 years ([design](ai-workflow/staged-levers-design.md)). It takes the Traditionalist to 28.7 years.
- **The rest of the complex** adds 4 to 11% masonry on top ([calculation](finished-complex.md)).
- **Quarry rate:** at 0.13 / 0.19 (used) / 0.26 / 0.35 m³ per worker-day the Traditionalist takes 35.6 / 28.0 / 23.5 / 20.7 years and the Engineer 42.0 / 35.4 / 31.7 / 28.9.
- **Turn time (`v4.8`)** has no measurement. The engine uses 2 min per right angle and 3.5 per hairpin:

| Minutes per right angle (hairpins in proportion) | 0.5 | 1 | 2 (used) | 2.8 | 4 | 6 | Breaks 27 yr above |
|---|---:|---:|---:|---:|---:|---:|---:|
| Engineer | 25.6 | 28.5 | 35.4 | 40.9 | 49.3 | 63.1 | 0.7 min |
| Traditionalist | 23.4 | 24.7 | 28.0 | 30.6 | 34.5 | 41.1 | 1.7 min |

- **The 27 years are an estimate too.** Readings of Khufu's reign run from 23 to 46 years. At a limit of 30 / 34 / 40 years the Traditionalist is done in time in 30 / 86 / 100% of the shock runs and the Engineer in 0 / 2 / 53% ([details](sites/giza-khufu.md)).
- **Lever speed** hardly matters for these designs, because levers move under 0.2% of their stone. A levers-only build with a granite ramp takes 43 years at our 45 min per step and fits 27 only below 17 min, with staging and about 31,000 people.
- **Times are not confirmed.** The engine missed most measured times. In the sealed test, against another computer model of an edge ramp, our times were 13 to 28% longer. That failed [a test fixed beforehand](ai-workflow/sealed-test/results.md). It also failed on how the pace changes with height, so we make no claim about that for edge ramps.
- **Not independent evidence.** The designers and the engine's author are Claude models. Gemini reviewed `v4.10` to `v4.27` and found two material errors each in `v4.25` and `v4.26`. They are fixed in `v4.27`. Gemini found only small points in it, settled in `v4.28`. Two Gemini reviews of `v4.28` and `v4.29` found six errors, fixed in `v4.30`; none changes a verdict ([answer](ai-workflow/gemini-review-v4.29-response.md)).
- **A leaning ramp (`v4.24`)** was missing until now. It stands on the ground and needs no joint with the face, but it does not save time:

| Quarry benches, the same for all | 2 | 3 | 5 |
|---|---:|---:|---:|
| Stone ramp, leaning ramp, channel ([repaired](../plans/agent-runs/2026-12-23-leaning-rubble-ramp-repaired/trace.md), drawn with 3) | 30.2 yr | 26.1 yr | 23.4 yr |
| The same without the leaning ramp (2 and 5 benches on `v4.28`, not redone) | 29.8 yr | 26.2 yr | 21.9 yr |
| Traditionalist (drawn with 2; needs a joint of 31 kPa) | 28.0 yr | 24.0 yr | 21.1 yr |
| Engineer, one steep ramp, repaired (drawn with 5) | 29.4 yr | 23.8 yr | 20.8 yr |
| Minimalist, repaired (drawn with 5) | 29.2 yr | 25.8 yr | 23.4 yr |

  The repaired plan is **CONDITIONAL** (18): 26.1 / 32.7 yr, 15,482 people, stays possible in 38%, done in time in 13% of the shock runs. **Compare plans only at the same number of benches.** Much of the difference between the plans as drawn comes from that number.

**1B. The quarry (`v4.3`).** The main quarry starts about 268 m south of the pyramid (240 to 314 m) and gave about
2.76M m³ of rock ([AERA](https://aeraweb.org/great-pyramid-quarry/)). The pyramid alone needs about 2.39M m³ in this
model, waste included.

| Plan | Ramp foot from the base | Over the quarry | Stone needed, total | Against 2.76M m³ |
|---|---:|---:|---:|---:|
| Engineer | 515 m | 247 m | 2.83M m³ | 5% more |
| Traditionalist | 245 m | none | 2.63M m³ | fits |
| Dreamer | no ramp | none | 2.39M m³ | fits |

- **A warning, not a failure.** The volume is approximate, and other quarries at Giza have not been measured. A larger shortage
  becomes a condition.
- **The extra stone is the ramp itself.** Both plans build a solid ramp of cut stone. The excavated ramp remains
  are rubble and clay ([Hawass](https://gizapyramids.org/static/pdf%20library/hawass_fs_stadelmann.pdf), pp. 57–58).
- **An old objection.** Hawass (p. 57) rejects a straight ramp to the full height because it would extend "over and beyond
  the quarry". The scholars' own ramp rises from the quarry to about 30 m at the southwest corner. The Engineer's
  stops at 65 m, but still has the quarry problem.
- **Rubble instead of cut stone (`v4.6`).** Rubble ramps need sloping sides, which makes them two to three times larger. All three ramp plans then have no
  hard failure at any strength tried (0 to 74 kPa), though conditions remain. In `v4.4` they failed at 14 kPa, on limits that are now conditions.
  Nobody has measured the strength of the Giza material.
- **Reused ramp stone (`v4.5`)** is no longer counted twice, which saves the Engineer stone.
- **Not in the robustness figures:** those draws keep the quarry volume fixed.

**1C. Older family plans**, not redesigned:

| Family | What the review found | Effect |
|---|---|---|
| Outside ramp | Nothing checked whether a ramp can stand on the 51.8° face. By friction alone its safety factor is μ / tan(slope) = 0.6 / 1.27 = **0.47**, whatever its width; 1.20 is required | Blocked (`G3`) |
| Inside ramp (Houdin) | One spiral tunnel was counted as four, one per face | 16.0 → **32.3 yr**: over budget (`G6`, `G7`) |
| Edge channels (Rosell Roig) | Open channels were checked for 2.5 m headroom, not for the height of the wall behind them (width × 1.27) | Blocked (`G2`): 3.3 m between channels near the top, 9.2 m needed |

Two rules were too strict and were relaxed at the same time: the safety gap between sledges was added on
top of the time spent turning a corner, and the heaviest blocks (Course 1) were tested as if hauled up a
ramp although they are set at ground level.

**What would rescue them:**
- **Outside ramp.** If the ramp is keyed into the face with about 77 kPa of shear resistance (less for the
  narrow upper part), the reference build passes in 18.9 years (Exp 10). A plan must now declare this
  seating and how it is made. A gypsum or stepped joint might provide it; a loose-fill body would not.
- **Edge channels.** Rosell Roig's own design uses one-way channels 3.8 m wide and cuts from four to two at
  course 184 and to one at course 199 ([arXiv:2511.06112](https://arxiv.org/abs/2511.06112)). The archived
  plan has four two-way channels, 7.2 m wide, all the way up, so its failure does not carry over to his design. The Engineer plan above uses a single channel.
- **Inside ramp.** A second or third lane speeds it up but widens the tunnel.

Among the 16 baseline plans, only the one that assumes ancient high technology (`11-w3`) passed on `v4.4`. On `v4.15` none passes as written: `11-w3` and the
elephant plan run 8 to 13.5 m wide machinery up to a 0.64 m wide tip. Both are conditional again if levers finish the last courses (`scripts/tip_finish_check.py`).

### Finding 2 — AI Review Rounds Added Rules That Mostly Blocked Unconventional Plans
One automated review round (`v3.2`) added nine categorical rules, none with a citation. Those rules
account for 16 of 23 categorical blockers on `NOVEL_COMPATIBLE` Khufu plans, but 1 of 14 on `ATTESTED`
ones ([rule-ablation-audit.md](../reports/rule-ablation-audit.md)). Several may well be right: loose
rollers on a steep slope are a real hazard. The blockers come from
only five plans. The skew probably arose because audits were triggered mainly by unconventional plans that
passed. [methodology.md](methodology.md) §5 lists the countermeasures, and
the nine rules are queued for a human engineer
([human-engineer-review-sheet.md](human-engineer-review-sheet.md)).

### Finding 3 — Extra Workers and a Year-Round Canal Barely Change the Schedule; Quarry Faces and Working Time Do (Exp 7, Exp 8)
One assumption changed at a time on the strict Old Kingdom reference build (`agent3-strict-w1a-v7`, one
shift, two quarry benches), on `v4.29`. **Every row is also blocked by the levers at the tip (`G2`) and by ramp sliding (`G3`)**; the table
shows what happens to the time.

| Change | Base | Shock `P50` | On time (`27 yr`) | People | Reading |
|---|---:|---:|---:|---:|---|
| **None (reference)** | 30.2 yr | 33.6 yr | 0% | 13,500 | Quarry-bound |
| One quarry bench | 37.8 yr | 41.1 yr | 0% | 12,000 | Among the largest effects in the table |
| Three / four benches | 27.0 / 25.6 yr | 30.4 / 29.2 yr | 7% / 20% | 15,400 / 17,300 | Still quarry-bound. Each deeper bench starts later (`v4.29`) |
| Two shifts | 23.4 yr | 26.3 yr | 63% | 19,700 | Faster, but needs half as many people again |
| 240 / 340 working days a year | 37.5 / 26.7 yr | 41.5 / 29.8 yr | 0% / 10% | 13,500 / 13,200 | Calendar matters nearly in proportion |
| Coerced labour (`0.68×` output, 12% rework) | 40.2 yr | 44.6 yr | 0% | 14,500 | Follows directly from the assumed output penalty, which has no source |
| Year-round canal / wetter catchment | 30.2 / 30.2 yr | 33.3 / 33.3 yr | 0% / 0% | 13,300 / 13,300 | No change in base time: more than 95% of the stone is local |
| Workforce cap 12,000 / 50,000 instead of 35,000 | 30.5 / 30.2 yr | 34.0 / 33.6 yr | 0% / 0% | 11,000 / 13,500 | Small loss below, no gain above |
| 250 elephants, dry climate | 30.2 yr | 33.6 yr | 0% | 14,800 | No gain: the quarry sets the pace |

**Extra workers help only up to a point,** because quarry output is set per metre of rock face. That limit is an unsourced input.

**Which part sets the pace depends on two unsourced constants** (`quarrymen_per_m_face`, `extra_bench_face_gain`). Until `v4.15` some builds
were limited by the ramps instead. Now the four older family plans are all quarry-bound, except the edge channels with four benches.

### Finding 4 — Blocks of 200 Tonnes and More Need More People on the Ropes Than Our Crowding Limit Allows (Exp 4)

**Corrected on 2026-12-24.** This page used to report a "wall" of about 200 to 250 tonnes for hauling by people alone. That was our own limit on
how many people can pull one block, not physics. The limit has no firm source, so since `v4.6` it is an open condition and no longer a failure. This page had not followed.

The sweep pulls one block straight up a ramp on wet clay: 8 slopes from −1 to 8.5% and 7 widths from 12 to 50 m, 48 ropes of 90 mm. On `v4.28`:

| Block | Possible, of 56 | Of those, within the crowding limit |
|---|---:|---:|
| Puma Punku, 131 t sandstone | 42 | 29 |
| Sacsayhuamán, 120–128 t limestone | 42 | 33 |
| Khafre's temple, 200 t wall stones | 35 | 0 |
| Khafre's temple, 400 t stone | 33 | 0 |
| Baalbek, 800 t | 33 | 0 |

- **What this means.** Up to about 130 tonnes people can do it with the crew sizes we accept. From 200 tonnes on they can do it only if far more people pull one stone than we
  have evidence for: about 1,160 for 200 tonnes on the flat, 2,320 for 400 and 4,640 for 800. At 800 tonnes most cases also use ropes below their normal safety margin.
- **Not a clean boundary.** The sweep has no block between 131 and 200 tonnes. Slopes of 0% and less fail because the blocks have to end up higher than they start, and 0.5% at Khafre and Baalbek because the ramp gets too long for the site.
- **Khufu's 60 t granite beams:** steady pulling at 8.5 to 9.5% needs more people than an 8 m corridor holds. Every plan here uses short heaves on a wider ramp, or a counterweight.
- **Machines.** The Bronze Age capstan plan for the 400 t stone and the Roman one at Baalbek are possible under conditions too; both need more people than fit by our limit. No capstan sockets have been found at Khafre's temple; lever bosses have.
  Wooden rollers get through in about as many cases as sledges ([raw results](../reports/novel-insights-experiments.json)). This page used to say that they are crushed. The engine still warns that heavy blocks overload them, but that too is a condition now.

### Finding 5 — Petrie's `2.09 m` Grand Gallery Envelope, `54.1 m → 8.25°` Slipway Geometry & Course-1 `6.34 t` Pinch (Exp 5)
Running **200 correlated T3 primitive + monolith-mass (`45–72 t`) Monte Carlo draws** highlights
three concrete geometric constraints on Khufu reconstructions:
1. **Real `2.09 m` Grand Gallery width (Petrie 1883):** Above its `0.52 m` benches (narrowing back
   to `1.04 m` at the corbelled ceiling), even **3 staggered longitudinal cross-beam tiers** cap
   parallel sheaves at **`27 × 85 mm`** or **`21 × 110 mm`** (`1.68–1.69 m <= 1.78 m`).
2. **Real 3D Grand Gallery orientation & termination (`v3.2`):** The Grand Gallery starts north of
   center at `z ≈ 21.3 m` (fed from the North), climbs southward at `26.2°`, and **terminates at
   `z = 42.9 m`** (`21.6 m` below Campbell's chevrons at `64.5 m`). An `8°` internal slipway from
   `z = 43 m` reaches only `z = 54.4 m` at pyramid center; only raising the handover deck to
   `z ≈ 54 m` lets an `8.25°` (`0.145`) internal slipway reach `64.6 m` cleanly without exceeding the
   `2.09 m` gallery rope limit.
3. **Course-1 blocks (withdrawn in `v4.1`):** this page used to report a traction "pinch" for the 6.34 t blocks
   of Course 1. They are set at ground level and never climb the ramp. With that corrected, none of the
   200 draws fails traction for either plan.

### Finding 6 — Uncapped Rankine Retaining-Wall Scaling & Mudbrick Crushing Reference Curve (Exp 2)
Standard Rankine gravity-wall mechanics (textbook geotech, included as a quantitative reference
curve rather than a discovery) separates straight-ramp wall materials cleanly under `v3.2`
cracked-base toe bearing (`q_max = 2W / 3x_res` when `e > B/6`):
- **Cellular mudbrick/tafla walls (`0.95 MPa` compressive ceiling):** Pass at **`H <= ~20–22 m`**
  (`FoS = 1.42` at `20 m`), then crush above **`~24–25 m`** (`FoS = 1.14` at `25 m`, `0.95` at
  `30 m`) — the same order of height as the mudbrick ramp remains reported at Meidum, Lisht, and
  Karnak (qualitative comparison; heights not digitized `[verify in E2]`).
- **Dressed-stone gravity walls (`8.25 MPa`):** Stay structurally stable (`FoS ≈ 1.73–1.76`) at all
  heights, but their masonry volume scales cubically ($V_{\text{walls}} \propto H^3 / \text{grade}$):
  `0.8%` of Khufu at `20 m`, `7.9%` at `43 m`, `21.4%` at `60 m`, `52.2%` at `81 m` (while
  overflowing Giza's `750 m` South plateau past `H ≈ 64 m` at `8.5%`).
- *(Exp 3 Bent Pyramid note: Flattening Dashur's Bent Pyramid `54.45° → 43.37°` at `z = 47 m` cut
  total volume by `8.7%` and remaining upper masonry by `32.5%`, subordinate archaeologically to
  soft-foundation differential settlement and inward-to-horizontal course transition.)*

### Finding 7 — Datum-Split Energy Floor, Neutral Fringe Bounds & Optional Subterranean `G8`
- **Datum-split gravity floor:** Lifting Khufu's `2.13M m³` (`4.97 Mt`) net masonry costs **`1.95 TJ`**
  above base (`z = 0`), plus **`0.70 TJ`** out of the `-15 m` quarry and **`0.09 TJ`** up the
  `+43.5 m` harbor escarpment (`2.74 TJ` pure gravity floor; **`~9.5–12.2 TJ`** mechanical work
  across the Bronze-Age family plans).
- **Neutral fringe evaluations:**
  - *Manual Nile-pumped water-lock (`08`):* `HARD_FAIL` (`~27.9 TJ` pumping work, `~64 yr`, karst
    seepage, `>60 m³` pontoon displacement per granite beam). Even under a hypothetical
    `green_sahara_wet` gravity catchment (`wildcard-water-lock-rescue-v1`), hydrostatic sliding caps
    lock head at `<= 6.1 m` and Giza watershed elevation caps gravity supply at `z <= 60 m`.
  - *High-lime cast geopolymer (`12`, `5%` CaO at `900 °C`):* Fails arid `2560 BCE` biomass fuel
    (`~207 kt > 140 kt` ceiling); rescues only under `green_sahara_wet` (`350 kt` ceiling,
    `wildcard-geopolymer-rescue-v1`), while low-lime recipes remain constrained by T1 petrography
    (horizontally bedded nummulites, Klemm & Klemm 2008) and Merer's solid-block logs.
  - *Arid `2560 BCE` oxen (`wildcard-arid-oxen-v1`):* Fails on multi-yoke harnessing (`28 > 24` cap)
    and steep wet-clay hoof slip rather than arid fodder (`3.6 / 15.0 kt/yr`).
- **Optional Subterranean Gate `G8` (`--subterranean`):**
  - *Mapped Khufu (`1×` scale):* Adds `~0.2–1.2 yr` site-leveling & seal friction
    (`wildcard-subterranean-g8-khufu-v1`, `~17.8 yr`; since `v4.1`–`v4.2` its zigzag ramps also slide and overlap, and it exceeds its workforce), while its narrow `1.05 × 1.20 m` blind
    tunnel misses the Course-20 seal window — consistent with the unfinished Subterranean Chamber.
  - *Djoser (`5.7 km` real labyrinth):* Underground work takes `> 4–10 yr` even across `12` shafts,
    making subterranean excavation a primary schedule driver rather than an afterthought.
  - *Giza `42–45 m` Nile karst water-table wall vs. dry Saqqara (`59 m` ASL):* Deepening Giza shafts
    to `~45 m` below base intersects peak *Akhet* karst seepage (`~324 m³/d`), whereas Saqqara's
    higher terrace keeps Djoser's `28 m` shaft dry (`~1.4 m³/d`).

### Finding 8 — The Counterweights Need Rope Thicker Than 6.5 cm (Exp 9)
The thickest Egyptian rope we can date is papyrus rope from the Tura quarry caves. Its thickness is
given two ways: about 2.5 inches (6.4 cm) by Lucas (1948, p. 161), and "approximately 8 cm" by
[Hall (2025)](https://www.electrummagazine.com/?p=4746), who takes it from personal communication without
written records. Hall also dates it to about 320–20 BCE, more than two thousand years after Khufu. The engine allows
11 cm, which has no dated source. [Wendrich (2008)](https://link.springer.com/rwe/10.1007/978-1-4020-4425-0_8686) describes papyrus ropes of up to
16 cm. We could not read a date or a find spot for them, so they do not show that Khufu had them.

| Granite ropes of at most | Outside ramp (planned: 28 × 85 mm) | Houdin and Rosell Roig (planned: 24 × 75 mm) |
|---|---|---|
| 6.5 cm | too thick as planned; holds with more, thinner ropes | **too weak**, also when re-rigged (20–60 ropes tried) |
| 8 cm | too thick as planned; holds with more, thinner ropes | holds as planned |
| 11 cm (engine limit) | holds as planned | holds as planned |

The table covers the rope gate (`G4`) only. A single surviving rope shows what was made, not what was
impossible, so thickness does not block a plan. Any rope above 8 cm, the more generous figure, is labelled
**unattested** in the report. That applies to the outside ramp's 85 mm ropes.

### Finding 9 — Smoothing Menkaure's Granite Would Have Roughly Doubled the Granite Work (Exp 1, Exp 1b)
The bottom 16 courses of Menkaure's pyramid (~3,500 blocks, ~7,000 m² of outer face) are Aswan granite
whose outer faces were mostly left rough. One question is how much work smoothing them would have added.

The input assumptions largely fix the ratio. Smoothing raises the dressed share of each block from
0.38 to 0.54 and the depth removed from 1.2 to 1.65 cm, which gives 1.95 times as much stone to pound
away. The years depend on the pounding rate, which published experiments put anywhere between 5 and
25 cm³ per hour:

| Pounding rate | Rough faces, prep / total | Smoothed faces, prep / total |
|---|---:|---:|
| 5 cm³/hr | 38.0 / 41.3 yr | 74.2 / 77.6 yr |
| 12 cm³/hr (central) | 17.1 / 20.4 yr | 33.3 / 36.6 yr |
| 25 cm³/hr | 9.3 / 12.6 yr | 18.1 / 21.4 yr |

Assumptions: 450 granite workers and a 22-year reign.

- **What holds:** smoothing roughly doubles the granite work at any pounding rate, given those inputs.
- **What does not:** the claim that rough faces are exactly what fits the reign. At the central rate the
  rough version fits (20.4 of 22 years); at the slow end neither version fits; at the fast end both do. Crew size shifts the years in the same way.
- **Other explanations remain:** the usual one is that the king died before the work was finished. The
  model is compatible with that and does not test it.
- **For comparison:** all 96 courses in rough granite would take ~55 years of prep at the central rate,
  and Khafre's single granite course ~3.3 years.

---

## 2. The Four Older Family Plans, and the `v3.2` Audit

### 2A. The Four Older Plans (Dry Climate, `2560 BCE`)

Times are base / slow case (`P90`). Robustness is 0% for all four, because each now fails at the central
constants.

| Family | Representative plan | Verdict | Base / `P90` | People | Ramp fill | Open problem |
|---|---|---|---|---:|---:|---|
| **1. Outside ramp**, wrapping upward, stepped granite ramp, levers at the tip | `agent3-strict-w1a-v7` | **PHYSICALLY_BLOCKED** (`G3`) | 18.6 / 23.0 yr | 18,110 | 0.60M m³ | No declared grip on the face; no ruins of tall retaining walls; the south ramp crosses the main quarry |
| **2. Inside ramp** (Houdin 2007), spiral tunnel and Grand Gallery counterweight | `04b-houdin-steelman-2shift` | **BUDGET_EXCEEDED** (`G6`, `G7`) | 32.3 / 46.6 yr | 17,139 | 0.29M m³ | One tunnel is too slow; ScanPyramids has not confirmed a spiral; sheaves are unattested in the 4th Dynasty |
| **3. Edge channels** (after Rosell Roig 2025/26) and Grand Gallery counterweight | `06b-rosell-roig-steelman` | **PHYSICALLY_BLOCKED** (`G2`) | 17.1 / 21.7 yr | 10,831 | 0.01M m³ | Channels overlap near the top; no backfilled channels identified. On `v4.29` 24.4 yr as drawn; [repaired](../plans/agent-runs/2026-12-25-rosell-roig-edge-ramp-repaired/trace.md) 35.8 / 46.7, or 26.9 with four narrow roads for as long as they fit; its beams still cannot turn |
| **4. Human counterweights** on the 52° face (AI design) | `agent1-blind-balanced-funicular-hybrid` | **PHYSICALLY_BLOCKED** (`G2`, `G7`) | 15.1 / 20.7 yr | 30,004 | 0.53M m³ | Upper channels overlap; over its own 25,000 cap; riding sledges on a 52° slope is hazardous; no trace at Giza. On `v4.29` 20.6 / 26.8 yr as drawn; [repaired](../plans/agent-runs/2026-12-25-human-counterweights-repaired/trace.md) 29.7 / 40.3, or 23.9 / 31.4 with four narrow roads for as long as they fit; still over its cap |

If its ramps are keyed into the face, family 1 passes and survives 77% of 400 joint draws. The open-corner
zigzag variant without sheaves no longer passes even with seating: its stacked hairpin legs overlap (`G2`, `v4.2`).

### 2B. The `v3.2` Cold-Read Audit Casualty Log (Wildcards Broken by `v3.2` Rules)
Prior to `v3.2`, several Wildcards passed our internal AI red-teamed simulator (`v2.6–v3.1`). A
zero-history 3-critic Cold-Read Audit (AI personas: Egyptologist, Civil/Rigging Engineer, Science
Editor; not human experts) reported **10 physical and geographic omissions**. Patching them in `v3.2`
broke every Wildcard below.

> **Rule-ablation qualifier** ([reports/rule-ablation-audit.md](../reports/rule-ablation-audit.md)):
> 6 Khufu plans passed in `v3.1` and fail in `v3.2` (Stealth, Herodotus-Isler, Desert Minimalist,
> Wind-Treadwheel, hydro-roll tower, green-Sahara elephants). For 5 of them every categorical rule
> that now blocks them was introduced in `v3.2` (`9` rules, none cited); Wind-Treadwheel is also
> blocked by a `v2.1` capstan rule that the `v3.2` `4.5 m` capstan spacing activated. Their other
> failures are duration, fuel or timber budgets. These failures are robust to `±25%` threshold changes but not yet to the question
> of whether each `v3.2` rule is correct. That needs a sourced or human-expert review of those 9
> rules (listed in the report).

| Archived Wildcard (`plans/wildcards/`) | Pre-`v3.2` Claim (withdrawn) | **Verdict at `v3.2`** | Exact Simulator Bug(s) Exposed by Cold-Read Audit |
|---|---|---|---|
| **#10: Zero-Evidence Stealth Architect** (`wildcard-stealth-zero-trace-v1.yaml`) | *"Dissolves missing ramp paradox (`18.7 yr`, `0 m³` masonry)"* | **`HARD_FAIL` (`G2, G4, G5, G6, G7`) — `48.1 yr`** | (1) **Wrong end & height of Grand Gallery:** real gallery starts north of center (`z=21.3 m`), rises southward, and **ends at `42.9 m`** (`21.6 m` below Campbell's chevrons); (2) hardcoded `240 s` `FLANK_TRACK` headway hid `1.73 m/s` hoisting (`10×` cap); (3) impossible loose `rolling_wood` rollers on `20%` and `51.84°` slopes + wood crushing; (4) `633 > 270` crest-hauler crowding on Course 184 deck. |
| **#1: Herodotus-Isler Family #5** (`wildcard-herodotus-isler-steelman-v1.yaml`) | *"Resurrects zero-ramp Herodotus (`20.1 yr`)"* | **`HARD_FAIL` (`G2, G4, G5, G6, G7`) — `40.7 yr`** | (1) Khufu's `51.84°` step tread (`0.51–0.70 m`) is too narrow for `1.1–1.4 m` multi-tonne blocks + 14-man lever crew without exterior scaffolding; (2) loose `rolling_wood` on `51.84°` face; (3) height-independent `260 s` `ROLLING_CRADLE` headway. |
| **#7: `4,428`-Worker Desert Minimalist** (`wildcard-desert-minimalist-v1.yaml`) | *"Minimum viable state is `~4,400` people (`20.9 yr`)"* | **`HARD_FAIL` (`G2, G4, G5, G7`) — HC `5,514+`** | (1) Same impossible `z = 22.9 m` Grand Gallery handover (`G2`); (2) loose `rolling_wood` unstable on `16–22%` grade (`sin θ > μ_r cos θ`) + Hertzian crushing (`G4/G5`); (3) `supply.py` under-billed quarry haulers by `~4×` vs. work-energy (`752 MJ/day`), assigned `28` people to `550` donkeys, and used an ultra-lean `16%` camp ratio. |
| **#9: Wind-Sail & Treadwheel** (`wildcard-wind-treadwheel-v1.yaml`) | *"Zero-ramp, zero-CW PASS (`19.7 yr`)"* | **`HARD_FAIL` (`G2, G4, G5, G6, G7`) — `42.5 yr`** | Loose `rolling_wood` on `51.84°`, unshored `0.43 m` apex step-levers from Course 163, height-independent cradle kinematics, and `4.5 m` capstan circle spacing (`651 > 384`). *(Note: the separate wind-power estimate — Giza's `4–6 m/s` Etesian winds against a `5–7 kN` direct-torque requirement without gearing — does not depend on the bugs above.)* |
| **#4: Khafre `400 t` Bronze-Age Capstans** (`wildcard-khafre-400t-bronze-age-v1.yaml`) | *"60–80 wooden capstans solve Khafre `400 t` (`1.77 yr`)"* | **`HARD_FAIL` (`G5`: `1,890 > 1,152` operators)** | Realistic `4.5 m` capstan sweep-bar circle spacing (replacing `1.5 m`) blocks packing `1,890` capstan operators into a `54 m` yard — matching archaeology (no bedrock capstan sockets at Khafre; real blocks show basal lever bosses). |
| **#11: Baalbek `800 t` on Plain Oak Rollers** (`wildcard-baalbek-roman-limit-v1.yaml`) | *"800 t passes on Roman oak rollers (`1.08 yr`)"* | **`HARD_FAIL` (`G4` oak crushing `22.9 > 15.5 MPa` + `G5`)** | Removing the `has_hardened_tech` wood-crushing bypass shows `800 t` crushes plain oak rollers. Switching Archetype D to **Adam (1977)'s greased oak skids (`flat_sledge`) + `24 m` workyard** restores `800 t PASS` (`1.08 yr`) while `1,650 t` DAI still `HARD_FAIL`s `G5`. |

## 3. Eight Explicit Methodological & Archaeological Caveats

1. **Macro analytical bounds + 2D Micro-DES, NOT 3D FEA or dynamic rigging validation:** `G1–G8`
   use 1D closed-form mechanics, Rankine earth pressures, Hertzian line contact, and 2D
   `SimPy`/`shapely` queueing. They do not model 3D foundation karst settlement, dynamic rope
   snap-back waves, wooden axle thermal charring cadence, multi-line load-equalization across 40+
   parallel ropes, or quarry-to-base overland traffic queues.
2. **Automated AI red-teaming is NOT academic peer review:** All 5 internal review rounds were
   automated LLM subagent audits. As our `v3.2` Cold-Read Audit proved, LLM-on-LLM red-teaming is
   strong at catching algebraic/code loopholes (30+ closed), yet still misses real-world rigging and
   site-geography errors until fresh domain scrutiny is applied.
3. **Feasibility ≠ historical proof (`ATTESTED` tools ≠ attested ramp footprint):** Each of the 3
   published Khufu families carries a real archaeological tension: missing
   `23–34 m` stone retaining-wall ruins & quarry overlap (Family 1), no *ScanPyramids* spiral tunnel
   or 4th-Dynasty rotating sheaves (Family 2), or no observed 4-channel core backfill seams (Family
   3).
4. **Simplified subterranean rock & air models (`G8`):** Gate `G8` uses a simplified rock-mass
   bearing ratio (`0.22 × UCS`), a clamped bedded-slab flexural check (`2.0 m` Member II bed), and a
   1D exponential O₂/CO₂ lamp-endurance approximation (`exp(-L/95)`). These are order-of-magnitude
   systems screens, not full Hoek-Brown / Diederichs-Kaiser voussoir rock mechanics or 3D
   buoyancy-driven tunnel CFD.
5. **On-site workforce floor excludes the agricultural hinterland:** Even after `v3.2` fixed
   energy-consistent quarry haulers, donkey drovers, and raised on-site camp/trades support to `28%`
   (`~19.7k` people on `agent3-v7` at its own cap; Finding 3), total *national* population required to feed, clothe, and rotate crews across Egypt was
   much larger.
6. **Khufu reign uncertainty (`~23–27 yr`) & wide empirical error bars (`2.5–6×`):** Stone-working
   rates (`Stocks 2003`: `3–18 cm³/hr` sawing, `5–25 cm³/hr` pounding) and quarry output (`0.20–0.55
   m³/worker-day`) span `2.5–6×` ranges. Always read headline durations as approximate ranges
   alongside `P10 / P50 / P90` Monte Carlo intervals rather than 2-decimal precision.
7. **Unmodeled or weakly supported mechanisms:** Short-stroke multi-lever inching (for Khafre's `200–400 t` temple
   blocks with basal lever bosses) is modelled with unsourced limits (`MA ≤ 8`, grade `≤ 4%`,
   `~35 m/day`); steep `51.84°` wet-tafla retention uses uniform evaporation rather than
   runoff hydraulics; and our T3 lower rope bound (`18 MPa`) comes from a desiccated papyrus rope
   from the Tura caves, probably Graeco-Roman rather than Old Kingdom (fresh flax/halfa cordage reached `30–65 MPa`).
8. **Composite & non-Egyptian site abstraction:** `giza-khafre-temple` combines upper mortuary
   temple monoliths (`~68–70 m` ASL) and valley temple pillars (`~20 m` ASL) at a `58 m` ASL datum,
   and Andean/Roman sites reuse Giza-calibrated physical primitives without site-specific
   recalibration.

---

## 4. Audit & Hardening Changelog

- **`v2.0` (3-Agent Red-Team + Hard Realism):** Added quarry benches, granite deadline, copper
  ceiling, Rankine wall scaling, and Micro-DES corner deadlocks.
- **`v2.1 → v2.2` (AI Audit Rounds 1–2):** Uncapped Rankine $V \propto H^3$ + `0.95 MPa` mudbrick
  crushing; Menkaure `3,500`-block dolerite/anathyrosis model; typed `NovelAssumptionParams`;
  Newton's 3rd Law on capstans; Bronze-Age `flat_sledge` `mu_k >= 0.14`; megalith South plateau run.
- **`v2.3` (Mandatory Pharaoh Whistleblower Debrief — 12 of 15 exploits closed):** Fixed `p_ratio`
  cancellation (`coerced_slaves`); enforced Petrie's real `2.09 m` Grand Gallery width (`27×85` /
  `21×110 mm` 3-tier cap); `2T cos θ` crest pullout; living-climber gondola packing & `<= 0.18 m/s`
  hoist cap; Course-1 `6.34 t` traction pinch; `<= 110 mm` Bronze-Age rope cap.
- **`v2.4 → v2.5` (AI Audit Rounds 3–4 + Site #11):** Ground-fed rig timber height (`z_top`), 3D
  internal slipway reach (`z_handover + 0.5*deck*grade >= z_meg`), cedar cross-beam bending,
  continuous 4-face spiral wrap pitch, multi-lane Micro-DES corner capacity, and Site #11
  (`giza-khafre-temple`).
- **`v2.6 → v2.7` (Wildcards Waves 1–2 + Two-Sided Dissent):** Hardened 16 untested-branch checks
  (`LEVER_TIER`, `ROLLING_CRADLE`, `oxen_team`, `WATER_LOCK`, `IER`, `NovelAssumptionParams` T3
  scaling) + 2 valid dissent fixes (dry roller evap removal, `2×` cast-marl digging).
- **`v2.8 → v3.1` (Optional Gate `G8` Subterranean Hard-Realism + AI Audit Round 5):** Added
  toggleable `G8` (confined tunneling, O₂/CO₂ lamp endurance, karst aquifer flooding, bedded-slab
  flexure, two-way `G8 ↔ G7` coupling) and closed 9 P0/P1 findings (`+1.8 m` *Akhet* floodplain rise,
  Saqqara `59 m` ASL, `W1a` gating of New Kingdom shadufs/bellows/fire-setting & `40 m` shaft
  spacing, unified Pass-2 `G7`).
- **`v3.2` (Zero-History 3-Critic Cold-Read Audit — 10 Real Physics & Geography Fixes):**
  1. True 3D Grand Gallery North-to-South orientation & `z = 42.9 m` termination (`z_handover >= 41.5 m`).
  2. Kinematic round-trip hoist floors on `FLANK_TRACK` and `ROLLING_CRADLE`.
  3. Banned statically unstable loose `rolling_wood` rollers on slopes `> 10%` + added bulk-course
     wood-roller Hertzian crushing + removed `has_hardened_tech` oak-roller crushing bypass (updating
     Roman Baalbek Archetype D to Adam 1977 greased oak skids) + added `N-1` steep-incline rope
     redundancy.
  4. Enforced `FLANK_TRACK`/`ROLLING_CRADLE` crest-redirection footing & top-deck hauler crowding,
     and removed the `2.5 m` cap on wide-lane crest cross-beam spans.
  5. Enforced real step-tread width (`min_step_w >= 0.90 × block_depth`) on bulk unshored
     `LEVER_TIER` phases below `80%` monument height.
  6. Billed overland quarry haulers by actual work-energy conservation (`1.7×` return-walk overhead),
     added `n_donk / 5` donkey drovers, raised on-site camp/trades support to `28%`, and added
     realistic `2`-shift twilight/night-hauling overhead (`1.35×` + torch fuel).
  7. Coupled Grand Gallery counterweight friction to T3 corners, enforced `4.5 m` horizontal capstan
     sweep-bar spacing, fixed cracked-base masonry toe bearing (`e > B/6`), coupled cellular
     mudbrick wall volume to Rankine base width, and stripped inflated rock-mechanics & "peer-review"
     terminology.
- **`v3.3 → v4.0`:** Added lever-inching for very heavy blocks, moved unsourced constants into
  `evidence/engine-constants.yaml`, split `HARD_FAIL` into `PHYSICALLY_BLOCKED` and `BUDGET_EXCEEDED`,
  derived ramp headways from hauling speed, and merged the first sourced constants (Phase 1).
- **2026-12-22:** One two-shift multiplier for lifting, quarrying and Micro-DES; Engine 1 split into one
  module per gate with identical results; findings on this page corrected
  ([findings.md](findings.md)).
- **`v4.1` (2026-12-22, after a four-reviewer AI critique):** one helix counts as one channel; ramps on
  the face are checked for sliding; open channels need their full back-wall height; corner time overlaps
  the safety gap; Course 1 is not hauled up the ramp; a turning pad serves only as many sledges as it
  holds; one shared headway for G6 and the Micro-DES. Ropes above 8 cm are labelled unattested.
- **`v4.2` (2026-12-22, after four AI design runs):** ramp side walls must fit on the face; hairpin legs must not
  overlap; zigzags from the ground are checked for sliding; reusing a ramp that is still needed is caught; open
  channels are charged for being filled in; machines need their own width; declared seating is reported as
  unattested. Tall stone ramps are charged as solid stone when that is cheaper than two retaining walls;
  narrow zigzags are no longer overcharged; a machine may declare its timber. Ramp-building time and headcount
  now come from one crew.
- **`v4.3` (2026-12-22):** the main quarry's position and volume are checked in `G7`. Rock under a south ramp is
  unavailable while the ramp stands. Short of the measured volume is a warning; short of it by more than 20% fails.
- **`v4.4` (2026-12-22):** ground ramps can be built of rubble and clay (`rubble_clay_embankment`), with side slopes from a
  slip-surface calculation and their stone taken from quarry waste first.

- **`v4.30` (2026-12-26):** six errors from two Gemini reviews fixed; every plan 0 to 0.3 years faster, no verdict changes ([decisions and results](ai-workflow/v4.30-decisions.md)).
- **`v4.29` (2026-12-25):** quarry levels open one after another; new options for blocks that roll and granite that rises with the building ([decisions and results](ai-workflow/v4.29-decisions.md)).
- **`v4.28` (2026-12-24):** the sledge runs in the middle of its lane; later versions between this and `v4.15` are in [findings.md](findings.md).
- **`v4.15` (2026-12-23):** lever steps use each course's own slope; the "ramps keyed to the face" what-if no longer assumes staging as well.
- **`v4.14` (2026-12-23):** levers on steps under half the block's depth fail unless the plan declares staging. The Dreamer, the lever plan and four older plans become blocked.
- **`v4.13` (2026-12-23):** directly pulled novel machines for the granite pay rope friction; no plan affected.
- **`v4.12` (2026-12-23):** gaps Gemini found in those fixes: levers no longer need a return lane, rope friction also loads animals, rope posts in loose fill are a condition.
- **`v4.11` (2026-12-23):** fixes from the Gemini review: widths checked up to the tip, granite ramps counted everywhere, ramp sides and walls sized at their real height.
- **`v4.10` (2026-12-23):** lever crews counted in full, and only on the steps where levers work.
- **`v4.9` (2026-12-23):** lever-step range widened to five timed trials (3.7 to 90 min); centre kept at 45.
- **`v4.8` (2026-12-23):** turn-time ranges widened to published assumptions; no measurement exists.
- **`v4.7` (2026-12-23):** a crew that cannot stand in its declared space fails the plan; crews longer than a turning pad are a condition.
- **`v4.5` and `v4.6` (2026-12-22):** limits without a source set conditions; reused stone credited; pull, friction, earthwork and lever rates revised from
  measurements; engine compared with 24 real jobs.