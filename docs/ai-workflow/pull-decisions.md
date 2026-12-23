# How Hard Can a Person Pull? Decisions Before the Search

Written by Claude on 2026-12-23, after [the sealed test](sealed-test/results.md) and before searching or running anything.

**Why now.** Rosell Roig lets each person pull 200 to 300 N. We use 120 N, the median of nine published values for pulls kept up for hours. Our times were 13 to 28% longer than his. The pull is one possible cause.

**The question.** Do those nine values fit this work? A crew pulls a sledge up for a while, then walks back empty. That is work with breaks, not a steady pull all day.

**Rules**

1. The number changes only for measured pulls or field records of comparable work: loads dragged by people, repeated over hours or days. Whether a new value brings us closer to Rosell Roig is no reason for or against it.
2. Pulls of seconds or minutes, modern athletes and safety limits do not count as a daily pull. They are listed.
3. A value needs its force or enough to work it out (weight, friction, people), its duration and a source I have read. If friction is only assumed, it is marked as weak.
4. If the search finds fewer than three usable new values, the number stays and the gap is written down.
5. Force and speed go together. A person who pulls harder at the same power walks more slowly, so any change is judged with the speed.
6. Any change is calibration after the test. It gets a new engine version, a review and new numbers for all plans.

## Results

**The pull stays at 120 N.** Seven web searches on 2026-12-23 (hauling sledges on snow, moving large stones, boat towing, handcarts, forestry) found no new measured pull kept up over a day. The Antarctic study that measured it with a strain gauge refuses automated access, as it did before. Fewer than three new values, so rule 4 applies.

**The gap.** One source we already use suggests that breaks matter: the pull that three in four working men find acceptable is 120 N over 61 m every 2 minutes, and 208 N every 30 minutes (Garg 2014, fitted to Snook and Ciriello). A crew on our ramps hauls much farther than 61 m, so this cannot be carried over. A test with people pulling a sledge up a slope for a day would settle it.

**The pull is not why our times are longer.** I had guessed that it was. With his 300 N our stacking time at 7 degrees drops only from 15.8 to 14.9 years; his is 13.7. People who pull harder at the same power walk more slowly, and the corners set the pace.

| Changed alone, 7 degrees | Our stacking time |
|---|---:|
| Nothing | 15.8 yr |
| Pull 300 N | 14.9 yr |
| Every working hour counts, not 85% | 13.5 yr |
| Turn at a corner 1 minute, not 2 | 11.1 yr |

**What does explain it.** Halfway up, our gap between sledges is 235 seconds and his is 240, so we nearly agree. But of the 10 hours we count about 78%, after pauses, stops and rework; he counts all of it. Our lowest blocks are also heavier than his: 4.8 against 2.3 tonnes, so they come less often: about 1,020 a day in the lowest courses, where his fixed 4 minutes gives 1,800.

**For our own plans the pull hardly changes the time either:**

| Plan | 120 N | 196 N | 300 N |
|---|---|---|---|
| One steep ramp, repaired | 20.2 yr, 17,485 people | 20.2 yr, 16,664 | 22.2 yr, 15,740 |
| Minimalist, repaired | 22.1 yr, 19,234 | 22.2 yr, 17,938 | 23.0 yr, 17,003 |
| Traditionalist | 27.7 yr, 11,884 | 27.5 yr, 11,405 | 27.4 yr, 11,152 |
| Leaning ramp, repaired | 25.5 yr, 15,546 | 25.6 yr, 14,631 | 26.2 yr, 14,009 |

**So the numbers worth measuring are the time per corner and the share of the day that is really worked.** Neither has a source. [A plan for a field test](../field-test.md). The engine is unchanged. Reproduce: `uv run python scripts/pull_and_time_check.py`.
