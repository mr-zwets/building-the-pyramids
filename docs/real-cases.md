# Testing the simulator on real, measured jobs

**What it can and cannot show:** 24 cases were collected and the engine can express 21. Of the 8 reserved ones, 7 were scored; D1 was not blind, because its source had been used earlier. No case has long ramps with bends or
years of work, so the result says little about the two ramp designs. The scores below are for the engine versions named, not for `v4.27`. The Red Pyramid was run forward separately ([result](ai-workflow/red-pyramid-test-rules.md)).

The protocol is in `docs/findings.md` (entry `v4.5`, "How the real cases will be used"). Conditions are in `evidence/real-cases/`.

## Hauling cases (written before any outcome was opened)

- The split is made per file (hauling, building), because the two files arrived at different times.
- **Correction set:** H02, H04, H07, H08, H09, H10, H11, H12. **Held out:** H01, H03, H05, H06.
- **Not blind:** H01, H02, H08 (famous) and H09 (used earlier in this project). **Possibly seen:** H03, H04, H05, H06 (authors or
  regions appear in earlier sourcing notes). **Blind:** H07, H10, H11, H12.
- Predictions: `scripts/predict_real_cases.py`, engine `v4.5`, SHA-256 `189596504985d0eada2f02bb1c581c8fec4640f4e588d95ccdfc357d580c1a30`.
- Sealed outcomes: SHA-256 `d58b9ec45d03865afb7063d20f99294e38b08c7d55aff9ad3e413b01779d3ee2`.
- Known before scoring: the engine has no value for bare soil, dry timber or forest ground, no time for carrying rollers forward, and no
  rests. A nearest value was used and is named in the prediction file. Slopes that no source reports are assumptions of ours.
- Known before scoring: 8 of the 10 crew predictions span more than a factor of four, so they
  count as uninformative even if the measured value falls inside them.

## Hauling results, correction set (engine `v4.5`, uncorrected)

| Case | Quantity | Predicted low / central / high | Measured | Measured / central | Score | Note |
|---|---|---:|---:|---:|---|---|
| H02/up | haulers (people) | 318 / 486 / 986 | 130 | 0.27 | miss | 130 were available; the authors also call it roughly the minimum |
| H02/down | haulers (people) | 151 / 275 / 646 | 60 | 0.22 | miss (range over 4x) |  |
| H04 | pullers, best conditions (people) | 36 / 63 / 165 | 40 | 0.63 | uninformative | mass doubtful |
| H07 | haulers (people) | 804 / 1305 / 8709 | 550 | 0.42 | miss (range over 4x) | seven-day job; surface unknown |
| H08 | haulers (people) | 6 / 11 / 27 | 10 | 0.91 | uninformative | short run |
| H09/a | haulers (people) | 327 / 506 / 971 | 300 | 0.59 | miss | 200 did not move it, 300 did |
| H09/d | haulers (people) | 53 / 98 / 269 | 36 | 0.37 | miss (range over 4x) | 0.65 m/s |
| H09/d:a | pull on rollers / pull on ground (ratio) | 0.129 / 0.193 / 0.3 | 0.1 | 0.52 | miss |  |
| H10/stoneboat | mean pull (N) | 2722.45 / 3103.6 / 3537.6 | 1740 | 0.56 | miss |  |
| H10/tongs | mean pull (N) | 2330.73 / 2657.04 / 3028.59 | 2360 | 0.89 | hit |  |
| H10/choker | mean pull (N) | 2330.73 / 2657.04 / 3028.59 | 2430 | 0.91 | hit |  |
| H11 | speed with 30 people (m/s) | 0.243 / 0.53 / 0.688 | 0.0148 | 0.03 | miss | fifth trial, the faster one; includes carrying rollers |
| H12 | time for 995 m, 4 people (min) | 24.121 / 42.324 / 78.263 | 60 | 1.42 | hit | includes rests |

Score: miss 5, miss (range over 4x) 3, uninformative 2, hit 3. Not scored: H09/b and H09/c (no crew reported) and "haulers needed" in H11 (30 were present, no minimum tested).
For the 7 crew sizes the median of measured / central is **0.42**, below the 0.67 set in advance: the engine asks for too many people.

What this does and does not show:
- Most trials were short pulls. The engine assumes a force that can be kept up for hours (190 N per person). Part of the gap may be that
  difference, part may be friction set too high. A crew count alone cannot separate them.
- The one job that took days (H07) also used fewer people than the lowest prediction, but its surface is unknown.
- The engine moves rollers forward at no cost in time. H11 was about 36 times slower than predicted.
- No engine value has been changed because of these results.

## Building cases (split made before any outcome was opened)

- **Correction set:** A1-inca-andesite-dressing, A2-boyds-corner-quarrying, A3-ny-docks-granite-cutting, B1-turf-rampart-volunteers, B2-california-levee-barrows, C2-retaining-wall-relaying, D2-dolmen-capstone-crib-lift, E2-vale-royal-abbey-1280.
- **Held out:** B3-india-famine-code-earthwork, C1-bell-rock-lighthouse-masonry, D1-sisyphus-lever-ramp, E1-eddystone-lighthouse.
- Famous, so not blind: A1, C1, E1. Explosives were used in A2, steel tools in A3.
- Sealed outcomes: SHA-256 `88ebe6c1a571a795fa9866169d403e69b72f43c6c6e3d6db047c6886ea801ac6`. Predictions: SHA-256
  `01426c34bcdc02175ca61e9223d4dae33f4392df1e9347e432fd3f40f2312ad7`, saved before any building outcome was opened.
- C2 is not blind either: other figures from the same handbook were already noted beside the engine's masonry rate.

The sealed files are stored compressed as `evidence/real-cases/SEALED-*.json.gz` so that a text search does not show held-out results.

## Building results, correction set (engine `v4.5`, uncorrected)

| Case | Quantity | Predicted low / central / high | Measured | Measured / central | Score | Note |
|---|---|---:|---:|---:|---|---|
| A1 | time for one dressed face (h) | 90 / 187.5 / 450 | 0.333 | 0.0018 | miss (range over 4x) | removed depth unknown; we assumed 3 cm |
| A1 | time for three faces (h) | 270 / 562.5 / 1350 | 1.5 | 0.0027 | miss (range over 4x) | upper bound |
| A2/dimension | labour per cubic yard, all trades (days) | 1.39 / 2.184 / 3.823 | 1.95 | 0.89 | hit | explosives used |
| A2/rubble | labour per cubic yard, all trades (days) | 1.39 / 2.184 / 3.823 | 0.668 | 0.31 | miss | explosives used |
| B1 | turfs cut, moved and placed (per man-hour) | 6.186 / 8.247 / 12.887 | 5 | 0.61 | miss | untrained; haul unknown |
| B2 | daily volume of the gang of 14 (m3/day) | 16.8 / 22.4 / 28 | 82.6 | 3.7 | miss | source calls the load doubtful, twice the usual |
| B2 | round trip (min) | 3.074 / 3.842 / 5.123 | 7.5 | 2 | miss | includes loading and tipping |
| C2 | masonry laid per day by the gang of 19 (m3/day) | 11.4 / 15.2 / 19 | 27.5 | 1.8 | miss | iron tools, derrick; author calls it efficient work |
| D2 | time to lift 0.75 m (min) | 27.9 / 30 / 32.423 | 60 | 2 | miss | first attempt; rounded |
| D2 | time to lift and place (min) | 49.15 / 55 / 62.423 | 120 | 2.2 | miss | first attempt; rounded |

Score: miss (range over 4x) 2, hit 1, miss 7. The engine cannot express A3 (granite cut with steel tools) or E2 (no volumes or loads reported).

- The errors go both ways. Earth moving and masonry went faster than predicted with wheelbarrows, a derrick and iron tools, none of
  which Khufu's builders are known to have had. Untrained people moving turf were slower than predicted.
- The engine lifts any block one step in 30 minutes, whatever its mass. The one measured lift, of 1.2 t, took twice that.
- The stone-dressing miss (A1) mostly shows that a removed depth of 3 cm was the wrong assumption for a small raw block. It cannot
  correct a rate, because the source gives no removed volume.

## Final test on the held-out cases (engine `v4.6`)

- Predictions: SHA-256 `1b9a861ab2522dbe8e8b4444ef7b6028434865f8f918c2f50296ec7afc6cc5e7`, saved before the held-out outcomes were opened.
- Engine (all `src/pyramids/**/*.py` in byte order, then `primitives.yaml` and `engine-constants.yaml`): SHA-256 `a5d12a6b2c4de1f1cf56e8ae8c10423d21abcb51ac556452bbad2f186a398798`.
- Cannot be expressed: E1, and the calendar time of C1 (tides and weather set the pace).
- Not scored: C1/2, because the source gives tides and not hours.

| Case | Quantity | Predicted low / central / high | Measured | Measured / central | Score | Note |
|---|---|---:|---:|---:|---|---|
| H01/a | haulers (people) | 5 / 10 / 34 | 40 | 4.00 | miss (range over 4x) | sufficient, not minimum |
| H01/a | speed (m/s) | 0.412 / 0.55 / 0.688 | 2.2 | 4.00 | miss | burst over 5 m |
| H01/b | haulers (people) | 21 / 84 / 241 | 40 | 0.48 | uninformative | sufficient, not minimum |
| H01/b | friction coefficient (ratio) | 0.1 / 0.27 / 0.48 | 0.2 | 0.74 | uninformative |  |
| H01/c | haulers (people) | 45 / 81 / 151 | 40 | 0.49 | miss | sufficient, not minimum |
| H01/c | time for 20 m (s) | 29.091 / 36.364 / 48.485 | 15 | 0.41 | miss | burst |
| H03/A-gravel | pullers (people) | 13 / 26 / 51 | 30 | 1.15 | hit | 10 women, 20 children |
| H03/A-asphalt | pullers (people) | 13 / 24 / 43 | 20 | 0.83 | hit | children; 4 adults pushed at the start |
| H03/B-gravel | pullers (people) | 5 / 8 / 15 | 21 | 2.62 | miss | 16 children, 5 adults |
| H03/B-asphalt | pullers (people) | 5 / 8 / 15 | 14 | 1.75 | hit | children |
| H05/Anakalang | people pulling (people) | 100 / 288 / 481 | 300 | 1.04 | uninformative | ceremony |
| H05/Wainyapu | people pulling (people) | 50 / 144 / 241 | 150 | 1.04 | uninformative | ceremony |
| H06 | people (people) | 278 / 584 / 933 | 1.2e+03 | 2.05 | miss | ceremony, far above a minimum |
| H06 | duration (h) | 1.212 / 1.515 / 2.02 | 3 | 1.98 | miss | pauses included |
| B3/1 | loam per worker-day, diggers and carriers (m3/day) | 0.97 / 1.6 / 3.2 | 0.818 | 0.51 | miss | work norm; computed from digger and carrier tasks |
| B3/2 | loam per worker-day, diggers and carriers (m3/day) | 0.97 / 1.6 / 3.2 | 1.19 | 0.74 | hit | work norm; computed |
| C1/1 | building time with two cranes (h) | 70.833 / 83.333 / 100 | 80 | 0.96 | hit | famous; crane number assumed by us |
| D1/steepest | people on levers (people) | 11 / 21 / 50 | 26 | 1.24 | uninformative |  |
| D1/level | people on levers (people) | 8 / 8 / 21 | 8 | 1.00 | hit |  |
| D1 | climb time (h) | 3.92 / 4.612 / 6.149 | 2 | 0.43 | miss | includes the turn |

Score: miss (range over 4x) 1, miss 8, uninformative 5, hit 6. This result is final. No engine value was or will be changed to fit these cases, and they can no longer be used
as a blind test.

- **Crew sizes:** the median of measured / central over 12 crews is 1.10, inside the 0.67 to 1.5 set in advance, so there is no overall bias.
  Single cases are off by up to four times. Many crews were ceremonial, mixed or simply available, and are not minimum crews.
- **Time and speed:** four of the five were missed, in both directions. Short bursts were faster than the engine allows; a real 3 km haul was slower.
- **Not proof of better values:** the correction cases showed a bias and these do not, but the cases and the mapping rules differ too.
- **Consequence:** the engine can give the order of size of a crew. Its building times have not been shown to be reliable, so a
  plan that finishes in 20 or 25 years on paper is not a tested prediction.
