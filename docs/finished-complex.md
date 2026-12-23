# The Finished Monument: White Casing, Golden Tip and the Rest of the Complex

Written on 2026-12-23. **The amounts, method and limit were set before the calculation was run.** It is a separate, optional calculation; the engine is unchanged by it. **Results updated for `v4.17`.**

## What is plausible

| Feature | Evidence | Status | In the simulator |
|---|---|---|---|
| White limestone casing | Blocks still in place on the lowest course; Petrie measured joints of about 0.5 mm. The stone is from Tura | Well supported | **Yes:** 84,876 m³ is quarried, shipped, cut, raised and finished |
| Smooth outer face | Same blocks. Unfinished casing on Menkaure's and Henutsen's pyramids suggests faces were smoothed after laying | Well supported | **Partly:** a fixed 320 working days without a source |
| Golden tip | Khufu's capstone is lost. The known capstones of his dynasty are white limestone without gilding. A gilded one is first mentioned under Sahure, one dynasty later | Possible, no evidence for Khufu | No |
| Three queens' pyramids and the small pyramid G1-d | Still there | Certain | No |
| Causeway, pyramid temple, paved court, wall, boat pits | Remains or reports of each | Certain, sizes partly unknown | No |
| Valley temple, harbour, workers' town | Valley temple not excavated | Certain or likely, size unknown | No, and not counted here either |

Sources: [Great Pyramid](https://en.wikipedia.org/wiki/Great_Pyramid_of_Giza), [list of capstones](https://en.wikipedia.org/wiki/List_of_Egyptian_pyramidia), [Petrie, ch. 6](http://www.ronaldbirdsall.com/gizeh/petrie/c6.html),
[ARCE on the temple](https://arce.org/project/great-pyramid-temple-conservation-project/), [causeway](https://gizatravel.com/landmarks/causeway-of-khufu-giza/). Most are secondary. The primary publications were not read.

## Method

- **Extra works:** volumes with a range in `evidence/sites/giza-khufu/finished-complex.yaml`. Each cubic metre costs as much time as an average cubic metre of the pyramid in the same plan. That is unfavourable, since these works are low.
  Two cases: the same crews do it afterwards, or extra people do it alongside.
- **Smoothing the casing:** from the top down, in a ring around the pyramid, three rows of masons 1.5 m apart (our assumption). No measured work rate was found. So the calculation asks how slow the work may be before the plan breaks its limit.
- **Golden tip:** a capstone the size of the Red Pyramid's (1.57 m wide, 1.00 m high) with 0.1 mm of gold (our assumption).

**Limit:** the P90 time, with scaffolding for the levers and all extra works done afterwards, stays within 27 years.

## Result

The extra works are 4 to 11% of the pyramid's own masonry (91,000 to 236,000 m³, central 136,500). Times include the scaffolding.

| Plan | Without | All works afterwards, central | Largest estimate | Alongside, extra people and quarry time |
|---|---:|---:|---:|---:|
| Engineer, base / `P90` | 26.0 / 33.0 yr | 27.7 / 35.1 yr | 28.9 / 36.7 yr | about 590 to 1,520 and 0.7 to 1.7 yr |
| Traditionalist, base / `P90` | 27.7 / 34.3 yr | 29.5 / 36.5 yr | 30.8 / 38.1 yr | about 500 to 1,300 and 0.8 to 2.2 yr |

With these works done afterwards both plans are over 27 years. The Engineer fits without them, except in its slow case.

- **The white casing costs little extra**, because its stone, shipping and lifting were already counted.
- **Smoothing it is an open question.** The engine charges the equivalent of about 3.4 person-days per m², partly overlapping other work. We found no measured rate. No time is left in either plan for slower work.
- **A golden tip hardly matters:** about 8 kg of gold on a 2.1 t block.
- **The limit is strict here.** Slabs over the boat pits carry the name of Khufu's successor, so parts of the complex were probably finished after his reign.

**Changed after the first run:** the first version crashed before it printed any times. The fix also corrected the smoothing allowance, which had credited all 320 days although the engine adds only 65% of them.

**Not counted:** valley temple, harbour, town, levelling the site, granite and basalt cutting for the temple, and shipping white stone for the smaller pyramids, temple, court and wall. The extra stone also
adds to a quarry that is already short: the plans need 2.90 to 3.00M m³ and about 2.76M m³ was removed.

Reproduce: `uv run python scripts/finished_complex.py`.
