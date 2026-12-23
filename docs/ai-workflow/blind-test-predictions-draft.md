# The Sealed Test: What We Expect and What Each Result Would Mean

**Draft, written by Claude on 2026-12-23, engine `v4.24`; tightened the same day after [Gemini's review](gemini-review-v4.24.md). The numbers were updated for `v4.25`. The data have not been opened.** It becomes binding when the engine is frozen and this file is committed with the final numbers. The four tests and their limits in [`preregistered-validation.md`](../preregistered-validation.md) stay as they are. This file only adds harder ones.

## What the test can and cannot show

The sealed data are the files behind Rosell Roig's **computer model** of an edge ramp. They are not measurements of the pyramid. So the test asks: do two models, built separately, agree when given the same plan?

- **No result can show how the pyramid was built**, by whom, or when.
- **Agreement does not show that either model is right.** Both could share an error. We have also read his paper, and our edge-ramp plan is based on it.
- **Disagreement does not show who is wrong.** It shows where to look.

## The registered tests are too easy

| Test | Limit | What would pass without our engine |
|---|---|---|
| U1 Speed at different heights | Rank correlation 0.85; ratio within 30% | With three height bands the limit means exactly the right order, and one order in six is right by chance |
| U2 Building time | Within 20% | **Always answering 16.5 years**, if the times lie in the 13.8 to 20.6 years of his paper |
| U3 Haulers per block | Within 10% | Anyone using the same textbook formula |
| U4 Stone by height | Average error up to 5% | A plain pyramid with sides drawn 2% too long (4.0%) |

So passing all four would mean little. These are added:

| Added test | Passes if |
|---|---|
| **U1b** | Our upper-to-lower speed ratio is closer to his than the answer "equally fast everywhere" (ratio 1) |
| **U2b** | Our average error in years is smaller than that of always answering 16.5. Needs at least two different plans in the data. With four or more plans we also report whether we beat the average of his own times, which is harder |
| **U2c** | With four or more plans, ours puts them in nearly the same order from fast to slow (rank correlation at least 0.8). With two or three plans: we agree on which of his fastest and slowest plan is the faster |

If the data do not contain what a test needs, it is marked `NOT_IN_DATASET`. No other test takes its place.

## What we expect

From our edge-ramp plan `06b`, supply left out, on `v4.25`. The final numbers will use his own inputs.

**These numbers changed a lot between two versions, before anything was opened.** `v4.25` no longer counts the open roads as room for setting blocks. `06b` has four roads 7.2 m wide up to the top, where they leave almost no room. On `v4.24` the upper part went at 376 blocks a day (ratio 0.92), and the whole took 18.9 years. Rosell Roig's own design has narrower roads and fewer of them near the top, so `06b` is a poor stand-in there.

| | Our engine now | Chance of passing (Claude's judgement, not calculated) |
|---|---|---:|
| U1 | Middle fastest, then lower, then upper: 450, 409 and 92 blocks a day; upper-to-lower ratio 0.22 | 35% |
| U1b | Much slower at the top | 30% |
| U2 | 16.3 years of stacking, 19.0 with the channels filled in, 20.9 in all | 50% |
| U2b, U2c | A steeper slope is faster up to about 12%: with filling 21.7 years at 7%, 19.0 at 12% and 19.1 at 13%; without filling 17.4, 16.3 and 16.5 | 35% |
| U3 | Same formula | 85% |
| U4 | Same pyramid | 95% |

**Which of our times U2 uses is settled before his results are opened.** Our stacking time leaves out the stone that later fills the channels. Comparing it with a time for the finished pyramid would be unfair, and would also turn the effect of the slope around. The agent who splits the data decides from file names, column names and descriptions only:

| His time covers | We compare |
|---|---|
| Laying the stone, with the channels left open | Stacking |
| Laying the stone and filling the channels | Stacking and filling |
| All the stone of each layer at once, with no separate filling | Stacking and filling |
| Not clear | Both. U2, U2b and U2c then pass only if they pass with **both** |

**U1 and U1b** always use the three height bands above, also if his data are finer.

## What we will say afterwards

| Result | What we will say | What we will not say |
|---|---|---|
| U3 or U4 fails | We have a basic error, or the inputs were copied wrongly. The other results do not count until it is explained | That his model is wrong |
| U2 passes, U2b fails | Our times are no better than a fixed guess | That our times are confirmed |
| U2 and U2b pass, U2c fails | The average time is in range, but we mispredict how the time changes with the shape of the ramp | That we can say which ramp is better |
| U2, U2b and U2c pass | On edge ramps, two models agree on the time | That the pyramid took that long, or had such ramps |
| U2 fails | Our times for this kind of ramp are off by the amount found, or his are. Every time we give gets that warning | That only the inputs were to blame |
| U1 or U1b fails | We do not know how the pace changes with height. Claims about which height is slowest are withdrawn for edge ramps | That the total still proves the pace |
| All pass | The part of the engine that works out the shape of edge ramps and the pace on them agrees with his model | That the rest is tested: other ramps, quarry, supply, number of people, stability of ramps, or lifting the granite |

**Our main statements that this test cannot touch:** ramps on the sloping face need a joint nobody has found; the main quarry is tight; the leaning ramp saves no time. They rest on other parts of the engine.

## How it will be done

1. **Freeze.** Commit the engine and note the commit. No change to code or constants after this.
2. **Split.** A separate agent opens the files, writes his inputs to one file and his results to another, and seals the results with a SHA-256. It tells the others only which inputs exist and which tests are possible.
3. **Translate.** His inputs become our plans. Whatever our plans cannot express is written down. Everything his inputs do not give (working days, hours, delays, corner size, surface, supply left out) stays as in plan `06b` or the engine, without tuning. The mapping is sealed with a SHA-256. A second model checks the translation without seeing the results.
4. **Predict.** The engine runs once. The numbers are committed, and pushed with the owner's permission so that the date is public.
5. **Open.** The results are compared by a script written beforehand. Every pass and failure is recorded as it is.
6. **After that** the data are used up. Any later fix is calibration, not a prediction.

## When we are ready

- A review round of the engine to be frozen finds no material error. **Done once:** Gemini found none in `v4.24`. `v4.25` changed the engine again, so it needs a new review.
- This file has been reviewed too. **Done once;** the changes made after it have not been checked.
- The other checks on real buildings that we still want have been done.
- The owner says yes.
