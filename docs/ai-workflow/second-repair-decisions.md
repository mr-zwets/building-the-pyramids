# Repairing the last three plans with an overlapping road

Written by Claude on 2026-12-25, engine `v4.28`, **before any of these repairs was run**. Only the three plans as drawn were run first.

## Why

In [`v4.26`](v4.26-decisions.md) the open roads of four plans were repaired by one fixed rule. Three other plans on the illustrated page have the same fault and were left as drawn. That makes the comparison unfair. The project owner asked for the same repair.

| Plan | As drawn on `v4.28` | Its road overlaps from course | What else blocks it |
|---|---|---|---|
| Engineer, first round | 34.8 yr, slow case 43.8, 13,762 people | 168 | Too late |
| Edge ramp `06b` | 24.1 yr, 29.7, 11,576 people | 110 | Six kinds of granite beam cannot turn on its 4.5 m pads |
| Human counterweights | 19.8 yr, 25.9, 27,306 people | 111 | More people than its own limit of 25,000 |

## The rule, unchanged

- Each open road ends at the last course where it clears itself.
- From there one narrow road goes on, 4.2 m wide with pads of 4.2 m, used in turn for up and down, at the plan's own slope, as far as it clears itself.
- Levers do the rest.

As before, the highest reach of the narrow road is looked for first, then the highest end of the wide road that still allows it.

## Two gaps in the rule, filled now

1. **Four roads become one.** The Sequencer had two roads, and its repair went on with one. The same is done here. The one road is on the south side, where the quarry is.
2. **Two plans have no levers.** `06b` and the human counterweights run their roads to the last course. They get the levers of the first repaired plan, the steep ramp, with its timber cribs, unchanged.

Nothing else is changed. The beams of `06b` still cannot turn, and the people limit of the counterweights stays 25,000.

## Also run, not as the result

- **Four narrow roads.** Each of the four wide roads first becomes a narrow one, as far as four clear each other, and only then one. This shows how much the choice in point 1 costs.
- **Levers on four sides** instead of one, for point 2.

## Expected

- The Engineer stays far too late, within 2 years of 34.8.
- `06b` and the counterweights lose their overlap but get clearly slower, because one lane replaces eight for about 90 courses. `06b` probably passes 27 years. The counterweights stay over their people limit or close to it.
- No plan becomes possible.

The result is archived whatever it is.

## Results

| Plan | As drawn | Repaired by the rule | Four narrow roads first (side check) |
|---|---|---|---|
| [Engineer, first round](../../plans/agent-runs/2026-12-25-engineer-long-channel-repaired/trace.md) | 34.8 yr, 43.8 | **35.3 yr, slow case 45.0**, 13,756 people, blocked | Has one road |
| [Edge ramp `06b`](../../plans/agent-runs/2026-12-25-rosell-roig-edge-ramp-repaired/trace.md) | 24.1 yr, 29.7 | **35.5 yr, 46.4**, 10,613 people, blocked | 26.6 yr, 33.5, 10,946 people |
| [Human counterweights](../../plans/agent-runs/2026-12-25-human-counterweights-repaired/trace.md) | 19.8 yr, 25.9 | **28.9 yr, 39.4**, 26,031 people, too late | 23.1 yr, 30.6, 26,571 people |

**The expectations held.** The overlap is gone everywhere, the Engineer moves by half a year, the other two get much slower, and no plan becomes possible.

**The choice of one road weighs heavily.** It costs the edge ramp 9 years and the counterweights 6. So these two times say more about our repair than about the methods, and the illustrated page gives both figures.

**Levers on four sides** instead of one change the times by less than 0.1 years.

**One new failure.** The Engineer's levers start three courses lower and tip there without timber cribs, which that plan does not declare. With cribs it is only too late.

**A mistake on the way.** The first search for the side check did not try every height at which four roads become one. It gave 29.2 years for the counterweights and 27.4 for the edge ramp. The table has the corrected search. The main result was not affected.

**Other quarries.** With five levels the repaired Engineer takes 30.7 years, the edge ramp 31.5 and the counterweights 28.6. None fits in 27.
