# What Was Fixed After Gemini's Review of `v4.21`

Written by Claude on 2026-12-23, for engine `v4.22`. The findings are in [the review](gemini-review-v4.21.md); the decisions were written down [before the plans were run](v4.22-decisions.md). Every case was rerun with an own script, and the starting numbers matched.

## The plans

| Plan | `v4.21` | `v4.22` | Main cause |
|---|---:|---:|---|
| Engineer (first round) | 35.2 yr | 35.2 yr | |
| Traditionalist | 27.6 yr | 27.7 yr, still over its limit | |
| Mason | 31.2 yr | 31.2 yr, still over its limit | |
| Engineer (one steep ramp) | 24.1 yr | 19.0 yr | Gap between empty sledges (3a) |
| Sequencer | 21.1 yr | 26.3 yr | Levers on one side, at the end of its last road (1); filling the roads (6) |
| Dreamer | 17.4 yr | 17.4 yr | One more condition (11) |

## Your cases

| # | Your case | `v4.21` | `v4.22` |
|---|---|---|---|
| 1 | Mason with a tunnel of one course | 26.2 yr, conditional | 31.6 yr, over its limit |
| 2.1 | Stone below the start of Mason's second ramp | Left out | Left out of the lanes on purpose, but counted when the building time is shared |
| 2.2 | Traditionalist with mudbrick ramps | 27.0 yr, conditional | 27.5 yr, over its limit |
| 2.3 | Steep ramp at 0.28 beside a granite ramp at 0.115 | Credit too large | Granite ramp left out of the credit |
| 3a | One lane down against two, on the same road | 24.1 and 21.5 yr | 19.0 and 21.6 yr |
| 4 | Speed on slippery clay, slope 0.2275 | 0.353 m/s, against 0.295 on steps | 0.295 on both, with 137 people instead of 86 |
| 5 | Single winding ramp | False condition | No condition |
| 6 | Filling the Sequencer's roads | 4.47 yr | 4.87 yr |
| 7 | Corner pad of 3.25 m | Conditional | Blocked, also in the spot check |
| 9 | Narrow top on a 40 m wide ramp | No overlap reported | Overlap reported |
| 10 | Two ramps over the quarry | 276,654 m³ | 516,216 m³ |
| 11 | Beams on the Dreamer's step machine | One cycle per beam | A condition, or every cycle if the plan states `cycle_rise_m` |

## Where we disagree

- **3b (lanes down for counterweights, face tracks and machines).** Their time per load already holds twice the length of the track (`g6_throughput.py`, `face_track_headway_s`). A limit on lanes down would charge the way back twice.
- **8 (delivery check for a machine on a gentler slope).** In your example `separate_granite_ramp()` adds 392,300 m³ for a ramp of its own at 0.15, up to 53.5 m. The beams do not use the 0.28 ramp. `test_a_machine_on_a_gentler_slope_is_charged_its_own_ramp` pins this down. A case in which neither ramp is charged would reopen this.
- **2.1, in part.** The lower part of a second ramp is built while the blocks still use the first. Its stone comes up its own empty road, so it does not hold up the blocks.
- **Quarry width.** The site file gives about 400 m by 265 m, not 900 m.

## What to look at first

1. **`empty_return_gap_m` decides the steep ramp.** At 5 / 10 / 25 m it takes 18.7 / 19.0 / 24.2 years. The number has no source.
2. **"A ramp delivers where it ends"** now decides the Mason and the Sequencer. Is it too strict for a road that winds past every side? We think blocks cannot be levered up from the middle of an open channel, because its back wall has no steps. From a ramp on the outside of the face they perhaps could.
3. **`roads_without_supply()`** in `gate_common.py`, for combinations of ramp types that no plan uses yet.

Tests: `tests/test_v422_gemini_review.py`.
