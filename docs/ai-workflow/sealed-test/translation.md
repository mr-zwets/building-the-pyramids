# From His Inputs to Our Plans

Written by Claude on 2026-12-23, before the engine ran on any of these plans and without seeing his results. The inputs come from [`inputs-raw.json`](inputs-raw.json). Reproduce: `uv run python scripts/sealed_test_translate.py`.

**What I already knew:** the published 13.8 to 20.6 years, 4 to 6 minutes between sledges and about 24 to 25 haulers. I also knew our own times for plan `06b`.

## What we take over

| His input | In our plan |
|---|---|
| Slopes of 6, 7 and 8 degrees | Grade 0.10510, 0.12278, 0.14054 |
| Roads: 16, 8, 4, 2 and 1, changing at 7.1, 14.91, 130.64 and 141.29 m | Courses 1-6, 7-15, 16-187, 188-204 and 205-210, the nearest by height. His last road ends at 144.84 m; ours goes on to the top |
| Road 3.8 m wide | 3.8 m |
| 10 hours a day, 6 days a week, no seasonal break | 10 hours, 313 days a year |
| A stop every 6 hours, 5 to 12 minutes | 97.7% of the time available |
| U3: block of 2,267.96 kg, friction 0.2 | The same |
| U3: pull 200 to 300 N, 300 N in the text | 300 N, his only single value. With the known 24 to 25 haulers this choice is not blind |

## The hard part: roads up and roads down

He has separate roads for going up and coming down, for example 3 up and 1 down. Our plans can only put lanes side by side in one road. No version fits fully:

| Version | Loaded lanes (his: 3) | Open roads (his: 4 of 3.8 m) | Use |
|---|---|---|---|
| **`scored`**: 3 roads, each split in a lane up and a lane down of 1.9 m | 3 | 3 of 3.8 m | **Scored** |
| `all-roads-shared`: 4 roads of one lane, used both ways | 4 shared, which the engine counts as 1.7 | 4 of 3.8 m | Reported only |
| `wide-roads`: 3 roads with two lanes of 3.8 m | 3 | 3 of 7.6 m | Reported only |

`scored` is closest on both counts, and its narrow lane holds people two by two, as he describes. It leaves out the road down, so about a quarter too little stone is left open and filled in later, and near the top slightly too much deck is free (61% instead of 56% at course 187). A fourth version, 3 roads with lanes of 2.19 m, would match the volume but not his road width; it is not used. The lower phases follow the same rule: 12 of 16 roads and 6 of 8. The top two phases have roads used both ways, which we can express directly.

## What our plans cannot express

These stay as they are in the engine or the site data. The word in brackets says what that does to our time compared with his inputs:

- **Pull per person (slower).** He gives 200 to 300 N. Our engine uses 120 N, so about 56 people per block of his size at 7 degrees instead of 24. Only U3 uses his value.
- **Working time (slower).** Of his 10 hours the engine counts 85% as productive, of the 97.7% available time 98%, and it adds 4.5% for rework. We could have raised the inputs to undo this and did not.
- **Straight roads low down (slower).** His 16 and 8 roads do not turn. Every edge ramp in our engine does, in courses 1 to 15.
- **His time between sledges.** It was withheld, because it may be an outcome. If he chose it himself, we replace one of his inputs with our own calculation. That matters for reading U1 and U2.
- **Friction 0.2.** The nearest surface is wet clay on sleepers with 0.18, as in `06b`. Our wet sand has 0.31. Slightly faster.
- **Blocks and courses.** He has equal blocks of 2.27 t and courses of 0.71 m. We use the measured courses.
- **Speeds** of 0.15 and 0.2 m/s, **corner delay** of 2.8 minutes and **18 m per team.** The engine works out its own.
- **Rock core.** Ours has one inside the pyramid; he gives none.
- **Corner platform** of 5.64 m and parapet. He calls them refinements and does not say that the timed design uses them. The pads stay 4.5 m, as in `06b`.
- **Empty sledges** come back on the same road in ours, also round the corners (slower).
- **People four by four** in the top two phases, where he has them two by two (faster).
- **Small things:** height and side clearance of the road, distance between rows of people, and his slightly different base and height. For courses 205 to 210 the engine fills in more stone than there is, about 900 m³.
- **His phase heights** are given for 7 degrees. We use them for all three slopes.

## Check

A second Claude agent checked this without seeing the results and without running the engine. It found no wrong number and nothing that calls for another plan, and chose the same version itself. It found that this text left out the pull, the working-time factors, the straight roads and the withheld time between sledges. They were added before the prediction; the plans did not change. [`mapping.sha256`](mapping.sha256) seals the plans, this text and the script.
