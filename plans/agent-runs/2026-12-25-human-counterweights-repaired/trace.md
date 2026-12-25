# Trace: human counterweights, repaired

Written by Claude on 2026-12-25, engine `v4.28`. No agent designed this plan. It is the [original](../2026-12-21-mode-a-blind-funicular-hybrid/trace.md), changed by the fixed rule of [`v4.26`](../../../docs/ai-workflow/v4.26-decisions.md). How the rule applies here was [written down before the repair was run](../../../docs/ai-workflow/second-repair-decisions.md).

## Why

Sledges turn on level pads, so an open road climbs only between them. Seen that way, the four original roads cut into each other from course 111.

## What changed

- The four original roads end at course 110.
- One narrow road on the south side, 4.2 m wide with pads of 4.2 m, goes on over courses 111 to 196. Loaded and empty sledges use it in turn.
- Levers do the rest. The original has none, so it gets those of the repaired steep ramp. Everything else is as it was, and nothing was tuned.

## Result

| | Original on `v4.28` | Repaired on `v4.28` |
|---|---|---|
| | 19.8 yr, slow case 25.9, 27,306 people, blocked | 28.9 yr, slow case 39.4, 26,031 people, too late |

The roads no longer overlap, so nothing in the geometry blocks the plan any more. It is now 1.9 years too late and still needs more people than its own limit of 25,000. It is done in time in 1% of 10,000 runs with setbacks. With one shift a day instead of two it takes 36.9 years with 16,224 people.

**The rule costs this plan a lot.** If four narrow roads go on as far as four clear each other (to course 145) and only then one, it takes 23.1 years (slow case 30.6) with 26,571 people. Then only the people limit is exceeded. That was announced beforehand as a side check, not as the result.

## Simulator Audit & Loophole Disclosure

- The narrow road is one lane for both directions. The engine uses a flat factor of 0.42 for that, which has no source.
- The crews are far longer than the 4.2 m pads. How they turn a sledge there is not designed.
- The rule looked for the highest point the narrow road can reach, so the last turns clear the wall below with almost nothing to spare.

## Modeling Dissent & Feedback Box

- Riding sledges down a slope of 52 degrees is dangerous. The engine does not judge that.
