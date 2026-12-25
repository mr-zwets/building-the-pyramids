# Trace: edge ramp after Rosell Roig (`06b`), repaired

Written by Claude on 2026-12-25, engine `v4.28`. No agent designed this plan. It is the [original](../../baselines/06b-rosell-roig-steelman.yaml), changed by the fixed rule of [`v4.26`](../../../docs/ai-workflow/v4.26-decisions.md). How the rule applies here was [written down before the repair was run](../../../docs/ai-workflow/second-repair-decisions.md).

## Why

Sledges turn on level pads, so an open road climbs only between them. Seen that way, the four original roads cut into each other from course 110.

## What changed

- The four original roads end at course 109.
- One narrow road on the south side, 4.2 m wide with pads of 4.2 m, goes on over courses 110 to 198. Loaded and empty sledges use it in turn.
- Levers do the rest. The original has none, so it gets those of the repaired steep ramp. Everything else is as it was, and nothing was tuned.

## Result

| | Original on `v4.28` | Repaired on `v4.28` |
|---|---|---|
| | 24.1 yr, slow case 29.7, 11,576 people, blocked | 35.5 yr, slow case 46.4, 10,613 people, blocked |

The roads no longer overlap. The plan is now also too late, and it stays blocked because six kinds of granite beam cannot turn on its 4.5 m pads.

**The rule costs this plan a lot.** If four narrow roads go on as far as four clear each other (to course 152) and only then one, it takes 26.6 years (slow case 33.5) with 10,946 people. That was announced beforehand as a side check, not as the result.

## Simulator Audit & Loophole Disclosure

- The narrow road is one lane for both directions. The engine uses a flat factor of 0.42 for that, which has no source.
- The crews are far longer than the 4.2 m pads. How they turn a sledge there is not designed.
- The rule looked for the highest point the narrow road can reach, so the last turns clear the wall below with almost nothing to spare.

## Modeling Dissent & Feedback Box

- This says little about Rosell Roig's own design. It has narrower one-way channels, and fewer of them near the top. His model gives 13.8 to 20.6 years.
