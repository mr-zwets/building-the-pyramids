# Trace: one steep ramp with rolling blocks

Written by Claude on 2026-12-25, engine `v4.29`. It is the [repaired steep ramp](../2026-12-23-engineer-one-steep-ramp-repaired/trace.md) with one change, [fixed before the run](../../../docs/ai-workflow/v4.29-decisions.md): on the steep ramp the blocks are made round with wood and rolled. Higher up they go on sledges as before.

## Result

| | Sledges | Rolling | Rolling with an endless rope (side check) |
|---|---:|---:|---:|
| Years | 20.9 | **64.2** | 26.0 |
| Slow case | 28.6 | 86.6 | 35.1 |
| People at the busiest time | 17,787 | 13,682 | 15,296 |
| Crew for a block of 2.6 t on the ramp | 111 | 45 | 45 |
| Speed of the block | 0.30 m/s | 0.07 m/s | 0.15 m/s |

**Too late by far.** The crew is less than half as large, but the block moves at a quarter of the speed.

- **The rope halves the pull and the speed.** The crew walks two metres for every metre of the block. On a slope it therefore also lifts its own weight twice as high.
- **The stops halve the speed again.** After 15 m the block is wedged and the rope is laid again.
- **It does not save work.** Per metre of ramp a sledge costs about 380 person-seconds, a rolling block about 670, and about 310 with an endless rope.
- **Kinder guesses do not rescue it.** With stops of one minute instead of two it takes 48.8 years. With stages of 40 m, stops of one minute and a resistance of 0.15 it takes 53.3. With an endless rope and 0.15 it takes 25.4.

This says nothing against rolling on level ground, where nobody has to climb. In Parry's trial two or three people pushed the block along there. We did not test that: the haul from the quarry does not set the pace in this plan.

## Simulator Audit & Loophole Disclosure

- The time to lay the rope again and to strap the wood on has no source.
- Wear of the wood and of the road is not charged.
- The engine refuses rolling on roads with corners, because no trial is known.

## Modeling Dissent & Feedback Box

- The safety gap of 25 m between crews is kept behind the free road a rolling crew needs. That may count some room twice. Even without the gap a lane would pass less than half as many blocks as with sledges.
- The plan keeps the lanes of the steep ramp. Smaller crews might fit in narrower lanes, so more lanes. That would be a new design.
