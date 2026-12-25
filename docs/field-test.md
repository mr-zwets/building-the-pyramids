# Field Test: One Sledge, One Slope, One Corner

A plan for a university, a museum or a group of volunteers. Written by Claude on 2026-12-23. Nobody has tried it yet, and no engineer or safety officer has checked it.

**Two questions decide most of our building times, and we found no measurement of either:**

1. How long does it take to turn a loaded sledge round a corner? We assume 2 minutes.
2. How much of a working day do people really work? We assume 85%, before stops and rework.

## What you need

| | Full version | Small version |
|---|---|---|
| Stone on a wooden sledge | 2 tonnes together | 1 tonne together |
| Pull while moving, uphill at 12% (calculated) | About 5,800 N | About 2,900 N |
| Pull to start | About 6,700 N | About 3,400 N |
| People pulling, at our 120 N each | 49 | 25 |
| Others: turning crew, water, timekeepers, safety | About 12 | About 10 |

- **A slope** of about 12% (7 degrees; our roads with corners climb 12 to 15.5%), 40 m long, then a **level corner**, then 20 m more slope at a right angle. An old quarry road could do.
- **Surface:** timbers across the road with wet clay between them.
- **Corner pad** marked with chalk. Try 4.2 m square, the smallest in our plans, and 6.4 m.
- **Instruments:** a load cell between rope and sledge, a video camera above the corner, stopwatches. A scale for the sledge.

## Safety first

- A responsible person with experience in moving heavy loads approves the setup and can stop everything.
- Nobody stands below the sledge or inside the bend of a tight rope. Someone follows with chocks from the side.
- Modern ropes and fixings, chosen by that person. Nobody winds a rope round a hand or the body.
- Volunteers are adults who agreed in writing. Water, shade, first aid, and anyone may stop at any time.
- First without a load, then with a quarter of it, then half.

## Part 1: the corner (one or two days)

Try three ways, in mixed order: **levers**, **pulling round a post**, and **swinging the sledge with side ropes**. If a day is left, try a fourth: a **square, flat-bottomed sledge that never turns**, which a second crew pulls sideways out of the corner. Practise each until the time no longer drops. Then do 30 turns of each, on both pads if there is time.

Write down for every turn:

- the time from the front of the sledge reaching the pad until it stands in the new direction
- the time until sledge **and crew** have left the pad, because only then can the next one come
- the number of people, the highest pull, and anything that went wrong

If times vary by about 30%, 30 turns give the average to within about 11%.

## Part 2: the working day (three days)

One crew hauls up, walks back with an empty sledge and starts again, for a normal working day with the breaks it wants. Rest a day between test days. A camera records each minute as **hauling, turning, walking back, waiting, resting** or **repairing**.

- **Share of the day worked** = everything except resting, waiting and repairing, divided by the whole day, meals included.
- Also note the pull per person, the speed, and whether the last hour is slower than the first.
- Stop when the crew has had enough. That is a result too.

## What each result would mean

Fixed before any test. Years for our four main plans, with only that number changed. Hairpin bends on the ledge ramps are taken as 1.75 times a corner, as now. Worked out on `v4.27` on 2026-12-23 and again on `v4.28` a day later, when the steep ramp became 0.6 to 0.9 years slower:

| Minutes per corner | 0.5 | 1 | **2 (now)** | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| One steep ramp, repaired | 19.4 | 19.4 | **20.9** | 22.4 | 23.8 |
| One rubble ramp, repaired | 17.9 | 17.9 | **22.1** | 26.4 | 30.8 |
| Steep ramp, then ledge ramps | 23.1 | 24.4 | **27.7** | 30.9 | 34.2 |
| Leaning ramp, repaired | 22.3 | 22.6 | **25.5** | 28.4 | 31.4 |

| Share of the day worked | 65% | 75% | **85% (now)** | 100% |
|---|---:|---:|---:|---:|
| One steep ramp, repaired | 26.4 | 23.3 | **20.9** | 18.1 |
| One rubble ramp, repaired | 27.0 | 24.0 | **22.1** | 20.0 |
| Steep ramp, then ledge ramps | 30.5 | 28.9 | **27.7** | 26.3 |
| Leaning ramp, repaired | 29.1 | 27.0 | **25.5** | 23.9 |

- **Corners of about 1 minute:** all four plans take under 27 years.
- **Corners of 3 minutes:** the ledge ramps and the leaning ramp miss 27 years, and the rubble ramp barely makes it (26.4). **At 4 minutes** only the steep ramp still fits, because most of its stone never turns a corner.
- **A crew that cannot get the sledge round on 4.2 m:** plans with corners that small do not work as drawn.
- **Whatever the result,** we use the measured average and its spread, also if our plans get worse.

## What it cannot show

- **How the pyramid was built.** It shows what people can do, not what the builders did.
- **What a trained crew could do after years.** Volunteers are probably slower, so their times are more likely too long than too short.
- **Heavier loads.** The lowest blocks weigh about 5 tonnes and the granite beams 25 to 70.

It also gives three numbers we lack for free: the friction of a sledge on wet clay, how well feet grip it, and the pull a person keeps up all day ([why that matters less than we thought](ai-workflow/pull-decisions.md)).

Calculations: `uv run python scripts/field_test_stakes.py`. With `grid` behind it, it gives both numbers varied at once.
