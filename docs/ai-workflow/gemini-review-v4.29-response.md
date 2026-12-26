# Two Gemini Reviews of `v4.28` and `v4.29`, and Our Answer

2026-12-26. Two separate Gemini sessions reviewed `git diff 9759bc9 HEAD -- src evidence`. The table lists every finding of both, in our words. Every point was checked in the code before anything was changed. Changes: [v4.30-decisions.md](v4.30-decisions.md).

| Finding | Reviews | Our answer |
|---|---|---|
| The ramp trip of rising granite takes no time | both | **Right, fixed.** It now takes 0.43 years. Both expected later plans. They stay as they are, because the beams arrive while the builders wait for the quarry |
| That gap makes the steep ramp 0.46 years faster if its granite is said to "rise" | second | **Right, closed** by the same fix |
| A declared slope can switch off the checks of the delivery ramp | first | **Right, fixed.** No archived plan used it |
| Haulers billed in the wrong courses; two shifts billed as one | both | **Right, fixed.** The two plans with granite from 20 m need about 530 people fewer |
| More lever crews than beams | second | **Right, fixed.** No archived plan is affected |
| The strip for the next quarry level mixes rock and usable stone | both | **Right, fixed.** Rubble ramp 0.15 years faster, steep and leaning ramp 0.1 |
| Deeper quarry levels should open more slowly | both, as a question | **No.** The 0.55 is a shorter face, not crowding. The constant now says so |
| Granite cutters idle while the first ramp is built | first | **Right, fixed.** Rising granite from the ground 0.24 years faster |
| Waiting for levers and for the quarry is counted twice | first | **Wrong.** A course ends at the later of the two. A test records it |
| Waiting is compared with the laying time before the quarry is known | both | True, but harmless for the same reason |
| Rolling blocks need rope room on the way back | both | **Right, fixed.** No effect on the result |
| Wood, wear and crushing of rolling blocks and packing not charged | both | True. Listed as not simulated; the plan takes 64 years without them |
| Beams lifted whole, not one end at a time | second | Fair. The stricter choice stays |
| Limestone roof beams not checked for uneven lifting | first | True, harmless: 0.4 MPa by hand |
| Quarrymen billed before all levels are open | both | True for plans that peak in the first three years. None does |

Both reviews redid and confirmed: the opening of quarry levels, the pull and pace of rolling blocks, the bending of beams and levers, and all three changes of `v4.28`.
