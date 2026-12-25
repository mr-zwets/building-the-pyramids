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

## Results

Two fresh agents each designed a plan on `v4.24`. Both said afterwards that they remembered the published building times, and that the question about course 30 had reminded them. **So this was not blind.** Their errors were fixed in [`v4.25`](v4.25-decisions.md), and the plans were run again. The shares were recalculated with an own script.

| Plan | People | Time | Stone laid after four years | Counts? |
|---|---:|---:|---:|---|
| [One stone ramp](../../plans/red-pyramid/2026-12-23-one-stone-ramp/trace.md), 97 m high | 17,256 | 13.1 yr | 72% | Yes, 4 conditions (6 since `v4.26`) |
| [Four open roads](../../plans/red-pyramid/2026-12-23-four-open-roads/trace.md) | 16,992 | 10.7 yr | 65% | No: on `v4.25` its pads cut into the road above |

By the rules set beforehand, the stone ramp **fits the long reading (17 years) but not the short one (10 to 11)**, and **fits the four years** (at least 50%). My expectation was 12 to 16 years, which held, and about 40% after four years, which was too low.

**On `v4.29`** (2026-12-25) quarry levels open one after another. The stone ramp then takes 14.6 years with 16,727 people (56% laid after four years), and 17.9 years with 12,066 people at three levels (45%). The conclusion stays the same. The tables here are on `v4.25`.

The same stone ramp with other numbers:

| Changed | People | Time | After four years |
|---|---:|---:|---:|
| 2 quarry benches | 9,792 | 21.7 yr | 39% |
| 3 quarry benches | 12,161 | 17.2 yr | 52% |
| 4 quarry benches | 14,608 | 14.7 yr | 64% |
| Quarry front of 450 m | 10,042 | 21.1 yr | 40% |
| Quarry rate 0.13 instead of 0.19 m³ a day | 15,034 | 16.7 yr | 54% |
| Quarry rate 0.26 | 18,734 | 12.5 yr | 73% |

## What this means

- **With a quarry as large as Giza's** (a front of 900 m, 4 to 5 benches) the engine fits the long reading and the four years. That removes our earlier concern that it is too slow everywhere. **It still does not reach the short reading** of 10 to 11 years with a possible plan. (Wording changed after Gemini's review of `v4.25`; it first said that there was no sign any more that the engine is too slow.)
- **Four years from when?** The 72% counts from the first course, as the rules say. Counted from the start of the project, with 1.3 years of ramp building included, it is 51%. The mark on the casing does not tell us which is right. The 72% is no evidence that the engine is too fast.
- **It does not confirm the engine.** The number of people and the length of the quarry front decide the outcome, and neither is known. The front of 900 m equals Giza's in our file and looks copied.
- **The site file is weak.** Its courses are all 0.72 m, against 1.02 m measured by Perring at the bottom, and its block weights do not match their sizes. By the agents' runs, matching them saves 1.7 to 1.9 years.
- **What would help most:** a measured quarry at Dahshur, and Stadelmann's own list of dated blocks with their heights.

Reproduce: `uv run python scripts/red_pyramid_forward.py`.
