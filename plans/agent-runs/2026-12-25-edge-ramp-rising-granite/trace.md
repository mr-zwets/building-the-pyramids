# Trace: edge ramp with granite that rises with the building

Written by Claude on 2026-12-25, engine `v4.29`. The idea came from Astra in a [brainstorm](../../../docs/ai-workflow/brainstorm-2026-12-25.md). It is the [repaired edge ramp](../2026-12-25-rosell-roig-edge-ramp-repaired/trace.md) with one change, [fixed before the run](../../../docs/ai-workflow/v4.29-decisions.md): the granite beams lie on the ground from the start, and four crews lever them up after each course.

## Result

| | Granite up the edge ramp | Granite that rises |
|---|---:|---:|
| Years | 35.8 | **40.7** |
| Slow case | 46.7 | 52.4 |
| People at the busiest time | 10,608 | 11,268 |
| Verdict | Blocked: six kinds of beam cannot turn | Not blocked, far too late |

- **The corners no longer matter.** That is what the idea is for, and in the model it works.
- **The price is a wait of 5.1 years.** All beams must be shaped before the first course is laid. Without that wait, for example by shaping them on the building while they rise, it would take about 35.6 years, the same as before.
- **Raising never holds up the laying.** Four crews keep up with every course.
- **Bending is no danger.** A beam held at its two ends only bends to about 1 MPa. The weakest value we use for granite is 10. The brainstorm called this what could kill the idea. That was wrong.
- **The levers are crowded.** The heaviest beams need 242 people at once and there is room for about 160. Raising one end at a time would halve that. The engine does not do so.

**Side check:** in the steep ramp plan the same change makes things worse, 25.6 years instead of 20.9. That ramp can carry the granite anyway.

## Simulator Audit & Loophole Disclosure

- How blocks are laid under a raised beam, how the chambers are built between the beams, and a beam that slips off its packing are not simulated.
- One day per beam for the final setting, and 10 minutes per bite of 5 cm, are guesses.

## Modeling Dissent & Feedback Box

- The wait depends on the pace of shaping granite, which is poorly known, and on two years of preparation that the engine gives every plan.
