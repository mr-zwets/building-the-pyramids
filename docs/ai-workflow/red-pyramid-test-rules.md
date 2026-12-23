# Running the Red Pyramid Forward: Rules

Written by Claude on 2026-12-23, engine `v4.24` (commit `4b22a06`), **before any building time for the Red Pyramid was calculated**. The engine stays as it is while Gemini reviews it.

## Why this pyramid

It was built for Khufu's father, with the same tools, and marks on its casing carry dates. It is the closest real building we have. The test is **not blind for Claude**, who knows the dates. Two fresh agents therefore design the plans without being told them. They may remember them from their training, and must say so.

## The evidence

| Quantity | Figure | Source | Weakness |
|---|---|---|---|
| Whole building | about 17 years (Stadelmann), 10 to 11 (Krauss) | [Wikipedia](https://en.wikipedia.org/wiki/Red_Pyramid) | Same marks, read in two ways. One site gives about 20 for Stadelmann |
| "Some 30 courses higher" than a corner block marked year 15 | "only four years later" | [ancient-egypt.co.uk](https://www.ancient-egypt.co.uk/dahshur/pages/dashur_jul_2006_0063.htm), after Lehner | Second-hand. The blocks seem to come from the debris, and a mark may date quarrying, delivery or laying |
| Course height | 21 courses measured by Perring total 21.4 m; Stadelmann 1 to 1.3 m at the corners | Müller-Römer 2008, note 43 | Our site file has 145 equal courses of 0.72 m, which is too thin at the bottom |

Thirty courses are 22 m high in our file and 30 to 39 m by the measurements: 50% to 75% of the stone.

The 16.9 years calculated by Müller-Römer (2008) are a model, not evidence.

## Scoring

Only plans that are possible (`PASS` or `CONDITIONAL`) and need at most 20,000 people count. That number is an assumption borrowed from Giza. No workforce for Dahshur is known.

1. **Whole building.** Base time up to 11 years fits both readings; 11 to 17 fits only the long one; above 17 is too slow for either.
2. **First four years.** The share of the stone laid four years after the first course starts. At least 50% fits. From 25% to 50% is too slow by up to a factor of two; below that by more.

Both are also given at other sizes of workforce. If no plan reaches the dates, we say that the engine is probably too slow. **No constant will be changed to make it fit.** If the plans are fast enough, that shows only that the dates are possible in the engine, because people and method were free to choose.

**Expected:** 12 to 16 years for the whole, and about 40% after four years.

## Other cases that were planned

- **NOVA's 186 stones and the trial of Burgos and Laroze** set our quarry rate in `v4.16`. They cannot test it again.
- **The Eupalinos tunnel:** the 12 to 15 cm a day are Kienast's calculation, not a record.
- **The six-ton lever trial:** not found. A search gave only lighter trials (1.1 to 2.5 t), and the engine's lever time already rests on such trials.
