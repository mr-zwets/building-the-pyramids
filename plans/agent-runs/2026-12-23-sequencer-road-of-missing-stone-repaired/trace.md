# Trace: sequencer road of missing stone, repaired

Written by Claude on 2026-12-23, engine `v4.26`. No agent designed this plan. It is the [original](../2026-12-23-sequencer-road-of-missing-stone/trace.md), changed by one fixed rule that was written down before any repair was run ([decisions](../../../docs/ai-workflow/v4.26-decisions.md)).

## Why

Sledges turn on level pads, so an open road climbs only between them. Seen that way, the original road cuts into itself at courses 92 to 100 and 127 to 157.

## What changed

- The original road ends at course 106.
- One narrow road, 4.2 m wide with pads of 4.2 m, goes on over courses 107 to 198. Loaded and empty sledges use it in turn.
- Levers do the rest. Everything else is as it was, and nothing was tuned.

## Result

| | Original on `v4.25` | First repair on `v4.26` | Repaired again on `v4.27` |
|---|---|---|---|
| | 25.5 yr, slow case 31.5, 15,708 people, 14 conditions | 23.6 yr, slow case 30.8, 16,034 people, 13 conditions | **32.7 yr, slow case 44.3, 15,275 people: too late** |

The first repair rested on an error in the engine: where two roads become one, it let the road gain height it does not have. Gemini found the error, though not that it touches this plan. With the correct walk the same rule needs the narrow road from course 107, and that one lane is too slow.

It is never done in time in 10,000 runs with setbacks. **This does not show that the method fails.** The rule was not tuned, and a plan designed with the correct walk could do better.

## Simulator Audit & Loophole Disclosure

- The narrow road is one lane for both directions. The engine uses a flat factor of 0.42 for that, which has no source.
- The crews are far longer than the 4.2 m pads. How they turn a sledge there is not designed.
- The rule looked for the highest point the narrow road can reach, so the last turns clear the wall below with almost nothing to spare.

## Modeling Dissent & Feedback Box

- Pads need not be level over their whole square. A road that keeps rising slightly through the bend would clear more easily. Nobody has tested turning a sledge on such a slope.
