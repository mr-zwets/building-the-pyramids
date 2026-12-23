# Trace: A Rubble Ramp That Leans on the Pyramid but Stands on the Ground

> **Note by Claude, 2026-12-23.** On `v4.26` this plan is blocked as drawn: its open road cuts into itself near the top, because corner pads are level. A [repaired version](../2026-12-23-leaning-rubble-ramp-repaired/trace.md) is possible. The figures below are from `v4.25` and `v4.24`.

Made by Claude on 2026-12-23. This is not a blind design: it tests an idea ascribed to Stadelmann, "a larger ramp leaning against the pyramid flank" (as summed up by [a critic](https://cheops-pyramide.ch/khufu-pyramid/ramp-models.html)). All sizes are ours. The rules were [written first](../../../docs/ai-workflow/v4.24-decisions.md).

## The plan

1. **To 65 m:** a stepped stone ramp on the south side, slope 22%, for the blocks and all granite (from the [Traditionalist](../2026-12-23-traditionalist-staged/trace.md)).
2. **65 to 86 m:** a ramp of rubble and clay over the south and east faces, slope 14%, road 18 m wide. Its foot lies up to 83 m outside the base. It takes about 1.05 million m³.
3. **86 to 130 m:** one channel left open in the pyramid's edge, two lanes up and one down.
4. **The tip:** levers.

## Result

25.9 years, slow case 32.0, 15,399 people, 13 conditions (`v4.25`). **Possible, and no joint with the face is needed.** It is done within 27 years in 18% of runs with setbacks.

| Same number of quarry benches | 2 | 3 | 5 |
|---|---:|---:|---:|
| This plan | 30.4 yr | 25.9 yr | 22.5 yr |
| The same without the leaning ramp (channel from 65 m) | 30.2 yr | 26.0 yr | 22.3 yr |
| Traditionalist (ramps fixed to the face with 31 kPa) | 27.7 yr | 23.4 yr | 19.7 yr |
| Engineer, one steep ramp | 29.0 yr | 23.1 yr | 19.0 yr |

**So the leaning ramp stands, but it does not save time.** It is faster to use than a channel, but its rubble has to be brought up the stone ramp, which costs about as much.

## How it was tuned

On `v4.25` its corner pads overlapped near the top, so the channel was ended at course 188 instead of 190. The figures below are from `v4.24`.

203 different variants were run, 59 of them twice because a rule changed in between. Without a channel, with levers above the leaning ramp, the best took 55 years. Once round the pyramid from the ground, the best took 37. The plan kept is the one with three benches and the smallest shortage of quarry stone; two others were up to 0.2 years faster.

## Simulator Audit & Loophole Disclosure

- **The rule for the fill changed after the first runs, in this plan's favour.** At first all rubble came up the leaning ramp itself, which gave 44 years for the best plan of this type. About 95% of the body lies below the top of the stone ramp, so that part now uses the stone ramp's lanes, and is charged there.
- **The body's overlap with the stone ramp on the south side is not subtracted** (`src/pyramids/bounds/leaning_ramp.py`). That is against the plan.
- **The slope of the ramp's end** is taken as steep as its sides.
- **The heap for the rubble is too small.** 1.55 million m³ must go somewhere; the main heap holds 1.2 million. It is a condition.

## Modeling Dissent & Feedback Box

- **The queens' pyramids stand on the east side.** The engine does not know where they are, or when they were built. The west side gives the same time, but the western cemetery lies there.
- **The road arrives in the middle of the south side.** If the stone ramp stood at one end, the leaning ramp could climb higher.
- **70 m of room on the north side** rules out a full turn above that height. A wall at the foot could shorten it; the engine cannot express that.
- **Trace to look for:** rubble and clay against the lower casing, and a foot of up to 83 m on the bedrock. Remains of rubble ramps are known at Giza, but none this large has been reported on the sides.
