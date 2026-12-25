# Second brainstorm with Astra: decisions before running

Written by Claude on 2026-12-25, engine `v4.29`, **before either design was run**. Astra got the text of the two pages, two pictures and a summary of our results, not the simulator. The engine does not change.

## Known beforehand

In the repaired steep ramp the ramp ends at 101 m. There the possible traffic drops from 288 to 107 blocks a day (course 137 to 138). The change of method takes 0.35 years. From there on the road sets the pace, not the quarry: courses 139 to 152 take 1.43 years to lay and 0.13 years to cut.

## 1. Two short roads at the head of the steep ramp

Astra: split the traffic at the head of the ramp over two roads, for as long as both fit.

- **Change:** the open channel starts on two opposite sides instead of one. It goes back to one at the highest course where the engine still finds that two roads clear each other. After that the plan is as before.
- **Same** widths, slopes, corner pads and crews.
- **Not the same as Astra's drawing.** Its two roads mirror each other and leave from one spot. The engine knows roads that start on opposite sides. Reaching the second one means crossing the building, about 72 m on the flat.
- **Expected:** 0.5 to 1.0 years faster, so about 20 years. Astra's own upper bound for 101 to 110 m is 0.8.

## 2. Granite that starts to rise at 20 m

Astra: our test made the beams wait on the ground, so all had to be ready before the first course. At 20 m they have the first years of building to be shaped in.

- **Change** to the [rising granite plan](../../plans/agent-runs/2026-12-25-edge-ramp-rising-granite/trace.md): a straight stone ramp of its own on the south side, 1 in 10, up to 20 m, brings the beams. From there they rise with the building.
- **Width and ropes** as the granite ramp of "Ramp outside": 19 m, 28 ropes of 85 mm.
- **Expected:** the wait of 5.1 years mostly disappears, so 36 to 37 years. The beams still need about 240 people on the levers.

**One end at a time** is a sum, not a run: half the people (about 121 where 160 fit) and twice as many bites. As a side check the bites take twice as long.

## Not run

- **Rolling with longer stages.** Already tried: 40 m stages, one-minute stops and less resistance still took 53 years. Of the 662 person-seconds per metre 300 go to pulling and 362 to stopping, laying the rope again and walking back.
- **Two blocks on one sledge, and corners cut off at 45 degrees.** Interesting, but the engine has no rule for either.

Results are added below whatever comes out.
