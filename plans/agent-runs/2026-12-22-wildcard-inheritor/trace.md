> Archived unchanged from the agent's own run. Every result below was computed with engine v4.1, before the
> v4.2 rule changes this trace helped to cause. For the same plan under the current rules see `report.json`
> here and the v4.2 entry in `docs/findings.md`. Local file paths were shortened; nothing else was edited.

# Pharaoh 3, the Inheritor

## Scenario and design

**Older body (invented, unsourced).** About 2800 BC, in the late Second or early Third Dynasty, local rulers
squared off the bedrock knoll at Giza and wrapped it in broad stone terraces, as a hill-shrine and burial
place. Seasonal crews of 3,500 to 3,900 people worked 120 days a year with copper chisels, one quarry bench
and one short ramp. The climate was semi-arid (`late_ahp_arid`). A 5000 BC wet-Sahara variant was also run.

**Khufu's phase.** He cuts key-seats in the old faces, adds at least 12 m of new masonry on every side, builds
the gallery and chambers himself, finishes the top and cases everything.

**How stone rises.** One 28 m wide south ramp, grade 0.11, 598 m long, to z=65.7 m (Course 81), carries bulk
stone and all chamber beams. Above it, blocks are hauled in open channels left in the new outer masonry: two
to Course 140, one two-way to Course 186, one one-way to Course 195. Levers set the last 11.3 m. The channels
are filled from the top down. No ramp rests on the 51.8 degree face, so `face_interface_cohesion_pa` is zero.
No pulleys, counterweights, ramp animals or `NovelAssumption`. Ropes are 0.05 to 0.075 m.

## How inherited stone was modelled

The schema cannot express it. `inheritor.py` edits an in-memory copy of the site; engine and gates are unmodified.

| Changed | How |
|---|---|
| `courses[i].core_volume_m3`, `gross_volume_m3` | minus the older body in that course |
| `gross_volume_m3` | minus the older body's total |
| `bedrock_volume_fraction` (low, central, high) | rescaled so bedrock stays the same in m3 |

Casing, side lengths, areas, heights, megaliths, quarries and sinks are unchanged. The older body is an inset
copy of the pyramid's profile with a flat top, knoll inside. Above z=17 m a 20 x 75 m slot is left open for
Khufu's gallery and chambers. The script checks that Engine 1 places the same net volume that Engine 2 quarries.

The older body is then judged as its own site: no casing or megaliths, `stepped_terraces: true`, its own plan.
That flag waives the face-sliding check for its terrace ramp, so the terraces must be wider than its 6.8 m
ramp. The flag is not used in Khufu's phase.

| Share of net masonry (2,126,292 m3) | Older stone, m3 | Flat top z |
|---|---:|---:|
| 10% | 212,629 | 12.3 m |
| 30% | 637,888 | 28.5 m |
| 60% | 1,275,775 | 77.4 m |

## Results

Judge settings: coupled supply, Micro-DES, 100 shocks, limit 27 years, cap 25,000 people.

**Khufu's phase**

| Inherited | Verdict | Base / P50 / P90, yr | On time | Headcount | Temporary fill, m3 | Constant draws passed (400) |
|---|---|---|---:|---:|---:|---:|
| **0% (unmodified site)** | **PASS** | 20.1 / 23.5 / 25.9 | 94% | 15,790 | 1,070,395 | 74.8% |
| 10% | PASS | 19.0 / 22.7 / 25.2 | 97% | 15,972 | 1,070,395 | 75.2% |
| 30% | PASS | 17.6 / 21.2 / 23.6 | 98% | 16,029 | 1,070,395 | 75.2% |
| 60% | PASS in the engine; rejected on geometry, below | 15.0 / 18.1 / 20.2 | 99% | 16,174 | 1,070,395 | 75.2% |

**Margins (all PASS)**

| Inherited | G1 | G2 | G3 | G4 | G5 | G6 | G7 |
|---|---:|---:|---:|---:|---:|---:|---:|
| 0% | +0.21 | +0.20 | +0.56 | +2.58 | +0.49 | +0.29 | +0.26 |
| 10% | +0.21 | +0.20 | +0.56 | +2.58 | +0.49 | +0.31 | +0.29 |
| 30% | +0.21 | +0.20 | +0.56 | +2.58 | +0.49 | +0.35 | +0.35 |
| 60% | +0.19 | +0.20 | +0.56 | +2.58 | +0.49 | +0.44 | +0.35 |

**Older phase**

| Share | Climate, date | Verdict | Base / P50 / P90, yr | Headcount | Fill, m3 | Copper, t | Lowest margin |
|---|---|---|---|---:|---:|---:|---|
| 10% | semi-arid, 2800 BC | PASS | 7.1 / 8.0 / 10.7 | 3,483 | 13,065 | 5.7 | G7 +0.30 |
| 30% | semi-arid, 2800 BC | PASS | 23.3 / 24.9 / 28.0 | 3,889 | 99,916 | 18.1 | G7 +0.22 |
| 60% | semi-arid, 2800 BC | PASS | 57.4 / 75.9 / 90.3 | 3,816 | 124,610 | 35.4 | G7 +0.36 |
| 60% | wet, 5000 BC, 90 days/yr | PASS | 76.4 / 96.1 / 112.7 | 3,717 | 124,610 | 35.4 | G7 +0.38 |

The 5000 BC result still assumes copper tools and copper-tool quarry rates, because the engine has no
stone-tool setting. It should not be read as feasible with stone tools.

**What this says**

- The method, not the inheritance, makes the plan pass. It also passes on the unmodified site.
- Inheritance saves little: 60% of the stone saves 25% of Khufu's time, 10% saves 5%. It is the lowest and
  cheapest stone, and the ramp, upper courses, beams and casing are still needed.
- It does not save labour overall. Peak headcount x years x season days, a rough upper figure, gives 95, 94, 95
  and 99 million worker-days for 0, 10, 30 and 60%, both phases together.
- The 60% case conflicts with the known chambers. The older body reaches z=77.4 m, above the beams
  (z=48.9 to 64.5 m), so a 60 m deep slot would have to stand open between the phases. No gate checks this.
  30% is the largest tested share that stays below the King's Chamber.

**Adverse case.** With all primitives at their pessimistic values and low bedrock the plan fails, at 0% and at
60%: rope safety 1.17 against 1.50 on 72 t beams, 818 haulers against 774, 114 bulk haulers per block against
112 (G4 and G5, z=48.9 m), and 33.7 and 29.7 years (G7).

## Larger underground works (10,500 m3, an allowance and not evidence)

Scale 16.5 x the engine's 636 m3. The brief quotes 450 to 550 m3 as mapped; the engine's central value is higher.
Default depth is 30 m.

| Case | Verdict | Underground, yr | Total base / P50 / P90, yr | G8 |
|---|---|---:|---|---:|
| Mapped, one heading | PASS | 6.4 | 20.5 / 23.9 / 26.3 | +0.61 |
| 10,500 m3, one heading | BUDGET_EXCEEDED | 229.7 | 229.9 / 233.3 / 235.7 | -7.51 |
| 10,500 m3, 4 extra shafts | BUDGET_EXCEEDED | 27.5 | 27.8 / 31.2 / 33.6 | -0.02 |
| 10,500 m3, 8 extra shafts | PASS | 11.8 | 20.9 / 24.3 / 26.7 | +0.56 |
| Same, 45 m deep (seepage 324 m3/day) | PASS | 12.7 | 21.0 / 24.4 / 26.8 | +0.53 |
| 30% inherited, one heading | BUDGET_EXCEEDED | 229.7 | 230.0 / 233.5 / 236.0 | -7.51 |
| 30% inherited, 8 extra shafts | PASS | 11.8 | 18.6 / 22.2 / 24.7 | +0.56 |

One heading also breaks the fuel limit (533.5 against 140 kt), because lamps and camp run for 230 years.

**Separate estimate.** Rate = headings x cutters x 0.42 x 2.2 m3 per worker-day x 0.8 ventilation, 300 days,
one shift. The 0.8 is assumed. All 10,500 m3 is treated as heading work.

| Headings | Crawl tunnel, 1.26 m2 face | Room-sized, 4 m2 face |
|---:|---:|---:|
| 1 | 30.5 yr | 11.8 yr |
| 4 | 7.6 yr | 3.0 yr |
| 8 | 3.8 yr | 1.5 yr |
| 16 | 1.9 yr | 0.7 yr |

The 230 years come mostly from the model turning extra volume into a 2,310 m blind tunnel. Rooms opened from a
few shafts are within reach for either phase. Eight extra shafts are not mapped, so that case predicts eight
filled shafts in the bedrock.

## What was tried

| Attempt | Result |
|---|---|
| v1: 5 up-lanes, one-way channel from Course 141 | PASS at 22.9 yr, but P50 27.1 and 47% on time; too little margin |
| v2: 6 up-lanes, two-way channel to Course 186 | P50 23.7, 94% on time. At 60%, G1 only +0.14, MARGINAL (z=65.7 m) |
| v3 (final): ramp grade 0.105 to 0.11, levers from Course 196 | G1 +0.21 and +0.19. Above about Course 197 a hauling team no longer fits between corners; no gate checks that |
| Older body, 3,000 people | G7 fails: 3,361 (10%) and 3,763 (30%) needed; cap raised to 5,000 |
| Older body 60%, straight ramp to its top | G1 fails: 1,343,531 m3 fill against a 1,200,000 m3 sink. G2 fails: 775 m run against 750 m (z=77.5 m). Replaced by a terrace ramp |

Evaluations: 32 of 60, including the two pessimistic runs. Separately, robustness used 4 x 400 constant draws,
100 more to find failing gates, and 100 inside each passing CLI run.

**Robustness.** In the 100-draw check, 22 failures were the apex levers (G2) and 2 were the schedule. Most follow
one unsourced constant, `summit_cap_height_frac`: levers start at 0.92 of full height, and draws above that
fail. The pass rate shows dependence on uncertain constants, not the chance that the method was used.

## Assumptions

| Assumption | Source |
|---|---|
| An older body existed; its shape, date, crews and season | Unsourced, invented |
| 12 m minimum new masonry; 20 x 75 m open slot | Unsourced |
| Terraces wider than 6.8 m on the older body | Unsourced; Djoser is the stepped precedent in this repo |
| Open channels in the outer masonry | Rosell Roig, [arXiv:2511.06112](https://arxiv.org/abs/2511.06112), as cited in the repo; unattested in texts. This layout is mine |
| South ramp 598 m long, stone-walled | Within the site file's 750 m limit; this ramp is not attested |
| 3 benches, 300 days, 8.5 h, 25,000 cap, 1,000 donkeys | Repo ranges, except three benches (its mainstream setting has two) |
| Rope 0.075 m at most | Below the thickest reported find (0.08 m) in `evidence/primitives.yaml` |
| Beams moved in short heaves at 380 N per person | `human_peak_pull_n`; the plan's choice |
| New masonry bonds to a weathered old face | Unsourced and unchecked |

## Evidence against an older body

- **Mortar dates.** The 1984 dates averaged 374 years older than expected and the 1995 dates 100 to 200 years.
  Khufu's scatter over about 400 years; the excavators favour old wood as the cause
  ([AERA](https://aeraweb.org/how-old-are-the-pyramids/)). All fall in or near the 3rd millennium BC. That rules
  against a 5000 BC body wherever samples were taken, and fits 2800 BC no better than old wood does.
- **Khufu's name.** Gang marks with his name were found in the chambers Vyse opened in 1837
  ([summary](https://en.wikipedia.org/wiki/Great_Pyramid_of_Giza)). They tie that level to his reign. They do not
  date the masonry below 30 m, but they count strongly against 60%.
- **Quarry.** About 2,760,000 m3 is missing from the quarry against a 2,590,000 m3 pyramid
  ([AERA](https://aeraweb.org/great-pyramid-quarry/)). One project explains this simply. An older body using the
  same quarry would give the same total, so the figure cannot separate the two.
- **No positive evidence.** I know of no reported seam, buried casing or older mortar inside the pyramid.

Weak points in favour: cedar from the Queen's Chamber shaft is dated 3341-3094 BC, which its publishers read as
probably old wood ([Curtis and Eladany](https://journals.ub.uni-heidelberg.de/index.php/cipeg/article/view/86467)).
Covington's Tomb shows Dynasty 2 or 3 building at south Giza
([Harvard Giza Project](https://giza.fas.harvard.edu/sites/1999/full/)). Neither shows a structure under the pyramid.

## Predicted traces

| Trace | Found? |
|---|---|
| Stepped seam at least 12 m behind the face, below z=12 or 28 m | Not reported, as far as I know |
| Weathered or dressed old faces inside the core | Not reported |
| Mortar in two age groups, older inside | Not shown; I found no inner-core sampling |
| Joint or settlement offset where passages cross from new to old stone | Not reported; the passages are open to inspection |
| Backfilled channel seams near the edges above z=66 m | Not confirmed |
| Ramp foundations about 28 m wide running south | Not confirmed at this size |

**Deciding test.** Drill short cores from the Descending Passage and the Well Shaft, 5 to 40 m behind the face
below z=28 m. Date short-lived plant remains in the mortar, not wood charcoal, and look for a weathered seam. If
inner and outer mortar agree within error and no seam appears, the 10 and 30% cases are refuted. Muon imaging of
the lower corners could show a seam only if it differs in density.

## Simulator Audit & Loophole Disclosure

The pass on the unmodified site leans on several of these. It is a result inside this model, not a proven method.

1. **Channel filling is not charged.** `src/pyramids/engine1/gate_common.py:183` books 0.15 x 2.5 m x width. My
   layout leaves out 35,751 m3, about 44,500 blocks placed last. At an assumed 150 blocks per lane per day this
   adds about 0.6 to 0.7 years, which fits the 27-year limit but is missing from the results.
2. **Channel corners near the top.** `src/pyramids/engine1/g2_geometry.py:126` checks pitch at one course, and
   nothing checks that a team fits between two corner pads. At Course 195 about 9.2 m is left for a team of about
   7.4 m; higher up it would not fit. I stopped there by choice.
3. **Channel count from faces.** `src/pyramids/engine2/ramp_kinematics.py:65` counts one channel per active face.
   Naming one face gives one spiral channel, although it wraps all four. I use it that way.
4. **Ramp through the quarry.** `src/pyramids/engine1/g2_geometry.py:58` checks only the 750 m run. The main quarry
   is 450 m away, so a 598 m ramp probably crosses working ground. No gate checks this, or raising the ramp while
   six lanes are in use.
5. **Quarry size.** `src/pyramids/engine2/supply.py` checks quarry rate, not total stone. This plan needs roughly
   3.05 million m3 with ramp walls, rework and 12% waste, above the 2.76 million m3 estimate unless wall stone
   is reused.
6. **Old-new joint.** No gate checks settlement, bonding, or a slot left open between phases. That is why 60% passes.
7. **Copper in any epoch.** `src/pyramids/engine2/supply.py:278` allows 8.5 t of copper a year even at 5000 BC.
8. **Shafts help too much.** In `src/pyramids/engine2/subterranean.py`, going from 4 to 8 extra shafts cuts 27.5
   years to 11.8, partly through a step at six shafts, and nothing asks whether shafts under the pyramid stay usable.

## Modeling Dissent & Feedback Box

1. **Extra volume becomes tunnel length.** `src/pyramids/engine2/subterranean.py:65` multiplies tunnel length by the
   scale: 140 m becomes 2,310 m with one heading. Larger rooms would be a fairer reading, and 230 years against
   my 12 to 31 years shows the size of the effect.
2. **No inherited masonry.** The schema needs an existing-structure entry with volume by course, date, terrace
   width and joint strength. It would also let ramps stand on old terraces, which could cut the 1.07 million m3 of
   fill. My copies give no such credit.
3. **Fixed site-wide earthwork rates.** `src/pyramids/engine1/g6_throughput.py:346` fixes 1,200 m3/day of loose fill
   and 600 of masonry whatever the crew, so 8.3 years of temporary works and finishing barely change with
   inheritance or workforce.
4. **Lever cut-off.** The 0.80 height rule in `g2_geometry.py` is a step on an unsourced constant and causes most of
   this plan's robustness failures. A check on tread width and block size at every height would be better.
5. **Underground work cannot belong to an earlier phase.** G8 ties it to Khufu's schedule. An older community could
   have cut it over decades.

## Reproduce

From the repository root, with `P=plans/agent-runs/2026-12-22-wildcard-inheritor`:

```bash
uv run pyramids eval $P/plan.yaml --micro-des --shocks 100
uv run pyramids eval $P/plan.yaml --micro-des --shocks 100 --subterranean --subterranean-scale 16.5
uv run python $P/inheritor.py main      # Khufu phase, 0/10/30/60%
uv run python $P/inheritor.py old       # older phase
uv run python $P/inheritor.py under     # underground cases
uv run python $P/inheritor.py robust    # 400 draws per share
uv run python $P/inheritor.py channels  # channel volume and heading estimate
uv run python $P/extra.py               # pessimistic corner and failing gates
```
