# Phase 1 — Blinded Literature Sourcing Batch (AI-only workflow)

Status: **issued 2026-12-21, after Phase 0 (`6182ba9`)**. Replaces the placeholder `±25%` bands in
`evidence/engine-constants.yaml` with ranges that trace to checkable published sources, without any
person outside the AI loop. Companion to `docs/preregistered-validation.md` and
`docs/human-engineer-review-sheet.md`.

## 1. Roles and information barriers

| Role | Who | Sees | Never sees |
|---|---|---|---|
| **Sourcer** | Fresh, zero-history subagents (dispatched by Gemini), one item per agent | Section 2 instructions + one item block from Section 4 | This repository, `gates.py`, any plan, verdict, pass rate, current engine value, or which direction would help or hurt any theory |
| **Verifier** | Claude, fresh session | Sourcer output + the cited source itself (fetched) | Plan verdicts while verifying |
| **Merger** | Claude | Verified log + `evidence/engine-constants.yaml` | — (merges mechanically per Section 5; no discretion) |

Rules for the dispatcher: paste Section 2 and exactly one item block into each fresh subagent. Do
not add context, examples, the current value, or anything about pyramids being tested. Return the
raw JSON unedited. One item may be re-dispatched once to a second fresh agent; both outputs are kept.

## 2. Instructions given to every Sourcer (paste verbatim)

> You are a research assistant finding **published, checkable** values for one physical or
> organisational quantity relevant to pre-industrial (Bronze Age to early modern, no engines)
> heavy construction and hauling. Context: Old Kingdom Egypt (~2600–2500 BCE), but comparable
> pre-industrial, experimental-archaeology, ethnographic or engineering-handbook data are allowed
> if you say so.
>
> Rules:
> 1. Only report values you can tie to a specific source: author, year, title, venue, DOI or stable
>    URL, page/table/figure, and a **verbatim quote** (≤ 60 words) containing the number or the data
>    it is computed from. No source → no value.
> 2. Never invent or "estimate" a number. If you find nothing usable, return
>    `"status": "NOT_FOUND"` with what you searched.
> 3. Report every relevant source you find, including ones that disagree with each other. Do not
>    pick a favourite.
> 4. Convert to SI and show the arithmetic. State the conditions of the measurement (material, load,
>    surface, period, culture, experimental vs. historical) and how closely they match the context.
> 5. Do not search for, and do not use, any source that models how a specific pyramid was built
>    (e.g. ramp theories, construction simulations, "how the pyramids were built" books or videos).
>    Primary measurements, experiments, excavation reports, engineering handbooks and labour-
>    energetics studies only.
>
> Return JSON only:
> ```json
> {
>   "item_id": "<as given>",
>   "status": "FOUND | PARTIAL | NOT_FOUND",
>   "sources": [
>     {
>       "citation": "Author (Year). Title. Venue.",
>       "doi_or_url": "...",
>       "locator": "p. / table / figure",
>       "quote": "verbatim ≤ 60 words",
>       "reported_value": "as written in source, with units",
>       "si_value_or_range": [low, high],
>       "conversion": "arithmetic shown",
>       "conditions": "what was measured, where, how",
>       "applicability": "HIGH | MEDIUM | LOW, one sentence why"
>     }
>   ],
>   "searched": ["queries / databases used"],
>   "notes": "conflicts, caveats"
> }
> ```

## 3. Which constants go to Phase 1 (literature) vs Phase 2 (rule trial)

Phase 1 covers quantities that exist in the physical world and can be measured. Modelling choices
(where a check is evaluated, how stages overlap, normalisation references) have no literature value;
they go to the Phase 2 prosecution/defence trial, whose default for an unsupported choice is to
remove it or turn its rule into a soft warning.

| Phase 2 (modelling choices, not sourced here) | Why |
|---|---|
| `summit_cap_height_frac`, `upper_check_height_frac` | Where a check is evaluated; should be replaced by checking every course |
| `gallery_sheave_width_frac`, `sheave_min_pitch_m` | Geometric clearance conventions |
| `stack_workforce_frac`, `temp_finish_serial_frac`, `extra_bench_face_gain` | Organisational / scheduling abstractions of the model |
| `pace_reference_mu_k` | Normalisation reference, not a physical quantity |
| `ramp_safety_buffer_m`, `internal_tunnel_dwell_s` | Operating policy; no measurement exists to our knowledge (sourcer may still be tried once) |
| `summit_min_step_width_m` | Tied to rule R11; judged with the v3.2 rules |

## 4. Item blocks (one per Sourcer)

Each block is self-contained. Field names in brackets are for the Merger only and may be removed
before dispatch.

**P1-01 [rope_diameter_cap_m]** — Largest diameter of hand-made plant-fibre rope (papyrus, halfa
grass, date-palm fibre, flax) that is documented as used for hauling or rigging before industrial
rope-making, and any documented practical upper limit for hand-handling such rope. Units: m.
Archaeological rope finds (diameters) and ethnographic/historical rope-making records are both useful.

**P1-02 [rope_splice_efficiency]** — Fraction of the breaking strength of natural-fibre rope retained
at an eye splice, end splice or knot (strength at termination ÷ strength of plain rope). Unitless.

**P1-03 [rope_bend_efficiency_redirected]** — Fraction of natural-fibre rope breaking strength retained
when the rope runs over a fixed beam, post, or pulley, as a function of bend diameter to rope diameter
(D/d) where available. Unitless.

**P1-04 [rope_bend_efficiency_straight]** — Fraction of natural-fibre rope breaking strength
retained in straight tension in service (no bend), relative to new-rope laboratory breaking strength,
excluding termination effects. Unitless.

**P1-05 [rope_wear_efficiency]** — Fraction of natural-fibre rope breaking strength remaining after
sustained outdoor use with abrasion, grit, sun and wetting/drying cycles (any documented exposure
period). Unitless.

**P1-06 [megalith_haulers_per_file, bulk_haulers_per_m_lane]** — Maximum number of people pulling
effectively in a single line on one rope (one "file"), and the number of parallel files used, in any
documented human hauling of heavy loads (depictions, historical accounts, experiments). Count;
also report load mass and number of ropes.

**P1-07 [hauler_file_pitch_m]** — Lateral spacing between adjacent parallel lines of people hauling on
separate ropes. Units: m.

**P1-08 [hauler_rank_pitch_m]** — Longitudinal spacing between consecutive people pulling on the same
rope. Units: m.

**P1-09 [hauler_body_mass_kg]** — Body mass of adult male labourers in ancient Egypt (skeletal
estimates) or comparable pre-industrial populations. Units: kg.

**P1-10 [sledge_length_m]** — Length of wooden sledges used to move stone blocks of roughly 1–6 t in
ancient Egypt (surviving sledges, depictions with scale, or experiments). Units: m.

**P1-11 [max_haul_speed_m_s]** — Measured travel speed of a team hauling a sledge-mounted load of
1–60 t on level or gently sloping prepared ground (experiments or timed historical accounts).
Units: m/s; report slope and surface.

**P1-12 [hatnub_max_grade]** — Measured slope of the ramp with flanking staircases and post holes
excavated at the Hatnub travertine quarry (Egypt), and the steepest documented slope of any ancient
sledge-hauling ramp. Units: rise/run.

**P1-13 [shift_productive_frac_1shift]** — Fraction of a working day that is productive heavy manual
work (excluding rest, transit, meals, heat breaks) for pre-industrial or manual construction labour
in hot climates. Unitless.

**P1-14 [shift_productive_frac_2shift, two_shift_daily_multiplier]** — Productivity of night or
second-shift manual labour relative to a day shift, and total daily output of two shifts relative to
one, under pre-electric lighting (torches, lamps) or manual industrial settings. Unitless.

**P1-15 [earthwork_loose_m3_per_day]** — Volume of loose earth or rubble one worker can dig, carry
and place per day with hand tools and baskets, as a function of carry distance where available.
Units: m³ per worker-day. (Labour-energetics experiments are the target literature.)

**P1-16 [earthwork_masonry_m3_per_day]** — Volume of rough dry-stone or mud-mortared masonry wall one
worker can build per day (including handling of stones already on site). Units: m³ per worker-day.

**P1-17 [quarrymen_per_m_face]** — Number of workers per metre of working face in hand quarrying of
soft limestone with copper or stone tools (or the width of separation channels per worker), from
quarry archaeology or experiments. Units: workers per m.

**P1-18 [camp_support_ratio]** — Ratio of support personnel (food preparation, water carrying, tool
maintenance, transport, administration) to directly productive workers on large pre-industrial
construction projects. Unitless. Flag any source that derives its figure from Giza workers'-town
population estimates.

**P1-19 [quarry_haul_overhead]** — Ratio of total round-trip time (or energy) to loaded-haul time (or
energy) for people carrying or dragging loads over a fixed distance and returning empty. Unitless.

**P1-20 [ramp_turn_90_dwell_s, ramp_turn_180_dwell_s]** — Time needed to turn a sledge-mounted stone
load of 1–6 t through 90° and through 180° by levering or re-rigging, in experiments or accounts.
Units: s.

**P1-21 [ier_min_vertical_pitch_m]** — Stature of adult male ancient Egyptians (skeletal estimates),
and documented heights of sledge-plus-block loads of 1–6 t. Units: m.

**P1-22 [lever_inching (v3.3, still literals in `gates.py`)]** — For moving very heavy stones
(50–400 t) with wooden levers: documented maximum mechanical advantage of a single timber lever,
the steepest ground slope on which lever-inching has been documented, the number of people per lever,
and the distance advanced per day. Units: unitless, rise/run, count, m/day.

## 5. Verification and merge rules (fixed before any result is seen)

**Verifier** (Claude, per source):
1. Fetch the DOI/URL. If unreachable or paywalled with no accessible copy → `UNVERIFIABLE`.
2. Locate the quote at the stated locator. Absent or materially different → `REJECTED`.
3. Check the number, units and conversion. Arithmetic error → correct it and mark `CORRECTED`.
4. Check the conditions claim against the source text. Mismatch → `REJECTED`.
5. Otherwise `VERIFIED`, keeping the sourcer's applicability rating unless the source text
   contradicts it.

Results go to `evidence/source-verification-log.md` (one table row per source: item, citation,
locator, status, SI range, applicability, verifier note).

**Merger** (mechanical; no discretion, no looking at verdicts):
1. Use only `VERIFIED` / `CORRECTED` sources with applicability `HIGH` or `MEDIUM`. If none, the field
   keeps its placeholder band and `source_id: unsourced_engine_judgement_*`.
2. `low` = smallest, `high` = largest SI value across those sources' ranges.
3. `central` = median of the sources' range midpoints. With one source, its midpoint (or its single
   value).
4. `source_id` lists the citation keys; `tier: T3`; `notes` record applicability and conditions.
5. Where a source gives a per-worker rate but the engine uses a site-wide rate (P1-15, P1-16), the
   field is **not** merged; it waits for a code change that makes the engine crew-scaled, in a
   separate, cross-reviewed commit.
6. One item per commit; re-run `constant_sensitivity_audit.py` and `rule_ablation_audit.py`; record
   verdict changes in `docs/findings.md` **after** the merge, never as a reason to revisit a merge.
7. Merges are complete before the v4.0 freeze. No merge after the Figshare data are opened.

## 6. Amendment M1 to the merge rules (Claude, written before any verification result)

Written after the raw sourcer outputs arrived and after seeing a sample of P1-08, P1-12 and P1-13
values (including Gourdon et al.'s reported ~29% Hatnub slope), but before any source was verified
or any merge was computed. Recorded here so the change is visible.

**Problem.** Five fields are *limits*, not typical values: `rope_diameter_cap_m`,
`hatnub_max_grade`, `max_haul_speed_m_s`, `megalith_haulers_per_file`, `bulk_haulers_per_m_lane`.
Sources for them mostly report single instances (one rope, one ramp, one hauling team). An instance
shows that value was achieved; it is a lower bound on the limit, not an estimate of it. The §5
median-of-midpoints rule would set a limit at a typical instance and fail plans for doing what is
documented to have been done.

**Rule M1 (limit fields only).** Among `VERIFIED`/`CORRECTED` sources with applicability `HIGH` or
`MEDIUM` whose conditions match the field definition:
- `central` = the largest value from a `HIGH`-applicability source (largest documented instance);
  if there is none, the largest `MEDIUM` value;
- `high` = the largest value from any eligible source;
- `low` = the median of all eligible values.

A source that explicitly states a limit (e.g. "ropes thicker than X could not be handled") is used
as that limit, ahead of instances.

**Consequence stated in advance.** M1 tends to *loosen* hard-fail thresholds relative to §5 (for
`hatnub_max_grade`, likely above the current `0.25`). That is intended: a hard fail should only
trigger beyond what is documented as achieved. All other fields keep the §5 rule.

**Field mapping notes (fixed now).**
- P1-06 gives haulers per rope line → `megalith_haulers_per_file` only. `bulk_haulers_per_m_lane`
  needs a file pitch, and P1-07 returned no HIGH/MEDIUM source, so it stays a placeholder.
- P1-14 sources are assigned to `shift_productive_frac_2shift` or `two_shift_daily_multiplier` by
  what each reports; a source reporting neither is not merged.
- P1-21 (stature, load height) does not map directly to `ier_min_vertical_pitch_m`; it needs a
  stated derivation and goes to Phase 2.
- P1-15, P1-16 (per-worker earthwork rates) wait for the crew-scaled code change (§5 rule 5).
- P1-22 (lever-inching) values are verified and logged, but the thresholds are still literals in
  `gates.py`; merging them first needs a behaviour-neutral move into `engine-constants.yaml`.

## 7. Phase 1 result: verification done, merges not applied (Claude, 2026-12-21)

**Verification** (`evidence/source-verification-log.md`, all 141 sources): 37 verified (34 by
mechanical quote matching on fetched text, 1 corrected locator, 1 agent-relayed, 1 verified but
downgraded to LOW applicability), 74 unverifiable (paywalls, bot blocks, lending-only books, three
non-existent archive.org identifiers, quotes not located), 30 LOW-applicability sources not checked.

**Mechanical merge proposals under §5 + M1 (not applied):**

| Field | Current | Rules as written give | Eligible verified sources | Problem |
|---|---:|---|---|---|
| `hatnub_max_grade` | 0.25 | low 0.245, **central 0.29**, high 0.29 | Gourdon et al. 2020 (29%), Jarus 2018 (≥ 20%) | None found: direct measurement of the quantity |
| `rope_splice_efficiency` | 0.80 | low 0.45, central 0.70, high 0.95 | Gutenberg manila tests; IHSA SPG14 table | None found: direct |
| `quarry_haul_overhead` | 1.7 | low 1.57, central 1.76, high 2.0 | Maloiy et al. 1986; P1-19-04 | Conversion from load-carriage energetics to round-trip ratio made by the sourcer |
| `shift_productive_frac_1shift` | 0.85 | low 0.25, central 0.50, high 0.90 | 5 sources (ILO 2019, Yi & Chan 2017, Ioannou 2017, NIOSH 2016, Kjellstrom 2009) | Direct, but unclear whether the plan's `effective_shift_hours` already excludes breaks (double counting) |
| `hauler_body_mass_kg` | 70 | 58, 61.5, 65 (one source) | FAO/WHO/UNU 1985 reference profiles | Single source: zero-information range; modern reference persons, not skeletal data |
| `hauler_rank_pitch_m` | 1.1 | 1.067 (one source, zero width) | US Ordnance Manual 1862 | Single source collapses the band to a point |
| `rope_bend_efficiency_redirected` | 0.78 | 1.0 (one source, zero width) | 29 CFR 1910.184 sling ratings | Single source; rated capacities with D/d ≥ 8, not measured retention |
| `rope_wear_efficiency` | 0.84 | 0.19, **0.435**, 0.95 | Coir geotextile buried in soil; accelerated weathering of fibre composite | Proxies (not rope in hauling service) |
| `rope_diameter_cap_m` (M1) | 0.11 | **0.040** | Rope-cave *ply* diameter; TWIF sport rule; grip lab studies | Proxies: ply ≠ rope; modern sport rule; cylinder grip |
| `megalith_haulers_per_file` (M1) | 38 | **172** | Djehutihotep scene: 43 per rope, 172 in total | Rule picks the total, not the per-rope count |
| `max_haul_speed_m_s` (M1) | 0.55 | **0.017** | Nias: 3 km in 2 days | Daily average advance, not hauling speed |
| `sledge_length_m` | 3.0 | — | Reisner CG 4928 (ship drag, LOW) | No eligible source |
| others (P1-04, -07, -14, -17, -18, -20) | — | — | none verified or proxies only | — |

**Why nothing was merged.** The §5/M1 rules assumed every eligible source reports the field's own
quantity. Several eligible sources are proxies (ply diameter, buried geotextile, a sport rule, a
daily average) or report a related total, and single sources collapse ranges to a point, which
would silently remove those fields from the joint uncertainty audit. Fixing this requires a
judgement per source ("is this the field's quantity, and how does it map?"). The Merger (Claude)
already knows which plans each constant helps or hurts, so it is not blind and should not make that
judgement after seeing these proposals.

**Proposed resolution (needs the user's go-ahead):**
1. **Blind mapping judge.** A fresh Gemini subagent receives only the field definition (as in §4)
   and the verified sources' quote, conditions and SI value (no current value, no plan, no verdict,
   no proposal table) and labels each source `DIRECT`, `CONVERTIBLE` (with the conversion written
   out) or `PROXY`. A second fresh subagent does the same independently; disagreements stay unmerged.
2. **Amendment M2 (direction-neutral):** a field is merged only with ≥ 2 independent `DIRECT`/
   `CONVERTIBLE` sources, except limit fields under M1, where one `HIGH` direct instance suffices.
   A merged range narrower than the placeholder band keeps the placeholder width around the new
   central, so one study never removes uncertainty.
3. Then merge mechanically, one field per commit, re-running both audits.

Independent of merging, one factual correction is already made: the Hatnub ramp slope is ≈ 29%
(Gourdon et al. 2020), not "≥ 20%" (`docs/external-validation-and-citations.md`).

## 8. M2 adopted and merge decisions (Claude, before any merge or verdict computation)

The user proceeded with the blind mapping step; M2 (§7) is adopted. Two readings fixed now, before
computing any merge's effect: (1) "placeholder width" = `high − low` of the field's current entry in
`evidence/engine-constants.yaml`; a merged band narrower than that is re-centred on the merged
`central` with that width. (2) Values come from the judges' `mapped_si_value_or_range` where both
judges agree (they agree for every merged source).

Blind mapping (`docs/ai-workflow/phase1-blind-mapping-outputs.json`, 35/37 label agreement) →
decisions:

| Field | Eligible (both judges DIRECT/CONVERTIBLE) | Decision |
|---|---|---|
| `rope_splice_efficiency` | P1-02-01 [0.45, 0.90], P1-02-02 [0.50, 0.95] | **merge** (§5): [0.45, 0.70, 0.95] |
| `megalith_haulers_per_file` (limit) | P1-06-01: 43 per rope, HIGH | **merge** (M1, one HIGH direct instance): central 43, band re-centred to width 19 → [33.5, 43, 52.5] |
| `hatnub_max_grade` (limit) | P1-12-01: 0.29 HIGH; P1-12-02: ≥ 0.20 | **merge** (M1): central 0.29; band re-centred to width 0.125 → [0.2275, 0.29, 0.3525] |
| `quarry_haul_overhead` | P1-19-03 [1.667, 2.0], P1-19-04 [1.571, 2.0] | **merge** (§5): central 1.81; band re-centred to width 0.85 → [1.385, 1.81, 2.235] |
| `shift_productive_frac_1shift` | P1-13-01 0.40, P1-13-03 [0.508, 0.64] | **hold**: sources measure the productive share of a *scheduled* day; the plan input `effective_shift_hours` is undefined as scheduled vs. net, so multiplying could double-count breaks (flagged in §7 before mapping). Merge after the schema defines it. |
| `hauler_rank_pitch_m` | P1-08-01 (judges split DIRECT/CONVERTIBLE, same value 1.067) | **hold**: M2 needs ≥ 2 independent sources for a non-limit field |
| `earthwork_masonry_m3_per_day` | P1-16-01 0.80, P1-16-04 [0.48, 0.95] per worker-day | **hold**: per-worker rate; engine uses a site-wide rate (§5 rule 5) |
| all other fields | proxies only, or no verified source | placeholder kept |

**Status:** the four merges landed as `6ffa560`, `5b69372`, `bd079aa`, `69182b1` (local, awaiting
cross-model review before push, methodology rule 7). Effects are in `docs/findings.md`.


## 9. Second sourcing round (Claude, 2026-12-22)

Six fields that were one source short, or had only unreachable sources, were sent to six fresh blind
agents (item text and §2 rules only; no current value, plan or verdict). **Deviations from §5:** the
sourcers and both mapping judges are Claude agents, not Gemini, so the sourcer and verifier are the same
model family. The judges were told to read one packet file only; their tools were not disabled.

Quotes were matched against the fetched source text. Two blind judges labelled 21 sources (20 new or
re-found, plus earlier verified ones) and agreed on all 21
(`docs/ai-workflow/phase1-round2-mapping.json`). P1-08 was not sent to the judges: the search found only
editions of the manual already logged, so M2 could not be met.

**Decisions, written before any effect was computed:**

| Field | Eligible (both judges DIRECT) | Decision |
|---|---|---|
| `max_haul_speed_m_s` (limit) | Fujiidera 1978 0.67; Love 1980s 0.38; UCL 2016 0.45–0.61 (three independent events, all MEDIUM) | **merge** (M1, no HIGH source so largest MEDIUM): central 0.67; band re-centred to width 0.275 → [0.5325, 0.67, 0.8075] |
| `rope_diameter_cap_m` (limit) | Tura cave rope 0.0635–0.0647 (HIGH); Gawasis photo 0.05 (MEDIUM) | **merge** (M1, one HIGH direct instance): central 0.0647; band re-centred to width 0.055 → [0.0372, 0.0647, 0.0922] |
| `hauler_body_mass_kg` | Raxter 2011 only (Old Kingdom non-elite men 60.2 kg, SD 5.2, n = 20) | **hold**: one independent source, M2 needs two |
| `hauler_rank_pitch_m` | US ordnance manuals 1.07 and 1.22, one text lineage | **hold**: one independent source |
| `sledge_length_m` | Met 24.1.84, 1.753 m | **hold**: one independent source |
| `quarrymen_per_m_face` | none (tunnel heading is a proxy) | **hold** |

**Status (updated the same day).** Neither value is in the engine.

- `max_haul_speed_m_s` was merged and then **withdrawn**: rereading the 1978 source showed that 0.67 m/s was
  a 15-second burst, apparently on rollers, not a sustained rate on a sledge. It is back to 0.55, unsourced.
- `rope_diameter_cap_m` was measured and then **not merged**, which departs from §5 rule 6. The project owner
  decided on 2026-12-22 that a single find shows what was made, not what was possible: the 11 cm modelling
  limit stays, unsourced, and ropes thicker than the thickest reported find are labelled unattested. The same
  rope is also reported as about 8 cm (Hall 2025, from personal communication), so 8 cm is the label threshold.

31 of 35 engine constants remained unsourced at this point.

**`v4.2` note.** The two site-wide earthwork rates are now per worker, so the unit objection that held
`earthwork_masonry_m3_per_day` in §8 no longer applies. Its sources (0.80 and 0.48–0.95 m³ per worker-day) agree
with the central value now used (0.80, carried over from `G7`), but no merge has been decided. `human_sustained_pull_n`
in `primitives.yaml` had its low end lowered from 150 to 118 N on one source (Rankine, continuous capstan or oar work),
read from OCR; this did not go through the blind sourcing steps and only widens the band. 33 of 37 engine constants
remain unsourced.
