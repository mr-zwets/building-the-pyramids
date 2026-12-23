# Inventory (no results in this file)

Figshare collection 10.6084/m9.figshare.c.8341519: four articles, one file each, CC BY. All four downloaded over the public API, 47 MB in all.

| Article | File | Bytes | SHA-256 |
|---|---|---:|---|
| 31565956, Additional file 1, "Supplementary Information" | 40494_2026_2405_MOESM1_ESM.pdf | 8305964 | 6bbb2fcac5c4b90e7ffd31004c72b4c1633b761a3b3d5673936c3b31a52173e5 |
| 31565962, Additional file 2, "Supplementary Movie" | 40494_2026_2405_MOESM2_ESM.mp4 | 10779574 | e7e6d8797604ed86b5848cc63fbd78be190e52feb7d1befc1a8528a3f74ef9d3 |
| 31565965, Additional file 3, "Supplementary Movie" | 40494_2026_2405_MOESM3_ESM.mp4 | 12545253 | e275be70d5067ba12c7cd89337d42b3f20ac972131d51aa6df262694e34353cd |
| 31565971, Additional file 4, "Supplementary Movie" | 40494_2026_2405_MOESM4_ESM.mp4 | 15351903 | 362a5b3303f69d06f8511c7a089f73e7530555b8917220ae6d8bc02fd0d4478c |

The MD5 sums match those Figshare lists. The local copies are named MOESM1_ESM.pdf and so on.

**There are no spreadsheets, logs or code.** The data are tables printed in the PDF. The PDF says the machine-readable files are on Zenodo. That record is not in this collection and was not opened. The videos were not watched; pictures do not count as data here.

## Configurations

config-A, config-B and config-C are the three rows of Table S9.2, in the order of the table. They differ only in slope: 6, 7 and 8 degrees.

Left out:
- A scenario that differs from the baseline only in the mean dispatch interval. That number is withheld, and the frozen engine works out its own. Further reason in the vault notes.
- Straight, external spiral and internal ramps (section S13). They are not edge ramps, and the registered tests are about edge ramps.
- Monte Carlo runs and single-parameter sensitivities.

## Tests

| Test | Possible | For |
|---|---|---|
| U1, U1b | Yes, by arithmetic on a table by course range | config-B only |
| U2, U2b, U2c | Yes | All three |
| U3 | Yes; slope, friction, mass and pull are all given | All three |
| U4 | Yes, by arithmetic on a table by course range; a few heights, not every course | Baseline |

His courses all have the same height and are numbered from 0, so the bands were matched by height with `courses.csv`.

## Which duration is used

On-site time for limestone at his baseline settings, from the table by phase (S9.3), total row. For the other two slopes: that same number, changed by the percentage that Table S9.1 gives for the slope. The table calls its percentages approximate. Monte Carlo medians are not used.

## What his time covers: unclear

- The section on the algorithm defines the placed blocks as a full layer minus the channel. That points to stacking with the channels open.
- The table is titled "onsite construction time" for the whole building sequence, and closing the channels is described elsewhere as part of that sequence. That points to more than stacking.
- No description says whether closing the channels is timed.

## Order of work

Inputs and results are in one PDF, so the splitter had read the whole text before fixing the configurations, the duration rule and the answer above. The reasons given here do not rest on values.
