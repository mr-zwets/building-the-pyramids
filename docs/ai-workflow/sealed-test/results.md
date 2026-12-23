# The Sealed Test: Results

2026-12-23. Opened once, after the predictions were public (`6f9e587`). Engine `v4.27`, frozen. [Predictions](scored/predictions.json) · [his results](results.json) · [full output](verdict.json) · [translation](translation.md) · [notes of the agent that split the data](splitter-notes.md)

**The engine failed the two tests that matter most: building time and speed by height.** Of the seven tests it passed four, and none of those four is strong evidence.

| Test | Result | Ours | His |
|---|---|---|---|
| **U1** Speed at different heights | **Fail** | 372, 360, 367 blocks a day from low to high; ratio 0.99 | 612, 450, 431; ratio 0.70 |
| U1b Better than "equally fast everywhere" | Pass, by a hair | Off by 0.285 | The flat answer is off by 0.296 |
| **U2** Building time within 20% | **Fail** | Stacking 15.1, 15.8, 17.0 years; with filling 16.0, 16.6, 17.8 | 13.3, 13.7, 13.9 |
| **U2b** Better than always answering 16.5 | **Fail** | Off by 2.4 years on average for stacking, 3.2 with filling | The fixed answer is off by 2.9 |
| U2c Order of the fastest and slowest | Pass | 6 degrees fastest, 8 slowest | The same |
| U3 Haulers per block | Pass | 23, 24, 25 | 23, 24, 25 |
| U4 Stone by height | Pass | | Average difference 1.8% at five heights |

His files do not say whether his time includes filling the channels, so by the rule set beforehand ours had to pass both ways. Our stacking time is 13%, 16% and 23% longer than his, and with filling 20%, 22% and 28%. **Stacking alone fails U2 too,** because of the 8 degree design. U2b fails only with filling.

## What we say now, as written beforehand

- **U2 fails:** our times for this kind of ramp are off by 13 to 28%, or his are. Every time we give gets that warning.
- **U1 fails:** we do not know how the pace changes with height. Claims about which height is slowest are withdrawn for edge ramps.
- **Not said:** that only the inputs were to blame, or that his model is wrong.

## What the passes are worth

- **U1b:** nothing. We predicted almost the same speed everywhere, which is the answer the test was meant to beat.
- **U2c:** little. It compares two plans, so a guess is right half the time. The size of the effect is wrong: from 6 to 8 degrees our stacking time grows by 13%, his by 4%.
- **U3:** little. It is the same textbook formula, and 300 N per person was chosen while knowing his published 24 to 25 haulers.
- **U4:** both use the same pyramid.

## One of the unscored versions passes everything. It does not count

The version with wider roads (3 roads of 7.6 m) passes all seven tests; the one with shared roads gives the same passes and failures as the scored one. We chose the scored version beforehand because it fits his road width best. Swapping it now would be fitting to the answer. It does show that **how we draw his roads changes our time by more than the margin of the test**: 12.7 to 19.7 years of stacking for the same design at 7 degrees.

## Limits of the test itself

Found only when the results were opened:

- **His time is a simple sum, not a traffic simulation:** blocks times a fixed 4 minutes, divided by the number of roads going up. So his speed by height only follows his number of roads.
- **It was hardly blind.** His 13.7 years is close to the 13.8 in the paper, which we had read.
- **His slope effect** is a rounded percentage in a table that he calls approximate.
- **His slower scenario was left out** by the splitting agent: 6 minutes between sledges, 20.6 years. It is the same plan with another spacing, and no single plan of ours could match both within 20%. Our times lie between the two.
- **The splitting agent had seen the values** before it fixed which plans, times and label to use. Its reasons do not rest on them, but it could not work blind.

These limits do not turn a failure into a pass.

## My expectations were off too

I gave U1 40%, U1b 35%, U2 50%, U2b and U2c 35%, U3 85% and U4 95%. In the draft I expected the top to be clearly slower, based on plan `06b`. With his narrower roads the engine said "about the same".

## From here

The data are used up. Any change to the engine made because of this is calibration, not a prediction. The freeze is lifted.
