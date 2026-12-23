# The Splitter's Notes

Written by the agent that split the data, sealed until the predictions were public (`6f9e587`) and copied here unedited below this line. File names refer to its working folder.


Source of everything: raw/f62507431/MOESM1_ESM.pdf (Figshare article 31565956, file 62507431), 43 pages. Text via pdftotext -layout (si.txt); page 21 also checked by eye. No spreadsheets exist; the other three files are videos (not viewed, only metadata read).

## Where the numbers come from
- Phases: Table S9.3, p. 21, columns Course Range, No. of Blocks, Estimated Working Years, rows Phase 1..3c. Total row: 2,317,000 blocks, 13.67 yr. (The rows sum to 2,312,470; his total is rounded or off.)
- Haulers 23 / 24 / 25: Table S9.2, p. 21, column Number of Workers, rows 6 / 7 / 8 degrees. Forces there: 6745 / 7121 / 7497 N. They match division by 300 N, rounded up; his text only says 200-300 N. Table S13 text says 300 N.
- years, config-B: Table S9.3, Total row. Not the Monte Carlo median 13.79 (Table S13.2, p. 43; note under S9.1).
- years, config-A and C: Table S9.1, p. 20, row "Ramp grade", last column: about -2.7% to 6 deg, +1.5% to 8 deg relative to 7 deg, "(reported)". Applied to 13.67. The table calls its entries approximate, "direction and order-of-magnitude".
- days per year 312 = 6 days/week (Table S3.2) x 52. Check: 317,000 x 4 min / 12 ramps / 10 h / 312 = 0.56 yr, as in the table.
- band_rates (config-B only): blocks / (years x 312) per phase; phases split over our bands by height (cuts 43.0 m and 102.867 m from courses.csv; his courses are 0.71 m each, numbered from 0). Phase 3a covers all three bands. Its blocks and time were split in proportion to floor(side/1.27)^2 per course (his N_full, section S4), scaled to his phase total. That split is ours. The rate inside phase 3a is constant in his table, so the split only sets the weights. Working: work.json.
- cumulative_volume_m3: running block count x 1.27 x 1.27 x 0.71 m, at the top of the last course of each phase (five points).

## Choices and caveats to read at opening
1. **U2 is hardly blind.** His table time is blocks x a fixed 4 min / ramps going up. It is the same baseline as the 13.8 yr in the paper, which the project had already seen (13.67 against a median of 13.79). The slope changes are also quoted as "reported".
2. **The conservative scenario was left out** (6 min headway, median 20.59 yr, Table S13.2). It differs from config-B only in headway, which is withheld and which our engine works out itself, so both would be the same plan of ours; its only duration is the summary figure that the registration excludes. This matters: a single plan could not match both within 20%.
3. **U1**: his rate per ramp is the same at every height. Only the number of ramps going up changes it. His table is not a traffic simulation by height. Fig. S9.4 (time per course) exists only as a picture and was not used.
4. **What the time covers was set to "unclear".** Section S4 defines placed blocks without the channel; the caption of S9.3 says "onsite construction time" and nothing about closing the channels. I had already seen the values when I decided. The values point to whole layers: 317,000 blocks in 10 courses is about the full tiling, and the total volume is about the full pyramid. The rule allowed names and descriptions only, so this was not used.
5. **Block mass**: 2267.96 kg on 1.145 m3 gives 1,980 kg/m3, against his own 2,600. Volume therefore uses dimensions, not mass.
6. **Withheld as unclear**: headway 4 min (Table S3.2 "Baseline headway"), tested 3-7 min, +-1 min, per course 2-13 min; S9 says it is derived from ramp lengths. Phase totals quarrying 15.7-21.5 yr, river 6.5-8.8, planning 1.0, seasonal pauses 3.3-4.5. Helical length 1290/1129/968 m. Turn heights: Table S12.1. Granite: Tables S10.1-S10.10.
7. **Rival ramps** (Table S13.2, this work, baseline): straight 40-50 yr, external spiral >=45-55, Houdin 35-45. Ranges, not edge ramps; left out.
8. S9.1 friction +50% gives +1.91 yr; a parameter change, not a named configuration; left out.
9. The whole PDF was read in one go, so choices about configurations and durations were written down after the values had been visible.
10. spill/ holds two text dumps the tool wrote outside the vault by accident; moved here.
