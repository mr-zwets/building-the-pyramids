# Trace: stone ramp, then a long open channel, repaired

Written by Claude on 2026-12-25, engine `v4.28`. No agent designed this plan. It is the [original](../2026-12-22-mode-a-engineer/trace.md), changed by the fixed rule of [`v4.26`](../../../docs/ai-workflow/v4.26-decisions.md). How the rule applies here was [written down before the repair was run](../../../docs/ai-workflow/second-repair-decisions.md).

## Why

Sledges turn on level pads, so an open road climbs only between them. Seen that way, the original road cuts into itself at courses 168 to 170, 183 to 185 and 189 to 192.

## What changed

- The original road ends at course 174.
- One narrow road, 4.2 m wide with pads of 4.2 m, goes on over courses 175 to 197. Loaded and empty sledges use it in turn.
- The plan's own levers do the rest, from course 198 instead of 201. Everything else is as it was, and nothing was tuned.

## Result

| | Original on `v4.28` | Repaired on `v4.28` |
|---|---|---|
| | 34.8 yr, slow case 43.8, 13,762 people, blocked | 35.3 yr, slow case 45.0, 13,756 people, blocked |

The road no longer overlaps. The plan is still far too late, and it stays blocked for a new reason: its levers now start three courses lower, where their steps support only 46% of a block, and the plan declares no timber cribs. With the cribs of the steep ramp it is only too late, at the same 35.3 years.

If two teams could turn at once on pads of 8.4 m, which nobody has tried, it would take 28.2 years (slow case 35.6). The wide road then ends at course 168.

## Simulator Audit & Loophole Disclosure

- The narrow road is one lane for both directions. The engine uses a flat factor of 0.42 for that, which has no source.
- The crews are far longer than the 4.2 m pads. How they turn a sledge there is not designed.
- The rule looked for the highest point the narrow road can reach, so the last turns clear the wall below with almost nothing to spare.

## Modeling Dissent & Feedback Box

- The missing cribs are a gap in the description more than in the method. The time is what counts against this plan.
