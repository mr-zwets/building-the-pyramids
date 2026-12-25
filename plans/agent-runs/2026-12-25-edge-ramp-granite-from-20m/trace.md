# Trace: edge ramp with granite that starts to rise at 20 m

Written by Claude on 2026-12-25, engine `v4.29`. It answers Astra's objection to the [first test](../2026-12-25-edge-ramp-rising-granite/trace.md): there all beams had to be ready before the first course. Here a straight ramp of 1 in 10 brings them to 20 m ([decisions](../../../docs/ai-workflow/brainstorm-2-decisions.md)).

| | By road round the corners | Rising from the ground | Rising from 20 m |
|---|---:|---:|---:|
| Years | 35.8 | 40.7 | **35.6** |
| Slow case | 46.7 | 52.4 | 46.5 |
| People at the busiest time | 10,608 | 11,268 | 11,113 |
| Verdict | Blocked | Too late | Too late |

**The wait is gone:** 5.1 years become 0.02. The building reaches 20 m just when the beams are ready. From 10 m the wait is still 2.9 years. The idea now removes the corner problem without costing time.

**Not as decided.** I wanted a ramp for the granite alone. The engine cannot end such a ramp at 20 m: my first run built one of 58 m and gave a useless 38.5 years. So the low ramp also carries the blocks of the lowest 20 m. That by itself changes the time by less than 0.1 years. By hand, a separate ramp would take about 41,000 m³.

## Simulator Audit & Loophole Disclosure

- Pulling the beams up the low ramp steadily takes up to 1,365 people where 688 fit. Short heaves, as in other plans, would need fewer. They are not worked out here.
- The heaviest beams need 242 people on the levers, with room for 160. Lifting one end at a time would halve that and double the bites. At half the speed the raising still never holds up the laying.

## Modeling Dissent & Feedback Box

- The match between 20 m and the time to shape the granite is partly luck. If shaping goes slower, the ramp has to be higher.
