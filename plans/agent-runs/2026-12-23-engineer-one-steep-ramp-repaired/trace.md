# Trace: engineer one steep ramp, repaired

Written by Claude on 2026-12-23, engine `v4.26`. No agent designed this plan. It is the [original](../2026-12-23-engineer-one-steep-ramp/trace.md), changed by one fixed rule that was written down before any repair was run ([decisions](../../../docs/ai-workflow/v4.26-decisions.md)).

## Why

Sledges turn on level pads, so an open road climbs only between them. Seen that way, the original road cuts into itself at courses 179 to 198.

## What changed

- The original road ends at course 182.
- One narrow road, 4.2 m wide with pads of 4.2 m, goes on over courses 183 to 200. Loaded and empty sledges use it in turn.
- Levers do the rest. Everything else is as it was, and nothing was tuned.

## Result

| | Original on `v4.25` | Repaired on `v4.26` | Repaired on `v4.27` | Repaired on `v4.28` |
|---|---|---|---|---|
| | 19.0 yr, slow case 25.9, 17,588 people, 5 conditions | 19.1 yr, slow case 26.2, 17,563 people, 9 conditions | 20.2 yr, slow case 28.0, 17,485 people, 10 conditions | **20.9 yr, slow case 28.6, 17,483 people, 10 conditions** |

Until `v4.26` everyone on the stepped ramp was counted as walking on steps, although part of each lane is the wet strip under the sledge. Gemini found this. Since `v4.28` the sledge runs in the middle of its lane, so two of the five files walk on steps and three on the strip. If nobody had steps it would take 22.9 years.

It is done in time in 78% of 10,000 runs with setbacks (`v4.28`). With crews 25 m apart on the way back instead of 10 it takes 26.2 years, and turns of 4 minutes give 23.8.

## Simulator Audit & Loophole Disclosure

- The narrow road is one lane for both directions. The engine uses a flat factor of 0.42 for that, which has no source.
- The crews are far longer than the 4.2 m pads. How they turn a sledge there is not designed.
- The rule looked for the highest point the narrow road can reach, so the last turns clear the wall below with almost nothing to spare.

## Modeling Dissent & Feedback Box

- Pads need not be level over their whole square. A road that keeps rising slightly through the bend would clear more easily. Nobody has tested turning a sledge on such a slope.
