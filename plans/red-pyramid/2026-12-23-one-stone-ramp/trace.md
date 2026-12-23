# Red Pyramid with Old Kingdom methods: one straight stone ramp and levers

> **Note by Claude, 2026-12-23.** Written by a design agent on engine `v4.24` and kept as delivered, apart from file paths. Test plans and scripts it names were not archived. The errors it reports were then fixed: on `v4.25` it is still possible, with 4 conditions (13.1 years) ([decisions](../../../docs/ai-workflow/v4.25-decisions.md)).

## Design

One straight ramp stands on the ground against the west face, slope 0.13, run 746 m (its foot is 644 m from the base).
It has 6 lanes up and 2 down (24 m road) to 68.8 m (course 95), then 3 up and 1 down (12 m) to 97.0 m (course 134).
Gangs pull sledges over wetted clay and sleepers with four 0.05 m ropes. Levers raise the last 11 courses (0.04% of the stone).
Oxen are not used. No novel assumption, no bond with the pyramid face, one 8.5 h shift.

The site has no granite. megalith_plan is the schema default. It costs 0.0 years, no ramp and no people; changing its
slope and width leaves the result at 13.11 years (tests.py, case 3).

## Result (the same ramp for all three crews)

| Plan | Cap | Benches | People | Base | P50 | P90 | Robustness |
|---|---|---|---|---|---|---|---|
| plan.yaml | 20,000 | 5 | 17,256 | 13.1 | 16.1 | 18.1 | 68% (400 draws) |
| plan-15k.yaml | 15,000 | 4 | 14,543 | 14.7 | 17.2 | 19.5 | 36% (CLI, 100 draws) |
| plan-10k.yaml | 10,000 | 2 | 8,942 | 22.1 | 24.2 | 27.0 | 44% (CLI, 100 draws) |

Verdict: CONDITIONAL, no failing gate, no deadlock. Conditions: (1) levers on 0.77 m steps need scaffolding that is not
charged; (2) the 69 m and 97 m stone ramp is checked only as one rigid block. Temporary fill 737,858 m3, nearly all stone.
G2 has only 6.7% margin at course 134. P50 and P90 come from 100 random runs, so expect some noise.

## Stone laid after the first course

Method: volume of core (without bedrock and voids) plus casing. Course ends come from BuildSchedule.plain_course_ends()
of evaluate_engine2_supply: lift_days / 300 days plus pause years, but no course before its own stone (and the ramp's) is cut.
Within a course the stone is spread evenly. About 1.3 years (2.0 for 10k) of ramp building come before the first course.

| Plan | Site values | 1 y | 2 y | 3 y | 4 y | 6 y | 8 y | Course 30 done | Total |
|---|---|---|---|---|---|---|---|---|---|
| 20k | central | 19.8 | 38.9 | 56.7 | 71.6 | 91.7 | 98.7 | 2.53 | 13.1 |
| 20k | least stone | 22.3 | 43.5 | 61.7 | 75.6 | 94.2 | 99.4 | 2.20 | 12.4 |
| 20k | most stone | 18.0 | 35.3 | 51.8 | 67.0 | 89.6 | 98.1 | 2.86 | 13.6 |
| 15k | central | 19.9 | 38.7 | 53.2 | 64.1 | 82.5 | 94.8 | 2.62 | 14.7 |
| 15k | least stone | 22.3 | 41.8 | 55.8 | 66.9 | 85.2 | 95.9 | 2.35 | 14.0 |
| 15k | most stone | 18.0 | 35.3 | 50.9 | 61.9 | 80.4 | 93.3 | 2.91 | 15.3 |
| 10k | central | 17.6 | 29.7 | 36.8 | 43.8 | 57.1 | 69.3 | 4.70 | 22.1 |
| 10k | least stone | 17.6 | 30.7 | 38.8 | 46.0 | 59.7 | 72.2 | 4.20 | 21.3 |
| 10k | most stone | 17.2 | 28.5 | 35.4 | 42.1 | 55.1 | 67.1 | 5.14 | 22.7 |

Lifting alone, without waiting for the quarry (central): 20k 19.8, 38.9, 56.8, 73.0, 95.8, 99.5; 10k 20.0, 39.4, 57.9, 75.0, 96.6, 99.9.
Course 30 lies between 21.00 and 21.72 m. "Least" and "most" set bedrock, voids and both densities to the ends of their
ranges in site.yaml; everything else stays central.

## What was tried

Every run is in log.txt and its plan is in runs/ (24 plans). In short:

- 01 one rubble ramp with levers from course 111: 33.3 years, spoil over the sink (1.88 of 1.5 million m3), ramp base wider
  than the usable face. Levers above 80 m alone took 9.7 years. 02 two rubble ramps: 39.4 years, 3.45 million m3.
- 03 mudbrick walls: G3 fails at 52.9 m (safety factor 0.62) and at 79.7 m (0.41).
- 04 stone walls: 25.3 years. Taking the ramp nearer the top removes most of the lever time.
- 05 to 09 three-width ramps, slope 0.15 and two ramps: 15.7 to 17.0 years.
- 10 to 18 two-width ramps: 13.1 to 16.0 years. 15 (13.11) was chosen. 19 rubble at 0.15: 29.4 years.
- 20 the same ramp as a Hatnub ramp at 0.20: 13.14 years with 430,000 m3 of fill. No gain in time, so not chosen.
- 21 to 24 the chosen ramp with 15,000 (4 and 3 benches: 14.7, 17.3 years) and 10,000 (2 and 1 benches: 22.1, 32.8).

Evaluations: 24 plans, 4 repeats to read messages, 9 for the timeline, 3 with the CLI, 7 tests = 47, plus 6 plan look-ups
of engine 1 alone. The 400 robustness draws and the CLI's own draws are not counted.

## Assumptions

| Assumption | Source |
|---|---|
| Friction 0.18, pull 120 N, power 80 W, quarry 0.19 m3 per worker-day | evidence/primitives.yaml |
| 300 days a year, 8.5 h | schema defaults, unsourced |
| 5 (or 4, 2) benches on a 900 m face | bench count unsourced; face see below |
| Crew spacing, lane gap, lever cycle 2,700 s, 0.1 batter | evidence/engine-constants.yaml, mostly judgement |
| A dry-laid stone ramp 97 m high | unsourced; far larger than any ramp I know to be attested |
| Straight ramps, sledges, wetting, ropes, levers in the Old Kingdom | general knowledge, no source looked up |

Sensitivity of the total (base 13.11): quarry rate 0.07 gives 27.8 years, 0.35 gives 12.5; lever cycle 220 s gives 12.6;
ramp side batter 0.27 gives 15.8 years and 1.28 million m3. The quarry rate is the weakest assumption for time, the tall
stone ramp for buildability.

## Expected traces

Ramp footings up to 644 m west of the base, about 700,000 m3 of ramp stone in heaps or reused, and a quarry of about 2.6 million
m3 with waste. I did not check whether these were found, because reports on this site could have shown me the dates.

## Building time remembered from training (written after the plan was final)

I remember that Stadelmann's excavations found dated marks on blocks of the Red Pyramid: one low down with the 15th cattle
count of Sneferu, and others some 30 courses up dated about two to four years later. I also remember estimates of the whole
building time of about 17 years, and a shorter one of about 10 to 11 years (Krauss). I may have details wrong.
This knowledge was present while I worked, and the question about course 30 brought it to mind. No setting was chosen or changed because
of it: the ramp was picked as the fastest run in the log, and the crews by the 20,000, 15,000 and 10,000 limits. I cannot prove
that it had no influence, so this is not a blind result. I also saw the file names in plans/ in a directory listing, not their contents.

## Compared with published ideas

After the design was final I read only the lines on straight ramps in docs/theories.md. This is the classic straight
ramp to near the top (listed there under Petrie and Edwards), with stone sides instead of rubble slopes. Its known weakness,
volume growing with the cube of the height, showed up in runs 01, 02 and 19.

## Site file errors

1. Slope and height disagree. 105 m over a half base of 110 m is 43.67 degrees; the stated 43.37 degrees gives 103.9 m. courses.csv follows 105 m.
2. Block mass and size disagree. Course 1: 2.0 x 1.2 x 0.7241 m x 2,250 kg/m3 = 3,910 kg, but the file says 2,400 kg. With the
   mass that follows from the size the plan takes 11.2 instead of 13.1 years (tests.py, case 2).
3. All 145 courses are 0.7241 m high (105 / 145). This is a division, not a survey, so the height of course 30 is not evidence.
   From memory the real pyramid has about 160 courses, thicker near the ground (not checked).
4. Quarry distance (450 m) and face (900 m) equal the values for Khufu's quarry at Giza. They look copied. The face sets the quarry
   rate, and so the time of all three plans.
5. The quarry has no edge, extent or volume, so quarry.py:366 returns None and no stone check runs. These plans need about 2.58 million m3 of rock.
6. The sink (1.5 million m3) and the four run limits are round numbers credited to a general book; Bent and Meidum have similar ones.
   A bedrock knoll up to 5 m has no source of its own, and the bedrock share is labelled T1 (direct measurement) without a measurement named.

## Simulator Audit & Loophole Disclosure

1. **The overturning check of a solid stone ramp cannot fail.** gate_common.py:85-95 tests a sideways load of 0.10 g. With batter 0.1 the
   safety factor is 2 + 10 x road / height, so it is above 2 for any height. Test: test-thin-wall.yaml, a stone wall 97 m high with a 3 m road, gets 2.36 in G3
   and fails only on time. My own ramp passes with this check, so its G3 result is weak evidence.
2. **A missing quarry measurement passes silently** (quarry.py:251 and 366). The ramp's foot lies 644 m out and the quarry is 450 m away. If both are
   on the west side the ramp covers part of the quarry; nothing says so. Even with a measured quarry only south ramps are checked (quarry.py:287).
3. **Casing is not hauled from the river to the pyramid.** supply.py:198-204 and g6_throughput.py:223 charge core only. Hand calculation: 182,000 t up 28 m and over
   an assumed 2 km is about 6e5 worker-days, or roughly 150 people over the build. Small.

Suspected: a smaller crew lifts faster (8.62 years at 10,000 against 9.31 at 20,000 for the same ramp), because the credit for ramp stone in
g6_throughput.py (in_series) grows when the ramp is built more slowly. The total still behaves, but the curve of early courses is slightly flattered.

## Modeling Dissent & Feedback Box

1. **Narrowing a ramp stops the whole site for 0.20 years** (g6_throughput.py:526), although lanes can be closed one at a time. Changing to levers costs 0.35 (line 522).
   Together 0.55 of the 13.1 years, unsourced.
2. **Levers get 2,700 s per step at every size of block.** The band is 220 to 5,400 s. The low end shortens this plan by 0.5 years, and it decides
   whether plans with more levers are usable at all (run 01).
3. **Ramp walls of rubble masonry in clay, stepped inside, cannot be expressed.** The choice is loose slopes, mudbrick or dressed stone.

## Reproduce

    nice uv run pyramids eval plans/red-pyramid/2026-12-23-one-stone-ramp/plan.yaml --micro-des --shocks 100
    nice uv run python plans/red-pyramid/2026-12-23-one-stone-ramp/final.py    # timeline
    nice uv run python plans/red-pyramid/2026-12-23-one-stone-ramp/tests.py    # tests
    nice uv run python plans/red-pyramid/2026-12-23-one-stone-ramp/robust.py   # robustness
