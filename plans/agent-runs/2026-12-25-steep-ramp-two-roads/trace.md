# Trace: one steep ramp with two roads at its head

Written by Claude on 2026-12-25, engine `v4.29`. The idea came from Astra. It is the [repaired steep ramp](../2026-12-23-engineer-one-steep-ramp-repaired/trace.md) with one change, [fixed before the run](../../../docs/ai-workflow/brainstorm-2-decisions.md): above the ramp two open roads climb on opposite sides for as long as both fit, up to course 164. After that one road goes on as before.

| | One road | Two roads |
|---|---:|---:|
| Years | 20.9 | **19.9** |
| Slow case | 28.6 | 27.0 |
| Done within 27 years | 78% | 90% |
| People at the busiest time | 17,787 | 17,939 |
| Conditions | 10 | 14 |

**Why it helps.** Where the big ramp ends, the possible traffic falls from 288 to 107 blocks a day. The quarry could supply about ten times more there. From that course on the road sets the pace.

One course more, and the two roads run into each other. At two or three quarry levels the plan takes 28.4 or 22.8 years.

## Simulator Audit & Loophole Disclosure

- **The second road starts on a side where no blocks arrive.** The way across the building, about 72 m on the flat, is not charged. The report says so as a condition.
- The change of method at 101 m still costs a fixed 0.35 years, whatever the number of roads.

## Modeling Dissent & Feedback Box

- Astra drew two roads that mirror each other and leave from one spot. The engine only knows roads that start on opposite sides.
